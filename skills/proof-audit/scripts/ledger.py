#!/usr/bin/env python3
# Viafex: from milestones to a readable proof
# Copyright (C) 2026 Hyunseok Kim
# SPDX-License-Identifier: GPL-3.0-or-later
# With an additional permission for the documents it produces; see EXCEPTION.md.
"""Proof ledger tool shared by proof-map, proof-prove, proof-audit, proof-write.

  ledger.py free NAME [NAME ...]      which of these folder names can still be used
  ledger.py init NAME                 create the folder NAME with an empty ledger NAME/proof.md
  ledger.py list                      every ledger below the current folder, and where it stands
  ledger.py use NAME OTHER            enter the theorem proved in the folder OTHER as a base fact of NAME
  ledger.py check NAME                report structural errors and warnings
  ledger.py next NAME                 say which skill acts next, and on which cell
  ledger.py packet NAME ID            print only what an auditor of ID may see
  ledger.py policy NAME BASE          what the user allows as base: attached, library or open
  ledger.py confirm NAME HOW       record that the user confirmed the milestones
  ledger.py proved NAME ID            proof written, ready for audit
  ledger.py pass NAME ID [NOTE]       audit passed
  ledger.py fail NAME ID REASON       audit found a gap (back to proof-prove);
                                      start REASON with LAYOUT if only the line length is at issue
  ledger.py stuck NAME ID REASON      cannot be filled as stated (back to proof-map)
  ledger.py reopen NAME ID [NOTE]     proof-map has dealt with a stuck cell

NAME is the folder of one proof, such as two-squares. One theorem, one folder.
"""
import glob, hashlib, os, re, sys, unicodedata

KINDS = {"def", "fix", "suppose", "have", "meanwhile", "so", "contra", "case",
         "part", "use", "hyp", "chain", "aside", "raw", "close"}
NEEDS_REASON = {"have", "meanwhile", "hyp"}
VERDICTS = {"keep", "split", "reject", "undecided"}
STATUSES = {"open", "proved", "audited", "gap", "stuck", "false"}
MAX_ROUNDS = 3
# what may enter the base besides 'proved' and 'approved' facts, by the user's choice
POLICY = {"undecided": {"attached"}, "attached": {"attached"}, "library": {"attached", "library"},
          "open": {"attached", "library", "standard"}}
VAGUE = re.compile(r"\b(clearly|obviously|trivially|easy to see|as (we )?(showed|shown|seen) (above|before|earlier))\b", re.I)
DECOR = re.compile(r"\\(?:text|page|f)?color\b|\\colorbox|\\definecolor|\\(?:shade|shadedraw|fill|filldraw)\b"
                   r"|\b(?:fill|shading|draw|color|text)\s*=\s*\w|\\includegraphics|tcolorbox|mdframed"
                   r"|\\(?:font|fontsize|fontfamily|Huge|huge|LARGE|Large)\b")
COLOURS = re.compile(r"\b(?:red|blue|green|orange|purple|violet|cyan|magenta|teal|yellow|brown|gray|grey)\b")
DRAWING = re.compile(r"\\(?:draw|arrow|ar|node|path|begin\{tikz)")
REF = re.compile(r"\[((?:(?:B|L|M)\d+|S|GOAL)(?:\s*,\s*(?:(?:B|L|M)\d+|S))*)\]")
RELS = re.compile(r"(?<![:\\])=|\\(?:leq?|geq?|equiv|cong|simeq|subseteq|Rightarrow|Leftrightarrow|iff)\b|(?<!\\)[<>]")

TEMPLATE = """# THEOREM
(exact statement)

# META
- title: (short title)
- confirmed: no
- base-policy: undecided
- material: (files the user attached, and how far they may be used)
- conventions: (choices of definition, separated by semicolons)

# BASE

# SETUP
(objects fixed for the whole proof)

# CELLS

## [M1] (statement)
- by: user
- verdict: undecided
- status: open
- deps:
- rounds: 0
### sketch
### proof
### audit

## [GOAL] (the theorem)
- by: user
- verdict: undecided
- status: open
- deps: M1
- rounds: 0
### sketch
### proof
### audit
"""


class Entry:
    def __init__(self, id, title):
        self.id, self.title, self.fields, self.body, self.sections = id, title, {}, [], {}

    def text(self, name):
        return "\n".join(self.sections.get(name, [])).strip("\n")

    def deps(self):
        return [d.strip() for d in self.fields.get("deps", "").split(",") if d.strip()]


