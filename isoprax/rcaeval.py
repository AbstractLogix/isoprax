"""Offline qualification for the compact RCAEval fault-case index."""

from __future__ import annotations

import hashlib
import json
import math
from collections import Counter
from pathlib import Path
from typing import Any, Iterable, Mapping

from isoprax.commensurability import (
    ObservationProcess,
    OutcomeDefinition,
    Threshold,
    Window,
)
from isoprax.public_dataset import sha256_path

RCAEVAL_CASE_COUNT = 735
RCAEVAL_DATASET = "phamquiluan/RCAEval"
RCAEVAL_ROWS_SHA256 = "58515ef27cdab75ed996bb7327311d7b093ce5180c42d2eff5dbd0d9c0afd2db"


def rcaeval_outcome_definition() -> OutcomeDefinition:
    """Describe injected-fault telemetry states within a case."""

    return OutcomeDefinition(
        id="rcaeval.injected_fault.timestep.v1",
        event="telemetry timestep at or after injected fault",
        observation_process=ObservationProcess(
            "RCAEval fault-injection telemetry",
            parameters=(
                ("dataset", "RCAEval"),
                ("unit", "within-case-timestep"),
            ),
        ),
        window=Window(None, "case_timestep", "fault_injection"),
        thresholds=(Threshold("telemetry_state", "=", "faulty"),),
        description="At/after-injection timesteps compared with the pre-injection baseline only within the same injected-fault case.",
    )


def _extract_rcaeval_cases(data: object) -> list[Mapping[str, Any]]:
    if not isinstance(data, dict):
        raise ValueError("RCAEval JSON must be a dataset-server response object")
    if data.get("dataset") != RCAEVAL_DATASET:
        raise ValueError("dataset must identify the author-hosted RCAEval source")
    if data.get("config") != "cases" or data.get("split") != "train":
        raise ValueError("config and split must identify the RCAEval cases index")
    rows = data.get("rows")
    if not isinstance(rows, list):
        raise ValueError("RCAEval dataset-server response must contain a rows array")
    declared_total = data.get("num_rows_total")
    if isinstance(declared_total, bool) or not isinstance(declared_total, int):
        raise ValueError("num_rows_total must be an integer")
    if declared_total != len(rows):
        raise ValueError("num_rows_total does not match rows length")
    if any(not isinstance(row, dict) for row in rows):
        raise ValueError("each RCAEval case row must be an object")
    return rows


def _required_text(row: Mapping[str, Any], field: str, case_index: int) -> str:
    value = row.get(field)
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"case row {case_index} requires non-empty {field}")
    return value.strip()


def _nonnegative_int(row: Mapping[str, Any], field: str, case_index: int) -> int:
    value = row.get(field)
    if isinstance(value, bool) or not isinstance(value, int) or value < 0:
        raise ValueError(f"case row {case_index} requires non-negative integer {field}")
    return value


