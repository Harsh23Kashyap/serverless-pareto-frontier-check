# UI spec: study-025, Odyssey planner frontier check

## Audience and job
A systems researcher (Boris Grot's group first) who knows serverless query planning. In under a minute they should learn what Odyssey's Section 7.4.1 says, what we rebuilt, and that the separable control matches the paper; the coupled-model result follows in the study section. Then they pick any of the 64 saved queries, read its frontier counts under both cost models, compare two queries and export the pair.

## Direction (from the research object)
- Product: a check of one planner claim, with every saved query open for inspection.
- Character: exact, dry, printed.
- World: a query plan printout. A plan is a chain of stages with a configuration per stage, and a Pareto frontier is a staircase of plans on a latency and cost plane. The page borrows the printout's rule lines and monospaced counts, not its colors.
- Moments: the saved query's stage chain (separable model on the first screen, coupled model in the study section), and the recall strip.
- Signature: a small staircase step glyph next to each query whose as-written frontier lost points. It appears in the query list, in the evidence table and in the strip legend, nowhere else.

## Type pairing
Avenir Next (fallback: Segoe UI, Helvetica Neue, sans-serif) for headings, labels and buttons at weights 500 and 600. Charter (fallback: Iowan Old Style, Georgia, serif) for running text at 400. Menlo (fallback: ui-monospace) for seeds, counts and recalls, with tabular figures. Scale 14, 16, 20, 25, 32. Sentence case everywhere, no tracking on labels.

## Palette with contrast (checked by prt, see palette.json)
- Light: paper #f6f7f4, raised #ffffff, text #22262b (14.15:1), muted #545b64 (6.39:1), accent #24548f (7.13:1), missed #a1342b (6.42:1), hairline #7d858e for lines only.
- Dark: ink #15191e, raised #1f252c, text #e6e8ea (14.37:1), muted #a7afb8 (7.96:1), accent #8fb0dc (7.91:1), missed #e8968b (7.7:1), hairline #6b747e (3.72:1).
- Accent marks the selected query and the primary action. Missed (brick) is used only for queries and ticks where as-written recall is below 1.0. Everything else is neutral.

## Spacing
4px grid: 8, 12, 16, 24, 32, 48. Cards pad 20. Section gap 48. Hairline rules, radius 4 on controls, 6 on panels, no shadows.

## Layout archetype
Plan printout. First screen: a text column (question, what the planner does and claims, what we rebuilt, the separable control with its denominator, one action into the desk) beside a saved query panel (query 1004 under the separable model). Then two halves side by side: the paper, and our work; our half carries the coupled-model setup, its result, the keyed fix and the same saved query under the coupled model, each under its own heading (plan 5.8). Then the query desk: 64-query list on the left, cost-model switch, evidence table, compare picker, export and playback on the right. Then one chart. Then closed disclosures for methods, limits, evidence and sources. Below 760px everything stacks into one column.

## Signature visualisation
Recall strip: three rows of 64 ticks on one recall axis from 0.9 to 1.0. Rows: as written under the coupled model, keyed under the coupled model, as written under the separable model. The first row is the only one with ticks left of 1.0, drawn in the missed color; the other two rows stack at 1.0. A table under a disclosure gives the same values.

## Control states
Buttons: rest (hairline border), hover (raised surface step), focus (2px accent outline, offset 2), pressed (aria-pressed shows accent fill with white text), disabled not used. Query list items: aria-current shows an accent left rule and accent text. All controls at least 44px tall.

## Motion
One user-started playback that steps through the 64 queries every 600 ms, stops at the last, pauses on a hidden tab and on Pause. Under reduced motion the Play and Pause buttons are hidden. No load animation.

## Copy tone
Plain and specific. Each claim sits under a heading naming its setting (cost model, query set, pruning key). The paper's claim and our differing result are framed as a difference in setup: the paper does not say how a stage with an unset partition count is scored.

## References used
1. Odyssey arXiv 2510.24307v2, Algorithm 2 and Figure 9a: decided the vocabulary (configuration, kept set, frontier) and that the chart shows recall, not configuration counts.
2. Unslop signs list (Damir Sokolovsky, CC BY 4.0): decided one accent, no uppercase labels, no gradients, one chart.
3. /ui skill design-lead method: decided the earthy dusty blue-slate accent and the single signature glyph.
4. EXPLAIN output in DuckDB and PostgreSQL: decided monospaced stage lines in the saved query panel.
