# Claims: study-025

Every sentence and number planned for the site or the email. Machine copy with evidence pointers: claims.json.

## C1 (clean rerun)
In our Python rebuild of Odyssey's planner, Algorithm 2 as written missed at least one exhaustive frontier point on 28 of 64 synthetic 4-stage queries under the coupled cost model (0.44, Wilson 95% interval 0.32 to 0.56).

Evidence: results/extension-validation.json#/recomputed/primary_endpoint, results/extension-validation.json#/recomputed/n, results/extension-validation.json#/recomputed/share, results/extension-validation.json#/recomputed/wilson95, results/extension.json#/rows, results/rerun.json#/matched

## C2 (clean rerun)
Keying the pruning by (w, s, m) instead of (w, s) reached recall 1.0 on 64 of 64 queries under the same coupled model.

Evidence: results/extension-validation.json#/recomputed/keyed_coupled_exact, results/rerun.json#/matched

## C3 (clean rerun)
With the separable cost model, where the output term does not depend on worker size, Algorithm 2 as written reached recall 1.0 on 64 of 64 queries.

Evidence: results/extension-validation.json#/recomputed/separable_as_written_exact, results/extension-validation.json#/recomputed/separable_keyed_exact, results/rerun.json#/matched

## C4 (clean rerun)
On all 28 failing queries, the keyed search and the separable control both reached recall 1.0 on the same query.

Evidence: results/extension-validation.json#/recomputed/mechanism_check, results/extension-validation.json#/recomputed/primary_endpoint

## C5 (clean rerun)
Failing queries missed 6.3 frontier points on average and 23 at most; the worst query had recall 0.914 against a 266-point exhaustive frontier.

Evidence: results/extension-validation.json#/recomputed/missed_mean, results/extension-validation.json#/recomputed/missed_max, results/extension-validation.json#/recomputed/lowest_recall, results/extension.json#/rows

## C6 (clean rerun)
The keyed search's largest kept set was 1.89 times the as-written one on average (range 1.25 to 2.51).

Evidence: results/extension-validation.json#/recomputed/kept_ratio_mean, results/extension-validation.json#/recomputed/kept_ratio_min, results/extension-validation.json#/recomputed/kept_ratio_max

## C7 (clean rerun)
Exhaustive frontiers had 178 to 631 points (mean 386), from 19,440 to 810,000 enumerated plans per query.

Evidence: results/extension-validation.json#/recomputed/frontier_min, results/extension-validation.json#/recomputed/frontier_max, results/extension-validation.json#/recomputed/frontier_mean, results/extension-validation.json#/recomputed/enum_min, results/extension-validation.json#/recomputed/enum_max

## C8 (separately implemented local validation)
An independent validator passed 24 of 24 checks and rejected 7 of 7 planted corruptions, and a clean rerun matched 900 of 900 compared values.

Evidence: results/extension-validation.json#/checks, results/extension-validation.json#/corruption_tests, results/rerun.json#/values_compared, results/rerun.json#/matched

## C9 (separately implemented local validation)
Section 7.4.1 of the paper states the two frontiers are equal without showing results; our different result most likely reflects a difference in setup, because the paper does not say how a stage with an unset partition count is scored.

Evidence: GAP.md#Weakness, PROTOCOL.md#Validation scope

## C10 (separately implemented local validation)
All numbers come from one rebuilt model with assumed constants, at most 30 configurations per stage, 4 stages and synthetic stage chains, not from Odyssey's code, which is not released.

Evidence: PROTOCOL.md#Validation scope, src/odyssey_model.py

## C11 (separately implemented local validation)
The share of 0.44 is a rough estimate: its interval half-width of 0.12 is wider than the 0.10 precision floor we planned.

Evidence: results/extension-validation.json#/recomputed/wilson95, PROTOCOL.md#Analysis plan

