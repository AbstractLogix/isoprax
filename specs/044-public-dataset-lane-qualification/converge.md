# Convergence Record: Public Dataset Lane Qualification

## Result

The implementation now satisfies the feature requirements and plan boundaries.
Convergence found one FR-004 gap: a GHA `success` or `failure` conclusion paired
with a nonterminal lifecycle status could enter the binary-candidate count.
T017 adds status-aware censoring and a regression case for `queued` and
`in_progress` rows. Native conclusion categories remain visible in the report.
T018 adds an RCAEval index fetcher that normalizes dataset-viewer pages, checks
the canonical rows digest as the enforceable content pin, and atomically writes
only a verified local export under ignored `data/`. The source revision is
recorded as provenance because the rows API does not select immutable revisions.

## Verification obtained

- `uv run pytest --no-cov tests/test_public_dataset_lane_qualification.py tests/test_fetch_rcaeval_index.py -q`:
  31 passed.
- Ruff check and format checks passed for the fetcher and its tests.
- The full `uv run pytest tests -q` run executed 612 passing tests and 4 skips,
  then exited at the repository coverage gate: 94.17% total against the 95%
  threshold. PyTorch's optional `gpu` extra was not installed, leaving the
  unrelated EB-JEPA module at 30% coverage. The changed GADFPD and RCAEval
  modules each reported 97% coverage in that run.

## Exact artifact verification after T017 and T018

The pinned GADFPD CSV is stored locally at the gitignored
`data/gadfpd/final_research_dataset_MASTER.csv` and passes the verifier after
the status-aware correction:

- 194,638,363 bytes and SHA-256
  `b6a89418e39e6144f4ac71496256474c7bc27651e099557fe074d7798da1e73e`.
- All 303,079 rows are accounted for; 145,839 GitHub Actions and 21,224
  TravisTorrent rows are explicit binary candidates.
- The 17 GHA rows with missing conclusions are the 16 `queued` and one
  `in_progress` rows; none are counted as binary candidates.

Reproduce with:

```bash
uv run python scripts/verify_public_dataset.py gadfpd data/gadfpd/final_research_dataset_MASTER.csv --json
```

The normalized RCAEval index matched the manifest's canonical rows digest and
passed the offline verifier. The dataset-viewer request itself was not
revision-qualified; the commit revision is source provenance:

- 735 cases: 733 paired, one baseline-only, one fault-only; 11 fault types.
- 491,748-byte JSON export; canonical rows SHA-256
  `58515ef27cdab75ed996bb7327311d7b093ce5180c42d2eff5dbd0d9c0afd2db`.
- The acquisition command retries transient HTTP/network errors and preserves
  the previous file unless the new export verifies.

Reproduce with:

```bash
uv run python scripts/fetch_rcaeval_index.py
uv run python scripts/verify_public_dataset.py rcaeval-index data/rcaeval/cases.json --json
```

## Pooling negative-path result

The actual GitHub Actions/RCAEval and TravisTorrent/RCAEval outcome-definition
pairs both return irreducible non-commensurability. Their event,
observation-process, window, and threshold definitions differ, and both results
set `pooling_allowed=false`. This completes the valid negative-path test. It
does not establish empirical calibration harm; the pair cannot support a
pooled-versus-per-family calibration comparison under the project contract.

## Evidence boundary

This qualification remains separate from replay admission. It establishes no
shared commit-to-deployment-to-operational lineage, pooled calibration-harm
result, predictive efficacy, Semantic Conformance, or Full Conformance.

## Review follow-up (2026-10-03)

- Clarified the GADFPD source-marker precedence and the RCAEval boundary convention (`normal_timesteps` before `inject_time`; `faulty_timesteps` at or after it). Updated the verifier contract to separate offline verification from explicit network acquisition and aligned the plan, data model, quickstart, and task references with the fetcher.
- The Hugging Face Dataset Viewer rows API does not expose revision selection. The fetcher now uses its documented query parameters and relies on the manifest's canonical rows digest as the enforceable content pin. A mismatch is rejected before atomic replacement.
- Added fetcher checks for the documented query shape and preservation of an existing output after digest rejection. Focused feature tests: 33 passed. Ruff check and format checks passed.
- A live acquisition to a temporary path verified 735 cases, coverage of 733 paired and one case on each one-sided boundary, and canonical rows SHA-256 `58515ef27cdab75ed996bb7327311d7b093ce5180c42d2eff5dbd0d9c0afd2db`.
