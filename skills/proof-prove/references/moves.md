# Moves

## What the goal asks for

| Shape of the goal | First move |
|---|---|
| for all x, P(x) | `fix:` an arbitrary x |
| there is x with P(x) | build a witness; state it, then verify it |
| P implies Q | `suppose:` P, derive Q; or the contrapositive if not-Q gives something concrete |
| P if and only if Q | two `part:` blocks |
| A ⊆ B | fix x in A, show x in B |
| A = B | both inclusions, or one inclusion and equal finite size or dimension |
| P or Q | suppose not P, derive Q |
| unique | take two, show they are equal |
| does not exist, irrational, infinite | contradiction |
| holds for all n | induction; if the step fails, try a stronger statement |
| a map is well defined | independent of the choice made, and lands in the codomain |

## What an assumption offers

- "There is": name the object at once.
- "For all": wait until there is something to apply it to.
- "Or": cases.
- "Not": push the negation through the quantifiers.

## When nothing connects

1. Restate assumption and goal until they use the same words.
2. Compute the smallest cases, by code if there are many.
3. Prove it with an extra hypothesis, then see where the hypothesis was used.
4. Look at an extremal object: smallest counterexample, largest element, a maximal chain.
5. Count the same thing twice, or find an invariant.
6. Search the base for a fact whose conclusion looks like the goal; its hypotheses are your next goals.
7. Prove something more general. Sometimes the special case hides the reason.

If three different attempts fail at the same place, that place is the missing milestone. Make it a lemma, or report the cell as stuck.
