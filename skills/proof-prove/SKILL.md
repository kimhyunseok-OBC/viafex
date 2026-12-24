---
name: proof-prove
description: Fills the gap between confirmed proof milestones with a rigorous, line-by-line proof that reads at a glance, one inference per line and every line justified. Use when a proof ledger (proof.md) has open or failed cells, when proof-map has just confirmed milestones, or when someone asks to fill in, write out or repair the steps of an outlined proof. Second of four skills (proof-map, proof-prove, proof-audit, proof-write).
---

# proof-prove: fill one cell

The reader should never have to remember or guess anything. Wherever they stop, three things are on the page: what is being shown, what may be used, and why this line is true. Proofs are hard to read when they leave that work to the reader's head. So write in this form from the first line; do not write a paragraph and dress it up afterwards.

Read `references/ledger.md` for the file format and the line kinds, and `references/style.md` before your first cell: it shows good and bad versions side by side. `references/moves.md` helps when you do not see how to start.

Work on the one cell that `python scripts/ledger.py next NAME` names.

## 1. Before writing

- Write the title out to its quantifiers. Its shape decides the first move (table in `references/moves.md`).
- List what you may use: the base facts and the titles of cells above, plus logic, elementary set theory, and arithmetic in Z, Q, R. Nothing else, and nothing from inside another cell's proof.
- Work forward from the assumptions and backward from the title until they meet. Keep this off the page. A witness found by working backward is stated first (`def:`) and then verified forward.
- Prefer a direct proof. Use contradiction only if the negated assumption is actually used; otherwise it is a direct proof in disguise.

## 2. The form

1. **The title is the claim, and the last line is the title.** End with `close:`, which restates it.
2. **One line, one inference.** Facts, then result, then reason. If a line holds two steps, it is two lines.
3. **Every line is justified** by a definition, by the address of a base fact or cell, or by the lines directly above it. If none of these fits, split the line further. This is the test for "detailed enough".
4. **Cite by address.** `[M2]`, never "as shown before".
5. **Check hypotheses where they matter.** If a base fact has a hypothesis that is not visibly satisfied, open `use:` and check each one with `hyp:` before drawing the conclusion. If they are all plain, citing the fact is enough.
6. **Show the strands.** When an independent second fact is brought in, start it with `meanwhile:`. The `so:` that uses both is where the strands join. The reader sees the shape of the argument without reading the words.
7. **Side matters go aside.** If a verification would interrupt the main line, put it in `aside:` right below the line it supports.

Also:
- Introduce every object before using it, with its type. If a definition involves a choice, check that the result does not depend on it.
- Name a set or map once and keep the name. Never reuse a letter within the proof.
- A computation with three or more relations is a `chain:`, one relation per line.
- Use `case:` only for cases that can occur, and make sure they cover everything.
- Words like "clearly" and "trivially" are refused by the checker. If it is easy, the reason is short: write it.
- Do not repeat the title in a `so:` just before `close:`.
- Use a `raw:` diagram where the mathematics has a shape: a commutative square, a lattice of fields or subgroups. State in lines what the diagram claims; it illustrates, it does not replace an inference.
- Symbols where they are shorter, words where they are clearer: constructions, counting and "it suffices to show" read better in words.

## 3. When the base is not enough

- **Short proof:** add a lemma `[L1]` directly above the cell, `by: ai`, `verdict: keep` with a sketch, and prove it as its own cell.
- **In the library?** If the ledger says `base-policy: library`, look there first: `python scripts/library.py list WORDS`, then `get`. Copy the statement word for word with `kind: library` and its source.
- **Long proof:** stop and ask the user, with the exact statement: assume it, or prove it?

Never use the fact silently, and never quote a theorem more strongly than the base states it.

## 4. When the cell will not close

Do not hide the hole in a confident line. If a sub-step resists, first try it as a lemma. If the title seems false, or needs a different route, run `ledger.py stuck NAME ID "what fails and what was tried"`. That sends it to proof-map; the milestone is not yours to change.

## 5. Before handing over

Read only the kinds and the titles: does the shape of the argument show? Then check each line once more against rule 3. Compare the list of assumptions with what you used: an unused hypothesis is a warning sign.

Run `ledger.py proved NAME ID`. It refuses missing reasons, unlisted citations and vague words. Passing it means the form is right, not that the mathematics is; that is for proof-audit. Then follow `ledger.py next`.

**Repairing a gap.** Read the reason under `### audit`. Fix the cause, not the wording: the same objection rephrased will fail again. If the repair changes a definition, reread every line that uses it.
