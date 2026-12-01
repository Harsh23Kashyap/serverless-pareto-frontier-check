# scripts

- `run_baseline.py`: development slice, seeds 0 to 4, 1 to 7 stages. Writes `results/baseline-dev.json` and refuses to overwrite it.
- `run_extension.py`: sealed evaluation run, seeds 1000 to 1063, 4 stages. Checks the seal first and never overwrites `results/extension.json`; `run(pkg, out_name=...)` writes elsewhere for reruns.
