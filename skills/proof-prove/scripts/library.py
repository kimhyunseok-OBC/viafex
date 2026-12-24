#!/usr/bin/env python3
# Viafex: from milestones to a readable proof
# Copyright (C) 2026 Hyunseok Kim
# SPDX-License-Identifier: GPL-3.0-or-later
# With an additional permission for the documents it produces; see EXCEPTION.md.
"""Read the public Viafex library: material that may serve as the base of a proof.

  library.py list [WORDS]     files in the library whose path contains every one of the WORDS
  library.py get PATH [...]   download files into ./viafex-library/ and say how to cite them

Only for proofs whose user allowed the library (ledger.py policy NAME library).
"""
import os, shutil, subprocess, sys, tempfile

REPO = os.environ.get("VIAFEX_LIBRARY", "https://github.com/kimhyunseok-OBC/viafex")
KINDS = (".pdf", ".md", ".tex", ".txt", ".djvu")


def git(*a, cwd=None, text=True):
    env = dict(os.environ, GIT_TERMINAL_PROMPT="0")
    return subprocess.run(["git", *a], cwd=cwd, capture_output=True, text=text, env=env, timeout=180)


def fetch():
    """The list of files only; each file is downloaded when it is asked for."""
    d = tempfile.mkdtemp()
    p = git("clone", "-q", "--depth", "1", "--filter=blob:none", "--no-checkout", REPO, d)
    if p.returncode:
        shutil.rmtree(d, ignore_errors=True)
        sys.exit("LIBRARY NOT REACHABLE: %s\\n  -> Do not offer the library to the user now; say that it cannot be reached."
                 .replace("\\n", "\n") % p.stderr.strip().split("\n")[-1])
    # names only: asking git for sizes would download every file
    p = git("ls-tree", "-r", "-z", "--name-only", "HEAD", "library/", cwd=d)
    if p.returncode:
        sys.exit("LIBRARY NOT REACHABLE: " + p.stderr.strip())
    files = [f[len("library/"):] for f in p.stdout.split("\0")
             if f.lower().endswith(KINDS) and f != "library/README.md"]
    return d, files, git("rev-parse", "--short", "HEAD", cwd=d).stdout.strip()


def main(a):
    if not a or a[0] not in ("list", "get") or (a[0] == "get" and len(a) < 2):
        print(__doc__)
        return 2
    d, files, commit = fetch()
    try:
        if a[0] == "list":
            hits = [f for f in sorted(files) if all(w.lower() in f.lower() for w in a[1:])]
            for f in hits:
                print(f)
            print("%d of %d files, version %s" % (len(hits), len(files), commit))
            if not files:
                print("THE LIBRARY IS EMPTY\n  -> Do not offer it to the user.")
            return 0
        bad = 0
        for f in a[1:]:
            if f not in files:
                print("not in the library: %s" % f)
                bad = 1
                continue
            p = git("show", "HEAD:library/" + f, cwd=d, text=False)
            if p.returncode:
                print("could not download %s: %s" % (f, p.stderr.decode(errors="replace").strip()[:200]))
                bad = 1
                continue
            out = os.path.join("viafex-library", f)
            os.makedirs(os.path.dirname(out), exist_ok=True)
            open(out, "wb").write(p.stdout)
            print("%s\n  cite as:  - kind: library\n            - source: Viafex library (version %s), %s, <page and number>" % (out, commit, f))
        return bad
    finally:
        shutil.rmtree(d, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
