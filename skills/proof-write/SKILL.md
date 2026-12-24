---
name: proof-write
description: Typesets a finished proof as a PDF that can be read without getting lost, with a roadmap, one inference per line, reasons at the right margin, generous spacing and well-placed page breaks. Use when every cell of a proof ledger (proof.md) has passed its audit, or when someone asks for the PDF or LaTeX of a proof made with proof-map and proof-prove, or for a better layout of one. Last of four skills (proof-map, proof-prove, proof-audit, proof-write).
---

# proof-write: put it on paper

A correct proof is lost on a reader who loses the line. Your job is where things stand on the page. **You add no mathematics.** Whatever you added would reach the reader without an audit. If the text needs a further step, a split line or a missing reason, it goes back to proof-prove.

Read `references/ledger.md` for the format of `proof.md`.

## 1. Render

```
python scripts/render.py NAME
```

It builds `NAME/NAME.tex` and `NAME/NAME.pdf` straight from the ledger, and refuses if a cell has not been audited. (`--draft` gives a preview that says so on the last page.) The layout rules below are built in; you check that they produced a page a person would like to read.

## 2. What the page must do

**A new line for**
- every inference, every new object, every assumption
- every conclusion, marked ∴
- every relation in a computation of three or more, aligned at the relation sign
- the reason, if it does not fit at the right margin beside its line

**More space for a bigger change**
- between two inferences: a little
- before a second strand ("Meanwhile"), a case or a direction: about twice that
- before a new step: about four times, with a bold label

A reader should see the structure from the white space alone, before reading a word.

**Nothing decorative**

The page looks like a plain mathematics paper: black on white, one typeface, bold only for labels. Every step has the same heading, whatever its importance; a heading that looks different makes the reader ask why, and the answer is never worth the interruption.

- No colour, no shading, no coloured or ornamental boxes, no icons, no side bars, no banners, no extra fonts or sizes. Do not try them "to see how it looks", and do not offer them.
- The one frame is the thin dashed one around a cited fact whose hypotheses are being checked. It has a job: it shows where the quotation begins and ends.
- Diagrams that carry mathematics are welcome: commutative diagrams, lattices of fields or subgroups, a graph of a function. Plain black lines, no filled shapes, no ornament. If the proof reads as well without the picture, leave it out.
- Do not edit `NAME.tex` or the preamble to add styling. The four spacing values are the only thing to adjust.

**Limits**
- An inference fills at most two printed lines; its reason fits on one. The renderer reports `TOO LONG` with cell and line. Do not shrink the type or squeeze the spacing to make it fit: send the line back with `ledger.py fail NAME ID "LAYOUT line N is too long, split the inference"`.
- Never two conclusions on one line, never a paragraph of running text inside a proof.
- A step title never stands alone at the foot of a page.

## 3. Look at every page

Turn the PDF into images (`pdftoppm -r 80 -png NAME/NAME.pdf page`) and look at all of them. A clean compile says nothing about readability. Check:

1. **Squint.** Can you tell steps, strands and conclusions apart by shape?
2. **Titles only.** Do the step titles, read in order, tell the proof?
3. **Any line.** Put a finger on a random line. Can you see at once what is being shown, and why this line holds?
4. **Breaks.** Is a computation or a dashed box torn apart? Does a page start with the last line of a step, or end right after a title? Start that cell on a new page: `--break M2,L1`. Do not leave more than about a third of a page empty for it.
5. **Edges.** Does anything stick out, collide, or sit against a reason?

To change the spacing everywhere, change the four lengths at the top of `assets/preamble.tex`, never single lines: the reader learns what a gap means, and one exception breaks that.

If a diagram would save the reader effort, ask proof-prove for a `raw:` block rather than drawing it yourself, since a diagram makes claims too.

## 4. Deliver

This ends the chain, so do not stop before the file is in the user's hands. If another proof was waiting for this one (`ledger.py list`), go on with it.

- Send `NAME.pdf`, and `NAME.tex` for those who want to edit it.
- In the chat, in the user's language and in three to five lines: what was proved, the route in one sentence, lemmas the AI added, facts that were assumed, and anything still open.
- The last page says that the proof passed an AI audit and was not machine verified. Leave it there and do not claim more in the chat.
- The PDF is in English. If the user wants another language, translate titles and words, never the mathematics, and check that the fonts have the characters.

No LaTeX on this machine? The renderer still writes `NAME.tex`. Deliver it and say that it was not compiled.
