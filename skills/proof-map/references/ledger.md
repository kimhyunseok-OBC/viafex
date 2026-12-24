# The proof ledger

One Markdown file, `NAME/proof.md`, holds one whole proof. The four skills never call each other with private messages; they read and change this file, and its state decides who acts next. This file is identical in all four skills.

## Contents
0. One theorem, one folder
1. Who acts next
2. File format
3. Proof lines
4. Rules every skill keeps

## 0. One theorem, one folder

Every proof lives in its own folder, named after the theorem: `two-squares/proof.md`, `artin-lemma/proof.md`. In all commands, `NAME` is that folder. The PDF is written into it as `NAME/NAME.pdf`.

- Never put two theorems in one ledger, and never reuse a folder for a new theorem. `init` refuses a name that is taken, also if it differs only in hyphens or capitals. The user chooses the name in a window that proof-map opens.
- Before continuing, run `ledger.py list`: it shows every proof here and what each is waiting for. If more than one could be meant, ask which; do not guess.
- Every answer of the tool names its proof: `NEXT [two-squares]: proof-audit M2`. Check that it is the one you are working on.
- Ids belong to one ledger. `M1` of one proof says nothing about `M1` of another, and no cell may cite a cell of another ledger. If one proof needs the theorem of another, use the bridge below.

**Building on another proof.** `ledger.py use NAME OTHER` enters the theorem of the folder OTHER, word for word, as a base fact of NAME (`kind: proved`). It needs no approval by the user, because the tool keeps the two together:

- Work on NAME may begin before OTHER is finished, but NAME cannot reach proof-write until every cell of OTHER is audited (`WAIT for OTHER`).
- If the theorem of OTHER is changed, NAME stops with an error until the statement is copied again, and every cell that cites it must be audited again. If only OTHER's proof changes, NAME waits for OTHER's new audit.
- Two proofs cannot rest on each other, directly or through others.
- Only the theorem crosses, never a milestone or lemma of OTHER. If a lemma is wanted, prove it in a folder of its own.
- The PDF of NAME also lists what OTHER assumes.

## 1. Who acts next

Run `python scripts/ledger.py next NAME` after finishing your part. It prints the next skill and cell.

| State | Next |
|---|---|
| a verdict is not `keep`, or the milestones are not confirmed | proof-map |
| a confirmed cell is `open`, or an audit left a `gap` | proof-prove |
| a cell is `proved` | proof-audit |
| a cell is `stuck` | proof-map |
| a cell failed its audit 3 times | ask the user |
| every cell is `audited`, but a proof it rests on is not finished | that proof (`WAIT for ...`) |
| every cell is `audited` | proof-write |

Then load the named skill (it may be listed with a prefix, such as `viafex:proof-audit`) and go on in the same turn, without asking. **The work is finished when the PDF is delivered, not when one skill is done.** The chain stops early only for a decision that belongs to the user: choosing the folder name, confirming milestones, approving a fact that is missing from the base, a cell that failed three times. Once they answer, go on by yourself; they should never have to call the next skill.

Respect what the user says about the pace: "only the map", "stop after each cell", "decide everything yourself". It holds for this proof until they say otherwise.

Do not leave the chain to save effort: no proof written straight into the chat, no audit skipped because a cell looks easy, no PDF typeset by hand. If the named skill is not installed, say which one is missing and stop.

Approvals carry a fingerprint. Changing a milestone voids the user's confirmation; changing a proof, or the statement of anything it depends on, voids its audit. So never edit `confirmed`, `stamp`, `rounds` or `status` by hand: use the commands.

## 2. File format

```
# THEOREM
Exact statement.

# META
- title: Sums of two squares
- confirmed: no
- base-policy: attached
- material: notes.pdf, chapters 1-3
- conventions: 0 is not in N; rings are commutative with 1

# BASE
## [B1] Lagrange's theorem
- kind: attached
- source: notes.pdf, p. 12, Theorem 2.3
$|G|<\infty$ and $H\le G$ $\Rightarrow$ $|H|$ divides $|G|$.

# SETUP
Objects fixed for the whole proof. Cite as [S].

# CELLS
## [M1] $f(G)=\{e\}$
- by: user
- verdict: keep
- status: open
- deps: B1, S
- rounds: 0
### sketch
### proof
### audit
```

- **Ids.** `B1..` facts from the base, `M1..` milestones, `L1..` lemmas added by the AI, `GOAL` the theorem itself, always last.
- **Order.** A cell may depend only on cells above it. A lemma goes directly above the first cell that uses it.
- **Titles are statements.** A title is a complete mathematical claim, never "Preliminary computation".
- **Named objects.** If a cell proves that something exists and later cells need that very object, add `- fixes: $x$`. From then on the name means that object.
- **base-policy**: what the user allows as base. `attached`: their own material. `library`: the public Viafex library. `open`: also standard theorems by name. `undecided` until they have chosen; set it only with `ledger.py policy NAME ...`. Changing it voids the confirmation.
- **kind** of a base fact: `attached` (in the user's material), `library` (copied from a file of the Viafex library), `proved` (the theorem of another ledger; use the command), `approved` (the user agreed to assume it), `standard` (only with `base-policy: open`).

## 3. Proof lines

One line, one inference: `kind: content :: reason`. Indent by two spaces to go inside a case, a part or a chain. Write mathematics as LaTeX in `$...$`.

| kind | meaning | reason |
|---|---|---|
| `def:` | Let ... := ... | why it is well defined, if not immediate |
| `fix:` | Fix an arbitrary / a chosen object | where it comes from |
| `suppose:` | an assumption, opened for this block | |
| `have:` | a new fact | required |
| `meanwhile:` | a new fact that starts a second strand | required |
| `so:` | follows from the lines just above, by logic or arithmetic alone | if anything else is used |
| `contra:` | the two facts that clash | |
| `case:` | a case; its lines are indented | |
| `part:` | a direction or component, such as `($\subseteq$)`; indented | |
| `use:` | id of a base fact whose hypotheses need checking | |
| `hyp:` | one hypothesis, checked; indented under `use:` | required |
| `chain:` | a computation; each indented line is one link, `$= ...$` | per link |
| `aside:` | detail that would interrupt the main line | |
| `raw:` | LaTeX for a mathematical diagram (`tikzcd`, a lattice, a plain graph); black lines only; indented | |
| `close:` | last line; restates the title automatically | if needed |

A reason is a short clause, ids in brackets, or both: `:: $x\neq 0$ [B2, M1]`.

## 4. Rules every skill keeps

- Nothing outside the base and the cells above is used silently. Free to use without listing: logic, elementary set theory, and arithmetic and order in $\mathbb Z,\mathbb Q,\mathbb R$.
- A cell may cite another cell's title, never a line inside its proof. If an inner fact is needed elsewhere, make it a lemma.
- Each skill does its own job only. proof-map does not write proofs, proof-prove does not change milestones, proof-audit does not repair, proof-write adds no mathematics.
- No decoration anywhere: no colour, shading, icons, frames or font changes. The checker refuses them. Diagrams that carry mathematics are welcome.
- Talk to the user in their language. The ledger's mathematics and the PDF are in English.
