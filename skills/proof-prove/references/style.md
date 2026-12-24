# The form, shown

Each pair proves the same thing. The bad version is correct too; it just leaves the work to the reader.

## 1. Two strands that meet

Bad:
> Since f(G) ≅ G/ker f, |f(G)| divides 15 by Lagrange, and since f(G) ≤ H it also divides 8, so |f(G)| = 1 and f is trivial.

Good:
```
## [M1] $f(G)=\{e\}$
have: $f(G)\cong G/\ker f\Rightarrow |f(G)|$ divides $|G|=15$ :: [B1, B2]
meanwhile: $f(G)\le H\Rightarrow |f(G)|$ divides $|H|=8$ :: [B2]
so: $|f(G)|$ divides $\gcd(15,8)=1$
close:
```
Two independent facts, and one line where they join. The reader sees that before reading a word.

## 2. A theorem whose hypotheses need checking

Bad:
> By pigeonhole there are two pairs with the same image.

Good:
```
use: B2
  hyp: $A$ and $\mathbb Z/p\mathbb Z$ are finite :: by definition
  hyp: $|A|=(k+1)^2>p=|\mathbb Z/p\mathbb Z|$ :: $k+1>\sqrt p$
  so: $f$ is not injective
so: $\exists (u,v)\neq(u',v')$ in $A$ with $f(u,v)=f(u',v')$
```
Most wrong proofs quote a true theorem in a place where one hypothesis fails. Here the reader can see that none does.

## 3. A computation

Bad:
> (p−1)! = ∏k ∏(p−k) ≡ h!·(−1)^h h! = x² since h is even.

Good:
```
chain: $(p-1)!$
  $= \prod_{k=1}^{h}k\cdot\prod_{k=1}^{h}(p-k)$ :: by splitting the factors at $h$
  $\equiv h!\cdot\prod_{k=1}^{h}(-k)\pmod p$ :: $p-k\equiv -k$
  $= (-1)^h\,(h!)^2$
  $= x^2$ :: $h$ even
```
One relation per line, with the reason beside the relation it belongs to.

## 4. A witness

Bad:
> We need δ(δ + 2|a|) < ε, so let us take δ small enough, for example min(1, ε/(2|a|+1)).

Good:
```
fix: $a\in\mathbb R$ and $\varepsilon>0$
def: $\delta:=\min\{1,\ \varepsilon/(2|a|+1)\}$ :: $2|a|+1>0$
suppose: $|x-a|<\delta$
have: $|x+a|\le |x-a|+2|a|<1+2|a|$ :: $\delta\le 1$
chain: $|x^2-a^2|$
  $= |x-a|\,|x+a|$
  $< \delta\,(2|a|+1)$ :: $|x-a|<\delta$ and the bound above; if $x=a$ the left side is $0$
  $\le \varepsilon$ :: definition of $\delta$
close:
```
How the witness was found does not belong in the proof. That it works does.

## 5. A detail that would interrupt

```
def: $\bar f:G/\ker f\to H,\quad g\ker f\mapsto f(g)$
aside: Well defined: $g\ker f=g'\ker f\Rightarrow g^{-1}g'\in\ker f\Rightarrow f(g)=f(g')$.
have: $\bar f$ is an injective homomorphism :: $f(g)=e\Rightarrow g\in\ker f$
```
The main line stays short and nothing is skipped.

## 6. Titles

| Bad | Good |
|---|---|
| Preliminary computation | $[E:\mathbb Q]=6$ |
| The degree of the extension | $[E:\mathbb Q(\alpha)]=2$ |
| Comparing the fields | $\mathbb Q(\alpha)\subseteq E\cap\mathbb R$ |
| Conclusion | $E\cap\mathbb R=\mathbb Q(\alpha)$ |

Read the right column from top to bottom: it is already the proof.

## Reasons

A reason is shown to the reader as (∵ ...), so write what fits after "because": `$x\neq 0$`, `$f$ is injective`. Reasons that start with `by` are shown as they are: `by definition`, `by subtracting`. Never write a bare verb (`subtract`). Keep it shorter than the claim; if it grows, it is an inference of its own and gets its own line.
