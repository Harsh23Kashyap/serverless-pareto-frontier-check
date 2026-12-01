"""Independent validator for results/extension.json.

Reads only raw outputs, PROTOCOL.md rules and the frontier recall definition
(found exhaustive frontier points divided by exhaustive frontier size). Does not
import any module from src/ or scripts/.
Usage: python3 -B validate/validate_extension.py [--out results/extension-validation.json]
"""
import copy
import gzip
import hashlib
import json
import math
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXT = "results/extension.json"
PROG = "results/extension.progress.jsonl"
RECEIPT = "results/receipts/extension.json.gz"
FREEZE = "results/freeze.json"
SEEDS = list(range(1000, 1064))
N_STAGES = 4
MAX_PLANS = 810000

# Values reported by the stage 9 experimenter in CONTINUATION.md, checked here.
REPORTED = {"failing": 28, "n": 64, "wilson_lo": 0.32, "wilson_hi": 0.56,
            "missed_mean": 6.3, "missed_max": 23, "missed_max_seed": 1004,
            "lowest_recall": 0.914, "kept_ratio_mean": 1.89, "kept_ratio_min": 1.25,
            "kept_ratio_max": 2.51, "frontier_min": 178, "frontier_max": 631,
            "frontier_mean": 386, "enum_min": 19440, "enum_max": 810000}


