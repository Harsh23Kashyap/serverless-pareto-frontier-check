# study-025 website

Static site for the Odyssey planner frontier check. `build/project_data.py` writes `public/data.json` from the validated results only; `build/check_projection.py` compares every projected field back.

Build: `npm ci`, `npm run build`, `npm run check`. QA: `cd ../../../toolkit/qa && node qa.mjs <package>`. Export check: `python3 tools/check_export.py <file>`.
