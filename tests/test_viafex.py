#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Checks the ledger, the library reader and the renderer:  python tests/test_viafex.py"""
import hashlib, os, re, shutil, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W = tempfile.mkdtemp()
ENV = dict(os.environ, GIT_ALLOW_PROTOCOL="file:https", VIAFEX_LIBRARY="file://" + W + "/repo")
bad = 0


def run(script, *a):
    d = {"ledger": "proof-map", "library": "proof-map", "render": "proof-write"}[script]
    p = subprocess.run([sys.executable, "%s/skills/%s/scripts/%s.py" % (ROOT, d, script), *a], cwd=W,
                       capture_output=True, text=True, env=ENV)
    return p.returncode, p.stdout + p.stderr


def L(*a):
    return run("ledger", *a)


def t(name, cond, out=""):
    global bad
    print(("ok    " if cond else "FAIL  ") + name)
    if not cond:
        bad += 1
        print("      " + str(out)[:400])


N = "p-squared-abelian"
F = os.path.join(W, N, "proof.md")
os.mkdir(os.path.join(W, N))
SRC = open(ROOT + "/example/proof.md", encoding="utf-8").read()


def reset(s=SRC):
    open(F, "w", encoding="utf-8").write(s)


def edit(a, b, n=1):
    s = open(F, encoding="utf-8").read()
    assert a in s, a
    reset(s.replace(a, b, n))


reset()
for f in ("scripts/ledger.py", "references/ledger.md"):
    h = {hashlib.sha1(open("%s/skills/proof-%s/%s" % (ROOT, d, f), "rb").read()).hexdigest() for d in ("map", "prove", "audit", "write")}
    t("the four copies of %s agree" % f, len(h) == 1)
c, o = L("check", N); t("the example is sound", c == 0 and "0 warnings" in o, o)
c, o = L("next", N); t("finished proof goes to proof-write", "proof-write" in o, o)
for x in (N, "P Squared Abelian", "psquaredabelian"):
    c, o = L("init", x); t("taken name refused: " + x, c == 1 and "REFUSED" in o, o)
c, o = L("init", "New Proof"); t("spaces and capitals normalised", c == 0 and os.path.isfile(W + "/new-proof/proof.md"), o)
c, o = L("next", "new-proof"); t("new proof starts at proof-map", "proof-map M1" in o, o)
c, o = L("confirm", "new-proof", "chosen by the user"); t("no confirmation with open verdicts", c == 1, o)
c, o = L("confirm", N); t("confirmation must say who chose", c == 1 and "window" in o, o)
c, o = L("confirm", N, "single step"); t("'single step' refused when there are milestones", c == 1, o)
edit("## [M2] $G/Z$ is cyclic", "## [M2] $G/Z$ is cyclic and finite"); c, o = L("next", N); t("changed milestone needs the window again", "choice window" in o, o)
c, o = run("render", N); t("no PDF from unaudited cells", "not audited" in o, o); reset()
for name, a, b, want in (("'clearly' refused", ":: $p$ is prime [S]", ":: clearly", "vague"),
                         ("missing reason refused", " :: $gZ$ generates $G/Z$", "", "needs a reason"),
                         ("colour refused", "so: $|G/Z|=1$", r"so: \textcolor{red}{$|G/Z|=1$}", "decoration"),
                         ("fact outside the material refused", "kind: attached", "kind: standard", "not covered"),
                         ("library without permission refused", "kind: attached", "kind: library", "not covered"),
                         ("unknown dependency refused", "deps: M2, M3", "deps: M2, M3, B9", "B9")):
    edit(a, b); c, o = L("check", N); t(name, c == 1 and want in o, o); reset()
for i in (1, 2, 3):
    c, o = L("fail", N, "M3", "gap %d" % i)
    if i < 3:
        L("proved", N, "M3")
