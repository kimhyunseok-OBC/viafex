#!/usr/bin/env python3
# Viafex: from milestones to a readable proof
# Copyright (C) 2026 Hyunseok Kim
# SPDX-License-Identifier: GPL-3.0-or-later
# With an additional permission for the documents it produces; see EXCEPTION.md.
"""Turn an audited ledger into LaTeX and PDF, without adding any mathematics.

  render.py NAME [--draft] [--break M2,L1]

Reads NAME/proof.md and writes NAME/NAME.tex and NAME/NAME.pdf.

--draft        allow cells that have not passed an audit (marked in the PDF)
--break IDS    start these cells on a new page
"""
import os, re, shutil, subprocess, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ledger as lg

HERE = os.path.dirname(os.path.abspath(__file__))


def label(id, L):
    if id == "GOAL":
        return "Conclusion"
    if id == "S":
        return "Setup"
    ids = [x for x in L.order if x[0] == id[0]] if id[0] in "ML" else list(L.base)
    n = ids.index(id) + 1
    return {"M": "Step %d", "L": "Lemma %d", "B": "F%d"}[id[0]] % n


def linkify(s, L):
    def one(x):
        x = x.strip()
        return r"\hyperref[%s]{%s}" % (x, label(x, L))
    return lg.REF.sub(lambda m: "[" + ", ".join(one(x) for x in m.group(1).split(",")) + "]", s)


def esc(s):
    """Escape what would break LaTeX outside math; ledger text is otherwise LaTeX already."""
    parts = re.split(r"(\$[^$]*\$)", s)
    return "".join(p if i % 2 else re.sub(r"(?<!\\)([%&#_])", r"\\\1", p) for i, p in enumerate(parts))


def reason(r, L):
    if not r:
        return ""
    m = re.match(r"^(.*?)\s*((?:\[[^\]]*\]\s*)*)$", r)
    words, cites = m.group(1).strip(), m.group(2).strip()
    out = []
    if words:
        lead = "" if re.match(r"^(by|from|since) ", words) else r"$\because$ "
        out.append("(%s%s)" % (lead, linkify(esc(words), L)))
    if cites:
        out.append(linkify(cites, L))
    return " ".join(out)


