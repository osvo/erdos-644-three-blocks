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

## Next question

For four or more blocks the argument selecting two profiles may leave several residual columns. An omission saving in one such column need not pay for the widths of the others. A further step would be to select the profiles jointly so that the total saving is large, or to construct a seven-row witness when every pair falls short.
