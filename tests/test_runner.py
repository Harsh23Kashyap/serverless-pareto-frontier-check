import json
import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
import run_extension as rx


def _pkg(tmp_path, digest_ok=True):
    (tmp_path / "results").mkdir()
    (tmp_path / "PROTOCOL.md").write_text("p")
    import hashlib
    digest = hashlib.sha256(b"p").hexdigest() if digest_ok else "0" * 64
    (tmp_path / "results" / "freeze.json").write_text(json.dumps({"files": {"PROTOCOL.md": digest}}))
    return str(tmp_path)


def test_refuses_without_seal(tmp_path):
    with pytest.raises(SystemExit):
        rx.run(str(tmp_path), seeds=[1], n_stages=2)


def test_refuses_broken_seal(tmp_path):
    with pytest.raises(SystemExit):
        rx.run(_pkg(tmp_path, digest_ok=False), seeds=[1], n_stages=2)


def test_runs_once_then_refuses_overwrite(tmp_path):
    pkg = _pkg(tmp_path)
    out = rx.run(pkg, seeds=[1], n_stages=2, out_name="t.json")
    assert json.load(open(out))["rows"][0]["coupled"]["keyed_recall"] == 1.0
    with pytest.raises(FileExistsError):
        rx.run(pkg, seeds=[1], n_stages=2, out_name="t.json")