def body(c, L):
    P = lg.parse_proof(c.text("proof"))
    out, stack, asides, i = [], [], [], 0

    def emit(target, s):
        target.append(s)

    def line(marker, content, r, n):
        return r"\pfline{%s}{%s}{%s}{%s:%d}" % (marker, linkify(esc(content), L), reason(r, L), c.id, n)

    def block(i, depth, tgt):
        """Render lines from i while their depth is >= depth; return next index."""
        while i < len(P):
            n, d, k, s, r = P[i]
            if d < depth:
                return i
            if k is None:
                sys.exit("%s line %d is malformed: %s" % (c.id, n, s))
            if k in ("case", "part"):
                tgt.append(r"\pfcase{%s}{%s}" % ("Case." if k == "case" else "", linkify(esc(s), L)))
                tgt.append(r"\begin{pfindent}")
                i = block(i + 1, d + 1, tgt)
                tgt.append(r"\end{pfindent}\par\addvspace{\pfstrand}")
                continue
            if k == "use":
                id = s.strip("[] ")
                b = L.base.get(id) or L.cells.get(id)
                tgt.append(r"\begin{pfuse}")
                tgt.append(r"\textbf{%s}\hfill{\small %s}\par\smallskip %s" % (
                    esc(b.title) if id in L.base else label(id, L), linkify("[%s]" % id, L),
                    linkify(esc(" ".join(x for x in b.body if x.strip()) if id in L.base else b.title), L)))
                tgt.append(r"\par\setcounter{pfhyp}{0}")
                i = block(i + 1, d + 1, tgt)
                tgt.append(r"\end{pfuse}")
                continue
            if k == "chain":
                links = []
                i += 1
                while i < len(P) and P[i][2] == "link" and P[i][1] > d:
                    links.append(P[i])
                    i += 1
                rows = []
                head = s.strip().strip("$")
                for j, (n2, _, _, ls, lr) in enumerate(links):
                    m = re.match(r"^\$\s*(\\[A-Za-z]+|[=<>])\s*(.*)\$$", ls)
                    if not m:
                        sys.exit("%s line %d: a link must look like $= ...$" % (c.id, n2))
                    rr = r"\tag*{\small %s}" % reason(lr, L) if lr else ""
                    rows.append(r"\hspace{1.5em}%s &%s %s &&%s" % (head if j == 0 else "", m.group(1), m.group(2), rr))
                tgt.append(r"{\setlength{\abovedisplayskip}{0.5em}\setlength{\belowdisplayskip}{0.5em}\setlength{\jot}{0.45em}"
                           "\n\\begin{flalign*}\n" + " \\\\\n".join(rows) + "\n\\end{flalign*}}")
                continue
            if k == "aside":
                asides.append((s, r, n))
                mark = r"\,\textsuperscript{(%s%d)}" % (r"$*$", len(asides))
                if tgt and tgt[-1].startswith(r"\pfline"):
                    # attach the marker to the content of the line above
                    a = tgt[-1]
                    depth_b, cnt, pos = 0, 0, 0
                    for pos, ch in enumerate(a):
                        if ch == "{" and a[pos - 1] != "\\":
                            depth_b += 1
                        elif ch == "}" and a[pos - 1] != "\\":
                            depth_b -= 1
                            if depth_b == 0:
                                cnt += 1
                                if cnt == 2:
                                    break
                    tgt[-1] = a[:pos] + mark + a[pos:]
                i += 1
                continue
            if k == "raw":
                i += 1
                raw = []
                while i < len(P) and P[i][2] == "rawline":
                    raw.append(P[i][3])
                    i += 1
                tgt.append("\\begin{center}\n" + "\n".join(raw) + "\n\\end{center}")
                continue
            if k == "close" and not r and i and P[i - 1][2] in ("so", "have") and P[i - 1][1] == d \
                    and re.sub(r"\s", "", P[i - 1][3]) == re.sub(r"\s", "", c.title):
                pass        # the line above already is the title
            elif k == "close":
                tgt.append(line(r"\pfso ", c.title, r, n))
            elif k == "so":
                tgt.append(line(r"\pfso ", s, r, n))
            elif k == "meanwhile":
                tgt.append(r"\pfnewstrand")
                tgt.append(line("Meanwhile, ", s, r, n))
            elif k == "contra":
                tgt.append(line(r"\pfso ", s + ", a contradiction.", r, n))
            elif k in ("def", "fix", "suppose"):
                tgt.append(line({"def": "Let ", "fix": "Fix ", "suppose": "Suppose "}[k], s, r, n))
            elif k == "hyp":
                tgt.append(r"\stepcounter{pfhyp}" + line(r"\pfhypmark ", s, r, n))
            elif k == "have":
                tgt.append(line("", re.sub(r"^[a-z](?=[a-z])", lambda m: m.group(0).upper(), s), r, n))
            i += 1
        return i

    block(0, 0, out)
    if c.fields.get("fixes"):
        out.append(r"\pfline{}{From now on, %s %s fixed with this property.}{}{%s:0}" % (
            c.fields["fixes"], "are" if "," in c.fields["fixes"] else "is", c.id))
    for j, (s, r, n) in enumerate(asides, 1):
        out.append(r"\begin{pfaside}{Aside ($*$%d)}" % j)
        for piece in re.split(r"\s*;;\s*", s):
            out.append(r"\pfline{}{%s}{}{%s:%d}" % (linkify(esc(piece), L), c.id, n))
        out.append(r"\end{pfaside}")
    return "\n".join(out)


LIB = re.compile(r"^Viafex library \(version (\w+)\), (.+?\.(?:pdf|md|tex|txt|djvu)), *(.*)$", re.I)


def source(b, files):
    """Where a fact comes from; a library file is named in full only once, in the list 'files'."""
    src = b.fields.get("source", "")
    m = LIB.match(src)
    if m:
        files.setdefault("Viafex library, version %s: %s" % (m.group(1), m.group(2)), None)
        return "%s, %s" % (os.path.basename(m.group(2)), m.group(3))
    return src


