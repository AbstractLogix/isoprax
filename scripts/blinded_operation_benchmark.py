"""Prediction-only protocol feasibility command; no independent labels/results.

Run: uv run python -m scripts.blinded_operation_benchmark DEV.json HOLDOUT.json
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
from pathlib import Path
from typing import Any

from isoprax.operation_gate_experiment import _permits

OPERATIONS = frozenset({"compare", "rank", "pool", "transfer", "average", "combine"})
FACTS = frozenset(
    {
        "same_target",
        "mixture_declared",
        "decision_mapping_declared",
        "metric_compatible",
        "samples_aligned",
        "weights_declared",
        "population_same",
        "transport_validated",
        "calibration_evidence",
        "prediction_time_aligned",
        "heldout_evaluation",
        "independent_sources",
        "dependence_model",
    }
)
IDENTIFIER = re.compile(r"^[a-zA-Z0-9_-]{1,64}$")


def _unique_object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON field: {key}")
        result[key] = value
    return result


def _closed(value: Any, keys: set[str] | frozenset[str]) -> dict[str, Any]:
    if not isinstance(value, dict) or set(value) != keys:
        raise ValueError("unexpected or missing fields")
    return value


def _identifier(value: Any) -> str:
    if not isinstance(value, str) or IDENTIFIER.fullmatch(value) is None:
        raise ValueError("invalid opaque identifier")
    return value


def load_cases(raw: bytes, split: str) -> list[dict[str, Any]]:
    """Validate a closed unlabeled schema; independent custody remains necessary."""
    document = _closed(
        json.loads(raw, object_pairs_hook=_unique_object),
        {"schema", "split", "cases"},
    )
    if type(document["schema"]) is not int or document["schema"] != 1:
        raise ValueError("unsupported schema")
    if split not in {"dev", "holdout"} or document["split"] != split:
        raise ValueError("wrong split")
    cases = document["cases"]
    if not isinstance(cases, list) or not cases:
        raise ValueError("cases must be a nonempty list")
    ids: set[str] = set()
    for case in cases:
        _closed(case, {"case_id", "source_group", "operation", "facts"})
        identifier = _identifier(case["case_id"])
        _identifier(case["source_group"])
        if identifier in ids:
            raise ValueError("duplicate case ID")
        ids.add(identifier)
        if (
            not isinstance(case["operation"], str)
            or case["operation"] not in OPERATIONS
        ):
            raise ValueError("unsupported operation")
        facts = _closed(case["facts"], FACTS)
        if any(type(value) is not bool for value in facts.values()):
            raise ValueError("facts must be booleans")
    return cases


def contract_policy(case: dict[str, Any]) -> bool:
    """Transparent baseline; plain contract plus ordinary conservative policy.

    This is not an ODCS implementation or result from an external reviewer.
    A conventional policy is deliberately allowed to tie or beat the candidate.
    """
    operation = case["operation"]
    same = case["same_target"]
    if operation == "compare":
        return same and case["metric_compatible"] and case["samples_aligned"]
    if operation == "rank":
        return (
            (same or case["decision_mapping_declared"])
            and case["metric_compatible"]
            and case["samples_aligned"]
        )
    if operation == "pool":
        return (
            (same or case["mixture_declared"])
            and case["weights_declared"]
            and case["samples_aligned"]
            and case["metric_compatible"]
        )
    if operation == "transfer":
        return case["calibration_evidence"] and (
            (same and case["population_same"]) or case["transport_validated"]
        )
    if operation == "average":
        return same and case["prediction_time_aligned"] and case["heldout_evaluation"]
    if operation == "combine":
        return same and (case["independent_sources"] or case["dependence_model"])
    raise ValueError("unsupported operation")


def predict(dev_raw: bytes, holdout_raw: bytes) -> dict[str, Any]:
    """Emit predictions without reading any adjudication labels."""
    dev = load_cases(dev_raw, "dev")
    held = load_cases(holdout_raw, "holdout")
    for key in ("case_id", "source_group"):
        if {case[key] for case in dev} & {case[key] for case in held}:
            raise ValueError(f"overlapping dev/holdout {key}")
    rows = []
    for case in sorted(held, key=lambda item: item["case_id"]):
        public = {"operation": case["operation"], **case["facts"]}
        rows.append(
            {
                "case_id": case["case_id"],
                "operation": case["operation"],
                "decisions": {
                    "metadata_only": _permits("metadata_only", public),
                    "contract_policy": contract_policy(public),
                    "operation_specific": _permits("operation_specific", public),
                },
            }
        )
    return {
        "schema": 1,
        "status": "prediction-only; independence and blinding not verified",
        "dev_sha256": hashlib.sha256(dev_raw).hexdigest(),
        "holdout_sha256": hashlib.sha256(holdout_raw).hexdigest(),
        "predictions": rows,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dev", type=Path)
    parser.add_argument("holdout", type=Path)
    args = parser.parse_args()
    print(
        json.dumps(
            predict(args.dev.read_bytes(), args.holdout.read_bytes()),
            indent=2,
            sort_keys=True,
        )
    )


if __name__ == "__main__":
    main()
