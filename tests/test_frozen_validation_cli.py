"""Run integrity checks against disposable files only."""
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

import pytest


@pytest.fixture
def audit(tmp_path, monkeypatch):
    script = Path(__file__).resolve().parents[1] / "scripts/reproduce/final_validate_project.py"
    spec = importlib.util.spec_from_file_location("audit_cli", script)
    cli = importlib.util.module_from_spec(spec)
    monkeypatch.setattr(sys, "path", sys.path.copy())
    spec.loader.exec_module(cli)
    monkeypatch.setattr(cli, "PROJECT_ROOT", tmp_path)
    monkeypatch.setattr(sys, "argv", ["audit", "--verify-only"])

    def fixture_manifest(group, count):
        files = {}
        for n in range(count):
            name = f"{group}-{n}.md"
            (tmp_path / name).write_bytes(b"fixture\n")
            files[name] = hashlib.sha256(b"fixture\r\n").hexdigest()
        return files

    research = tmp_path / "artifacts/phase8/final_frozen_checksums.json"
    papers = tmp_path / "artifacts/phase9/PHASE9_FINAL_MANUSCRIPT_CHECKSUMS.json"
    for path in (research, papers):
        path.parent.mkdir(parents=True)
    research.write_text(json.dumps({"checksums": fixture_manifest("research", 110)}))
    papers.write_text(json.dumps(fixture_manifest("paper", 17)))
    checkpoint = tmp_path / "data/processed/phase4/checkpoints/best_checkpoint_seed42.pt"
    checkpoint.parent.mkdir(parents=True)
    checkpoint.write_bytes(b"fixture checkpoint")
    monkeypatch.setattr(cli, "CHECKPOINT_SHA256", hashlib.sha256(checkpoint.read_bytes()).hexdigest())
    return cli


def test_verify_only_is_read_only(audit, tmp_path):
    assert audit.main() == 0
    assert not (tmp_path / "reports").exists()


@pytest.mark.parametrize("failure", ["changed", "missing", "checkpoint", "truncated", "invalid"])
def test_integrity_failure_is_nonzero(audit, tmp_path, failure):
    papers = tmp_path / "artifacts/phase9/PHASE9_FINAL_MANUSCRIPT_CHECKSUMS.json"
    if failure == "changed":
        (tmp_path / "research-1.md").write_text("changed")
    elif failure == "missing":
        (tmp_path / "paper-1.md").unlink()
    elif failure == "checkpoint":
        (tmp_path / "data/processed/phase4/checkpoints/best_checkpoint_seed42.pt").unlink()
    elif failure == "truncated":
        papers.write_text("{}")
    else:
        papers.write_text("{")
    assert audit.main() != 0
    assert not (tmp_path / "reports").exists()
