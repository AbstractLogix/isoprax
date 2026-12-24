"""Contract tests for the separate operational and historical evidence lanes."""

import json
from pathlib import Path

import pytest

from scripts import replay_flagship_archive as archive


def test_historical_archive_replays_with_unchanged_original_tests() -> None:
    archive.replay()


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