class Ledger:
    def __init__(self, path):
        self.path = path
        self.lines = open(path, encoding="utf-8").read().split("\n")
        self.theorem, self.setup, self.meta = [], [], {}
        self.base, self.cells, self.order = {}, {}, []
        self.dups = []
        part, cur, sec = None, None, None
        for ln in self.lines:
            m = re.match(r"^# (\w+)\s*$", ln)
            if m:
                part, cur, sec = m.group(1), None, None
                continue
            m = re.match(r"^## \[(\w+)\]\s*(.*)$", ln)
            if m and part in ("BASE", "CELLS"):
                cur, sec = Entry(m.group(1), m.group(2).strip()), None
                store = self.base if part == "BASE" else self.cells
                if cur.id in self.base or cur.id in self.cells:
                    self.dups.append(cur.id)
                store[cur.id] = cur
                if part == "CELLS":
                    self.order.append(cur.id)
                continue
            m = re.match(r"^### (\w+)\s*$", ln)
            if m and cur:
                sec = m.group(1)
                cur.sections[sec] = []
                continue
            f = re.match(r"^- ([\w-]+):\s*(.*)$", ln)
            if part == "META" and f:
                self.meta[f.group(1)] = f.group(2).strip()
            elif cur and sec:
                cur.sections[sec].append(ln)
            elif cur and f:
                cur.fields[f.group(1)] = f.group(2).strip()
            elif cur:
                cur.body.append(ln)
            elif part == "THEOREM":
                self.theorem.append(ln)
            elif part == "SETUP":
                self.setup.append(ln)

    # ---- hashes: an approval is void as soon as what it approved changes
    @staticmethod
    def _h(*parts):
        return hashlib.sha1("\x00".join(re.sub(r"\s+", " ", p).strip() for p in parts).encode()).hexdigest()[:10]

    def confirm_hash(self):
        ms = [c for c in self.order if c[0] == "M" or c == "GOAL"]
        return self._h("\n".join(self.theorem), self.meta.get("conventions", ""), self.meta.get("base-policy", ""),
                       *[i + self.statement(i) for i in ms])

    def statement(self, id):
        e = self.base.get(id) or self.cells.get(id)
        return "" if e is None else e.title + "\n" + "\n".join(e.body)

    def cell_hash(self, id):
        c = self.cells[id]
        return self._h("\n".join(self.setup), self.meta.get("conventions", ""), c.title, c.text("proof"),
                       *[d + self.statement(d) for d in sorted(c.deps())])

    def confirmed(self):
        return self.meta.get("confirmed", "no").split(" ")[0] == self.confirm_hash()

    def status(self, id):
        c = self.cells[id]
        s = c.fields.get("status", "open")
        if s == "audited" and c.fields.get("stamp", "") != self.cell_hash(id):
            return "proved"      # edited after its audit: must be audited again
        return s

    # ---- edits
    def set_field(self, id, key, val):
        start = next(i for i, l in enumerate(self.lines) if re.match(r"^## \[%s\]" % re.escape(id), l)) + 1
        i = start
        while i < len(self.lines) and re.match(r"^- [\w-]+:", self.lines[i]):
            if self.lines[i].startswith("- %s:" % key):
                self.lines[i] = "- %s: %s" % (key, val)
                break
            i += 1
        else:
            self.lines.insert(i, "- %s: %s" % (key, val))
        self.save()

    def set_meta(self, key, val):
        for i, l in enumerate(self.lines):
            if l.startswith("- %s:" % key):
                self.lines[i] = "- %s: %s" % (key, val)
                return self.save()
        i = self.lines.index("# META")
        self.lines.insert(i + 1, "- %s: %s" % (key, val))
        self.save()

    def log(self, id, note):
        i = next(i for i, l in enumerate(self.lines) if re.match(r"^## \[%s\]" % re.escape(id), l)) + 1
        j = i
        while j < len(self.lines) and not re.match(r"^#{1,2} ", self.lines[j]):
            j += 1
        k = next((x for x in range(i, j) if self.lines[x].strip() == "### audit"), None)
        if k is None:
            while self.lines[j - 1].strip() == "" and j > i:
                j -= 1
            self.lines[j:j] = ["### audit", "- " + note, ""]
        else:
            while self.lines[j - 1].strip() == "" and j - 1 > k:
                j -= 1
            self.lines.insert(j, "- " + note)
        self.save()

    def save(self):
        open(self.path, "w", encoding="utf-8").write("\n".join(self.lines))
        self.__init__(self.path)