def sha256(rel):
    with open(os.path.join(PKG, rel), "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def wilson(k, n, z=1.959964):
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return c - h, c + h


def hits(recall, size):
    """Recall is hits/size; return the integer hits or None if not an integer."""
    h = recall * size
    r = round(h)
    return r if abs(h - r) < 1e-6 else None


def check(data, progress):
    """Return (checks, recomputed). Each check is {name, ok, detail}."""
    out = []

    def add(name, ok, detail=""):
        out.append({"name": name, "ok": bool(ok), "detail": detail})

    rows = data.get("rows", [])
    add("cohort label", data.get("cohort") == "evaluation", str(data.get("cohort")))
    add("n_stages is 4", data.get("n_stages") == N_STAGES, str(data.get("n_stages")))
    add("seed list is 1000 to 1063", data.get("seeds") == SEEDS, f"{len(data.get('seeds', []))} seeds")
    row_seeds = [r.get("seed") for r in rows]
    add("rows in seed order, one per seed", row_seeds == SEEDS, f"{len(rows)} rows")
    add("no duplicate seeds", len(set(row_seeds)) == len(row_seeds))

    prog_ok = [p.get("seed") for p in progress] == row_seeds and all(
        p.get("coupled_recall") == r["coupled"]["as_written_recall"] for p, r in zip(progress, rows))
    add("progress log matches rows (seed order and coupled recall)", prog_ok, f"{len(progress)} progress lines")

    card_ok, enum_ok, int_ok, range_ok = True, True, True, True
    bad = []
    for r in rows:
        cards = r.get("cards", [])
        if len(cards) != N_STAGES or not (1e10 <= cards[0] <= 1e12):
            card_ok = False
        else:
            for a, b in zip(cards, cards[1:]):
                if not (0.01 - 1e-12 <= b / a <= 0.5 + 1e-12):
                    card_ok = False
        c, s = r["coupled"], r["separable"]
        if c["enumerated"] != s["enumerated"] or not (0 < c["enumerated"] <= MAX_PLANS):
            enum_ok = False
        for tag, blk in (("coupled", c), ("separable", s)):
            for k in ("as_written_recall", "keyed_recall"):
                v = blk[k]
                if not (0.0 <= v <= 1.0):
                    range_ok = False
                if hits(v, blk["exhaustive_frontier"]) is None:
                    int_ok = False
                    bad.append(f"{r['seed']}/{tag}/{k}")
            if blk["exhaustive_frontier"] > blk["enumerated"]:
                enum_ok = False
    add("stage cardinalities follow the Data rule (10 GB to 1 TB, 1% to 50% per stage)", card_ok)
    add("enumerated plans equal across variants and at most 810,000", enum_ok)
    add("recall values in [0, 1]", range_ok)
    add("recall x frontier size is an integer hit count (identity)", int_ok, ", ".join(bad[:5]))

    if not (int_ok and len(rows) > 0):
        return out, {}

    failing = [r for r in rows if r["coupled"]["as_written_recall"] < 1.0]
    k, n = len(failing), len(rows)
    lo, hi = wilson(k, n)
    keyed_c = sum(r["coupled"]["keyed_recall"] == 1.0 for r in rows)
    sep_aw = sum(r["separable"]["as_written_recall"] == 1.0 for r in rows)
    sep_k = sum(r["separable"]["keyed_recall"] == 1.0 for r in rows)
    mech = all(r["coupled"]["keyed_recall"] == 1.0 and r["separable"]["as_written_recall"] == 1.0 for r in failing)
    missed = [(r["coupled"]["exhaustive_frontier"] - hits(r["coupled"]["as_written_recall"],
               r["coupled"]["exhaustive_frontier"]), r["seed"]) for r in failing]
    ratios = [r["coupled"]["keyed_kept_max"] / r["coupled"]["as_written_kept_max"] for r in rows]
    fr = [r["coupled"]["exhaustive_frontier"] for r in rows]
    en = [r["coupled"]["enumerated"] for r in rows]
    rec = {"primary_endpoint": k, "n": n, "share": k / n, "wilson95": [lo, hi],
           "keyed_coupled_exact": keyed_c, "separable_as_written_exact": sep_aw,
           "separable_keyed_exact": sep_k, "mechanism_check": mech,
           "missed_mean": sum(m for m, _ in missed) / len(missed) if missed else 0,
           "missed_max": max(missed)[0] if missed else 0,
           "missed_max_seed": max(missed)[1] if missed else None,
           "lowest_recall": min(r["coupled"]["as_written_recall"] for r in rows),
           "kept_ratio_mean": sum(ratios) / n, "kept_ratio_min": min(ratios), "kept_ratio_max": max(ratios),
           "frontier_min": min(fr), "frontier_max": max(fr), "frontier_mean": sum(fr) / n,
           "enum_min": min(en), "enum_max": max(en)}

    R = REPORTED
    add("primary endpoint 28 of 64 as reported", k == R["failing"] and n == R["n"], f"{k} of {n}")
    add("Wilson 95% interval rounds to 0.32 to 0.56", round(lo, 2) == R["wilson_lo"] and round(hi, 2) == R["wilson_hi"],
        f"{lo:.4f} to {hi:.4f}")
    add("keyed recall 1.0 on 64 of 64 (coupled)", keyed_c == n, f"{keyed_c} of {n}")
    add("separable as-written recall 1.0 on 64 of 64", sep_aw == n, f"{sep_aw} of {n}")
    add("separable keyed recall 1.0 on 64 of 64", sep_k == n, f"{sep_k} of {n}")
    add("mechanism check holds on every failing query", mech, f"{k} failing queries")
    add("numerical target met (at least 1 of 64 plus keyed 64 of 64)", k >= 1 and keyed_c == n)
    add("missed points mean 6.3, max 23 at seed 1004",
        round(rec["missed_mean"], 1) == R["missed_mean"] and rec["missed_max"] == R["missed_max"]
        and rec["missed_max_seed"] == R["missed_max_seed"], f"{rec['missed_mean']:.3f}, {rec['missed_max']}, seed {rec['missed_max_seed']}")
    add("lowest recall 0.914", round(rec["lowest_recall"], 3) == R["lowest_recall"], f"{rec['lowest_recall']:.4f}")
    add("kept set ratio mean 1.89 (1.25 to 2.51)",
        round(rec["kept_ratio_mean"], 2) == R["kept_ratio_mean"] and round(rec["kept_ratio_min"], 2) == R["kept_ratio_min"]
        and round(rec["kept_ratio_max"], 2) == R["kept_ratio_max"],
        f"{rec['kept_ratio_mean']:.3f} ({rec['kept_ratio_min']:.3f} to {rec['kept_ratio_max']:.3f})")
    add("coupled frontier 178 to 631, mean 386",
        rec["frontier_min"] == R["frontier_min"] and rec["frontier_max"] == R["frontier_max"]
        and round(rec["frontier_mean"]) == R["frontier_mean"], f"{rec['frontier_min']} to {rec['frontier_max']}, mean {rec['frontier_mean']:.2f}")
    add("enumerated plans 19,440 to 810,000", rec["enum_min"] == R["enum_min"] and rec["enum_max"] == R["enum_max"],
        f"{rec['enum_min']} to {rec['enum_max']}")
    return out, rec


def load():
    with open(os.path.join(PKG, EXT)) as f:
        data = json.load(f)
    with open(os.path.join(PKG, PROG)) as f:
        progress = [json.loads(line) for line in f if line.strip()]
    return data, progress


def corruptions(data, progress):
    tests = []

    def run(name, d, p):
        checks, _ = check(d, p)
        tests.append({"name": name, "rejected": not all(c["ok"] for c in checks)})

    d = copy.deepcopy(data)
    d["rows"][0], d["rows"][1] = d["rows"][1], d["rows"][0]
    run("reorder two rows", d, progress)

    d = copy.deepcopy(data)
    i = next(j for j, r in enumerate(d["rows"]) if r["coupled"]["as_written_recall"] == 1.0)
    d["rows"][i]["coupled"]["as_written_recall"] = 0.99
    run("score change: one coupled recall 1.0 to 0.99", d, progress)

    d, p = copy.deepcopy(data), copy.deepcopy(progress)
    i = next(j for j, r in enumerate(d["rows"]) if r["coupled"]["as_written_recall"] < 1.0)
    f = d["rows"][i]["coupled"]["exhaustive_frontier"]
    d["rows"][i]["coupled"]["as_written_recall"] = 1.0
    p[i]["coupled_recall"] = 1.0
    run("score change kept consistent with progress log: one failing query set to 1.0", d, p)

    d = copy.deepcopy(data)
    d["seeds"][-1] = 1064
    d["rows"][-1]["seed"] = 1064
    run("membership change: seed 1063 replaced by 1064", d, progress)

    d, p = copy.deepcopy(data), copy.deepcopy(progress)
    del d["rows"][5]
    del d["seeds"][5]
    del p[5]
    run("membership change: one seed dropped everywhere", d, p)

    d = copy.deepcopy(data)
    i = next(j for j, r in enumerate(d["rows"]) if r["coupled"]["as_written_recall"] < 1.0)
    r = d["rows"][i]
    r["coupled"], r["separable"] = r["separable"], r["coupled"]
    run("label flip: coupled and separable swapped on one failing query", d, progress)

    d = copy.deepcopy(data)
    r = d["rows"][i]
    r["coupled"]["as_written_recall"], r["coupled"]["keyed_recall"] = r["coupled"]["keyed_recall"], r["coupled"]["as_written_recall"]
    run("label flip: as-written and keyed swapped on one failing query", d, progress)
    return tests


def main():
    out_rel = "results/extension-validation.json"
    if "--out" in sys.argv:
        out_rel = sys.argv[sys.argv.index("--out") + 1]
    data, progress = load()
    checks, rec = check(data, progress)

    with open(os.path.join(PKG, FREEZE)) as f:
        freeze = json.load(f)
    seal_bad = [k for k, v in freeze["files"].items() if sha256(k) != v]
    checks.append({"name": "seal hashes in results/freeze.json match current files", "ok": not seal_bad,
                   "detail": f"{len(freeze['files']) - len(seal_bad)} of {len(freeze['files'])} match"})
    rc = json.loads(gzip.open(os.path.join(PKG, RECEIPT)).read())
    checks.append({"name": "receipt: exit 0, not timed out, runner is run_extension.py",
                   "ok": rc.get("returncode") == 0 and not rc.get("timed_out") and "run_extension.py" in str(rc.get("cmd")),
                   "detail": f"returncode {rc.get('returncode')}, {rc.get('seconds')} s"})

    tests = corruptions(data, progress)
    passed = all(c["ok"] for c in checks) and all(t["rejected"] for t in tests)
    result = {"validator": "validate/validate_extension.py",
              "inputs": {EXT: sha256(EXT), PROG: sha256(PROG), RECEIPT: sha256(RECEIPT), FREEZE: sha256(FREEZE)},
              "metric_definition": "frontier recall = exhaustive frontier points found by the search / exhaustive frontier size; primary endpoint = queries with coupled as-written recall below 1.0",
              "limits": "Raw frontier point lists are not saved, so recall is checked for integer hit counts and cross-file agreement, not recomputed from points.",
              "passed": passed, "checks": checks, "corruption_tests": tests, "recomputed": rec}
    path = os.path.join(PKG, out_rel)
    if os.path.exists(path):
        raise FileExistsError(path)
    with open(path, "x") as f:
        json.dump(result, f, indent=1)
    failed = [c["name"] for c in checks if not c["ok"]] + [t["name"] for t in tests if not t["rejected"]]
    print("PASS" if passed else "FAIL", f"{sum(c['ok'] for c in checks)} of {len(checks)} checks,",
          f"{sum(t['rejected'] for t in tests)} of {len(tests)} corruptions rejected", failed)
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())
