# validate

- `validate_extension.py`: independent check of `results/extension.json` and its progress log. Imports nothing from `src/` or `scripts/`. Recomputes every reported number, checks seal hashes and the receipt, and runs 7 planted corruptions. Pass `--out <path>` to write somewhere other than `results/extension-validation.json`; it never overwrites.
- `compare_rerun.py`: compares `results/rerun-clean/extension.json` with `results/extension.json` value by value (timing fields excluded) and writes `results/rerun.json`.
