# Feasibility

- Machine: Apple laptop, CPU only. Python 3.12.13 via uv 0.11.31 (Homebrew).
- Install commands used: `cd environment && uv lock -p 3.12 && uv sync -p 3.12`.
- Lockfile: environment/uv.lock (numpy 2.3.5, pytest 8.4.2, and their dependencies; 8 packages resolved).
- Pinned input: arXiv 2510.24307v2 PDF, sha256 8109dcb51c9e212044639720117d376615905c0b322faa73ba71331cdd39fc7a (cache/arxiv/2510.24307v2/). No data download: queries are synthetic and seeded (src/odyssey_model.py, make_query).
- No released code exists; everything is a separately implemented local validation.
- Preflight: 9 of 9 tests pass (`environment/.venv/bin/pytest -q tests`). Baseline on 5 development queries took 44 s in total; the largest 4-stage query enumerates 648,000 plans in about 9 s per model variant.
- Extension cost estimate: 64 queries x 2 variants x up to about 10 s each, so up to about 22 minutes on one core. Not run in this stage.
- No credentials, no network access during runs, no server.
