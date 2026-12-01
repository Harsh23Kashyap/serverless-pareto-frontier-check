# Findings: exactness of Odyssey's Incremental Pareto Boundary Search in a local rebuild

Evidence label: separately implemented local validation, clean rerun. No Odyssey code is released, so every number below comes from our Python rebuild of Algorithms 1 and 2 and the appendix cost model (arXiv 2510.24307v2), with assumed constants for values the paper does not print.

## Primary result
Under the coupled cost model, where the output write term scales with worker size through the duration times memory money equation, Algorithm 2 as written missed at least one exhaustive frontier point on 28 of 64 evaluation queries (0.44, Wilson 95% interval 0.32 to 0.56). Each query is a synthetic 4-stage chain, seeds 1000 to 1063.

## Controls beside it
- The same search keyed by (w, s, m) instead of (w, s) reached recall 1.0 on 64 of 64 queries under the coupled model.
- Algorithm 2 as written reached recall 1.0 on 64 of 64 queries under the separable model, where the output term does not depend on worker size. The keyed search also reached 1.0 on 64 of 64 there.
- Mechanism check: on all 28 failing queries, the keyed search and the separable control both reached 1.0 on the same query. The missed points appear only where the coupling is present.

## Secondary measures
- Missed frontier points per failing query: mean 6.3, max 23. The worst query (seed 1004) had recall 0.914 against a 266-point exhaustive frontier, the lowest recall in the cohort.
- Cost of the fix: the keyed search's largest kept set was 1.89 times the as-written one on average (range 1.25 to 2.51).
- Exhaustive frontiers had 178 to 631 points (mean 386), from 19,440 to 810,000 enumerated plans per query.

## Checks on the result
- An independent validator that imports no producer code recomputed every number above and passed 24 of 24 checks. It rejected 7 of 7 planted corruptions.
- A clean rerun in the same locked environment matched the first run on 900 of 900 compared values, with 0 differences.

## Difference from the paper
Section 7.4.1 states that the incremental and exhaustive frontiers are equal but omits those results. Our rebuild finds them unequal under the coupled model. This is most likely a difference in setup, not evidence that Odyssey is wrong. The paper does not say how it scores a stage whose partition count is still unset when pruning runs, and its implementation may handle that term in a way our rebuild does not.

## What failed
- On the development baseline, the largest kept set grew from 120 configurations at 2 stages to 1,526 at 7 stages (12.7 times). Figure 9a stays near 1,000, so this is outside our 10 times tolerance. It is reported as a difference in per-stage search space.
- The first baseline attempt had two code defects. It is kept in results/failed-attempts/baseline-1/.

## Limits
- One rebuilt model with assumed constants (processing and write rates, request latency, prices), at most 30 configurations per stage, 4 stages and synthetic stage chains, not TPC-H plans. Says nothing about Lambda latency or cost accuracy.
- The development slice failed on 1 of 5 queries. The evaluation share came out at 0.44, so the interval half-width is 0.12, wider than the 0.10 precision floor planned at a share of 0.2. So the share of 0.44 misses the precision floor and should be read as a rough estimate only. The planned yes or no target (at least 1 of 64, with keyed recall 1.0 on 64 of 64) does not depend on that precision, and 28 is well clear of it.
- Recall matches points within relative 1e-9, while PROTOCOL.md says 12 significant digits. Frontier point lists are not saved, so the validator checks recall as integer hit counts, not from the points.

## Unrun
- Novelty search for prior work on this pruning question (quick depth).
- Exhaustive checks above 4 stages.
- Clean rerun of the development baseline. The script writes to results/baseline-dev.json, so a rerun needs a new output path first; the current command is `cd <workspace>/toolkit && python3 -m prt heavy -- ./environment/.venv/bin/python ./scripts/run_baseline.py`
