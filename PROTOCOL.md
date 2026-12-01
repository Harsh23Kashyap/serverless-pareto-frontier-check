# Protocol: exactness of Odyssey's Incremental Pareto Boundary Search

## Status at registration
UNRUN; locally frozen on 2026-12-01 by `prt seal`. Evidence label for any later result: separately implemented local validation. No released Odyssey code exists.

## Question
In a local rebuild of the Odyssey planner, does Algorithm 2's pruning keyed by (w_i, s_i) return the exact exhaustive frontier when the later-resolved output term depends on worker size, as it does under the paper's duration x memory money equation?

## Hypothesis
Mechanism: plans in one (w_i, s_i) group can differ in m_i; the stage-i output term, added only once p_i = w_{i+1} is known, scales with m_i in the coupled model, so dominance inside the group can reverse after pruning. Prediction: coupled model, as-written recall below 1.0 on at least 1 of 64 queries; (w, s, m)-keyed recall 1.0 on 64 of 64; separable control, as-written recall 1.0 on 64 of 64.

## Data
Synthetic 4-stage query chains from `make_query(seed, 4)` in src/odyssey_model.py: first-stage bytes log-uniform 10 GB to 1 TB, each later stage keeps log-uniform 1% to 50%. Assumed, not TPC-H plans.

## Evaluation cohort
Rule fixed now: seeds 1000 to 1063 (64 queries), 4 stages each. Development slice used before the seal: seeds 0 to 4 (results/baseline-dev.json). Evaluation seeds have not been generated (results/exposure-ledger.md).

## Methods
For each query and each model variant (coupled, separable): exhaustive enumeration of all plans (at most 30 configurations per stage, at most 810,000 plans), Pareto frontier on (latency, money) compared at 12 significant digits; Algorithm 2 as written; Algorithm 2 keyed by (w, s, m). Runner: scripts/run_extension.py, one receipt via `prt.integrity.run_with_receipt`, launched with `prt heavy`.

Mechanism check: on every query where as-written recall is below 1.0, the keyed search must reach 1.0 and the separable control must reach 1.0 on the same query; if missed points appear only where the coupling is present, the mechanism is supported.

## Control
Strongest equally informed control: the same as-written Algorithm 2 on the same queries with the separable output term (no dependence on m). Second reference: the (w, s, m)-keyed search, exact by construction.

## Primary endpoint
Share of the 64 evaluation queries on which as-written recall under the coupled model is below 1.0, with a Wilson 95% interval. Numerical target: at least 1 of 64, together with keyed recall 1.0 on 64 of 64.

## Analysis plan
- Independent unit: one query (seed). No clustering: seeds are independent draws.
- Discriminating power (development slice, before the seal): 1 of 5 dev queries failed under the coupled model (0.962 recall on seed 4). At an assumed failure share of 0.2, n = 64 gives a Wilson 95% interval of 0.12 to 0.31 (half-width 0.097, under the 0.10 precision floor; n = 48 gives 0.111, over the floor). If the true share were 0.05, the chance of seeing at least 1 failure in 64 is 0.962.
- Discordant-pair floor: the as-written versus keyed comparison is paired per query; the hypothesis needs at least 1 discordant query (as-written below 1.0, keyed 1.0).
- Tie: 0 of 64 failures; the upper Wilson bound is then about 0.057, reported as "no exactness loss seen, share under 6%".
- Method: count, Wilson interval, no test statistic. Deterministic code; no random seeds beyond the query seeds.
- Inconclusive: any keyed or separable recall below 1.0 (the model or code is wrong), or the run fails.

## Secondary measures
Mean and maximum number of missed frontier points per failing query; ratio of keyed to as-written largest kept set; exhaustive frontier sizes.

## Costs
CPU only, about 22 minutes estimated on one core, no money, no network.

## Rerun tolerance
The code is deterministic: a clean rerun must reproduce every recall value and count exactly.

## Failure handling
A crash or timeout keeps its receipt and progress file; the fix goes in AMENDMENT-1.md and a new output name. The runner refuses to overwrite results/extension.json and refuses to start on a broken seal.

## Validation scope
Valid only for this rebuilt model with the ASSUMED constants, at most 30 configurations per stage, 4 stages and synthetic stage chains. Says nothing about Odyssey's real implementation, which may score unset-partition stages differently, or about Lambda cost and latency.

## Unrun
- The extension itself: `cd <workspace>/toolkit && python3 -m prt heavy -- python3 -c "from prt import integrity; integrity.run_with_receipt(['./environment/.venv/bin/python','./scripts/run_extension.py'],'./results/receipts/extension.json.gz',timeout=3600)"`
- Novelty search (quick depth).
- Exhaustive checks above 4 stages.
