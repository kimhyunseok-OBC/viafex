# THEOREM
Let $p$ be a prime and $G$ a group with $|G|=p^2$. Then $G$ is abelian.

# META
- title: Groups of order $p^2$ are abelian
- confirmed: 4b5d2842d8 (chosen by the user)
- base-policy: attached
- material: algebra-notes.md (all of it)
- conventions: $Z(G)$ is the center of $G$

# BASE
## [B1] Lagrange's theorem
- kind: attached
- source: algebra-notes.md, Theorem 1
If $G$ is a finite group and $H\le G$, then $|H|$ divides $|G|$, and $|G/H|=|G|/|H|$ for normal $H$.

## [B2] Center of a $p$-group
- kind: attached
- source: algebra-notes.md, Theorem 2
Let $p$ be a prime and $k\ge 1$. If $|G|=p^k$, then $Z(G)\neq\{e\}$.

## [B3] Groups of prime order
- kind: attached
- source: algebra-notes.md, Theorem 3
Every group of prime order is cyclic.

## [B4] The center is normal
- kind: attached
- source: algebra-notes.md, Theorem 4
$Z(G)$ is a normal subgroup of $G$.

# SETUP
Fix a prime $p$ and a group $G$ with $|G|=p^2$. Write $Z:=Z(G)$.

# CELLS

## [M1] $Z\neq\{e\}$
- by: user
- verdict: keep
- status: audited
- deps: S, B2
- rounds: 0
- stamp: 87320eb5ac
### sketch
B2 with k=2.
### proof
have: $|G|=p^2$ with $p$ prime $\Rightarrow Z\neq\{e\}$ :: $k=2\ge 1$ [S, B2]
close:
### audit
- PASS p=2: Z/4, V4; hypothesis k>=1 checked against Theorem 2

## [M2] $G/Z$ is cyclic
- by: user
- verdict: keep
- status: audited
- deps: S, M1, B1, B3, B4
- rounds: 1
- stamp: 85145c4c3e
### sketch
|Z| is p or p^2, so |G/Z| is p or 1; both give a cyclic group.
### proof
have: $G/Z$ is a group with $|G/Z|=p^2/|Z|$ :: [S, B1, B4]
meanwhile: $|Z|$ divides $p^2$ and $|Z|>1$ :: $Z\neq\{e\}$ [B1, M1]
so: $|Z|\in\{p,p^2\}$ :: $p$ is prime [S]
case: $|Z|=p$
  so: $|G/Z|=p$, a prime
  so: $G/Z$ is cyclic :: [B3]
case: $|Z|=p^2$
  so: $|G/Z|=1$
  so: $G/Z=\langle e\rangle$ is cyclic
close:
### audit
- FAIL (round 1) line 3: |Z| divides p^2 and |Z|>1 gives |Z| in {p, p^2}; the case |Z|=p^2 is missing, and G=Z/4 is in that case
- PASS Z/4 (case p^2), both cases exhaustive since p prime; no other divisor of p^2 above 1

## [M3] $G/Z$ cyclic $\Rightarrow$ $G$ is abelian
- by: user
- verdict: keep
- status: audited
- deps: B4, S
- rounds: 0
- stamp: 647de40ee4
### sketch
Write elements as g^i z with gZ a generator; powers of g and central elements commute.
### proof
suppose: $G/Z$ is cyclic
fix: $g\in G$ with $G/Z=\langle gZ\rangle$ :: $G/Z$ is a cyclic group [B4]
fix: $a,b\in G$ arbitrary
have: $aZ=(gZ)^i$ and $bZ=(gZ)^j$ for some $i,j\in\mathbb Z$ :: $gZ$ generates $G/Z$
so: $a=g^iz$ and $b=g^jw$ for some $z,w\in Z$ :: $(gZ)^i=g^iZ$
chain: $ab$
  $= g^i\,z\,g^j\,w$
  $= g^{i+j}\,zw$ :: $z$ is central [S]
  $= g^{j+i}\,wz$ :: $w$ is central [S]
  $= g^j\,w\,g^i\,z$ :: $w$ is central [S]
  $= ba$
close:
### audit
- PASS quaternion group: G/Z=V4 not cyclic, line 2 breaks as it must; each chain link multiplied out

## [GOAL] $G$ is abelian
- by: user
- verdict: keep
- status: audited
- deps: M2, M3
- rounds: 0
- stamp: d221a6d7aa
### sketch
M2 gives the hypothesis of M3.
### proof
have: $G/Z$ is cyclic :: [M2]
so: $G$ is abelian :: [M3]
close:
### audit
- PASS matches the theorem as stated
