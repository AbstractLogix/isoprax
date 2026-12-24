"""Contract tests for the separate operational and historical evidence lanes."""

import json
import os
import shutil
from pathlib import Path

import pytest

from scripts import replay_flagship_archive as archive


@pytest.mark.skipif(
    os.name != "posix",
    reason="unchanged historical verifier requires POSIX; required Ubuntu CI replay",
)
def test_historical_archive_replays_with_unchanged_original_tests() -> None:
    archive.replay()


def test_native_live_guard_checks_actual_checkout(
    capsys: pytest.CaptureFixture,
) -> None:
    archive.main(["--live-only"])
    assert "historical replay NOT RUN" in capsys.readouterr().out


def test_historical_replay_requires_posix() -> None:
    archive._require_posix_replay("posix")
    with pytest.raises(RuntimeError, match="requires POSIX"):
        archive._require_posix_replay("nt")


@pytest.mark.skipif(os.name == "posix", reason="native non-POSIX fail-closed contract")
def test_native_non_posix_default_replay_fails_closed() -> None:
    with pytest.raises(RuntimeError, match="requires POSIX"):
        archive.main([])


def test_archive_metadata_rejects_changed_historical_identity(tmp_path: Path) -> None:
    manifest = json.loads((archive.ROOT / archive.ARCHIVE).read_bytes())
    manifest["archived_lock"]["sha256"] = "0" * 64
    path = tmp_path / archive.ARCHIVE
    path.parent.mkdir(parents=True)
    path.write_text(json.dumps(manifest), encoding="utf-8")
    with pytest.raises(ValueError, match="differs from the reviewed flagship snapshot"):
        archive._validated_metadata(tmp_path)


def test_archive_metadata_rejects_missing_snapshot(tmp_path: Path) -> None:
    with pytest.raises(FileNotFoundError):
        archive._validated_metadata(tmp_path)


def test_runtime_and_historical_locks_are_distinct() -> None:
    manifest = archive._validated_metadata(archive.ROOT)
    current_sha = archive._sha((archive.ROOT / "uv.lock").read_bytes())
    assert current_sha != manifest["archived_lock"]["sha256"]


def test_archive_rejects_operational_checkout_as_historical() -> None:
    with pytest.raises(ValueError, match="not the immutable flagship commit"):
        archive._verify_archive_bytes(archive.ROOT)


def test_archived_lock_bytes_cannot_be_replaced(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    for item in (archive.HISTORICAL_MANIFEST, archive.HISTORICAL_REGISTRY):
        target = tmp_path / item["path"]
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes((archive.ROOT / item["path"]).read_bytes())
    (tmp_path / "uv.lock").write_bytes(b"not the original dependency lock")
    identities = {
        ("rev-parse", "HEAD"): archive.HISTORICAL_COMMIT,
        ("rev-parse", "HEAD^{tree}"): archive.HISTORICAL_TREE,
        ("rev-parse", "HEAD:uv.lock"): archive.HISTORICAL_LOCK["git_blob"],
    }
    monkeypatch.setattr(archive, "_git", lambda root, *args: identities[args].encode())
    with pytest.raises(ValueError, match="archive source hash mismatch: uv.lock"):
        archive._verify_archive_bytes(tmp_path)


@pytest.fixture
def live_evidence_copy(tmp_path: Path) -> Path:
    original = json.loads(
        (archive.ROOT / archive.HISTORICAL_MANIFEST["path"]).read_bytes()
    )
    paths = (
        {entry["path"] for entry in original["files"] + original["result_sections"]}
        | {archive.HISTORICAL_MANIFEST["path"], archive.HISTORICAL_REGISTRY["path"]}
        | set(archive.HISTORICAL_OUTPUTS)
    )
    for relative in paths:
        target = tmp_path / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(archive.ROOT / relative, target)
    return tmp_path


@pytest.mark.parametrize(
    "relative",
    [
        archive.HISTORICAL_MANIFEST["path"],
        archive.HISTORICAL_REGISTRY["path"],
        "docs/research/Calibration Is Not Enough_ Outcome Commensurability as a Precondition for Cross-Family Failure Prediction.md",
        "isoprax/research_experiments.py",
        "scripts/flagship_paper_integrity.py",
        "tests/test_flagship_paper_integrity.py",
        *archive.HISTORICAL_OUTPUTS,
    ],
)
def test_live_guard_rejects_drift_even_with_untouched_archive(
    live_evidence_copy: Path, relative: str
) -> None:
    path = live_evidence_copy / relative
    path.write_bytes(path.read_bytes() + b" ")
    with pytest.raises(ValueError, match="live flagship source hash mismatch"):
        archive._verify_live_evidence(live_evidence_copy)


@pytest.mark.parametrize(
    "pointer", ["/benchmark_a", "/gate_comparison/cases", "/gate_comparison/rules"]
)
def test_live_guard_rejects_changed_result_sections(
    live_evidence_copy: Path, pointer: str
) -> None:
    path = live_evidence_copy / "docs/research/experimental-results.json"
    result = json.loads(path.read_bytes())
    parent, key = pointer.rsplit("/", 1)
    item = archive._pointer(result, parent) if parent else result
    item[key] = {"tampered": True}
    path.write_text(json.dumps(result), encoding="utf-8")
    with pytest.raises(ValueError, match="live flagship result section changed"):
        archive._verify_live_evidence(live_evidence_copy)


def test_live_guard_allows_only_separate_environment_and_unrelated_result_changes(
    live_evidence_copy: Path,
) -> None:
    archive._verify_live_evidence(live_evidence_copy)
    for relative in archive.OPERATIONAL_ENVIRONMENT_PATHS:
        (live_evidence_copy / relative).write_bytes(b"changed operational environment")
    path = live_evidence_copy / "docs/research/experimental-results.json"
    result = json.loads(path.read_bytes())
    result["shared_model"] = {"outside": "declared flagship result sections"}
    path.write_text(json.dumps(result), encoding="utf-8")
    archive._verify_live_evidence(live_evidence_copy)


def test_live_guard_rejects_missing_scientific_source(live_evidence_copy: Path) -> None:
    (live_evidence_copy / "isoprax/research_experiments.py").unlink()
    with pytest.raises(FileNotFoundError):
        archive._verify_live_evidence(live_evidence_copy)
