"""Compare every field in dist/data.json back to claims.json and results/. Exit 1 on any difference."""
import hashlib
import json
import os
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DIST = os.path.join(os.path.dirname(__file__), "..", "dist", "data.json")
FIELDS = ("enumerated", "exhaustive_frontier", "as_written_recall", "as_written_kept_max", "keyed_recall", "keyed_kept_max")


def main():
    data = json.load(open(DIST))
    claims = {c["id"]: c for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    ext = json.load(open(os.path.join(PKG, "results", "extension.json")))
    rec = json.load(open(os.path.join(PKG, "results", "extension-validation.json")))["recomputed"]
    problems = []
    if len(data["claims"]) != len(claims):
        problems.append("claim count differs")
    for c in data["claims"]:
        src = claims.get(c["id"])
        if not src:
            problems.append(f"claim {c['id']} not in claims.json")
        elif src["text"] != c["text"] or src["display_values"] != c["display_values"]:
            problems.append(f"claim {c['id']} differs from claims.json")
    if data["n_stages"] != ext["n_stages"]:
        problems.append("n_stages differs")
    rows = {r["seed"]: r for r in ext["rows"]}
    if len(data["queries"]) != len(rows):
        problems.append("query count differs")
    for q in data["queries"]:
        r = rows.get(q["seed"])
        if r is None:
            problems.append(f"seed {q['seed']} not in results")
            continue
        if q["cards"] != r["cards"]:
            problems.append(f"seed {q['seed']}: cards differ")
        for m in ("coupled", "separable"):
            for k in FIELDS:
                if q[m][k] != r[m][k]:
                    problems.append(f"seed {q['seed']}: {m}.{k} differs")
    for k, v in data["summary"].items():
        if rec.get(k) != v:
            problems.append(f"summary {k} differs")
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("data_sha256 does not match the body")
    for p in problems:
        print("FAIL", p)
    print("projection check", "FAIL" if problems else "PASS")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
