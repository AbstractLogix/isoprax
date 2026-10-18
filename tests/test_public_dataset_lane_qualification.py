"""Focused structural checks for the GADFPD and RCAEval evidence lanes."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

import isoprax.gadfpd as gadfpd
import isoprax.rcaeval as rcaeval
from isoprax.commensurability import check_commensurable
from isoprax.gadfpd import (
    GADFPD_COLUMNS,
    _summarize_gadfpd_rows,
    github_actions_outcome_definition,
    travistorrent_outcome_definition,
)
from isoprax.rcaeval import (
    _extract_rcaeval_cases,
    _summarize_rcaeval_cases,
    rcaeval_outcome_definition,
)


def _gha_row(**overrides: str) -> dict[str, str]:
    row = {column: "" for column in GADFPD_COLUMNS}
    row.update(
        {
            "workflow_id": "workflow-1",
            "run_id": "workflow-1",
            "run_attempt": "1",
            "conclusion": "success",
            "commit_sha": "a" * 40,
            "status": "completed",
        }
    )
    row.update(overrides)
    return row


def _rcaeval_case(case_id: str, **overrides: object) -> dict[str, object]:
    row: dict[str, object] = {
        "case": case_id,
        "system_name": "Online Boutique",
        "fault": "cpu",
        "root_cause_service": "adservice",
        "inject_time": 1_685_202_688,
        "normal_timesteps": 2,
        "faulty_timesteps": 3,
        "n_timesteps": 5,
    }
    row.update(overrides)
    return row


def _write_gadfpd_csv(path: Path, rows: list[dict[str, str]]) -> None:
    import csv

    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=GADFPD_COLUMNS)
        writer.writeheader()
        writer.writerows(rows)


def test_gadfpd_keeps_sources_native_labels_and_unknown_rows_separate():
    rows = [
        _gha_row(conclusion="success", run_id="success-run"),
        _gha_row(conclusion="failure", commit_sha="b" * 40, run_id="failure-run"),
        _gha_row(conclusion="skipped", run_id="skipped-run"),
        _gha_row(conclusion="", status="queued", run_id="queued-run"),
        _gha_row(
            workflow_id="",
            author="archival@travistorrent.org",
            conclusion="passed",
            commit_sha="c" * 40,
        ),
        _gha_row(
            workflow_id="",
            author="archival@travistorrent.org",
            conclusion="errored",
            commit_sha="d" * 40,
        ),
        _gha_row(workflow_id="", author="", conclusion="failure"),
    ]

    result = _summarize_gadfpd_rows(rows)

    assert result["rows"] == 7
    assert result["source_rows"] == {
        "github_actions": 4,
        "travistorrent": 2,
        "unclassified": 1,
    }
    assert result["github_actions_conclusions"] == {
        "failure": 1,
        "missing": 1,
        "skipped": 1,
        "success": 1,
    }
    assert result["github_actions_missing_conclusion_statuses"] == {"queued": 1}
    assert result["github_actions_explicit_binary_candidates"] == 2
    assert result["travistorrent_conclusions"] == {"errored": 1, "passed": 1}
    assert result["travistorrent_explicit_binary_candidates"] == 1
    assert result["unclassified_rows"] == 1
    assert result["unclassified_reasons"] == {"missing_source_identifier": 1}


def test_gadfpd_does_not_collapse_mixed_run_outcomes_by_commit():
    commit = "f" * 40
    rows = [
        _gha_row(
            workflow_id="run-a", run_id="run-a", conclusion="success", commit_sha=commit
        ),
        _gha_row(
            workflow_id="run-b", run_id="run-b", conclusion="failure", commit_sha=commit
        ),
        _gha_row(
            workflow_id="",
            author="archival@travistorrent.org",
            conclusion="failed",
            commit_sha=commit,
        ),
    ]

    result = _summarize_gadfpd_rows(rows)

    assert result["rows"] == 3
    assert result["source_rows"]["github_actions"] == 2
    assert result["source_rows"]["travistorrent"] == 1
    assert result["gha_distinct_commits"] == 1
    assert result["gha_commits_with_multiple_conclusions"] == 1
    assert result["gha_distinct_run_ids"] == 2
    assert result["gha_commits_with_multiple_runs"] == 1
    assert result["gha_commit_run_attempt_pairs"] == 2
    assert result["gha_repeated_commit_run_rows"] == 0


def test_gadfpd_conflicting_platform_markers_remain_unclassified():
    result = _summarize_gadfpd_rows(
        [
            _gha_row(author="archival@travistorrent.org", conclusion="success"),
        ]
    )

    assert result["source_rows"]["unclassified"] == 1
    assert result["unclassified_reasons"] == {"conflicting_source_identifiers": 1}


def test_gadfpd_tracks_missing_and_fallback_commit_run_identity():
    result = _summarize_gadfpd_rows(
        [
            _gha_row(
                workflow_id="run-a",
                run_id="run-a",
                commit_sha="",
                head_sha="e" * 40,
            ),
            _gha_row(
                workflow_id="run-b",
                run_id="",
                commit_sha="",
                head_sha="",
                conclusion="",
                status="",
            ),
        ]
    )

    assert result["gha_distinct_commits"] == 1
    assert result["gha_rows_missing_run_id"] == 1
    assert result["gha_rows_missing_commit_sha"] == 1
    assert result["gha_commit_run_attempt_pairs"] == 1
    assert result["github_actions_missing_conclusion_statuses"] == {"missing": 1}


def test_gadfpd_counts_duplicate_commit_run_attempt_rows():
    commit = "f" * 40
    rows = [
        _gha_row(run_id="same-run", commit_sha=commit, conclusion="success"),
        _gha_row(run_id="same-run", commit_sha=commit, conclusion="failure"),
    ]

    result = _summarize_gadfpd_rows(rows)

    assert result["gha_commit_run_attempt_pairs"] == 1
    assert result["gha_repeated_commit_run_rows"] == 1


def test_gadfpd_verifier_censors_binary_conclusions_with_nonterminal_status(
    tmp_path, monkeypatch
):
    artifact = tmp_path / "tiny.csv"
    rows = [
        _gha_row(conclusion="success", status="queued", run_id="queued-run"),
        _gha_row(conclusion="failure", status="in_progress", run_id="active-run"),
    ]
    _write_gadfpd_csv(artifact, rows)
    payload = artifact.read_bytes()
    import hashlib

    monkeypatch.setattr(gadfpd, "GADFPD_FILENAME", artifact.name)
    monkeypatch.setattr(gadfpd, "GADFPD_SIZE_BYTES", len(payload))
    monkeypatch.setattr(gadfpd, "GADFPD_SHA256", hashlib.sha256(payload).hexdigest())
    monkeypatch.setattr(gadfpd, "GADFPD_ROWS", len(rows))

    result = gadfpd.verify_gadfpd_csv(artifact)

    assert result["verified"]
    assert result["observed"]["github_actions_conclusions"] == {
        "failure": 1,
        "success": 1,
    }
    assert result["observed"]["github_actions_explicit_binary_candidates"] == 0
    assert result["observed"]["github_actions_nonterminal_statuses"] == {
        "in_progress": 1,
        "queued": 1,
    }


def test_gadfpd_verifier_checks_identity_and_streams_valid_csv(tmp_path, monkeypatch):
    artifact = tmp_path / "tiny.csv"
    _write_gadfpd_csv(artifact, [_gha_row(conclusion="success")])
    payload = artifact.read_bytes()
    import hashlib

    monkeypatch.setattr(gadfpd, "GADFPD_FILENAME", artifact.name)
    monkeypatch.setattr(gadfpd, "GADFPD_SIZE_BYTES", len(payload))
    monkeypatch.setattr(gadfpd, "GADFPD_SHA256", hashlib.sha256(payload).hexdigest())
    monkeypatch.setattr(gadfpd, "GADFPD_ROWS", 1)

    result = gadfpd.verify_gadfpd_csv(artifact)

    assert result["verified"]
    assert result["observed"]["rows"] == 1
    assert result["observed"]["source_rows"] == {"github_actions": 1}
    assert "commit-to-deployment-to-operational" in result["diagnostics"]["lineage"]
    assert "calibration harm" in " ".join(result["diagnostics"]["claim_limits"])


def test_gadfpd_verifier_fails_closed_for_identity_and_csv_errors(
    tmp_path, monkeypatch
):
    wrong_name = tmp_path / "wrong.csv"
    _write_gadfpd_csv(wrong_name, [_gha_row()])
    result = gadfpd.verify_gadfpd_csv(wrong_name)
    assert not result["verified"]
    assert result["observed"] == {}
    assert any("filename" in error for error in result["errors"])

    malformed = tmp_path / gadfpd.GADFPD_FILENAME
    malformed.write_text("not,a,gadfpd,header\n", encoding="utf-8")
    body = malformed.read_bytes()
    import hashlib

    monkeypatch.setattr(gadfpd, "GADFPD_SIZE_BYTES", len(body))
    monkeypatch.setattr(gadfpd, "GADFPD_SHA256", hashlib.sha256(body).hexdigest())
    result = gadfpd.verify_gadfpd_csv(malformed)
    assert not result["verified"]
    assert any("schema" in error for error in result["errors"])


def test_gadfpd_verifier_handles_unreadable_artifact(tmp_path):
    result = gadfpd.verify_gadfpd_csv(tmp_path / "missing.csv")

    assert not result["verified"]
    assert any("cannot be read" in error for error in result["errors"])


def test_gadfpd_csv_parser_rejects_extra_cells(tmp_path):
    artifact = tmp_path / "extra.csv"
    artifact.write_text(
        ",".join(GADFPD_COLUMNS)
        + "\n"
        + ",".join([""] * len(GADFPD_COLUMNS))
        + ",extra\n",
        encoding="utf-8",
    )

    with pytest.raises(ValueError, match="more cells"):
        list(gadfpd._csv_rows(artifact))


def test_rcaeval_counts_paired_and_one_sided_cases_without_independent_controls():
    cases = [
        _rcaeval_case("paired-a"),
        _rcaeval_case(
            "paired-b", normal_timesteps=4, faulty_timesteps=1, n_timesteps=5
        ),
        _rcaeval_case("baseline-only", faulty_timesteps=0, n_timesteps=2),
        _rcaeval_case(
            "fault-only", normal_timesteps=0, faulty_timesteps=3, n_timesteps=3
        ),
    ]

    result = _summarize_rcaeval_cases(cases)

    assert result["cases"] == 4
    assert result["coverage"] == {
        "paired": 2,
        "baseline_only": 1,
        "fault_only": 1,
    }
    assert result["normal_timesteps"] == 8
    assert result["faulty_timesteps"] == 7
    assert result["independent_fault_free_cases"] == 0
    cases_by_id = {row["case"]: row for row in result["case_details"]}
    assert cases_by_id["paired-a"]["inject_time"] == 1_685_202_688
    assert cases_by_id["paired-a"]["root_cause_service"] == "adservice"
    assert cases_by_id["baseline-only"]["faulty_timesteps"] == 0
    assert cases_by_id["fault-only"]["normal_timesteps"] == 0


@pytest.mark.parametrize(
    "cases",
    [
        [_rcaeval_case("duplicate"), _rcaeval_case("duplicate")],
        [_rcaeval_case("empty", normal_timesteps=0, faulty_timesteps=0, n_timesteps=0)],
        [_rcaeval_case("negative", normal_timesteps=-1, n_timesteps=2)],
        [_rcaeval_case("bool", normal_timesteps=True, n_timesteps=4)],
        [_rcaeval_case("wrong-total", normal_timesteps=3, n_timesteps=5)],
        [_rcaeval_case("missing-root", root_cause_service="")],
    ],
)
def test_rcaeval_rejects_invalid_case_rows(cases: list[dict[str, object]]):
    with pytest.raises(ValueError):
        _summarize_rcaeval_cases(cases)


def test_rcaeval_extracts_dataset_server_rows_and_checks_declared_total():
    rows = [_rcaeval_case("one")]
    response = {
        "dataset": "phamquiluan/RCAEval",
        "config": "cases",
        "split": "train",
        "num_rows_total": 1,
        "rows": rows,
    }

    assert _extract_rcaeval_cases(response) == rows

    with pytest.raises(ValueError, match="num_rows_total"):
        _extract_rcaeval_cases({**response, "num_rows_total": 2})
    with pytest.raises(ValueError, match="author-hosted RCAEval"):
        _extract_rcaeval_cases({**response, "dataset": "another/source"})
    with pytest.raises(ValueError, match="config and split"):
        _extract_rcaeval_cases({**response, "config": "telemetry"})


def test_rcaeval_extractor_rejects_unexpected_json_shapes():
    for value in (
        {
            "dataset": "phamquiluan/RCAEval",
            "config": "cases",
            "split": "train",
            "rows": "not-a-list",
        },
        {
            "dataset": "phamquiluan/RCAEval",
            "config": "cases",
            "split": "train",
            "rows": [],
        },
        3,
        [1],
    ):
        with pytest.raises(ValueError):
            _extract_rcaeval_cases(value)


def test_change_and_operational_definitions_never_authorize_pooling():
    definitions = (
        github_actions_outcome_definition(),
        travistorrent_outcome_definition(),
        rcaeval_outcome_definition(),
    )

    assert len({definition.id for definition in definitions}) == 3
    for change_definition in definitions[:2]:
        result = check_commensurable(change_definition, definitions[2])
        assert not result.pooling_allowed
        assert not result.commensurable


def test_rcaeval_verifier_validates_local_index_and_expected_case_count(
    tmp_path, monkeypatch
):
    artifact = tmp_path / "rcaeval.json"
    cases = [_rcaeval_case("one")]
    artifact.write_text(
        json.dumps(
            {
                "dataset": "phamquiluan/RCAEval",
                "config": "cases",
                "split": "train",
                "num_rows_total": 1,
                "rows": cases,
            }
        ),
        encoding="utf-8",
    )
    monkeypatch.setattr(rcaeval, "RCAEVAL_CASE_COUNT", 1)
    monkeypatch.setattr(
        rcaeval, "RCAEVAL_ROWS_SHA256", rcaeval._canonical_rows_sha256(cases)
    )

    result = rcaeval.verify_rcaeval_index(artifact)

    assert result["verified"]
    assert result["observed"]["cases"] == 1
    assert result["observed"]["canonical_rows_sha256"] == rcaeval.RCAEVAL_ROWS_SHA256
    assert result["observed"]["coverage"] == {
        "paired": 1,
        "baseline_only": 0,
        "fault_only": 0,
    }
    assert "commit-to-deployment-to-operational" in result["diagnostics"]["lineage"]
    assert "natural change-induced failures" in " ".join(
        result["diagnostics"]["claim_limits"]
    )


def test_rcaeval_verifier_reports_invalid_json_and_wrong_case_count(tmp_path):
    invalid = tmp_path / "invalid.json"
    invalid.write_text("{", encoding="utf-8")
    assert not rcaeval.verify_rcaeval_index(invalid)["verified"]

    short = tmp_path / "short.json"
    short.write_text(
        json.dumps(
            {
                "dataset": "phamquiluan/RCAEval",
                "config": "cases",
                "split": "train",
                "num_rows_total": 1,
                "rows": [_rcaeval_case("one")],
            }
        ),
        encoding="utf-8",
    )
    result = rcaeval.verify_rcaeval_index(short)
    assert not result["verified"]
    assert any("case count" in error for error in result["errors"])


def test_rcaeval_verifier_handles_missing_file(tmp_path):
    result = rcaeval.verify_rcaeval_index(tmp_path / "absent.json")

    assert not result["verified"]
    assert result["observed"] == {}
    assert any("case index is invalid" in error for error in result["errors"])


def test_verifier_cli_exposes_both_local_only_commands(tmp_path, capsys):
    from scripts.verify_public_dataset import main

    gadfpd_path = tmp_path / "not-pinned.csv"
    gadfpd_path.write_text("x\n", encoding="utf-8")
    assert main(["gadfpd", str(gadfpd_path), "--json"]) == 1
    assert json.loads(capsys.readouterr().out)["dataset_id"] == "gadfpd"

    rcaeval_path = tmp_path / "short.json"
    rcaeval_path.write_text(
        json.dumps(
            {
                "dataset": "phamquiluan/RCAEval",
                "config": "cases",
                "split": "train",
                "num_rows_total": 1,
                "rows": [_rcaeval_case("one")],
            }
        ),
        encoding="utf-8",
    )
    assert main(["rcaeval-index", str(rcaeval_path), "--json"]) == 1
    assert json.loads(capsys.readouterr().out)["dataset_id"] == "rcaeval"


def test_manifests_and_ledger_keep_artifacts_out_of_admitted_replay_lanes():
    root = Path(__file__).parents[1]
    gadfpd = json.loads((root / "examples/gadfpd/manifest.json").read_text())
    rcaeval = json.loads((root / "examples/rcaeval/manifest.json").read_text())
    ledger = json.loads(
        (root / "examples/public-datasets/decision-ledger.json").read_text()
    )
    decisions = {item["dataset_id"]: item for item in ledger["decisions"]}

    assert gadfpd["license"] == "CC BY 4.0"
    assert (
        gadfpd["artifact_sha256"]
        == "b6a89418e39e6144f4ac71496256474c7bc27651e099557fe074d7798da1e73e"
    )
    assert rcaeval["expected_cases"] == 735
    assert rcaeval["license"] == "MIT"
    assert (
        rcaeval["upstream_artifact_sha256"]
        == "c49a288920dbba2e8e724679a14636d5c7eb2b45426bba14007ef79a6c0ab1bb"
    )
    assert (
        rcaeval["canonical_rows_sha256"]
        == "58515ef27cdab75ed996bb7327311d7b093ce5180c42d2eff5dbd0d9c0afd2db"
    )
    for dataset_id in ("gadfpd", "rcaeval"):
        assert decisions[dataset_id]["status"] == "not-admitted"
        assert (
            "commit-to-deployment-to-operational" in decisions[dataset_id]["limitation"]
        )
        assert "pool" in decisions[dataset_id]["limitation"].lower()