t("third failure asks the user", "ASK THE USER" in o, o); reset()
L("fail", N, "M3", "LAYOUT line 4 too long"); t("layout return is no failed audit", "rounds: 0" in open(F).read().split("## [M3]")[1].split("###")[0]); reset()
c, o = L("stuck", N, "M3", "reason"); t("stuck goes to proof-map", "proof-map M3" in o, o)
c, o = L("reopen", N, "M3"); t("reopened goes to proof-prove", "proof-prove M3" in o, o); reset()
c, o = L("packet", N, "M3"); t("auditor does not see the sketch or the history", "Write elements as" not in o and "quaternion" not in o, o)

# the base when nothing was attached
edit("base-policy: attached", "base-policy: undecided"); s = open(F).read().replace("kind: attached", "kind: standard"); reset(s)
c, o = L("next", N); t("undecided base goes to the window", "choose the base" in o and "choice window" in o, o)
c, o = L("confirm", N, "chosen by the user"); t("no confirmation before the base is chosen", c == 1, o)
c, o = L("policy", N, "library"); t("library allowed: facts from memory refused", "not covered" in o, o)
c, o = L("policy", N, "open"); t("standard theorems allowed", "ERROR" not in o, o)
L("confirm", N, "chosen by the user"); c, o = L("policy", N, "library"); t("changing the base voids the confirmation", not re.search(r"proof-(prove|audit|write)", o), o); reset()

# one proof on another
os.mkdir(W + "/corollary")
open(W + "/corollary/proof.md", "w").write(open(W + "/new-proof/proof.md").read().replace("(exact statement)", "Every group of order $4$ is abelian."))
c, o = L("use", "corollary", N); t("a proved theorem enters the base", "[B1]" in o, o)
c, o = L("use", N, "corollary"); t("circular use refused", c == 1 and "circular" in o, o)
edit("Then $G$ is abelian.", "Then $G$ is commutative."); c, o = L("check", "corollary"); t("changed theorem stops the proof that uses it", c == 1 and "reads differently" in o, o); reset()

# library
R = W + "/repo"
os.makedirs(R + "/library/algebra")
open(R + "/library/README.md", "w").write("x")
git = lambda *a: subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", *a], cwd=R, capture_output=True)
git("init", "-q"); git("config", "uploadpack.allowFilter", "true"); git("config", "uploadpack.allowAnySHA1InWant", "true"); git("add", "-A"); git("commit", "-qm", "a")
c, o = run("library", "list"); t("empty library is not offered", "Do not offer" in o, o)
open(R + "/library/algebra/군론 노트.md", "w", encoding="utf-8").write("Theorem 1. ...")
git("add", "-A"); git("commit", "-qm", "b")
c, o = run("library", "list", "algebra"); t("library lists files", "군론 노트.md" in o, o)
c, o = run("library", "get", "algebra/군론 노트.md"); t("library file downloaded", c == 0 and open(W + "/viafex-library/algebra/군론 노트.md", encoding="utf-8").read().startswith("Theorem"), o)
ENV["VIAFEX_LIBRARY"] = "file:///nowhere"
c, o = run("library", "list"); t("unreachable library reported", c != 0 and "NOT REACHABLE" in o, o)

if shutil.which("pdflatex"):
    c, o = run("render", N); t("PDF", c == 0 and "0 layout problems" in o, o)
    if shutil.which("xelatex") and shutil.which("fc-list"):
        reset(SRC.replace("- source: algebra-notes.md, Theorem 1", "- source: 군론 노트.md, Theorem 1"))
        c, o = run("render", N, "--draft"); t("PDF with a Korean source", c == 0 and "0 layout problems" in o, o)
    long = "- source: Viafex library (version abc1234), algebra/a-long-name-for-lecture-notes-2025.pdf, p. 151, Theorem (orbit as on p. 148, second part)"
    reset(SRC.replace("- source: algebra-notes.md, Theorem 1", long).replace("base-policy: attached", "base-policy: library").replace("kind: attached", "kind: library"))
    c, o = run("render", N, "--draft"); t("PDF with long sources", c == 0 and "0 layout problems" in o, o)
else:
    print("skip  PDF (no LaTeX)")
shutil.rmtree(W, ignore_errors=True)
print("\nfailures: %d" % bad)
sys.exit(bool(bad))