def _summarize_rcaeval_cases(cases: Iterable[Mapping[str, Any]]) -> dict[str, Any]:
    seen_cases: set[str] = set()
    systems: Counter[str] = Counter()
    faults: Counter[str] = Counter()
    root_causes: Counter[str] = Counter()
    coverage: Counter[str] = Counter()
    case_details: list[dict[str, Any]] = []
    normal_total = 0
    faulty_total = 0
    case_count = 0

    for case_index, row in enumerate(cases, start=1):
        case_count += 1
        case_id = _required_text(row, "case", case_index)
        if case_id in seen_cases:
            raise ValueError(f"duplicate case identity {case_id!r}")
        seen_cases.add(case_id)
        system = _required_text(row, "system_name", case_index)
        fault = _required_text(row, "fault", case_index)
        root_cause = _required_text(row, "root_cause_service", case_index)
        injection_time = row.get("inject_time")
        if (
            isinstance(injection_time, bool)
            or not isinstance(injection_time, (int, float))
            or not math.isfinite(injection_time)
            or injection_time <= 0
        ):
            raise ValueError(f"case row {case_index} requires positive inject_time")
        normal = _nonnegative_int(row, "normal_timesteps", case_index)
        faulty = _nonnegative_int(row, "faulty_timesteps", case_index)
        total = _nonnegative_int(row, "n_timesteps", case_index)
        if normal + faulty != total:
            raise ValueError(
                f"case row {case_index} timestep counts do not sum to n_timesteps"
            )
        if normal == 0 and faulty == 0:
            raise ValueError(f"case row {case_index} has no normal or faulty timesteps")

        systems[system] += 1
        faults[fault] += 1
        root_causes[root_cause] += 1
        normal_total += normal
        faulty_total += faulty
        case_details.append(
            {
                "case": case_id,
                "system": system,
                "fault": fault,
                "root_cause_service": root_cause,
                "inject_time": injection_time,
                "normal_timesteps": normal,
                "faulty_timesteps": faulty,
            }
        )
        if normal and faulty:
            coverage["paired"] += 1
        elif normal:
            coverage["baseline_only"] += 1
        else:
            coverage["fault_only"] += 1

    return {
        "cases": case_count,
        "systems": dict(sorted(systems.items())),
        "fault_types": dict(sorted(faults.items())),
        "root_cause_services": dict(sorted(root_causes.items())),
        "case_details": sorted(case_details, key=lambda item: item["case"]),
        "coverage": {
            "paired": coverage["paired"],
            "baseline_only": coverage["baseline_only"],
            "fault_only": coverage["fault_only"],
        },
        "normal_timesteps": normal_total,
        "faulty_timesteps": faulty_total,
        "independent_fault_free_cases": 0,
    }


def _canonical_rows_sha256(cases: Iterable[Mapping[str, Any]]) -> str:
    ordered_rows = sorted(cases, key=lambda row: str(row["case"]))
    content = json.dumps(
        ordered_rows,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
        allow_nan=False,
    ).encode("utf-8")
    return hashlib.sha256(content).hexdigest()


def verify_rcaeval_index(path: str | Path) -> dict[str, Any]:
    """Validate a local RCAEval case-index JSON export without network access."""

    artifact_path = Path(path)
    artifact: dict[str, Any] = {
        "path": str(artifact_path),
        "bytes": None,
        "sha256": "",
    }
    errors: list[str] = []
    try:
        artifact["bytes"] = artifact_path.stat().st_size
        artifact["sha256"] = sha256_path(artifact_path)
        data = json.loads(artifact_path.read_text(encoding="utf-8"))
        cases = _extract_rcaeval_cases(data)
        observed = _summarize_rcaeval_cases(cases)
        rows_sha256 = _canonical_rows_sha256(cases)
        observed["canonical_rows_sha256"] = rows_sha256
    except (OSError, UnicodeError, json.JSONDecodeError, ValueError) as error:
        observed = {}
        errors.append(f"case index is invalid: {error}")

    if observed and observed["cases"] != RCAEVAL_CASE_COUNT:
        errors.append(f"case count must be {RCAEVAL_CASE_COUNT}")
    if observed and observed.get("canonical_rows_sha256") != RCAEVAL_ROWS_SHA256:
        errors.append(
            "canonical case-index content digest does not match the pinned revision"
        )
    report: dict[str, Any] = {
        "dataset_id": "rcaeval",
        "verified": not errors,
        "artifact": artifact,
        "observed": observed,
        "diagnostics": {
            "label_scope": "Pre-injection baseline and at/after-injection faulty timesteps within the same injected-fault case.",
            "independent_fault_free_cases": 0,
            "lineage": "Missing commit-to-deployment-to-operational-outcome linkage on the same system.",
            "claim_limits": [
                "Pre-injection slices are not independent healthy operating runs.",
                "Injected faults are not natural change-induced failures.",
                "Cannot establish pooled calibration harm, predictive efficacy, Semantic Conformance, or Full Conformance.",
            ],
        },
        "errors": errors,
        "warnings": [],
    }
    return report
