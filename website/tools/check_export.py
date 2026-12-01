"""Check an exported query pair against the site's data.json: provenance, claim ids, and every value."""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DATA_CANDIDATES = [os.path.join(HERE, "..", "dist", "data.json"), os.path.join(HERE, "..", "public", "data.json")]
FIELDS = ("exhaustive_frontier", "as_written_recall", "keyed_recall", "as_written_kept_max", "keyed_kept_max")


def main(path):
    exp = json.load(open(path))
    data = json.load(open(next(p for p in DATA_CANDIDATES if os.path.exists(p))))
    problems = []
    if exp.get("schema") != 1:
        problems.append("schema is not 1")
    if exp.get("data_sha256") != data["data_sha256"]:
        problems.append("data_sha256 does not match data.json")
    if exp.get("package_version") != data["package_version"]:
        problems.append("package_version does not match")
    known = {c["id"] for c in data["claims"]}
    if not exp.get("claim_ids") or not set(exp["claim_ids"]) <= known:
        problems.append("claim_ids missing or unknown")
    model = exp.get("model")
    rows = exp.get("queries", []) if model in ("coupled", "separable") else []
    if model not in ("coupled", "separable"):
        problems.append("model not recognised")
    if len(rows) != 2:
        problems.append("expected 2 queries")
    by_seed = {q["seed"]: q for q in data["queries"]}
    for row in rows:
        src = by_seed.get(row.get("seed"))
        if not src:
            problems.append(f"seed {row.get('seed')} not in data.json")
            continue
        for k in FIELDS:
            if row.get(k) != src[model][k]:
                problems.append(f"seed {row['seed']}: {k} differs")
        hits = round(row["as_written_recall"] * row["exhaustive_frontier"])
        if not math.isclose(hits / row["exhaustive_frontier"], row["as_written_recall"], rel_tol=1e-9):
            problems.append(f"seed {row['seed']}: recall is not a whole hit count over the frontier")
        if row.get("missed") != row["exhaustive_frontier"] - hits:
            problems.append(f"seed {row['seed']}: missed count does not equal frontier minus hits")
    for p in problems:
        print("FAIL", p)
    print("export check", "FAIL" if problems else "PASS", os.path.basename(path))
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
