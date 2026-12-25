"""Internally authored mechanical smoke tests; not benchmark evidence."""

import hashlib
import json

import pytest

from scripts.blinded_operation_benchmark import FACTS, load_cases, predict


def _record(case_id, group, operation="compare", **facts):
    return {
        "case_id": case_id,
        "source_group": group,
        "operation": operation,
        "facts": {**dict.fromkeys(FACTS, True), **facts},
    }


def _bundle(split, *cases):
    return json.dumps({"schema": 1, "split": split, "cases": cases}).encode()


def test_predictions_are_label_free_and_deterministic():
    dev = _bundle("dev", _record("dev", "first"))
    holdout = _bundle(
        "holdout",
        _record("b", "second", "compare", samples_aligned=False),
        _record("a", "third"),
    )
    result = predict(dev, holdout)
    assert result == predict(dev, holdout)
    assert result["holdout_sha256"] == hashlib.sha256(holdout).hexdigest()
    assert [row["case_id"] for row in result["predictions"]] == ["a", "b"]
    assert all(result["predictions"][0]["decisions"].values())
    assert result["predictions"][1]["decisions"] == {
        "metadata_only": True,
        "contract_policy": False,
        "operation_specific": False,
    }
    assert "not verified" in result["status"]


@pytest.mark.parametrize("bad", [{"label": True}, {"valid": False}])
def test_reject_label_fields(bad):
    case = _record("a", "group")
    with pytest.raises(ValueError, match="fields"):
        load_cases(_bundle("holdout", {**case, **bad}), "holdout")


def test_reject_duplicate_json_fields():
    with pytest.raises(ValueError, match="duplicate JSON"):
        load_cases(b'{"schema":1,"schema":1,"split":"holdout","cases":[]}', "holdout")


@pytest.mark.parametrize(
    "modified",
    [
        {"case_id": "bad id"},
        {"operation": "invent"},
        {"facts": {}},
        {"facts": {**dict.fromkeys(FACTS, True), "same_target": 1}},
    ],
)
def test_reject_malformed_records(modified):
    with pytest.raises(ValueError):
        load_cases(_bundle("dev", {**_record("a", "group"), **modified}), "dev")


def test_reject_duplicate_case_ids():
    with pytest.raises(ValueError, match="duplicate case"):
        load_cases(_bundle("dev", _record("a", "g"), _record("a", "h")), "dev")


@pytest.mark.parametrize("case", [_record("a", "other"), _record("b", "shared")])
def test_reject_declared_split_overlap(case):
    with pytest.raises(ValueError, match="overlapping"):
        predict(_bundle("dev", _record("a", "shared")), _bundle("holdout", case))


def test_compare_all_six_operations_without_label_inputs():
    dev = _bundle("dev", _record("dev", "first"))
    held = _bundle(
        "holdout",
        *[
            _record(op, "second", op)
            for op in ("compare", "rank", "pool", "transfer", "average", "combine")
        ],
    )
    assert len(predict(dev, held)["predictions"]) == 6


def test_contract_comparator_is_not_the_candidate_rule():
    dev = _bundle("dev", _record("dev", "first"))
    # An authored probe where the policy outputs differ, not a gold label.
    held = _bundle(
        "holdout",
        _record(
            "probe",
            "other",
            "rank",
            metric_compatible=False,
            decision_mapping_declared=False,
        ),
    )
    assert predict(dev, held)["predictions"][0]["decisions"] == {
        "metadata_only": False,
        "contract_policy": False,
        "operation_specific": True,
    }


def test_reject_nested_unknown_fact_and_wrong_split():
    record = _record("a", "g")
    record["facts"]["answer"] = True
    with pytest.raises(ValueError, match="fields"):
        load_cases(_bundle("dev", record), "dev")
    with pytest.raises(ValueError, match="wrong split"):
        load_cases(_bundle("dev", _record("a", "g")), "holdout")
