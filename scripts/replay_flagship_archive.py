"""Verify the immutable flagship snapshot using the patched operational Python.

This is deterministic replay under current dependencies, not reproduction of the
historical Python environment. Do not install the archive's vulnerable lock.
"""

from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
ARCHIVE = Path("docs/research/archives/flagship-2026-12-21.json")
HISTORICAL_COMMIT = "e4460b77c24388163734f64b9f93b03a68c0c507"
HISTORICAL_TREE = "da85fc4108c805d6af8812d7cc68aa215c6f2022"
HISTORICAL_LOCK = {
    "path": "uv.lock",
    "git_blob": "bd9d2fc3e68c9597eff2829d29ae08a831457e61",
    "bytes": 1054586,
    "sha256": "9b2fe76cd8827b7143e81d18af9551761f8ad346e677606806b496b17af5d2bd",
}
HISTORICAL_MANIFEST = {
    "path": "docs/research/paper-flagship-integrity-lock.json",
    "sha256": "12ba343cb1e31812a5f48c136257e79902d8856f4d22c14759dac7bddaf3a8cf",
}
HISTORICAL_REGISTRY = {
    "path": "docs/research/paper-claims-evidence.json",
    "sha256": "3fcc344f0dfe4e16a06adf3e86097086b33e4e28d288553cbc6dcd1e3f9334c1",
}
HISTORICAL_RESULTS_COMMIT = "79df12d14a1b931863ea263cf6c827bd7cb9fd71"
HISTORICAL_RUNNER_COMMIT = "780edda34a0b0f396001ea43bd4085502a88c892"
REPLAY_SCOPE = (
    "Pinned historical source executed with the patched current interpreter and dependencies; "
    "not exact historical environment reproduction."
)


def _sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _git(root: Path, *args: str) -> bytes:
    return subprocess.run(
        ["git", *args], cwd=root, check=True, capture_output=True
    ).stdout


def _validated_metadata(root: Path) -> dict[str, Any]:
    manifest = json.loads((root / ARCHIVE).read_text(encoding="utf-8"))
    locked = {
        "schema_version": 1,
        "snapshot_commit": HISTORICAL_COMMIT,
        "snapshot_tree": HISTORICAL_TREE,
        "source_record_commit": HISTORICAL_RESULTS_COMMIT,
        "runner_introduction_commit": HISTORICAL_RUNNER_COMMIT,
        "integrity_manifest": HISTORICAL_MANIFEST,
        "claim_registry": HISTORICAL_REGISTRY,
        "archived_lock": HISTORICAL_LOCK,
        "replay_scope": REPLAY_SCOPE,
    }
    if any(manifest.get(key) != value for key, value in locked.items()):
        raise ValueError("archive metadata differs from the reviewed flagship snapshot")
    return manifest


def _verify_archive_bytes(root: Path) -> None:
    """Verify the actual bytes materialized from the historical Git snapshot."""
    if _git(root, "rev-parse", "HEAD").decode().strip() != HISTORICAL_COMMIT:
        raise ValueError("archive checkout is not the immutable flagship commit")
    if _git(root, "rev-parse", "HEAD^{tree}").decode().strip() != HISTORICAL_TREE:
        raise ValueError("archive tree identity mismatch")
    if (
        _git(root, "rev-parse", f"HEAD:{HISTORICAL_LOCK['path']}").decode().strip()
        != HISTORICAL_LOCK["git_blob"]
    ):
        raise ValueError("archive lock Git blob identity mismatch")
    for entry in (HISTORICAL_MANIFEST, HISTORICAL_REGISTRY, HISTORICAL_LOCK):
        content = (root / entry["path"]).read_bytes()
        if _sha(content) != entry["sha256"]:
            raise ValueError(f"archive source hash mismatch: {entry['path']}")
        if "bytes" in entry and len(content) != entry["bytes"]:
            raise ValueError("archive lock byte length mismatch")

    original = json.loads((root / HISTORICAL_MANIFEST["path"]).read_bytes())
    for entry in original["files"]:
        path = root / entry["path"]
        if _sha(path.read_bytes()) != entry["sha256"]:
            raise ValueError(f"archive source hash mismatch: {entry['path']}")


def _replay_environment() -> dict[str, str]:
    # Nested pytest must not write historic checkout coverage to the live
    # operational coverage database or inherit a different source root.
    excluded = {
        "PYTHONPATH",
        "PYTHONHOME",
        "PYTHONSAFEPATH",
        "PYTEST_ADDOPTS",
        "PYTEST_CURRENT_TEST",
    }
    return {
        key: value
        for key, value in os.environ.items()
        if key not in excluded and not key.startswith(("COV_CORE_", "COVERAGE_"))
    }


def replay(root: Path = ROOT) -> None:
    """Execute the original verifier and all original tests at the pinned ref."""
    root = root.resolve()
    metadata = _validated_metadata(root)
    if _git(root, "rev-parse", "--is-shallow-repository").strip() != b"false":
        raise ValueError("flagship replay requires full Git history")
    if (
        _git(root, "rev-parse", f"{HISTORICAL_COMMIT}^{{tree}}").decode().strip()
        != HISTORICAL_TREE
    ):
        raise ValueError("reviewed flagship commit is missing or altered")
    # The current lock is deliberately not used as proof of the old result.
    if _sha((root / "uv.lock").read_bytes()) == metadata["archived_lock"]["sha256"]:
        raise ValueError("operational lock unexpectedly equals the historical lock")
    env = _replay_environment()
    with tempfile.TemporaryDirectory(prefix="isoprax-flagship-") as directory:
        archive = Path(directory) / "snapshot"
        # Disable CRLF conversion: the old protocol verifies exact file bytes.
        _git(
            root,
            "-c",
            "core.autocrlf=false",
            "-c",
            "core.eol=lf",
            "worktree",
            "add",
            "--detach",
            str(archive),
            HISTORICAL_COMMIT,
        )
        try:
            _verify_archive_bytes(archive)
            # The interpreter/dependencies are live operational, but imports
            # must resolve to original checkout code. Verify within the same
            # subprocess that executes the old verifier.
            subprocess.run(
                [
                    sys.executable,
                    "-c",
                    "from pathlib import Path; import sys; "
                    "import isoprax, scripts.flagship_paper_integrity as runner; "
                    "root=Path.cwd().resolve(); "
                    "(Path(isoprax.__file__).resolve().is_relative_to(root) and "
                    "Path(runner.__file__).resolve().is_relative_to(root)) or "
                    "sys.exit('archive import escaped pinned source root'); "
                    "raise SystemExit(runner.main(['--check-only']))",
                ],
                cwd=archive,
                env=env,
                check=True,
            )
            subprocess.run(
                [
                    sys.executable,
                    "-c",
                    "from pathlib import Path; import sys, pytest, isoprax; "
                    "Path(isoprax.__file__).resolve().is_relative_to(Path.cwd().resolve()) or "
                    "sys.exit('archive import escaped pinned source root'); "
                    "raise SystemExit(pytest.main(['-o', 'addopts=', '-q', "
                    "'tests/test_flagship_paper_integrity.py']))",
                ],
                cwd=archive,
                env=env,
                check=True,
            )
        finally:
            # The path was created specifically for this replay in our owned
            # temporary directory. Never clean the user's operational checkout.
            _git(root, "worktree", "remove", "--force", str(archive))
    print("PASS: pinned flagship archive replay under patched operational dependencies")


if __name__ == "__main__":
    replay()
