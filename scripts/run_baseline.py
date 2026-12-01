"""Development-slice baseline for Figure 9a: counts and frontier recall. Writes results/baseline-dev.json once."""
import json
import math
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(PKG, "..", "..", "toolkit"))
import odyssey_model as om
from prt import integrity

DEV_SEEDS = range(5)


def main():
    out = os.path.join(PKG, "results", "baseline-dev.json")
    progress = os.path.join(PKG, "results", "baseline-dev.progress.jsonl")
    record = {"slice": "development", "seeds": list(DEV_SEEDS), "counts": [], "frontier": []}
    cards7 = om.make_query(0, 7)
    for n in range(1, 8):
        cards = cards7[:n]
        enumerated = math.prod(sum(len(ms) for ms in om.gen_stage_space(c).values()) for c in cards)
        inc = om.incremental(cards, coupled=True)
        row = {"stages": n, "enumerated": enumerated, "kept_max": inc["kept_max"], "kept_per_stage": inc["kept_per_stage"]}
        record["counts"].append(row)
        integrity.append_progress(progress, row)
    for seed in DEV_SEEDS:
        cards = om.make_query(seed, 4)
        for coupled in (False, True):
            t0 = time.time()
            ex = om.exhaustive(cards, coupled)
            inc = om.incremental(cards, coupled)
            keyed = om.incremental(cards, coupled, key_with_m=True)
            row = {"seed": seed, "coupled": coupled, "enumerated": ex["enumerated"],
                   "exhaustive_frontier": len(ex["frontier"]),
                   "as_written_recall": om.frontier_recall(ex["frontier"], inc["frontier"]),
                   "as_written_kept_max": inc["kept_max"],
                   "keyed_recall": om.frontier_recall(ex["frontier"], keyed["frontier"]),
                   "keyed_kept_max": keyed["kept_max"], "seconds": round(time.time() - t0, 1)}
            record["frontier"].append(row)
            integrity.append_progress(progress, row)
    with integrity.open_new(out) as f:
        json.dump(record, f, indent=1)


if __name__ == "__main__":
    main()
