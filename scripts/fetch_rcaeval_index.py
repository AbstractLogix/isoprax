#!/usr/bin/env python3
"""Fetch and verify the content-pinned RCAEval case index into local storage."""

from __future__ import annotations

import argparse
import json
import os
import sys
import tempfile
from pathlib import Path
from time import sleep
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import urlopen

from isoprax.rcaeval import (
    RCAEVAL_CASE_COUNT,
    RCAEVAL_DATASET,
    RCAEVAL_ROWS_SHA256,
    verify_rcaeval_index,
)

ROOT = Path(__file__).resolve().parents[1]
MANIFEST_PATH = ROOT / "examples" / "rcaeval" / "manifest.json"
DEFAULT_OUTPUT = ROOT / "data" / "rcaeval" / "cases.json"
PAGE_SIZE = 100
FETCH_ATTEMPTS = 3
RETRYABLE_HTTP_STATUS = {408, 425, 429, 500, 502, 503, 504}


def _manifest_dataset() -> str:
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    source = manifest.get("canonical_source", "")
    dataset = source.rsplit("/datasets/", 1)[-1]
    if dataset != RCAEVAL_DATASET:
        raise ValueError("RCAEval manifest must identify the canonical dataset")
    if (
        manifest.get("expected_cases") != RCAEVAL_CASE_COUNT
        or manifest.get("canonical_rows_sha256") != RCAEVAL_ROWS_SHA256
    ):
        raise ValueError("RCAEval manifest and verifier pins do not match")
    return dataset


def _fetch_page(dataset: str, offset: int, length: int) -> dict:
    query = urlencode(
        {
            "dataset": dataset,
            "config": "cases",
            "split": "train",
            "offset": offset,
            "length": length,
        }
    )
    url = f"https://datasets-server.huggingface.co/rows?{query}"
    for attempt in range(FETCH_ATTEMPTS):
        try:
            with urlopen(url, timeout=60) as response:
                payload = json.load(response)
            break
        except HTTPError as error:
            if error.code not in RETRYABLE_HTTP_STATUS or attempt + 1 == FETCH_ATTEMPTS:
                raise
        except (URLError, TimeoutError):
            if attempt + 1 == FETCH_ATTEMPTS:
                raise
        sleep(0.5 * (2**attempt))
    if not isinstance(payload, dict):
        raise ValueError(f"RCAEval rows page at offset {offset} is not an object")
    return payload


def _rows_from_page(payload: dict, offset: int) -> list[dict]:
    if payload.get("num_rows_total") != RCAEVAL_CASE_COUNT:
        raise ValueError(
            "RCAEval dataset-server row total differs from the pinned count"
        )
    entries = payload.get("rows")
    if not isinstance(entries, list):
        raise ValueError(f"RCAEval rows page at offset {offset} has no rows array")
    rows = []
    for relative, entry in enumerate(entries):
        expected_index = offset + relative
        if not isinstance(entry, dict) or entry.get("row_idx") != expected_index:
            raise ValueError(f"RCAEval row index mismatch at {expected_index}")
        if entry.get("truncated_cells"):
            raise ValueError(f"RCAEval row {expected_index} contains truncated cells")
        row = entry.get("row")
        if not isinstance(row, dict):
            raise ValueError(f"RCAEval row {expected_index} has no row object")
        rows.append(row)
    return rows


def fetch_rcaeval_index(output: Path = DEFAULT_OUTPUT) -> dict:
    dataset = _manifest_dataset()
    rows = []
    for offset in range(0, RCAEVAL_CASE_COUNT, PAGE_SIZE):
        length = min(PAGE_SIZE, RCAEVAL_CASE_COUNT - offset)
        page = _fetch_page(dataset, offset, length)
        page_rows = _rows_from_page(page, offset)
        if len(page_rows) != length:
            raise ValueError(f"RCAEval page at offset {offset} is incomplete")
        rows.extend(page_rows)
    if len(rows) != RCAEVAL_CASE_COUNT:
        raise ValueError("RCAEval export does not contain the pinned number of cases")

    response = {
        "dataset": dataset,
        "config": "cases",
        "split": "train",
        "num_rows_total": RCAEVAL_CASE_COUNT,
        "rows": rows,
    }
    output.parent.mkdir(parents=True, exist_ok=True)
    temporary_path = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            dir=output.parent,
            prefix=f".{output.name}.",
            suffix=".tmp",
            delete=False,
        ) as temporary:
            temporary_path = Path(temporary.name)
            json.dump(response, temporary, ensure_ascii=False, indent=2)
            temporary.write("\n")
        report = verify_rcaeval_index(temporary_path)
        if not report["verified"]:
            raise ValueError(
                "fetched RCAEval index failed verification: "
                + "; ".join(report["errors"])
            )
        os.replace(temporary_path, output)
        return verify_rcaeval_index(output)
    finally:
        if temporary_path is not None:
            temporary_path.unlink(missing_ok=True)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args(argv)
    try:
        report = fetch_rcaeval_index(args.output)
    except (OSError, URLError, ValueError, json.JSONDecodeError) as error:
        print(f"RCAEval index fetch failed: {error}", file=sys.stderr)
        return 1
    observed = report["observed"]
    summary = {
        "dataset_id": report["dataset_id"],
        "verified": report["verified"],
        "artifact": report["artifact"],
        "observed": {
            "cases": observed["cases"],
            "coverage": observed["coverage"],
            "fault_types": len(observed["fault_types"]),
            "normal_timesteps": observed["normal_timesteps"],
            "faulty_timesteps": observed["faulty_timesteps"],
            "canonical_rows_sha256": observed["canonical_rows_sha256"],
        },
        "errors": report["errors"],
        "warnings": report["warnings"],
    }
    print(json.dumps(summary, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
