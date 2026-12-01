# Unslop review: study-025 site

Signs list: Unslop by Damir Sokolovsky, CC BY 4.0, commit 620163e (references/signs.md). Screenshots opened: 3 of 3 allowed (qa/screenshots/desktop-home.png, phone-text-250.png and tablet-text-200.png, the last two cropped into one view).

## Direction
- Product: a check of one planner claim in Odyssey, with all 64 saved queries open for inspection.
- Character: exact, dry, printed.
- World: a query plan printout; dusty blue-slate accent on a cool paper ramp, brick only for lost frontier points.
- Moments: the saved query's stage chain and the recall strip.
- Signature: the staircase step glyph beside queries whose as-written frontier lost points.

## Audit by group
- Surfaces and color: no gradients, glows, blobs or glass. One accent (selected query, primary action, pressed switch). Brick appears only on as-written misses. No finding.
- Type: headings at 500, sentence case, no tracked uppercase labels, tabular mono figures for counts and recalls. No finding.
- Icons: no emoji. One line glyph, one size, one stroke. No finding.
- Spacing: steps of 4 (4, 8, 12, 16, 20, 24 and rem multiples). Query list rows share one height and gap. No finding.
- Copy: no greetings, exclamation marks or hype; buttons have no trailing periods. Found: stage 4 of query 1004 read "0 GB in" on the first run, which looks like fake data. Fixed: sizes below 1 GB now print in MB.
- Components: one chart, no badges, no pills; radius 4 on controls and 6 on panels. No finding.
- Landing and hero: asymmetric split, one primary action, no badge above the headline. No finding.
- Visuals: no decorative images; the only visual is the measured recall strip. No finding.
- Motion: one user-started, finite step-through; no load animation, no hover scale beyond a 0.98 press. No finding.

## Enlarged text
- Tablet at 200%: headings, the finding with its denominator and the setting headings wrap cleanly in one column.
- Phone at 250%: one column, no squeezed columns, no horizontal overflow (QA checks pass).

## QA
- Run 1: 32 of 39 passed; axe flagged label-content-name-mismatch on the 64 query buttons (an aria-label that differed from the visible text). Fixed by removing the aria-label. Report kept in qa/history/.
- Run 2 (after both fixes): 39 of 39 passed.

## Rework 2026-12-01 (plan 5.8 first screen)
- Change: the first screen now leads with the question, what the planner does and claims, what we rebuilt, and the separable control (64 of 64), then the action into the query desk. The first-screen panel shows query 1004 under the separable model.
- Moved into our half under their own headings: the coupled-model setup (how a stage with an unset partition count is scored), the as-written result (28 of 64), the keyed fix, and query 1004 under the coupled model with its missed points. Numbers and claims unchanged.
- QA: one full run after the change, 39 of 39 passed. No rerun needed.
- Screenshots opened: 3 of 3 (desktop-home, phone-text-250, tablet-text-200). Desktop: every claim sits under a heading naming its cost model. Phone at 250% and tablet at 200%: one column, setting headings wrap cleanly; the evidence table scrolls inside its own region on tablet. No new Unslop sign found.
