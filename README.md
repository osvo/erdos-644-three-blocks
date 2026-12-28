# Seven-edge transversals and Erdős problem 644

Juan Camilo Osorio Oviedo · Research notes and reproducible checks

## Arbitrary families

[**A 57/68 bound for seven-edge transversals**](offsets/offsets.pdf) · [Proof and code](offsets/)

If every seven or fewer edges of a $k$-uniform hypergraph admit a transversal of size at most two, the entire family satisfies

$$
\tau(\mathcal H)\le\left\lceil\frac{57k}{68}\right\rceil+1.
$$

The new paper improves the coefficient of the preceding result by $1/2108$. Section 6 uses 241 exact integer sums to exclude all 1,935,360 choices in the final system. The [verifier](offsets/check.py) uses only the Python standard library. The conjectured asymptotic coefficient $3/4$ and the general question on limits remain open in this work.

## Occupancy at most 67/100

[**Seven-edge transversals above two-thirds occupancy**](cap/cap644.pdf) · [Proof and reproducible checks](cap/)

For complete profiles on arbitrary finite blocks, suppose every listed entry uses at most 67/100 of its block. Under the seven-edge hypothesis,

$$
\tau\le\lfloor 3k/4\rfloor+2s,
$$

where $s$ counts the blocks admitting occupancy above one half, together with blocks of size two admitting a nonzero entry. In particular, this gives the sharp coefficient $3/4$ for $s=o(k)$. Lemma 2 characterizes all integer demands for a system of supports built from nine forbidden triples.

## Previous unrestricted bound

[**A 26/31 bound for seven-edge transversals**](unrestricted/unrestricted.pdf) · [Proof and code](unrestricted/)

If every seven or fewer edges of a $k$-uniform hypergraph are met by at most two points, then

$$
\tau(\mathcal H)\le\left\lceil\frac{26k}{31}\right\rceil+1.
$$

This improves the unrestricted coefficient $157/187$ of [Moreno Ruiz](https://github.com/f3rnandomoreno/erdos-644-transversal-bounds/blob/114c7c3415476bfe00dfa7b6755e1f1cde2ed68e/refined.tex) by $5/5797$. Section 6 of the paper gives the final comparison directly. The supplementary files include 576 exact linear-combination certificates and a standard-library checker. The $3/4$ asymptotic conjecture remains open in this work.

## Seven edges in three arbitrary blocks

Juan Camilo Osorio Oviedo · 27 December 2026

[Paper (PDF)](threeblocks.pdf) · [LaTeX source](threeblocks.tex) · [Research record](RESEARCH.md) · [Test data](certificate.json)

**Partial result for [Erdős problem 644](https://erdosproblemaday.com/problem/644).** Partition a finite ground set into three blocks of any sizes, possibly empty. A profile prescribes the number of points of a set in each block. Take every $k$-set with one of any collection of allowed profiles. Assume that each subfamily of at most seven edges can be met by at most two points.

Theorem 1 gives a transversal for the whole family of size at most

$$
\left\lfloor \frac{3k}{4}\right\rfloor + 2.
$$

The same bound holds if more than six sevenths of each occurring profile class are retained. For a test on exactly seven distinct edges, take the maximum of this bound and six. The unrestricted question remains open in this work.

In [Moreno Ruiz's two-block result](https://github.com/f3rnandomoreno/erdos-644-transversal-bounds/blob/master/profiles/profiles.tex), the maximum for $k\ge9$ is $\lfloor(3k+5)/4\rfloor$. Those examples lie in the present class, so the upper and lower bounds differ by at most one and agree for $k\equiv1\pmod4$, $k\ge9$.

## Any number of blocks

The [second paper](largeblocks/largeblocks.pdf) gives $\lfloor3k/4\rfloor+5$ for any number of blocks of size at least $3k/4$ and permits smaller blocks with restricted occupancy. Its [code and instructions](largeblocks/) include the finite checks used in that proof. The three-block result above has no size restriction and a smaller additive constant.

## Reproduce the three-block result

Use Python 3.10 or later, with assertions on. Only the standard library is required. Run in this directory.

~~~sh
python3 -B check.py
python3 -B check.py --extended
latexmk -pdf -outdir=build threeblocks.tex
~~~

The default check tests 21,764 families, including every nonempty collection of profiles for each positive edge size on each sorted triple of block sizes at most three. It checks 38,332 Fano assignments and 16,213 matching assignments separately. The extended option tests 725,085 matching instances through block size 49. The PDF uses TeX Live, newtx and Source Sans Pro.

## Use the construction

~~~python
from construct import solve
from check import check_answer

sizes = (85, 85, 85)
profiles = [(7, 34, 59), (34, 59, 7), (59, 7, 34)]
answer = solve(sizes, profiles)
check_answer(sizes, profiles, answer)
print(answer[0])
~~~

The input sizes are nonnegative integers in increasing or equal order. Profiles are feasible integer triples with the same positive sum. The program treats the classes as complete.

* A result tagged `cover` gives three counts. Choosing that many arbitrary points from each block meets every edge.
* Every other result gives three lists of support masks. Each list represents a block and each entry a vertex. A one at bit $j$ means that the vertex belongs to row $j$, numbered from zero. The seven rows are allowed edges with no two-point transversal. Repetitions are harmless for the at-most-seven convention.

[The checker](check.py) transposes the masks back into actual sets and checks their profiles. For each vertex it verifies that the edges missing that vertex have empty common intersection. It also verifies transversal certificates directly from the profiles. These checks do not enter the proof.

OpenAI Codex developed the proof, text and programs. Other AI agents performed internal adversarial checks. No human peer review or formal verification is claimed.