def parse_proof(text):
    """Yield (lineno, depth, kind, content, reason); kind None if malformed."""
    out, raw_depth, chain_depth = [], None, None
    for n, ln in enumerate(text.split("\n"), 1):
        if not ln.strip():
            continue
        ind = len(ln) - len(ln.lstrip(" "))
        depth = ind // 2
        s = ln.strip()
        if raw_depth is not None and depth > raw_depth:
            out.append((n, depth, "rawline", ln[2 * (raw_depth + 1):], ""))
            continue
        raw_depth = None
        body, _, reason = s.partition(" :: ")
        if chain_depth is not None and depth > chain_depth:
            out.append((n, depth, "link", body.strip(), reason.strip()))
            continue
        chain_depth = None
        m = re.match(r"^(\w+):\s*(.*)$", body)
        if s == "close:" or (m and m.group(1) in KINDS):
            kind = m.group(1)
            content = m.group(2).strip()
            if content.startswith(":: "):
                content, reason = "", content[3:]
            out.append((n, depth, kind, content, reason.strip()))
            if kind == "raw":
                raw_depth = depth
            if kind == "chain":
                chain_depth = depth
        else:
            out.append((n, depth, None, s, ""))
    return out


def refs(s):
    r = []
    for m in REF.finditer(s):
        r += [x.strip() for x in m.group(1).split(",")]
    return r


def other(L, name):
    """The ledger of another proof, kept in a folder next to this one; None if there is none."""
    f = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(L.path))), name, "proof.md")
    return Ledger(f) if os.path.isfile(f) else None


def imports(L):
    return [b for b in L.base.values() if b.fields.get("kind") == "proved"]


def flat(lines):
    return re.sub(r"\s+", " ", " ".join(lines)).strip()


def finished(L):
    """Confirmed, every cell audited, and the same for every proof it rests on."""
    return (not check(L)[0] and L.confirmed() and all(L.status(i) == "audited" for i in L.order)
            and all(finished(other(L, b.fields["source"])) for b in imports(L)))


def circle(L, trail=()):
    me = tag(L)
    if me in trail:
        return list(trail[trail.index(me):]) + [me]
    for b in imports(L):
        O = other(L, b.fields.get("source", ""))
        c = O and circle(O, trail + (me,))
        if c:
            return c
    return None


def circle_with(L, O):
    """Would O, if L rested on it, lead back to L?"""
    return tag(O) == tag(L) or any(circle_with(L, P) for P in
                                   (other(O, b.fields.get("source", "")) for b in imports(O)) if P)


def check_imports(L, err, warn):
    c = circle(L)
    if c:
        err.append("circular: " + " rests on ".join(c))
        return
    for b in imports(L):
        name = b.fields.get("source", "")
        O = other(L, name)
        if O is None:
            err.append("%s: there is no proof in the folder %s" % (b.id, name))
            continue
        if flat(b.body) != flat(O.theorem):
            err.append("%s: the theorem of %s now reads differently; copy it again and audit the cells that cite %s: %s"
                       % (b.id, name, b.id, flat(O.theorem)))
        if flat([O.meta.get("conventions", "")]) != flat([L.meta.get("conventions", "")]):
            warn.append("%s: %s uses other conventions (%s); make sure the theorem means the same here"
                        % (b.id, name, O.meta.get("conventions", "") or "none stated"))
        if not finished(O):
            warn.append("%s: %s is not finished, so this proof cannot be finished either" % (b.id, name))


