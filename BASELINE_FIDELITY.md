# Baseline fidelity: Odyssey planner search (Section 7.4.1, Figure 9a)

Evidence label: separately implemented local validation. No code is released, so this rebuilds Algorithms 1 and 2 and the appendix cost model in Python (src/odyssey_model.py). Written before the baseline ran; the Verdict was added after.

## Reported
- Section 7.4.1 and Figure 9a, arXiv 2510.24307v2, measured on a c6a.8xlarge. Exhaustive search space grows exponentially with the number of stages. Plot readings, approximate: near 10^2 configurations at 1 stage, about 10^3 at 3, about 10^6 at 6, a few times 10^6 at 7, over 10^10 at 10 (out of memory).
- The incremental search keeps around 1,000 configurations, flat across stage counts.
- The text states that the incremental frontier equals the exhaustive frontier; the supporting results are omitted.

## Ours
- Cost model: the appendix equations with the paper's printed constants (40 ms invocation, 10 ms per worker above 1000, 300 then 70 MB/s fetch with a 150 MB break, throttling a = 0.65 and b = 0.66 above 5500 requests per second, 1770 MB per core). Processing rate, request latencies, prices and write bandwidth are assumed (ASSUMED in src/odyssey_model.py).
- Space per stage: 5 log-spaced worker counts inside the H1 bounds (the paper steps by 2, which is larger), cores in {1, 2, 4}, storage in {S3 Standard, S3 One Zone}: at most 30 configurations per stage. Partitions follow H5.
- Queries: synthetic stage chains from make_query (seeded), not TPC-H plans from HyperDB. Stage bytes are assumed.
- Two output-term variants: coupled (the paper's money equation, write time inside duration x memory, write threads scale with cores) and separable (the write term does not depend on cores).
- Development slice only: seeds 0 to 4 at 4 stages for frontier checks; seed 0 at 1 to 7 stages for counts. Exhaustive frontiers are computed up to 4 stages (810,000 plans at most); above that the enumerated count is the product of stage space sizes, not an enumeration.

## Tolerance
Stated before running:
- T1 ordering: the enumerated count grows by a geometric mean of at least 5x per added stage from 1 to 7 stages (the plot reading gives about 5.6x).
- T2 bounded kept set: the as-written incremental search's largest kept set at 7 stages is under 10^4 and within 10x of its value at 2 stages.
- T3 exactness: under the separable variant, as-written frontier recall is 1.0 on 5 of 5 development queries.
- No tolerance on absolute counts: our per-stage space (30) is not the paper's, so matching "about 1,000" is not claimed. Coupled-variant recall is recorded, not judged here; it is the extension's question.

## Verdict
Run 2026-12-01 on the development slice; output results/baseline-dev.json, receipt results/receipts/baseline-dev.json.gz (exit 0, 44 s). Attempt 1 had two code defects and is kept in results/failed-attempts/baseline-1/ with WHY.md.

- T1 ordering: within tolerance. Enumerated counts at 1 to 7 stages: 30, 900, 5,400, 32,400, 194,400, 1,166,400, 6,998,400. Geometric mean growth 7.8x per added stage (tolerance at least 5x).
- T2 bounded kept set: outside tolerance on the ratio. Largest kept set at 1 to 7 stages: 30, 120, 120, 430, 804, 1,212, 1,526. 1,526 is under 10^4, but it is 12.7x the 2-stage value (tolerance 10x). The kept set is 1,526 of 6,998,400 enumerated at 7 stages (0.02%), but it is not flat in our model.
- T3 exactness: within tolerance. Separable variant, as-written recall 1.0 on 5 of 5 queries.
- Recorded, not judged: coupled variant (the paper's money equation), as-written recall 1.0 on 4 of 5 queries and 0.962 on seed 4 (14 of 373 frontier points missed). The (w, s, m)-keyed search reached recall 1.0 on 5 of 5 under both variants.

Decision on the T2 discrepancy: proceed. The extension asks about frontier exactness, not about kept-set flatness, and our per-stage space differs from the paper's. The growing kept set is reported as a difference from Figure 9a, not hidden.
