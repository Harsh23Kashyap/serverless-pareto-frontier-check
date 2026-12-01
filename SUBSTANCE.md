# Substance: study-025

## What an expert learns
In a rebuild of Odyssey's planner, pruning keyed by (w, s) stays exact only when the later output term ignores worker size; under the duration times memory money term it missed frontier points on 28 of 64 queries, and adding m to the key restored recall 1.0 on 64 of 64 at about 1.89 times the kept set.

## Strongest objection
Odyssey's code is not released, so the failure may come from our own choices: we score a stage with an unset partition count by adding its output term only once the next stage fixes it, and we use assumed processing, write and price constants. Odyssey's implementation may fold that term in differently and stay exact. Our result shows the pruning rule needs that detail to be specified; it does not show Odyssey's planner returns a wrong frontier.

## Auditor verdict
Accept. All 11 of 11 claims in claims.json trace to a saved value that matches the text (checked by pointer resolution, see AUDIT.md). The result has a control that behaves as the mechanism predicts (separable model exact on 64 of 64, keyed search exact on 64 of 64), an independent validator (24 of 24 checks, 7 of 7 planted corruptions rejected) and an exact clean rerun (900 of 900 values). The limits are stated on the site and in the email: rebuilt model, assumed constants, our own rule for the unset partition count term, 4 stages, so the finding is about how the pruning rule must be specified, not a claim that Odyssey is wrong. Not thin.