def inherited(L, seen=None):
    """Every proof this one rests on, directly or not."""
    seen = {} if seen is None else seen
    for b in lg.imports(L):
        name = b.fields["source"]
        if name not in seen:
            seen[name] = lg.other(L, name)
            inherited(seen[name], seen)
    return seen


CJK = re.compile(r"[\u1100-\u11ff\u2e80-\u9fff\ua960-\ua97f\uac00-\ud7ff\uf900-\ufaff\uff00-\uffef]+")


def cjk_font():
    """A font for file names and titles in Korean, Japanese or Chinese, if this machine can set them."""
    if not (shutil.which("xelatex") and shutil.which("fc-list")):
        return None
    for lang in ("ko", "ja", "zh"):
        got = subprocess.run(["fc-list", ":lang=" + lang, "family"], capture_output=True, text=True).stdout
        names = sorted({n.split(",")[0].strip() for n in got.splitlines() if n.strip()})
        if names:
            return next((n for n in names if n.endswith("KR")), names[0])
    return None


def with_cjk(text):
    if not CJK.search(text):
        return text
    font = cjk_font()
    if not font:
        print("no font for some characters; they are left out of the PDF")
        return CJK.sub("[...]", text)
    text = text.replace(r"\begin{document}", "\\usepackage{fontspec}\n\\newfontfamily\\pfcjk{%s}\n\\begin{document}" % font, 1)
    return CJK.sub(lambda m: r"{\pfcjk %s}" % m.group(0), text)


def render(path, out, draft, breaks):
    L = lg.Ledger(path)
    err, _ = lg.check(L)
    if err:
        sys.exit("the ledger has errors:\n" + "\n".join(err))
    unfinished = [b.fields["source"] for b in lg.imports(L) if not lg.finished(lg.other(L, b.fields["source"]))]
    if unfinished and not draft:
        sys.exit("rests on proofs that are not finished: " + ", ".join(unfinished))
    unfinished = [lg.other(L, n).meta.get("title", "another proof") for n in unfinished]
    waiting = [i for i in L.order if L.status(i) != "audited"]
    if waiting and not draft:
        sys.exit("not audited yet: %s\n(proof-audit goes first; --draft for a preview)" % ", ".join(waiting))
    T = [open(os.path.join(HERE, "..", "assets", "preamble.tex"), encoding="utf-8").read(), r"\begin{document}"]
    T.append(r"{\LARGE\bfseries %s\par}\vspace{0.9em}" % esc(L.meta.get("title", "Proof")))
    T.append(r"\textbf{Theorem.}\enspace %s\par" % esc("\n".join(L.theorem).strip()))
    T.append(r"\pfhead{Roadmap}")
    for id in L.order:
        c = L.cells[id]
        if id[0] == "L":
            continue
        up = [label(d, L) for d in c.deps() if d in L.cells]
        if len(up) > 1 and all(u.startswith("Step") for u in up):
            up = ["Steps " + up[0][5:]] + [u[5:] for u in up[1:]]
        name = r"\hyperref[%s]{%s}" % (id, label(id, L))
        T.append(r"\pfrow{%s}{%s}{%s}" % (name, esc(c.title), ("from " + ", ".join(up)) if up else ""))
    conv = [x.strip() for x in L.meta.get("conventions", "").split(";") if x.strip()]
    if conv:
        T.append(r"\pfhead{Conventions}")
        T += [r"\pfline{}{%s}{}{conv:0}" % esc(x) for x in conv]
    setup = [x for x in L.setup if x.strip()]
    if setup:
        T.append(r"\pfhead{Setup}\phantomsection\label{S}")
        T += [r"\pfline{}{%s}{}{S:%d}" % (linkify(esc(x.strip()), L), i) for i, x in enumerate(setup, 1)]
    T.append(r"\pfhead{Proof}")
    for id in L.order:
        c = L.cells[id]
        if id in breaks:
            T.append(r"\clearpage")
        T.append("\n%% ---- %s ----" % id)
        T.append(r"\pfstep{%s}{%s}{%s}" % (label(id, L), id, esc(c.title)))
        extra = " ".join(x for x in c.body if x.strip())
        if extra:
            T.append(r"\pfline{}{%s}{}{%s:0}" % (linkify(esc(extra), L), id))
        T.append(body(c, L))
    T.append(r"\pfqed")
    if L.base:
        T.append(r"\pfhead{Facts used without proof}")
        files = {}
        for b in L.base.values():
            src = source(b, files)
            if b.fields.get("kind") not in ("attached", "library"):
                src = "" if b.fields["kind"] == "proved" else src
                src += {"approved": " (assumed with the author's approval)", "standard": " (standard)", "proved": "(proved separately)"}[b.fields["kind"]]
            T.append(r"\phantomsection\label{%s}" % b.id)
            T.append(r"\pfrow{[%s]}{\textbf{%s.}\enspace %s}{%s}" % (
                label(b.id, L), esc(b.title), esc(" ".join(x for x in b.body if x.strip())), esc(src)))
        for name, O in inherited(L).items():
            facts = [b for b in O.base.values() if b.fields.get("kind") != "proved"]
            if facts:
                T.append(r"\par\addvspace{\pfstrand}\noindent The proof of \textit{%s} assumes in turn:\par" % esc(O.meta.get("title", name)))
                T += [r"\pfrow{}{%s}{%s}" % (esc(b.title), esc(source(b, files))) for b in facts]
        if files:
            T.append(r"\par\addvspace{\pfstrand}{\small\raggedright %s\par}" % r"\\ ".join(esc(f) for f in files))
    ai = [i for i in L.order if L.cells[i].fields.get("by") == "ai"]
    note = "Checked line by line by an AI audit; not machine verified."
    if waiting:
        note = "DRAFT. Not audited: " + ", ".join(label(i, L) for i in waiting) + "."
    if unfinished:
        note = "DRAFT. Rests on unfinished proofs: " + ", ".join(unfinished) + ". " + note
    if ai:
        note += " Added by the AI: " + ", ".join(label(i, L) for i in ai) + "."
    T.append(r"\par\vspace{2em}{\small %s\par}" % note)
    T.append(r"\end{document}")
    open(out, "w", encoding="utf-8").write(with_cjk("\n".join(T) + "\n"))
    print("wrote " + out)


