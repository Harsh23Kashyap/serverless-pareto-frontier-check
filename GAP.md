# Gap: Odyssey planner search

## Demonstrated
Odyssey (arXiv 2510.24307v2) plans serverless query execution by choosing worker count, worker size, partition count and intermediate storage per stage. Section 7.4.1 and Figure 9a show, on a c6a.8xlarge, that exhaustive search grows from about 10^2 configurations at 1 stage to a few times 10^6 at 7 and runs out of memory near 10^10 at 10, while Incremental Pareto Boundary Search (Algorithm 2) keeps about 1,000. The text says the two frontiers are equal; those results are omitted. The cost model is the appendix equations; some constants (processing and decompression rates) are not published.

## Reproducible here
Algorithm 1, Algorithm 2 and the appendix cost model rebuilt in Python with labeled assumed constants, on synthetic stage chains: configuration counts against stage count, and frontier recall of Algorithm 2 against exhaustive enumeration up to 4 stages. Lambda cost and latency accuracy, Athena comparisons and planning time are not reproducible here (AWS and wall-clock).

## Weakness
Algorithm 2 prunes the plans at stage i inside groups keyed by (w_i, s_i), while stage i's partition count is still unset (H5: p_i = w_{i+1}). Plans in one group can differ in worker size m_i. Pruning is exact only if the output term that is resolved later does not depend on m_i. In the paper's money equation the worker is billed for duration times memory, and duration includes output writes, so that term scales with m_i. The paper does not say how a stage with an unset partition count is scored, and does not show the equality result.

## Prior work
Not searched at quick depth. In the reading, the paper itself states equality without results (Section 7.4.1) and compares against Ditto for worker counts (Section 7.5), which does not address frontier exactness.

## Outcomes
- Useful: under the coupled money term, as-written pruning misses frontier points on a measurable share of queries, and keying by (w_i, s_i, m_i) restores recall 1.0 at a stated growth in kept-set size.
- Tie: as-written recall 1.0 on every evaluation query; the coupling exists but does not change the frontier at this scale.
- Failure: the keyed search also misses points (our model or code is wrong), or the separable control misses points.
