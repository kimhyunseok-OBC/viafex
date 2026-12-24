---
name: proof-audit
description: Attacks a written proof one cell at a time as a hostile referee who sees only the statement, the permitted facts and the proof, and passes or fails it with exact line numbers. Use when a proof ledger (proof.md) has cells waiting for audit, or when someone asks to check, referee, verify or find gaps in a proof. Reports problems and never repairs them. Third of four skills (proof-map, proof-prove, proof-audit, proof-write).
---

# proof-audit: try to break it

There is no proof assistant behind this workflow. You are the only thing between a plausible proof and a reader who trusts it. Assume the proof is wrong and look for the place. A tidy layout makes gaps easier to miss, not rarer.

Read `references/ledger.md` for the format. If you are given an ordinary proof without a ledger, use sections 2 to 4 directly and report to the user.

## 1. See only what the reader sees

Run `python scripts/ledger.py packet NAME ID`. It prints the conventions, the permitted facts, the statement and the proof, and leaves out the sketch and earlier audits: knowing what the author meant makes you read it into the text.

If you can hand the packet to a separate agent, do that, with sections 2 to 4 as its instructions and nothing else about the proof. If you cannot, audit the packet as if a stranger had sent it, and do not reopen the reasoning you used to write it.

## 2. Line by line

For every line answer: **from exactly which earlier lines or permitted facts does this follow?** If you must supply a thought of your own, it is a gap, however easy the thought.

- `have:` and `meanwhile:`: does the reason really give this, and not something weaker?
- `so:`: does it follow from the lines just above by logic or arithmetic alone?
- `def:`: does the object exist, is it well defined, does it lie where the line says?
- `use:` and every citation: compare with the wording in the packet, and for `attached` and `library` facts with the source page (`python scripts/library.py get PATH`). The library is reviewed by a person, who can miss things, so test each fact from it once on small cases; a false one fails every cell that cites it. All hypotheses? Same direction? Not a stronger version from memory? For a fact proved in another ledger: do its conventions match the ones here?
- `case:`: do the cases cover everything, and can each one occur?
- strict against weak inequality; division by something that may be 0; equality up to a unit or an isomorphism used as equality
- the last derived line against the title: every quantifier, every condition

Then look at the whole: does every assumption of the statement get used? If one does not, either the statement is stronger than claimed, which deserves a remark, or something is wrong. Is any letter used for two things? Does a cited cell, followed back, rest on this one?

`references/traps.md` lists the mistakes typical of each field. Read the part that applies.

## 3. Attack

Reading alone is too friendly. Do at least two of these, and pick the ones most likely to hurt:

- Run the proof on a concrete small example and evaluate every line.
- Take the most degenerate case the statement allows and follow the proof through it.
- Drop one hypothesis. The statement is now probably false, so some line must break. If none does, find out why.
- Test the boldest line on its own, as a claim, with code over small cases.
- Try the same argument on a neighbouring statement that is known to be false. If it still "works", it proves too much.

## 4. Verdict

| Finding | Meaning | Result |
|---|---|---|
| **Wrong** | a line is false; give the counterexample | fail |
| **Gap** | a line may be true but does not follow from what is written | fail |
| **Slip** | a typo or wrong index; the intended line is certain and correct | fail, so that the text gets corrected |
| **Remark** | unused hypothesis, possible generalisation, clumsy wording | pass with a note |

If you are unsure whether a line holds, it is a gap. The author can add a line at little cost; the reader cannot.

- `ledger.py fail NAME ID "line 16: k^2<=p gives a^2<=p, but the title needs a^2<p"`. Name the line, what is claimed, and what is missing. Do not write the repair: whoever repairs their own finding stops looking for the next one.
- `ledger.py pass NAME ID "followed for p=5 and p=13; degenerate case b=0 checked"`. Record what you attacked with. A pass without attacks is only a reading.

If the statement itself is false, say so in the reason. proof-prove will then return the cell to proof-map.

Then follow `ledger.py next`. After three failures of one cell it tells you to ask the user: show them the three reasons side by side, since together they usually point at the real difficulty.

**The whole proof.** When the last cell passes, read all titles once more as one argument, and check that `GOAL` proves the theorem exactly as stated under `# THEOREM`.

Never describe the result as "verified". It passed an AI audit, which is less than a machine-checked proof and less than a referee's judgement.