def compile_(tex):
    d, f = tempfile.mkdtemp(), "proof.tex"
    shutil.copy(tex, os.path.join(d, f))
    eng = shutil.which("xelatex" if r"\newfontfamily\pfcjk" in open(tex, encoding="utf-8").read() else "pdflatex")
    if not eng:
        print("NO LATEX: deliver the .tex and say that it was not compiled")
        return 0
    for _ in range(3):
        p = subprocess.run([eng, "-interaction=nonstopmode", "-halt-on-error", f], cwd=d,
                           capture_output=True, text=True, errors="replace")
        if p.returncode:
            print("LATEX ERROR\n" + "\n".join([l for l in p.stdout.split("\n") if l.startswith("!") or l.startswith("l.")][:12]))
            return 1
    log = open(os.path.join(d, f[:-4] + ".log"), encoding="utf-8", errors="replace").read().replace("\n", "\n")
    bad = 0
    for l in sorted(set(re.findall(r"PROOF-LONG (\S+) (\w+)", log))):
        bad += 1
        print("TOO LONG  %s (%s): send this line back to proof-prove to be split" % l)
    for w in re.findall(r"Overfull \\hbox \((\d+\.\d+)pt too wide\)[^\n]*", log):
        if float(w) > 2:
            bad += 1
            print("OVERFULL  something sticks out by %spt; look at the pages" % w)
    m = re.search(r"Output written on .*?\((\d+) pages?", log)
    print("compiled: %s pages, %d layout problems" % (m.group(1) if m else "?", bad))
    shutil.copy(os.path.join(d, "proof.pdf"), tex[:-4] + ".pdf")
    shutil.rmtree(d, ignore_errors=True)
    return 0


if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    brk = []
    if "--break" in sys.argv:
        v = sys.argv[sys.argv.index("--break") + 1]
        brk = v.split(",")
        a.remove(v)
    if not a:
        sys.exit(__doc__)
    src = os.path.abspath(lg.locate(a[0]))
    folder = os.path.dirname(src)
    out = os.path.join(folder, os.path.basename(folder) + ".tex")
    render(src, out, "--draft" in sys.argv, brk)
    sys.exit(compile_(out))
