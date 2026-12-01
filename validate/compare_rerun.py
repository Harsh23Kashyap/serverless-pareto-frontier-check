"""Compare the clean rerun (results/rerun-clean/) with the original extension outputs.

PROTOCOL.md Rerun tolerance: every recall value and count must match exactly.
Only the per-row wall-clock "seconds" field is excluded. Writes results/rerun.json.
"""
import hashlib
import json
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ORIG, NEW = "results/extension.json", "results/rerun-clean/extension.json"
ORIG_P, NEW_P = "results/extension.progress.jsonl", "results/rerun-clean/extension.progress.jsonl"
VARIANT_FIELDS = ["enumerated", "exhaustive_frontier", "as_written_recall", "as_written_kept_max",
                  "keyed_recall", "keyed_kept_max"]


def sha(rel):
    with open(os.path.join(PKG, rel), "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def load(rel):
    with open(os.path.join(PKG, rel)) as f:
        return json.load(f)


def lines(rel):
    with open(os.path.join(PKG, rel)) as f:
        return [json.loads(x) for x in f if x.strip()]


def main():
    a, b = load(ORIG), load(NEW)
    diffs, compared = [], 0
    for k in ("cohort", "seeds", "n_stages"):
        compared += 1
        if a[k] != b[k]:
            diffs.append({"path": k, "original": a[k], "rerun": b[k]})
    if len(a["rows"]) != len(b["rows"]):
        diffs.append({"path": "rows", "original": len(a["rows"]), "rerun": len(b["rows"])})
    for i, (ra, rb) in enumerate(zip(a["rows"], b["rows"])):
        for k in ("seed", "cards"):
            compared += 1
            if ra[k] != rb[k]:
                diffs.append({"path": f"rows/{i}/{k}", "original": ra[k], "rerun": rb[k]})
        for tag in ("coupled", "separable"):
            for k in VARIANT_FIELDS:
                compared += 1
                if ra[tag][k] != rb[tag][k]:
                    diffs.append({"path": f"rows/{i}/{tag}/{k}", "original": ra[tag][k], "rerun": rb[tag][k]})
    pa, pb = lines(ORIG_P), lines(NEW_P)
    compared += 1
    if pa != pb:
        diffs.append({"path": "progress.jsonl", "original": len(pa), "rerun": len(pb)})
    log = open(os.path.join(PKG, "results/rerun-clean/run.log")).read()
    result = {
        "label": "clean rerun",
        "environment": "same locked environment (environment/.venv from environment/uv.lock, no new build); "
                       "PYTHONDONTWRITEBYTECODE=1, python -B, PYTHONHASHSEED=0, new output directory results/rerun-clean/",
        "commands": [
            "cd <toolkit> && python3 -m prt heavy -- /usr/bin/env "
            "PYTHONDONTWRITEBYTECODE=1 PYTHONHASHSEED=0 "
            "<package>/environment/.venv/bin/python -B -c "
            "\"import sys; sys.path.insert(0,'<package>/scripts'); "
            "import run_extension as r; print(r.run('<package>', "
            "out_name='rerun-clean/extension.json'))\"",
            "python3 -B validate/compare_rerun.py"],
        "methods_and_controls": ["coupled as-written", "coupled (w, s, m)-keyed", "coupled exhaustive",
                                 "separable as-written", "separable keyed", "separable exhaustive"],
        "inputs": {ORIG: sha(ORIG), NEW: sha(NEW), ORIG_P: sha(ORIG_P), NEW_P: sha(NEW_P)},
        "run_log_tail": log.strip().splitlines()[-3:],
        "compared": ["cohort", "seeds", "n_stages", "rows/*/seed", "rows/*/cards"]
                    + [f"rows/*/{t}/{k}" for t in ("coupled", "separable") for k in VARIANT_FIELDS]
                    + ["extension.progress.jsonl (all lines)"],
        "values_compared": compared,
        "excluded_fields": ["rows/*/seconds (wall-clock timing)"],
        "tolerances": {"all compared fields": "exact (PROTOCOL.md Rerun tolerance)"},
        "matched": not diffs,
        "differences": diffs,
    }
    out = os.path.join(PKG, "results/rerun.json")
    with open(out, "x") as f:
        json.dump(result, f, indent=1)
    print("MATCHED" if not diffs else "NOT MATCHED", f"{compared} values compared, {len(diffs)} differences")
    return 0 if not diffs else 1


if __name__ == "__main__":
    sys.exit(main())
