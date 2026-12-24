"""Verify the immutable flagship snapshot using the patched operational Python.

This is deterministic replay under current dependencies, not reproduction of the
historical Python environment. Do not install the archive's vulnerable lock.
"""

from __future__ import annotations

import argparse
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
# The unchanged historical verifier also check-compares these generated outputs,
# although they are not entries of its input manifest.
HISTORICAL_OUTPUTS = {
    "docs/research/paper-recomputed-results.json": "7a5166e6dac1493b3c27cdeb831afe35f260da784e3b70c195c6dfe165e8ed6d",
    "docs/research/paper-recomputed-tables.md": "f4ba7cf8974183dd3743baa839a1b6de6dbdbb50a1a2f1b20b7010a4fe75bad1",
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


# Only the developer dependency environment is allowed to move independently
# of the pinned historical scientific evidence.
OPERATIONAL_ENVIRONMENT_PATHS = frozenset({"pyproject.toml", "uv.lock"})


def _canonical(value: Any) -> bytes:
    # Match the original immutable verifier's result-section encoding.
    return json.dumps(
        value,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
        allow_nan=False,
    ).encode("utf-8")


def _pointer(value: Any, pointer: str) -> Any:
    if not pointer.startswith("/"):
        raise ValueError(f"invalid historical JSON pointer: {pointer}")
    for part in pointer[1:].split("/"):
        key = part.replace("~1", "/").replace("~0", "~")
        value = value[int(key)] if isinstance(value, list) else value[key]
    return value


def _verify_live_evidence(root: Path) -> None:
    """Reject current-tree evidence drift even when archived replay succeeds."""
    for entry in (HISTORICAL_MANIFEST, HISTORICAL_REGISTRY):
        if _sha((root / entry["path"]).read_bytes()) != entry["sha256"]:
            raise ValueError(f"live flagship source hash mismatch: {entry['path']}")

    # The manifest's own digest was validated first, so its paths, original
    # hashes and selected result pointers are the pinned historical contract.
    original = json.loads((root / HISTORICAL_MANIFEST["path"]).read_bytes())
    for entry in original["files"]:
        if entry["path"] in OPERATIONAL_ENVIRONMENT_PATHS:
            continue
        if _sha((root / entry["path"]).read_bytes()) != entry["sha256"]:
            raise ValueError(f"live flagship source hash mismatch: {entry['path']}")

    for path, expected_sha in HISTORICAL_OUTPUTS.items():
        if _sha((root / path).read_bytes()) != expected_sha:
            raise ValueError(f"live flagship source hash mismatch: {path}")

    for entry in original["result_sections"]:
        result = json.loads((root / entry["path"]).read_bytes())
        if _sha(_canonical(_pointer(result, entry["pointer"]))) != entry["sha256"]:
            raise ValueError(
                f"live flagship result section changed: {entry['pointer']}"
            )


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


def verify_live(root: Path = ROOT) -> None:
    """Validate live evidence on the native platform without claiming replay."""
    metadata = _validated_metadata(root)
    _verify_live_evidence(root)
    # The current lock is deliberately not used as proof of the old result.
    if _sha((root / "uv.lock").read_bytes()) == metadata["archived_lock"]["sha256"]:
        raise ValueError("operational lock unexpectedly equals the historical lock")


def _require_posix_replay(platform: str) -> None:
    # The unchanged historical runner uses str(Path) for two manifest keys.
    # Windows therefore cannot reproduce its original POSIX path contract.
    if platform != "posix":
        raise RuntimeError(
            "historical flagship replay requires POSIX (Linux/WSL); "
            "use --live-only for the native live evidence guard, "
            "then run the full replay separately in a POSIX checkout"
        )


def replay(root: Path = ROOT) -> None:
    """Execute the original verifier and all original tests at the pinned ref."""
    root = root.resolve()
    _require_posix_replay(os.name)
    verify_live(root)
    if _git(root, "rev-parse", "--is-shallow-repository").strip() != b"false":
        raise ValueError("flagship replay requires full Git history")
    if (
        _git(root, "rev-parse", f"{HISTORICAL_COMMIT}^{{tree}}").decode().strip()
        != HISTORICAL_TREE
    ):
        raise ValueError("reviewed flagship commit is missing or altered")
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
    print(
        "PASS: live flagship evidence unchanged; pinned archive replay under patched dependencies"
    )


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--live-only",
        action="store_true",
        help="verify current evidence hashes only (does not execute historical replay)",
    )
    args = parser.parse_args(argv)
    if args.live_only:
        verify_live()
        print("PASS: live flagship evidence unchanged; historical replay NOT RUN")
    else:
        replay()


if __name__ == "__main__":
    main()
