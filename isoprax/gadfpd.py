"""Offline qualification for the pinned GADFPD CI-history artifact."""

from __future__ import annotations

import csv
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any, Iterable, Mapping

from isoprax.commensurability import (
    ObservationProcess,
    OutcomeDefinition,
    Threshold,
    Window,
)
from isoprax.public_dataset import sha256_path

GADFPD_FILENAME = "final_research_dataset_MASTER.csv"
GADFPD_SIZE_BYTES = 194_638_363
GADFPD_SHA256 = "b6a89418e39e6144f4ac71496256474c7bc27651e099557fe074d7798da1e73e"
GADFPD_ROWS = 303_079
GADFPD_COLUMNS = (
    "run_id",
    "repo",
    "repo_name",
    "commit_sha",
    "conclusion",
    "status",
    "duration",
    "created_at",
    "run_started_at",
    "updated_at",
    "event",
    "head_branch",
    "run_number",
    "author_name",
    "author_email",
    "committer_name",
    "committer_email",
    "authored_date",
    "committed_date",
    "message",
    "msg_len",
    "is_merge",
    "num_parents",
    "additions",
    "deletions",
    "total_churn",
    "files_modified",
    "timestamp_raw",
    "commit_date",
    "author",
    "workflow_id",
    "node_id",
    "head_sha",
    "run_attempt",
    "actor_login",
    "triggering_actor_login",
    "time_since_last_commit",
    "timestamp",
)
_TRAVIS_ARCHIVE_MARKER = "archival@travistorrent.org"


def github_actions_outcome_definition() -> OutcomeDefinition:
    """Describe a GitHub Actions run conclusion as a CI event."""

    return OutcomeDefinition(
        id="gadfpd.github_actions.run_failure.v1",
        event="github actions workflow run concludes with failure",
        observation_process=ObservationProcess(
            "GitHub Actions workflow execution",
            parameters=(("dataset", "GADFPD"), ("label", "conclusion")),
        ),
        window=Window(None, "workflow_run", "run_lifecycle"),
        thresholds=(Threshold("workflow_conclusion", "=", "failure"),),
        description="Explicit GitHub Actions failure conclusion; success is the only explicit negative candidate.",
    )


def travistorrent_outcome_definition() -> OutcomeDefinition:
    """Describe an archived Travis CI build conclusion as a separate event."""

    return OutcomeDefinition(
        id="gadfpd.travis_ci.build_failure.v1",
        event="travis ci build concludes as failed",
        observation_process=ObservationProcess(
            "Travis CI build execution",
            parameters=(
                ("dataset", "GADFPD"),
                ("label", "conclusion"),
                ("source", "TravisTorrent archive"),
            ),
        ),
        window=Window(None, "travis_build", "build_lifecycle"),
        thresholds=(Threshold("travis_conclusion", "=", "failed"),),
        description="Explicit TravisTorrent failed conclusion; errored and canceled remain separate.",
    )


def _csv_rows(path: Path) -> Iterable[dict[str, str]]:
    with path.open("r", encoding="utf-8", newline="") as stream:
        reader = csv.DictReader(stream)
        if tuple(reader.fieldnames or ()) != GADFPD_COLUMNS:
            raise ValueError("CSV header does not match the pinned GADFPD schema")
        for row_number, row in enumerate(reader, start=2):
            if None in row:
                raise ValueError(f"CSV row {row_number} has more cells than the header")
            yield {key: value or "" for key, value in row.items()}


