# Research record

## Problem and scope

[Erdős problem 644](https://erdosproblemaday.com/problem/644) asks whether the maximum transversal number of a $k$-uniform family with the seven-edge property is asymptotic to $3k/4$. We use the convention that every subfamily of at most seven edges can be met by at most two vertices. The statement for seven distinct edges follows for families with at least seven members by extension.

The [paper](threeblocks.pdf) proves the proposed leading coefficient for three blocks of arbitrary sizes and any collection of complete profiles. It also gives a sufficient density condition for incomplete classes. A general family need not admit such a partition.

## Background consulted

* [Fon-Der-Flaass, Kostochka and Woodall (1999)](https://kostochk.web.illinois.edu/docs/2000/dm1999FlaWoo.pdf) give constructions and results on uniform families with property (7,2).
* [Plasma AI on block profiles](https://github.com/plasma-ai/erdos/blob/14395a4a7365b2a9884b34bd8436f879cf6b9974/wiki/research/erdos_644/block_profile_families.md) treats two blocks and gives a bound with a ground-set term.
* [Moreno Ruiz on one permitted profile](https://github.com/f3rnandomoreno/erdos-644-transversal-bounds/blob/master/blocks/blocks.tex) and [on integer bounds](https://github.com/f3rnandomoreno/erdos-644-transversal-bounds/blob/master/profiles/profiles.tex) give the balanced-profile method and sharp two-block bounds. The latter also treats the case of all blocks of size at least $k$ and a three-block case with a restriction on one block. We use the balanced-profile argument explicitly. The new selection and matching arguments are meant to remove the extra conditions in three blocks. Independent checks of priority are welcome.
* The [general bound of Moreno Ruiz](https://github.com/f3rnandomoreno/erdos-644-transversal-bounds/blob/master/refined.tex) uses a different argument for arbitrary families.

## Attempts and proof development

The first approach concerned the three rotations of a single profile in equal blocks. An early proof excluded one dangerous triple only in the overloaded block. A review found that the other two blocks also needed that exclusion. This led to a different method that prescribes the admissible supports simultaneously in every block.

Computing the convex hull of subsets of Fano line complements suggested inequalities on line sums and the total. The proof in Lemma 2 extends demands to total $4n$ and repairs the half-integral solution using two lines. Just one spare incidence cannot suffice in general. Seven demands of one on two vertices give a counterexample to that relaxation.

The next obstruction was a column receiving too many incidences from the other selected profiles. A matching on six positions allows two different profiles to be repeated three times while preserving the possibility of a seventh row. The cost of the omissions in this last row can be summed using the two profile totals. Choosing the least column that crosses its threshold is needed in the proof for small blocks. One profile may be high in more than one column.

An initial version gave the additive constant three. Requiring equal multiplicities of the three four-element supports wasted incidences. Splitting their total as evenly as possible gives the tighter integer formula in Lemma 3. In the exceptional case at $n=2$, demands $a=b=c=1$ already rule out granting one more vertex to the last row.

## Verification

Independent AI reviewers received the mathematical arguments without a proposed verdict. Separate checks covered the Fano assignment, the three-pair construction, arbitrary sizes, and the stronger rounding. They tested the residual column, the case of one marked vertex, repeated profiles, and a profile high in two columns. The paper states the hypotheses of each step and includes the exceptional integer cost.

The public programs generate concrete transversals or actual rows and verify them directly. The stored examples are small representatives of each branch encountered. The numerical experiments illustrate the proof. No exhaustive search over large families or human review is claimed.

## Extending the selection to many blocks

The [second paper](largeblocks/largeblocks.pdf) allows any number of blocks of size at least $3k/4$. A smaller block is admissible when every occupancy is at most half its size and a smaller block of size two has zero occupancy. See also [Plasma AI on large blocks](https://github.com/plasma-ai/erdos/blob/14395a4a7365b2a9884b34bd8436f879cf6b9974/wiki/research/erdos_644/large_block_profiles.md) and the integer bounds cited above, which treat blocks of size at least $k$.

For four or more blocks a pair selection can leave several residual columns. A saving in one column need not pay for the widths of the others. The five cyclic profiles in Section 6 make every pair too expensive. Three profiles suffice there. Even that test alone fails in a second example where the Fano arrangement works.

The argument uses three pairs of positions and two copies of each of three profiles. An interval calculation and a flow construction realize the demands. Rounding needs a correction at $n=3v+2$ with all three entries equal to $2v+1$. Selecting the profiles reduces to at most six columns and three infeasibility questions over the reals. Several weaker relaxations did not give a decision within the exploratory time limits. The [published systems](largeblocks/selection.py) retain the sharper inner cost in the four-column case.

Separate AI reviews covered the realization argument, the selection inequalities, their encoding, and the assembled manuscript. The [reproduction guide](largeblocks/README.md) separates the solver-dependent part of the proof from tests of the witness program.

## Next question

Can one allow a large occupancy in several small blocks at once? A profile can then have more than one entry above two thirds of the block size, and choosing its distinguished block no longer gives the off-diagonal estimates used by the selection lemma. The general problem also allows arbitrary subfamilies inside the profile classes.

## An unrestricted bound

The [third paper](unrestricted/unrestricted.pdf) proves $\tau\le\lceil26k/31\rceil+1$ without a block assumption. We started with the [157/187 argument](https://github.com/f3rnandomoreno/erdos-644-transversal-bounds/blob/114c7c3415476bfe00dfa7b6755e1f1cde2ed68e/refined.tex). Trying the new scale with the earlier two-block loads left feasible real sizes in the reverse direction. The product of two traces can instead travel as a whole. A second obstacle was an overloaded block in the four-edge comparison for $X>1$. Cutting the intersection first controls the number of points needed in all three blocks, which makes a new assignment possible.

We first tested the necessary conditions using exact linear real arithmetic. The proof now gives a direct comparison, with [checkable integer weights](unrestricted/certificates.json) for a separate verification of the last part. The nested reservations are important. The position of the second reservation in the original direction controls how much of the overlap has to be removed in the third comparison. The incidence check detected a transcription error in row III of the original draft. Both $P_3$ and $A_3$ go to block 1, consistent with the load calculation.

A reviewer found an incorrect intermediate estimate for the first load in the reverse direction. The proof now uses the assumption $h<c-x+5$ directly. It implies $x+h+a_1<5+c+a_1$, so row II works when $c+a_1\le21$. Otherwise row IV applies. The [direction check](unrestricted/direction.py) tests both alternatives.

The conjectured coefficient is $3/4$. Moving below $26/31$ by just rescaling encounters a boundary at $2X+Y=3$, $X=Y=1$ in the current units. The restriction on the union of a test triple and the disjunctions from the second reply then lose their margins at the same time. A further question is whether the actual test edges carry additional constraints beyond their scalar intersection sizes.

## Coordinated tests at 57/68

The [fourth paper](offsets/offsets.pdf) gives an unrestricted bound of $\lceil57k/68\rceil+1$. We asked how close a new edge could come to filling both of two prescribed intersections. Cutting the two sides unequally gives a narrower forbidden interval for the size of an intersection. In Lemma 12 we use this interval to keep one private region available during a balancing argument. If one of the three colour tests fails, the reply would have another intersection strictly inside the forbidden interval.

Changing the numerical scale alone left compatible profiles of intersection sizes. In one limiting profile, with edge size 93 and candidate cut size 78, the three initial doubles were 37, 34 and 23. An exploratory search over queries and permitted block assignments suggested using the same new edge in three tests. We coordinated the intervals on the smallest double so that two replies use disjoint parts, while a third overlaps selected parts of both. The final two assignments can be checked directly from the masks in Lemma 14.

A review caught a nonintegral point count in the repeated test of Lemma 6. Its last cut now uses a ceiling, which leaves the total below $57N+2$. The [certificate](offsets/certificates.json) and the [independent symbolic check](offsets/crosscheck.py) concern the last system of necessary inequalities. A feasible relaxation at a smaller coefficient would not by itself give a counterexample.

A next question is how much more can be learned by tracking the joint intersections of all three replies and their common test edge, instead of projecting onto the individual sets of four or five anchors.

## Arbitrary block sizes with a 67/100 occupancy cap

The [fifth paper](cap/cap644.pdf) crosses the two-thirds threshold for the complete-profile model. It gives $\lfloor3k/4\rfloor+2s$ where $s$ counts nonlight blocks. It also applies when each occurring class has density greater than six sevenths.

A universal sequence of fixed linear queries cannot enforce all seven Fano lines for unrestricted columns. For a line with positions $i<j<l$, put one in position $i$, the largest permitted values in $j,l$, and zeros elsewhere. If the query coefficients are nonnegative, the three coefficients on this line must sum to at least one. Summing over lines counts every pair once, but six queries give total allowance at most $9/2$. Cycling profiles and checking stationary marginal constraints on grids also left mixtures of a dense common part and alternating spikes.

In the [mixed-triple search](cap/discover.py), 1,860 maximal intersecting systems fall into 41 orbits. The system selected for Lemma 2 handles both a high entry with a moderate companion and the reversed situation. At size 100 the demands 44 and 67 pass the continuous inequalities but fail the parity condition. This led to the cutoff .439 for automatic use of the asymmetric test.

Minimizing the integrated positive part of $.75a-.372$ lets two later queries share a budget. The last query uses the actual third profile to enforce an integer total of at most $4n-2$ per block. An earlier argument incorrectly counted a saved unit when the zero cutoff was active. The proof now treats that case separately. Exact arithmetic and the integer construction are in [check.py](cap/check.py). Separate adversarial AI reviews examined the two local systems, the aggregate argument and the final paper.

The next issue is to handle larger occupancies. For instance, extending the present thresholds unchanged would lose the bound on the mass of peaks in Lemma 4. Another issue is to avoid a loss per block, especially when there are linearly many small blocks. Neither extension is claimed.
