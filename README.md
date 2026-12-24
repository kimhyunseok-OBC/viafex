# Viafex

*the road-maker*

You set the milestones. It builds the road between them.

You supply the theorem and the milestones; Claude fills in the rigour and gives you a PDF you can read without getting lost.

The name is coined from Latin: *via*, road, and *-fex*, maker, as in *artifex* and *pontifex*, the bridge-builder.

(한국어 안내는 아래에 있습니다.)

## How it works

| Skill | What it does |
|---|---|
| `proof-map` | judges each gap between milestones: keep, reject with a counterexample, or split |
| `proof-prove` | fills one gap at a time, one inference per line, every line justified |
| `proof-audit` | attacks the written proof without seeing the author's plan |
| `proof-write` | typesets the audited proof as a plain, spacious PDF |

They share one text file per theorem, the ledger, whose state decides which skill acts next. An audit that finds a gap sends the step back; a step that cannot be filled goes back to the milestones.

## Install

Claude Code:

```
/plugin marketplace add kimhyunseok-OBC/viafex
/plugin install viafex@viafex
```

Claude app: download [`dist/viafex.plugin`](dist/viafex.plugin) and upload it as a plugin.

## Using it

Say: *Prove that every group of order p² is abelian. My milestones are ... The attached notes may be assumed.*

You will be asked for a folder name and to confirm the milestones. After that it runs through to the PDF, unless a step needs your decision.

- **What may be assumed is up to you.** Attach notes or a textbook chapter, and only facts from there are used without proof. With nothing attached, you are asked which facts may be used: the public [library](library/) of this repository, standard theorems by name, or material you attach after all. The PDF lists every fact it assumes.
- **Later theorems can build on earlier ones.** If the earlier proof changes, the later one has to be checked again.
- **You set the pace.** "Only the map", "stop after each step", "continue p-squared-abelian", "show me all proofs".

`example/` holds a finished proof: the material, the ledger and the PDF.

## The library

[`library/`](library/) collects notes and openly licensed books that Viafex may cite. It is consulted only if you allow it for the proof at hand. Contributions are used without a review, so look at the facts the PDF lists. [How to contribute](library/README.md)

## Requirements

Code execution with Python 3. For the PDF also LaTeX (`pdflatex`, with `tcolorbox` and `tikz-cd`); without it you get the `.tex` file. For the library, `git` and access to github.com.

## Limits

The tools check form and order: that every line has a reason, that nothing outside the permitted facts is cited, that changed steps are audited again. Whether the mathematics is right is judged by an AI audit, which can be wrong. The result is **not** machine verified. Read it before you rely on it.

## License

Copyright (C) 2026 Hyunseok Kim. Viafex is free software under the GNU General Public License, version 3 or later (see `LICENSE`; files in `library/` keep their own licenses). You may use, change and share it; if you distribute it or a modified version, it has to stay under the same license, with its source. It comes without any warranty.

The proofs you write with it are yours: `EXCEPTION.md` makes sure that the ledger, the LaTeX and the PDF do not fall under this license.

---

## 한국어

*길을 놓는 이.* 라틴어 *via*(길)와 *-fex*(만드는 이)로 지은 이름입니다.

정리와 마일스톤을 주면, 그 사이의 간극을 엄밀하게 채워 읽기 좋은 PDF로 만들어 줍니다.

**시작:** "위수가 p²인 군은 가환임을 증명해 줘. 마일스톤은 ...이고, 첨부한 노트는 증명 없이 써도 돼."

1. 폴더 이름을 고릅니다.
2. 마일스톤 판정을 보고 확정합니다. 거짓인 마일스톤은 반례와 함께 기각됩니다.
3. 증명, 검토, PDF까지 이어집니다. 결정이 필요할 때만 다시 묻습니다.

증명 없이 써도 되는 지식은 첨부한 자료가 정합니다. 첨부하지 않으면 이 저장소의 공개 [자료실](library/)을 쓸지, 이름 있는 표준 정리를 쓸지, 자료를 첨부할지 묻습니다. PDF는 영어로 나옵니다.

**한계:** 수학이 맞는지는 AI가 검토하며, 틀릴 수 있습니다. 기계 검증을 거친 증명이 아니므로 직접 읽고 확인하세요.

**라이선스:** Copyright (C) 2026 Hyunseok Kim. GPL-3.0 이상(copyleft)입니다. 자유롭게 쓰고 고치고 나눌 수 있지만, 배포할 때는 고친 버전도 같은 라이선스로 소스와 함께 공개해야 합니다. 이 도구로 만든 증명 문서는 작성자의 것이며 이 라이선스가 적용되지 않습니다(`EXCEPTION.md`).