def check(L):
    err, warn = [], []
    check_imports(L, err, warn)
    for d in L.dups:
        err.append("duplicate id %s" % d)
    if not "".join(L.theorem).strip():
        err.append("THEOREM is empty")
    for n, ln in enumerate(L.lines, 1):
        m = DECOR.search(ln) or (DRAWING.search(ln) and COLOURS.search(ln))
        if m:
            err.append("file line %d: decoration is not allowed (%s); plain black diagrams only" % (n, m.group(0).strip()))
    if not L.order or L.order[-1] != "GOAL":
        err.append("the last cell must be GOAL")
    policy = L.meta.get("base-policy", "attached")
    if policy not in POLICY:
        err.append("base-policy must be one of " + ", ".join(POLICY))
        policy = "undecided"
    for b in L.base.values():
        k = b.fields.get("kind", "")
        if k not in ("attached", "library", "approved", "standard", "proved"):
            err.append("%s: kind must be attached, library, proved, approved or standard" % b.id)
        if not b.fields.get("source"):
            err.append("%s: no source" % b.id)
        if not "".join(b.body).strip():
            err.append("%s: no statement" % b.id)
        if k in ("standard", "library") and k not in POLICY[policy]:
            if policy == "undecided":
                warn.append("%s: provisional; the user has not chosen the base yet" % b.id)
            else:
                err.append("%s: kind %s is not covered by the base the user chose (%s); prove it as a lemma, find it there, "
                           "or get the user's approval (kind: approved)" % (b.id, k, policy))
    seen = set(L.base) | {"S"}
    for id in L.order:
        c = L.cells[id]
        if not re.match(r"^([ML]\d+|GOAL)$", id):
            err.append("%s: ids are M1.., L1.., GOAL" % id)
        if c.fields.get("verdict") not in VERDICTS:
            err.append("%s: verdict must be one of %s" % (id, ", ".join(sorted(VERDICTS))))
        if c.fields.get("status") not in STATUSES:
            err.append("%s: status must be one of %s" % (id, ", ".join(sorted(STATUSES))))
        if c.fields.get("by") not in ("user", "ai"):
            err.append("%s: by must be user or ai" % id)
        if c.fields.get("verdict") == "keep" and not c.text("sketch").strip():
            err.append("%s: kept without a sketch; 'looks fine' is not evidence" % id)
        if c.fields.get("verdict") == "reject" and not c.text("counterexample").strip():
            err.append("%s: rejected without a ### counterexample" % id)
        for d in c.deps():
            if d not in seen:
                err.append("%s: depends on %s, which is not established earlier" % (id, d))
        seen.add(id)
        st = L.status(id)
        if st != c.fields.get("status"):
            warn.append("%s: changed since its audit; needs a new audit" % id)
        if st in ("proved", "audited"):
            check_proof(L, c, err, warn)
    used = set()
    todo = ["GOAL"] if "GOAL" in L.cells else []
    while todo:
        x = todo.pop()
        if x in used or x not in L.cells:
            continue
        used.add(x)
        todo += L.cells[x].deps()
    for id in L.order:
        if id not in used:
            warn.append("%s: not needed for GOAL; missing dependency or idle step?" % id)
    return err, warn


def check_proof(L, c, err, warn):
    P = parse_proof(c.text("proof"))
    if not P:
        err.append("%s: marked proved but the proof is empty" % c.id)
        return
    cited = set()
    for n, depth, kind, content, reason in P:
        at = "%s line %d" % (c.id, n)
        if kind is None:
            err.append("%s: not of the form 'kind: content :: reason': %s" % (at, content[:60]))
            continue
        if kind == "rawline":
            continue
        cited |= set(refs(content + " " + reason))
        if kind == "use":
            cited.add(content.strip("[] "))
        if kind in NEEDS_REASON and not reason:
            err.append("%s: '%s' needs a reason after ' :: '" % (at, kind))
        v = VAGUE.search(content + " ;; " + reason) or re.match(r"^(this is )?trivial\b", reason)
        if v:
            err.append("%s: vague justification: %s" % (at, v.group(0)))
        if kind in ("have", "meanwhile", "so") and max([len(RELS.findall(x)) for x in re.findall(r"\$[^$]*\$", content)] or [0]) >= 4:
            warn.append("%s: long chain of relations; use 'chain:'" % at)
        if kind in ("have", "meanwhile", "so") and re.search(r"[.;] +[A-Z$]", content):
            warn.append("%s: more than one sentence; one inference per line" % at)
    if P[-1][2] != "close" or P[-1][1] != 0:
        err.append("%s: the proof must end with 'close:', which restates the title" % c.id)
    deps = set(c.deps())
    for x in sorted(cited - deps - {"S"}):
        err.append("%s: cites %s but does not list it in deps" % (c.id, x))
    for x in sorted(deps - cited - {"S"}):
        warn.append("%s: lists %s in deps but never cites it" % (c.id, x))


def order_of(action):
    """What the reader of 'next' has to do now; printed every time, so that the work does not stop halfway."""
    if action.startswith("ASK THE USER") or "ask the user" in action:
        return "Show the user what is needed, open a choice window, and wait for the answer. Do not answer it yourself."
    if action.startswith("FIX"):
        return "Correct the ledger now, then run next again."
    if action.startswith("WAIT"):
        return "Go on with that proof now, then come back to this one."
    return "Load the skill %s now and go on in the same turn. Do not end your turn here, unless the user asked to stop at this point." % action.split()[0]


def undecided_base(L):
    return L.meta.get("base-policy") == "undecided" and any(
        b.fields.get("kind") in ("standard", "library", "attached") for b in L.base.values())


