# Failed baseline attempt 1 (kept)
Two defects found in the output, both fixed before attempt 2:
- Enumerated count multiplied the per-key core lists (3^10 per stage) instead of summing them (30 per stage).
- Pareto compared raw floats, so plans with mathematically equal latency or cost differing at about 1e-16 created extra exhaustive frontier points; the (w, s, m)-keyed search, which is exact by construction, showed recall below 1.0 (for example seed 3 coupled: 3 of 371 points). Values are now compared at 12 significant digits.
