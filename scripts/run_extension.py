"""Sealed extension run: frontier recall of the as-written search under the coupled model on the evaluation cohort.
Refuses to start if the seal is broken and never overwrites results/extension.json."""
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "src"))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "..", "..", "toolkit"))
import odyssey_model as om
from prt import integrity

EVAL_SEEDS = range(1000, 1064)
N_STAGES = 4


def run(pkg, seeds=EVAL_SEEDS, n_stages=N_STAGES, out_name="extension.json"):
    seal_path = os.path.join(pkg, "results", "freeze.json")
    if not os.path.exists(seal_path):
        raise SystemExit("no seal at results/freeze.json")
    broken = integrity.check_seal(pkg)
    if broken:
        raise SystemExit(f"seal broken: {broken}")
    out = os.path.join(pkg, "results", out_name)
    if os.path.exists(out):
        raise FileExistsError(out)
    progress = os.path.join(pkg, "results", out_name.replace(".json", ".progress.jsonl"))
    rows = []
    for seed in seeds:
        cards = om.make_query(seed, n_stages)
        row = {"seed": seed, "cards": cards}
        t0 = time.time()
        for coupled, tag in ((True, "coupled"), (False, "separable")):
            ex = om.exhaustive(cards, coupled)
            inc = om.incremental(cards, coupled)
            keyed = om.incremental(cards, coupled, key_with_m=True)
            row[tag] = {"enumerated": ex["enumerated"], "exhaustive_frontier": len(ex["frontier"]),
                        "as_written_recall": om.frontier_recall(ex["frontier"], inc["frontier"]),
                        "as_written_kept_max": inc["kept_max"],
                        "keyed_recall": om.frontier_recall(ex["frontier"], keyed["frontier"]),
                        "keyed_kept_max": keyed["kept_max"]}
        row["seconds"] = round(time.time() - t0, 2)
        rows.append(row)
        integrity.append_progress(progress, {"seed": seed, "coupled_recall": row["coupled"]["as_written_recall"]})
    with integrity.open_new(out) as f:
        json.dump({"cohort": "evaluation", "seeds": list(seeds), "n_stages": n_stages, "rows": rows}, f, indent=1)
    return out


if __name__ == "__main__":
    run(os.path.dirname(HERE))
