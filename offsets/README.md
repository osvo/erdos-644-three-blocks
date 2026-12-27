# A 57/68 bound for seven-edge transversals

Juan Camilo Osorio Oviedo · 27 December 2026

[Manuscript](offsets.pdf) · [LaTeX source](offsets.tex) · [Problem 644](https://erdosproblemaday.com/problem/644) · [Research record](../RESEARCH.md)

For a family of $k$-sets, suppose any seven or fewer members can be hit by at most two points. The paper proves

$$
\tau(\mathcal H)\le\left\lceil\frac{57k}{68}\right\rceil+1.
$$

The family may be infinite. If testing only seven distinct members, take the maximum with six. This improves the coefficient in [the preceding paper](../unrestricted/unrestricted.pdf) by $1/2108$. It gives a partial result. The conjectured asymptotic coefficient $3/4$ and the general question on limits remain open in this work.

## Check the proof

Section 6 uses a finite certificate. The verifier and the two incidence checks require only the Python standard library. Run these commands from this directory with Python 3.10 or newer.

~~~sh
python3 -B -S incidences.py
python3 -B -S weights.py
python3 -B -S check.py
~~~

* [incidences.py](incidences.py) checks the intersections between every pair of masks that can represent a transversal pair in 16 preliminary assignments. It checks 122 pairs of types and 194 combinations of options.
* [weights.py](weights.py) constructs the exact membership regions of the final two assignments from intersection sizes. It checks 29 pairs of types and 64 combinations of options. It derives all 20 linear cost tests from the choices in the table, including the ten discarded in the proof.
* [linear.py](linear.py) is the list of affine inequalities in Section 6. Capital H, C and A denote the primed variables $h',c',a'$. The symbols E, Ex and lam denote $E_*, E_x$ and $\lambda$. A form stores its constant and then 24 integer coefficients. The two row constructors distinguish weak and strict inequalities.
* [check.py](check.py) replays [241 integer sums](certificates.json) and checks coverage of 1,935,360 choices. Each label without dots denotes a base row. The other labels give the group, alternative and row number, counted from one. For each group the checker removes sums that use an unavailable row. The intersection of the remaining sets must be nonempty for every combination. The largest multiplier is 1242, the largest number of rows in a sum is 23, and 19 sums have zero constant and use at least one strict inequality.

The arithmetic checks are exact. The paper supplies the mathematical reduction to the 58 base rows and 14 groups of alternatives. Checking the file does not formalize that reduction.

Two details help when checking the assignments by hand. For a two-block division, the rounding argument in Lemma 2 applies with a third block that is absent from every option. It stays empty. In the pivot in Lemma 13, both additional edges avoid the fixed double $BE$. The common intersection is therefore empty even if two of the anchors coincide.

## Independently reproduce the search

For the next commands only, install the Python package `z3-solver` (the tested solver reports 5.5.0). Run without Python optimization for the optional cross-check.

~~~sh
python3 -B crosscheck.py
python3 -B certify.py regenerated.json
python3 -B -S check.py regenerated.json
~~~

The [independent cross-check](crosscheck.py) transcribes the conditions directly, compares all 114 atomic rows including strictness, verifies the sums symbolically and searches for an uncovered choice as a Boolean satisfiability problem. It also recomputes the costs and tests the discarded expressions under consistent local hypotheses.

The [discovery program](certify.py) branches on the alternatives and reuses infeasible subsystems. For each one it obtains nonnegative rational multipliers and clears the denominators. Solver versions can return different sums. Only replaying a complete cover is needed for this final arithmetic step.

To compile with TeX Live, newtx and Source Sans Pro, run

~~~sh
latexmk -pdf -outdir=build offsets.tex
~~~

OpenAI Codex developed the mathematical argument, text and code. Separate AI agents reviewed the work adversarially. Human peer review and proof-assistant verification remain outstanding.
