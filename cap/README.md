# Seven-edge transversals above two-thirds occupancy

Juan Camilo Osorio Oviedo · 28 December 2026

[Paper](cap644.pdf) · [Source](cap644.tex) · [Research record](../RESEARCH.md)

This is a partial result on [Erdős problem 644(i)](https://erdosproblemaday.com/problem/644). Take a list of profiles on arbitrary finite blocks. Include all k-sets with any listed vector of block counts. Suppose every seven or fewer edges can be met by two points and every profile uses at most 67/100 of each block. Then

$$
\tau \le \lfloor 3k/4\rfloor + 2s ,
$$

where s counts the blocks that either admit an entry above half their size or have size two and admit a nonzero entry. This gives the sharp leading coefficient for s = o(k). The result extends to families containing more than six sevenths of every profile class that occurs. It leaves the unrestricted problem open.

Lemma 2 characterizes the integer counts realizable by a specific asymmetric system of supports for three copies of one profile and four of another. Its exceptional deficit of one follows from two parity checks. The proof also uses [the Fano and matching lemmas](../threeblocks.pdf) from our earlier paper.

## Reproduce the checks

Use Python 3.10 or later with assertions enabled. Both scripts use only the standard library.

~~~sh
python -B check.py
python -B discover.py
latexmk -pdf -outdir=build cap644.tex
~~~

The first command checks all 64 allowed supports, the nine tiles, the four polygon tests, the Fano line types and exact scalar inequalities. It constructs all 32,322 admissible triples with block size through 56. The decomposition in the paper works with no size cutoff. The function `realize(n, x, y)` in `check.py` returns one integer per point encoding its rows, with bit zero for the first row.

The optional second command enumerates 1,860 maximal intersecting systems of mixed triples in 41 orbits under permutations of the two groups. The search is separate from the proof. The third command builds the paper with TeX Live.