def next_action(L):
    err, _ = check(L)
    if err:
        return "FIX the ledger first (run check): " + err[0]
    for id in L.order:
        if L.status(id) in ("stuck", "false"):
            return "proof-map %s   (cannot be filled as stated)" % id
    for id in L.order:
        v = L.cells[id].fields["verdict"]
        if v != "keep":
            return "proof-map %s   (verdict: %s)" % (id, v)
    if undecided_base(L):
        return "proof-map   (ask the user to confirm the milestones and to choose the base)"
    if not L.confirmed():
        return "proof-map   (ask the user to confirm the milestones)"
    for id in L.order:
        if L.status(id) == "gap" and int(L.cells[id].fields.get("rounds", "0") or 0) >= MAX_ROUNDS:
            return "ASK THE USER about %s   (failed its audit %s times)" % (id, L.cells[id].fields["rounds"])
    for id in L.order:
        s = L.status(id)
        if s in ("open", "gap"):
            return "proof-prove %s" % id + ("   (repair: see ### audit)" if s == "gap" else "")
        if s == "proved":
            return "proof-audit %s" % id
    for b in imports(L):
        O = other(L, b.fields["source"])
        if not finished(O):
            return "WAIT for %s, on which [%s] rests; there: %s" % (tag(O), b.id, next_action(O))
    return "proof-write   (every cell has passed its audit)"


def packet(L, id):
    c = L.cells[id]
    out = ["CONVENTIONS", L.meta.get("conventions", ""), "", "SETUP", "\n".join(L.setup).strip(), "", "MAY BE USED"]
    for d in c.deps():
        if d == "S":
            continue
        e = L.base.get(d) or L.cells.get(d)
        out.append("[%s] %s" % (d, e.title))
        b = "\n".join(e.body).strip()
        if b:
            out.append(b)
        if d in L.base:
            out.append("(source: %s)" % e.fields.get("source", ""))
            if e.fields.get("kind") == "proved":
                O = other(L, e.fields["source"])
                out.append("(proved there under these conventions: %s)" % (O.meta.get("conventions", "") if O else "?"))
    out += ["", "TO BE PROVED [%s]" % id, c.title]
    b = "\n".join(c.body).strip()
    if b:
        out.append(b)
    out += ["", "PROOF"]
    out += ["%3d  %s" % (n, l) for n, l in enumerate(c.text("proof").split("\n"), 1)]
    return "\n".join(out)


def slug(name):
    s = unicodedata.normalize("NFC", name).strip().lower()
    return re.sub(r"-+", "-", re.sub(r"[\s_]+", "-", s)).strip("-")


def refusal(name):
    """Why this folder name cannot be used for a new proof; None if it can."""
    s = slug(name)
    if not re.match(r"^[^\W_]+(-[^\W_]+)*$", s):
        return "use letters, digits and hyphens only"
    if len(s) > 60:
        return "too long"
    for d in os.listdir("."):
        if slug(d).replace("-", "") == s.replace("-", ""):
            return "taken by " + d
    return None


def locate(name):
    return os.path.join(name, "proof.md") if os.path.isdir(name) else name


def tag(L):
    return os.path.basename(os.path.dirname(os.path.abspath(L.path)))


def say_next(L):
    act = next_action(L)
    print("NEXT [%s]: %s\n  -> %s" % (tag(L), act, order_of(act)))


