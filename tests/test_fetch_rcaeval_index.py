"""Tests for normalizing and validating RCAEval dataset-viewer pages."""

import io
import json
from urllib.error import HTTPError
from urllib.parse import parse_qs, urlsplit

import pytest

from isoprax.rcaeval import RCAEVAL_CASE_COUNT
from scripts import fetch_rcaeval_index
from scripts.fetch_rcaeval_index import _rows_from_page


def test_rows_from_page_unwraps_dataset_server_records():
    expected = [{"case": "case-a"}, {"case": "case-b"}]
    page = {
        "num_rows_total": RCAEVAL_CASE_COUNT,
        "rows": [
            {
                "row_idx": 10 + index,
                "row": row,
                "truncated_cells": [],
            }
            for index, row in enumerate(expected)
        ],
    }

    assert _rows_from_page(page, offset=10) == expected


@pytest.mark.parametrize(
    "page,offset",
    [
        ({"num_rows_total": 1, "rows": []}, 0),
        (
            {
                "num_rows_total": RCAEVAL_CASE_COUNT,
                "rows": [{"row_idx": 2, "row": {}, "truncated_cells": []}],
            },
            0,
        ),
        (
            {
                "num_rows_total": RCAEVAL_CASE_COUNT,
                "rows": [{"row_idx": 0, "row": {}, "truncated_cells": ["case"]}],
            },
            0,
        ),
        (
            {
                "num_rows_total": RCAEVAL_CASE_COUNT,
                "rows": [{"row_idx": 0, "row": None, "truncated_cells": []}],
            },
            0,
        ),
    ],
)
def test_rows_from_page_rejects_untrusted_dataset_server_records(page, offset):
    with pytest.raises(ValueError):
        _rows_from_page(page, offset)


def test_fetch_page_retries_transient_http_errors(monkeypatch):
    attempts = 0
    delays = []

    def open_page(url, timeout):
        nonlocal attempts
        attempts += 1
        if attempts == 1:
            raise HTTPError(url, 502, "Bad Gateway", None, io.BytesIO())
        return io.BytesIO(json.dumps({"rows": []}).encode())

    monkeypatch.setattr(fetch_rcaeval_index, "urlopen", open_page)
    monkeypatch.setattr(fetch_rcaeval_index, "sleep", delays.append)

    page = fetch_rcaeval_index._fetch_page("phamquiluan/RCAEval", 0, 100)

    assert page == {"rows": []}
    assert attempts == 2
    assert delays == [0.5]


def test_fetch_page_uses_supported_rows_query_parameters(monkeypatch):
    requested_urls = []

    def open_page(url, timeout):
        requested_urls.append(url)
        return io.BytesIO(json.dumps({"rows": []}).encode())

    monkeypatch.setattr(fetch_rcaeval_index, "urlopen", open_page)

    fetch_rcaeval_index._fetch_page("phamquiluan/RCAEval", 20, 40)

    assert parse_qs(urlsplit(requested_urls[0]).query) == {
        "dataset": ["phamquiluan/RCAEval"],
        "config": ["cases"],
        "split": ["train"],
        "offset": ["20"],
        "length": ["40"],
    }


def test_bad_digest_preserves_existing_output(monkeypatch, tmp_path):
    output = tmp_path / "cases.json"
    output.write_text("previous verified export", encoding="utf-8")
    monkeypatch.setattr(
        fetch_rcaeval_index, "_manifest_dataset", lambda: "phamquiluan/RCAEval"
    )
    monkeypatch.setattr(fetch_rcaeval_index, "PAGE_SIZE", RCAEVAL_CASE_COUNT)

    def fetch_page(dataset, offset, length):
        return {
            "num_rows_total": RCAEVAL_CASE_COUNT,
            "rows": [
                {
                    "row_idx": offset + index,
                    "row": {"case": f"case-{offset + index}"},
                    "truncated_cells": [],
                }
                for index in range(length)
            ],
        }

    monkeypatch.setattr(fetch_rcaeval_index, "_fetch_page", fetch_page)
    monkeypatch.setattr(
        fetch_rcaeval_index,
        "verify_rcaeval_index",
        lambda path: {"verified": False, "errors": ["canonical digest mismatch"]},
    )

    with pytest.raises(ValueError, match="canonical digest mismatch"):
        fetch_rcaeval_index.fetch_rcaeval_index(output)

    assert output.read_text(encoding="utf-8") == "previous verified export"
    assert not list(tmp_path.glob(".cases.json.*.tmp"))
