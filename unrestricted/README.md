# A 26/31 bound for seven-edge transversals

Juan Camilo Osorio Oviedo · 27 December 2026

[Manuscript (PDF)](unrestricted.pdf) · [LaTeX](unrestricted.tex) · [Problem 644](https://erdosproblemaday.com/problem/644)

Suppose every subfamily of at most seven edges in a $k$-uniform hypergraph is hit by at most two points. Theorem 1 gives

$$
\tau(\mathcal H)\le\left\lceil\frac{26k}{31}\right\rceil+1.
$$

There is no symmetry or finiteness hypothesis. For tests of exactly seven distinct edges take the maximum with six. The coefficient decreases by $5/5797$ from [Moreno Ruiz's $157/187$](https://github.com/f3rnandomoreno/erdos-644-transversal-bounds/blob/114c7c3415476bfe00dfa7b6755e1f1cde2ed68e/refined.tex). The integer bound saves at least one point for every $k\ge1160$. The conjectured asymptotic coefficient $3/4$ remains open.

Section 3.2 uses a gap in the possible intersection sizes to control a fourth edge by cutting a selected part of an intersection first. Section 4 applies the full gap separately to three test triples. Section 5 uses consecutive reservations of points and lets a product of two traces move between two blocks. Section 6 compares the resulting inequalities.

## Check the supporting calculations

The paper contains a direct proof. These two optional checks use only the standard library of Python 3.10 or later. Run from this directory.

~~~sh
python3 -B -S incidences.py
python3 -B -S check.py
~~~

[incidences.py](incidences.py) enumerates vertex types by membership in three to five edges, filters out forbidden types and tests every pair that meets the anchors. Every allowed choice of masks at the two endpoints must share a block. There are 15 assignments, 120 pairs counted across assignments and 186 choices. The tests check coverage. Capacities are treated in the manuscript.

[arithmetic.py](arithmetic.py) represents each inequality by a constant, twelve coefficients and a strictness flag. The final comparison uses the two regimes for $\ell$, alternatives A and B, four intervals for $X$ and the $3\times3\times4$ choices of the three rows. This gives 576 cases. Boundaries may be tested more than once. The breakpoints $3Y/2,2Y,(1+3Y)/2$ are ordered since $Y\le1$ and determine $e_0,\lambda_I,\lambda_F$.

[certificates.json](certificates.json) lists positive integer multipliers for each case. For example, **0A0-221** takes $\ell=0$, alternative A, the first interval and choices I2, G2, F1. The [checker](check.py) forms each sum in exact rational arithmetic. All twelve variables must cancel. The remaining constant must be negative, or zero with a strict input carrying positive weight. Each certificate uses 5 to 14 inequalities. Of the 576 sums, 567 reduce to $0>0$ and nine have a negative constant. The checker verifies the stated linear implications. It cannot establish the reduction of the mathematics to these inequalities.

## Optional regeneration and typesetting

The optional [direction checks](direction.py) and [certificate generator](certify.py) need Z3. The former test 52 scalar consequences of the two cuts in Lemma 6 and check that each set of assumptions has a model. In a Python environment with z3-solver 5.5.0.0 installed, run

~~~sh
python3 -B direction.py
python3 -B certify.py regenerated.json
python3 -B -S check.py regenerated.json
latexmk -pdf -outdir=build unrestricted.tex
~~~

The generator requests nonnegative multipliers that cancel the variables, then clears denominators. The sum of the weights on strict rows minus the remaining constant is normalized to one before rescaling. The checker accepts any valid certificate for each case. The PDF uses TeX Live, newtx and Source Sans Pro.

OpenAI Codex developed the proof, manuscript and code. Other AI agents reviewed the mathematical arguments independently. Human peer review and full formal verification remain outstanding.