def main(a):
    if a == ["list"]:
        found = sorted(glob.glob("**/proof.md", recursive=True))
        for f in found:
            L = Ledger(f)
            done = sum(L.status(i) == "audited" for i in L.order)
            print("%s  |  %s  |  %d of %d cells audited  |  next: %s" % (
                os.path.dirname(f) or ".", L.meta.get("title", ""), done, len(L.order), next_action(L)))
        if not found:
            print("no ledgers here")
        return 0
    if len(a) < 2:
        print(__doc__)
        return 2
    if a[0] == "free":
        for n in a[1:]:
            why = refusal(n)
            print("%s: %s" % (slug(n), "free" if why is None else "NOT AVAILABLE, " + why))
        return 0
    cmd, path = a[0], a[1]
    if cmd == "init":
        why = refusal(path)
        if why:
            print("REFUSED %s: %s\n  -> Open the choice window again with other names; do not pick one yourself." % (path, why))
            return 1
        path = slug(path)
        os.mkdir(path)
        path = os.path.join(path, "proof.md")
        open(path, "x", encoding="utf-8").write(TEMPLATE)
        print("created " + path)
        return 0
    path = locate(path)
    if not os.path.isfile(path):
        print("no ledger at " + path + "; try: ledger.py list")
        return 1
    L = Ledger(path)
    if cmd in ("packet", "proved", "pass", "fail", "stuck", "reopen"):
        if len(a) < 3 or a[2] not in L.cells:
            print("no such cell")
            return 1
        id, note = a[2], " ".join(a[3:])
        if cmd in ("fail", "stuck") and not note:
            print("give a reason")
            return 1
    if cmd == "use":
        O = other(L, a[2].rstrip("/")) if len(a) > 2 else None
        if O is None:
            print("no such proof next to this one; try: ledger.py list")
            return 1
        name = tag(O)
        if name == tag(L) or circle_with(L, O):
            print("circular: %s already rests on %s" % (name, tag(L)))
            return 1
        if any(b.fields["source"] == name for b in imports(L)):
            print("already in the base")
            return 1
        n = max([int(b[1:]) for b in L.base] or [0]) + 1
        i = L.lines.index("# SETUP")
        L.lines[i:i] = ["## [B%d] %s" % (n, O.meta.get("title", name)), "- kind: proved", "- source: " + name,
                        *"\n".join(O.theorem).strip().split("\n"), ""]
        L.save()
        print("entered as [B%d]%s" % (n, "" if finished(O) else "; note that %s is not finished yet" % name))
        return 0
    if cmd == "check":
        err, warn = check(L)
        for e in err:
            print("ERROR  " + e)
        for w in warn:
            print("warn   " + w)
        print("%d errors, %d warnings" % (len(err), len(warn)))
        return 1 if err else 0
    if cmd == "next":
        say_next(L)
    elif cmd == "packet":
        print(packet(L, id))
    elif cmd == "policy":
        if len(a) < 3 or a[2] not in ("attached", "library", "open"):
            print("choose attached, library or open")
            return 1
        L.set_meta("base-policy", a[2])
        err, _ = check(L)
        print("base: " + a[2])
        for e in err:
            print("ERROR  " + e)
        say_next(L)
    elif cmd == "confirm":
        bad = [i for i in L.order if L.cells[i].fields.get("verdict") != "keep"]
        if bad:
            print("cannot confirm: unresolved verdicts on " + ", ".join(bad))
            return 1
        if undecided_base(L):
            print("the base is not chosen yet: ledger.py policy NAME attached|library|open\n"
                  "  -> If the user attached nothing, open the choice window; do not choose for them.")
            return 1
        how = " ".join(a[2:])
        if how not in ("chosen by the user", "delegated by the user", "single step"):
            print("say how it was confirmed: 'chosen by the user', 'delegated by the user' or 'single step'\n"
                  "  -> If the user has not chosen in the window yet, open it now.")
            return 1
        if how == "single step" and any(c[0] == "M" for c in L.order):
            print("there are milestones, so the user has to confirm them in the window")
            return 1
        L.set_meta("confirmed", "%s (%s)" % (L.confirm_hash(), how))
        say_next(L)
    elif cmd == "proved":
        if not L.confirmed():
            print("the milestones are not confirmed")
            return 1
        err, warn = [], []
        check_proof(L, L.cells[id], err, warn)
        for w in warn:
            print("warn   " + w)
        if err:
            print("\n".join("ERROR  " + e for e in err))
            return 1
        L.set_field(id, "status", "proved")
        say_next(L)
    elif cmd == "pass":
        if L.status(id) != "proved":
            print("%s is not waiting for an audit" % id)
            return 1
        L.set_field(id, "stamp", L.cell_hash(id))
        L.set_field(id, "status", "audited")
        L.log(id, "PASS " + note)
        say_next(L)
    elif cmd == "fail":
        # a line sent back only because it is too long for the page is no failed audit
        r = int(L.cells[id].fields.get("rounds", "0") or 0) + (0 if note.startswith("LAYOUT") else 1)
        L.set_field(id, "rounds", str(r))
        L.set_field(id, "status", "gap")
        L.log(id, "FAIL (round %d) %s" % (r, note))
        say_next(L)
    elif cmd == "stuck":
        L.set_field(id, "status", "stuck")
        L.log(id, "STUCK " + note)
        say_next(L)
    elif cmd == "reopen":
        L.set_field(id, "status", "open")
        L.set_field(id, "rounds", "0")
        L.log(id, "REOPENED " + note)
        say_next(L)
    else:
        print(__doc__)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
