# Ideas

## Candidates
1. Exactness condition for Algorithm 2: compare as-written (w, s)-keyed pruning with (w, s, m)-keyed pruning against exhaustive search, under a money term that couples worker size with the later partition count and under one that does not.
2. Kept-set growth: measure how the largest kept set scales with the number of worker-count choices per stage (H2 step size), to test whether "about 1,000" is a property of the algorithm or of the heuristic grid.
3. Throttling sensitivity: vary the 5,500 requests per second threshold and count how often the frontier's fastest plan changes worker count.

## Novelty check
Not searched (quick depth). Closest paper met in the reading: Odyssey itself (arXiv 2510.24307v2, Section 7.4.1), which claims frontier equality without showing it.

## Chosen hypothesis
Candidate 1. Mechanism: when the output term that is resolved at stage i+1 depends on stage i's worker size, two plans in the same (w_i, s_i) group can swap dominance after that term is added, so as-written pruning can drop a plan that ends on the global frontier. Predictions that can be told apart:
- coupled model: as-written recall below 1.0 on at least 1 of 64 evaluation queries; (w, s, m)-keyed recall 1.0 on 64 of 64.
- separable model (control): as-written recall 1.0 on 64 of 64.
If as-written recall is 1.0 on all 64 coupled queries, the coupling exists but does not matter at 4 stages. If the keyed search or the separable control misses any point, the model or code is wrong.
