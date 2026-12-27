# Six columns suffice for large-block transversals

Juan Camilo Osorio Oviedo · 27 December 2026

[Paper](largeblocks.pdf) · [Source](largeblocks.tex) · [First paper](../threeblocks.pdf) · [Research record](../RESEARCH.md)

**Partial result for [Erdős 644](https://erdosproblemaday.com/problem/644).** Partition the vertices into any finite number of blocks. Take all the $k$-sets with a profile in a specified list. Each profile records the number of vertices used in each block. Suppose that any seven or fewer edges can be hit by two points. If every block has at least $3k/4$ vertices, then the entire family can be hit by

$$
\left\lfloor 3k/4\right\rfloor+5
$$

points. A smaller block is allowed if every profile uses at most half its vertices, with zero occupancy required for a smaller block of size two. The theorem extends to families retaining more than six sevenths of each occurring profile class. It leaves the unrestricted problem open.

## Reproduce the computer-assisted proof

Use Python 3.10 or later with assertions enabled. Run from this directory in a checkout that includes [construct.py](../construct.py) in the parent directory. The finite parts of the proof use the first three commands below. The fourth builds the paper with TeX Live.

~~~sh
python -m pip install -r requirements.txt
python -B vertices.py
python -B selection.py
latexmk -pdf -outdir=build largeblocks.tex
~~~

[vertices.py](vertices.py) solves 126 candidate systems with rational arithmetic, finds 12 vertices and checks the inequalities of the local realization lemma. [selection.py](selection.py) generates the three systems of Lemma 6 over the reals. It asks Z3 for a violation in each case. The expected output is

~~~text
case 4: z3 unsat
case 5: z3 unsat
case 6: z3 unsat
~~~

The systems use exact linear inequalities with Boolean combinations. They do not impose a grid on $k$ or on the entries. Each case can be run separately, for example `python -B selection.py 5`. The proof relies on the solver results. The commands below export the systems for inspection and show how to run a second solver. Generating them still requires the Z3 Python package. The optional run can take substantially longer.

~~~sh
python -B selection.py --engine export --export formulas
python -m pip install cvc5==1.5.0
python -B selection.py --engine cvc5
~~~

## Check explicit witnesses

These programs use just the Python standard library and the code in this repository.

~~~sh
python -B examples.py
python -B check.py
~~~

The first reproduces the two examples of Section 6. The second checks 78,670 local assignments and 5,160 families with a fixed seed. These are tests of the construction, separate from the proof above.

~~~python
from witness import solve
from check import check_result

sizes = (652, 652, 652)
profiles = [(450, 350, 0), (0, 450, 350), (350, 0, 450)]
answer = solve(sizes, profiles)
check_result(sizes, profiles, answer)
print(answer[0])  # Fano
~~~

Use a nonempty list of feasible integer profiles of equal positive sum. The input represents complete classes. The answer `cover` gives a number of points to take arbitrarily in each block. Other answers list one support mask per vertex. Its bit $j$ indicates membership in row $j$, counting from zero. The checker verifies all seven profiles and tests every pair of different or equal support masks.

OpenAI Codex developed the proof, programs and paper. Separate AI agents reviewed the reduction and code. Human mathematical review and independent verification of the finite checks are welcome.
