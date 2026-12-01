"""Write public/data.json from validated results only. Fails if a validation did not pass or its input hash changed."""
import hashlib
import json
import os

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")
MODELS = ("coupled", "separable")
FIELDS = ("enumerated", "exhaustive_frontier", "as_written_recall", "as_written_kept_max", "keyed_recall", "keyed_kept_max")
SUMMARY = ("primary_endpoint", "n", "share", "wilson95", "keyed_coupled_exact", "separable_as_written_exact",
           "separable_keyed_exact", "missed_mean", "missed_max", "missed_max_seed", "lowest_recall", "kept_ratio_mean")


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def main():
    validations = [f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json")]
    assert validations, "no validation results"
    for name in validations:
        rec = json.load(open(os.path.join(PKG, "results", name)))
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            assert sha256(os.path.join(PKG, rel)) == digest, f"{rel} changed after {name}"
    rerun = json.load(open(os.path.join(PKG, "results", "rerun.json")))
    assert rerun["matched"] is True, "clean rerun did not match"
    claims = json.load(open(os.path.join(PKG, "claims.json")))["claims"]
    ext = json.load(open(os.path.join(PKG, "results", "extension.json")))
    val = json.load(open(os.path.join(PKG, "results", "extension-validation.json")))
    queries = [{"seed": r["seed"], "cards": r["cards"], **{m: {k: r[m][k] for k in FIELDS} for m in MODELS}} for r in ext["rows"]]
    data = {
        "schema": 1,
        "package_version": "1.0.0",
        "claims": [{k: c[k] for k in ("id", "text", "display_values")} for c in claims],
        "n_stages": ext["n_stages"],
        "queries": queries,
        "summary": {k: val["recomputed"][k] for k in SUMMARY},
    }
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1)
    print("wrote", os.path.relpath(OUT, PKG))


if __name__ == "__main__":
    main()
