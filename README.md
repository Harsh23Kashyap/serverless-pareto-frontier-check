# Exactness of incremental Pareto search in a serverless query planner

[Study website](https://harsh23kashyap.github.io/serverless-pareto-frontier-check/)

This project rebuilds, in Python, the planner search from "Odyssey: An End-to-End System for Pareto-Optimal Serverless Query Processing" (arXiv 2510.24307v2). It checks one statement from the paper. Section 7.4.1 says the Incremental Pareto Boundary Search (Algorithm 2) returns the same cost and latency frontier as exhaustive search. Odyssey's code is not released, so everything here is a separate implementation from the paper's Algorithms 1 and 2 and its appendix cost model, with assumed constants where the paper prints none.

## Question
When Algorithm 2 prunes configurations keyed by worker size and partition count (w, s), does it keep every point of the exhaustive frontier?

## Finding
- Separable cost model, where the output term does not depend on worker size: Algorithm 2 as written reached recall 1.0 on 64 of 64 synthetic 4-stage queries. Label: clean rerun.

### A difference in setup: scoring a stage with an unset partition count
The paper does not say how it scores a stage whose partition count is still unset when pruning runs. Our rebuild adds that output term only once the next stage fixes it. With that rule and a coupled cost model (the output write term scales with worker size through duration times memory), Algorithm 2 as written missed at least one exhaustive frontier point on 28 of 64 queries (0.44, Wilson 95% interval 0.32 to 0.56). Label: clean rerun. This most likely reflects the difference in setup, not an error in Odyssey.

### Keyed pruning under the same setup
Keying the pruning by (w, s, m) reached recall 1.0 on 64 of 64 queries under the coupled model, with a largest kept set 1.89 times the as-written one on average (range 1.25 to 2.51). On all 28 queries with a miss, the keyed search and the separable model both reached 1.0 on the same query.

## What was reproduced, extended and measured
- Reproduced in our rebuild (development seeds 0 to 4): search-space growth of 7.8 times per stage (30 to 6,998,400 plans at 1 to 7 stages) and exact frontiers under the separable model on 5 of 5 queries. The largest kept set grew from 120 to 1,526 configurations between 2 and 7 stages (12.7 times), outside our 10 times tolerance against Figure 9a, which stays near 1,000.
- Extended: a sealed run on 64 evaluation queries (seeds 1000 to 1063) comparing the as-written search, the keyed search and exhaustive search under both cost models.
- Checked: an independent validator that imports no producer code passed 24 of 24 checks and rejected 7 of 7 planted corruptions. A clean rerun matched 900 of 900 compared values.

## The application
`website/` is a static page with a 64-query desk: pick a query, see its exhaustive frontier size and missed points, switch between the coupled and separable models, compare two queries and export the comparison as JSON. One chart shows frontier recall for all 64 queries in 3 rows.

## Install and run
Needs Python 3.12, uv and Node.js. The toolkit is expected at `../../toolkit`.

```
cd environment && uv sync -p 3.12 && cd ..
environment/.venv/bin/pytest -q tests
PYTHONPATH=../../toolkit python3 -B -m prt check-seal .
python3 -B validate/validate_extension.py --out results/my-validation.json
cd website && npm ci && npm run build && npm run check && npm run preview
```

The sealed extension took 481.8 s here. The exact rerun command is in `HANDOFF.md`.

## Evidence labels
`clean rerun` for numbers recomputed by the validator and matched by the rerun; `separately implemented local validation` for statements about the rebuild and its relation to the paper; `unrun` for anything not executed. Claims and their evidence pointers are in `CLAIMS.md` and `claims.json`.

## Limits
- One rebuilt model with assumed constants (processing and write rates, request latency, prices), at most 30 configurations per stage, 4 stages and synthetic stage chains, not TPC-H plans.
- Nothing here measures AWS Lambda latency or cost.
- The 0.44 share has an interval half-width of 0.12, wider than the 0.10 floor we planned, so read it as a rough estimate. The yes or no target (at least 1 of 64 misses with keyed recall 1.0 on 64 of 64) does not depend on it.
- Frontier point lists are not saved, so the validator checks recall as integer hit counts.
- Unrun: a novelty search, exhaustive checks above 4 stages, and a clean rerun of the development baseline.

## Licenses and credits
Our code is MIT (`LICENSE`). Dependencies and sources are listed in `DATA_AND_LICENSES.md` and `THIRD_PARTY_NOTICES.md`. The Odyssey paper lists Shengda Zhu and Shyam Jesalpura as equal first authors and Boris Grot as last author; it is cited, not copied.

Written by Harsh Kashyap with AI assistance; every number was produced by the code in this folder. This is an independent project and is not affiliated with or endorsed by the paper's authors or the University of Edinburgh.