def _summarize_gadfpd_rows(rows: Iterable[Mapping[str, str]]) -> dict[str, Any]:
    source_rows: Counter[str] = Counter()
    gha_conclusions: Counter[str] = Counter()
    gha_missing_statuses: Counter[str] = Counter()
    gha_nonterminal_statuses: Counter[str] = Counter()
    gha_binary_candidates = 0
    travis_conclusions: Counter[str] = Counter()
    unclassified_reasons: Counter[str] = Counter()
    commit_conclusions: dict[str, set[str]] = defaultdict(set)
    commit_runs: dict[str, set[tuple[str, str]]] = defaultdict(set)
    run_ids: set[str] = set()
    commit_run_pairs: set[tuple[str, str, str]] = set()
    repeated_commit_run_rows = 0
    gha_rows_missing_run_id = 0
    gha_rows_missing_commit_sha = 0
    row_count = 0

    for row in rows:
        row_count += 1
        workflow_id = str(row.get("workflow_id", "") or "").strip()
        author = str(row.get("author", "") or "").strip().lower()
        is_travis = author == _TRAVIS_ARCHIVE_MARKER
        if workflow_id and is_travis:
            source = "unclassified"
            unclassified_reasons["conflicting_source_identifiers"] += 1
        elif workflow_id:
            source = "github_actions"
        elif is_travis:
            source = "travistorrent"
        else:
            source = "unclassified"
            unclassified_reasons["missing_source_identifier"] += 1
        source_rows[source] += 1

        if source == "github_actions":
            status = str(row.get("status", "") or "").strip().lower()
            if status and status != "completed":
                gha_nonterminal_statuses[status] += 1
            conclusion = str(row.get("conclusion", "") or "").strip().lower()
            category = conclusion or "missing"
            gha_conclusions[category] += 1
            if not conclusion:
                gha_missing_statuses[status or "missing"] += 1
            elif conclusion in ("success", "failure") and status in ("", "completed"):
                gha_binary_candidates += 1
            commit_sha = str(row.get("commit_sha", "") or "").strip()
            if not commit_sha:
                commit_sha = str(row.get("head_sha", "") or "").strip()
            if commit_sha:
                commit_conclusions[commit_sha].add(category)
            run_id = str(row.get("run_id", "") or "").strip()
            attempt = str(row.get("run_attempt", "") or "").strip()
            if run_id:
                run_ids.add(run_id)
                if commit_sha:
                    commit_run_pair = (commit_sha, run_id, attempt)
                    if commit_run_pair in commit_run_pairs:
                        repeated_commit_run_rows += 1
                    else:
                        commit_run_pairs.add(commit_run_pair)
                    commit_runs[commit_sha].add((run_id, attempt))
            else:
                gha_rows_missing_run_id += 1
            if not commit_sha:
                gha_rows_missing_commit_sha += 1
        elif source == "travistorrent":
            conclusion = str(row.get("conclusion", "") or "").strip().lower()
            travis_conclusions[conclusion or "missing"] += 1

    travistorrent_binary_rows = (
        travis_conclusions["passed"] + travis_conclusions["failed"]
    )
    return {
        "rows": row_count,
        "columns": len(GADFPD_COLUMNS),
        "source_rows": dict(sorted(source_rows.items())),
        "github_actions_conclusions": dict(sorted(gha_conclusions.items())),
        "github_actions_missing_conclusion_statuses": dict(
            sorted(gha_missing_statuses.items())
        ),
        "github_actions_nonterminal_statuses": dict(
            sorted(gha_nonterminal_statuses.items())
        ),
        "github_actions_explicit_binary_candidates": gha_binary_candidates,
        "travistorrent_conclusions": dict(sorted(travis_conclusions.items())),
        "travistorrent_explicit_binary_candidates": travistorrent_binary_rows,
        "unclassified_rows": source_rows["unclassified"],
        "unclassified_reasons": dict(sorted(unclassified_reasons.items())),
        "gha_distinct_run_ids": len(run_ids),
        "gha_rows_missing_run_id": gha_rows_missing_run_id,
        "gha_rows_missing_commit_sha": gha_rows_missing_commit_sha,
        "gha_commit_run_attempt_pairs": len(commit_run_pairs),
        "gha_repeated_commit_run_rows": repeated_commit_run_rows,
        "gha_commits_with_multiple_runs": sum(
            len(runs) > 1 for runs in commit_runs.values()
        ),
        "gha_distinct_commits": len(commit_conclusions),
        "gha_commits_with_multiple_conclusions": sum(
            len(conclusions) > 1 for conclusions in commit_conclusions.values()
        ),
    }


def verify_gadfpd_csv(path: str | Path) -> dict[str, Any]:
    """Verify the pinned local artifact before inspecting and reporting rows."""

    artifact_path = Path(path)
    artifact: dict[str, Any] = {
        "path": str(artifact_path),
        "filename": artifact_path.name,
        "bytes": None,
        "sha256": "",
    }
    errors: list[str] = []
    try:
        artifact["bytes"] = artifact_path.stat().st_size
        artifact["sha256"] = sha256_path(artifact_path)
    except OSError as error:
        errors.append(f"artifact cannot be read: {error}")

    if artifact_path.name != GADFPD_FILENAME:
        errors.append(f"filename must be {GADFPD_FILENAME}")
    if artifact["bytes"] != GADFPD_SIZE_BYTES:
        errors.append(f"artifact size must be {GADFPD_SIZE_BYTES} bytes")
    if artifact["sha256"] != GADFPD_SHA256:
        errors.append(f"artifact SHA-256 must be {GADFPD_SHA256}")

    report: dict[str, Any] = {
        "dataset_id": "gadfpd",
        "verified": False,
        "artifact": artifact,
        "observed": {},
        "diagnostics": {
            "label_scope": "Run-level native CI conclusions; no commit-level collapse.",
            "lineage": "Missing commit-to-deployment-to-operational-outcome linkage on the same system.",
            "claim_limits": [
                "Not a deployment or service outcome.",
                "Cannot establish pooled calibration harm, predictive efficacy, Semantic Conformance, or Full Conformance.",
            ],
        },
        "errors": errors,
        "warnings": [],
    }
    if errors:
        return report

    try:
        observed = _summarize_gadfpd_rows(_csv_rows(artifact_path))
    except (OSError, UnicodeError, csv.Error, ValueError) as error:
        report["errors"].append(f"artifact content is invalid: {error}")
        return report
    report["observed"] = observed
    if observed["rows"] != GADFPD_ROWS:
        report["errors"].append(f"row count must be {GADFPD_ROWS}")
    if sum(observed["source_rows"].values()) != observed["rows"]:
        report["errors"].append("source groups do not account for all rows")
    report["verified"] = not report["errors"]
    return report
