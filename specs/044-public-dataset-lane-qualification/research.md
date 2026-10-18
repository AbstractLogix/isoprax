# Research: Public Dataset Lane Qualification

## GADFPD: GitHub Actions and TravisTorrent

- Canonical artifact: Mendeley Data dataset `mggwn7rj9f`, version 1, DOI `10.17632/mggwn7rj9f.1`, CC BY 4.0. The pinned file is `final_research_dataset_MASTER.csv`, 194,638,363 bytes, SHA-256 `b6a89418e39e6144f4ac71496256474c7bc27651e099557fe074d7798da1e73e`.
- Primary references: [Mendeley Data record](https://data.mendeley.com/datasets/mggwn7rj9f/1), [article on PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC13503099/).
- The complete artifact contains 303,079 data rows and 38 columns. The combined release includes a historical TravisTorrent subset and GitHub Actions rows; it is not the complete 2.6-million-build TravisTorrent corpus.
- Field-based attribution: 189,463 rows have `workflow_id`; 22,586 are marked as TravisTorrent by `author=archival@travistorrent.org`; 91,030 rows have neither identifier and no conclusion. Keep the latter unclassified even though `status` has success/failure-like values.
- GHA native conclusions: success 137,168; skipped 38,041; failure 8,671; cancelled 5,260; startup_failure 271; action_required 35; empty 17 (16 queued and one in_progress). Only explicit success/failure are binary candidates.
- TravisTorrent native conclusions: passed 17,522; failed 3,702; errored 1,253; canceled 109. Preserve errored/canceled as separate categories.
- There are 28,942 distinct commits among GHA-attributed rows; 10,614 commits occur with multiple raw conclusion categories. The verifier reports run-level counts and does not aggregate to one commit outcome.
- The GHA rows have 189,463 distinct `run_id` values; 18,888 commits are associated with multiple distinct run/attempt identities. The pinned rows contain no missing GHA run IDs or commit SHAs and no repeated commit/run/attempt row.
- Explicit binary candidates number 145,839 GHA runs and 21,224 TravisTorrent builds; these totals exclude all nonbinary native categories and unclassified rows.

## RCAEval

- Primary references: [Zenodo record](https://zenodo.org/records/14590730), [Hugging Face dataset card and case index](https://huggingface.co/datasets/phamquiluan/RCAEval), [maintainer repository](https://github.com/phamquiluan/RCAEval), [paper](https://arxiv.org/abs/2412.17015).
- The inspected author-hosted index revision is `afeacb11bcc94dadfd1c8f483ee4377b2b8b614e`; its `cases.parquet` artifact SHA-256 is `c49a288920dbba2e8e724679a14636d5c7eb2b45426bba14007ef79a6c0ab1bb`. The canonicalized 735-row JSON index digest is `58515ef27cdab75ed996bb7327311d7b093ce5180c42d2eff5dbd0d9c0afd2db`. The dataset card identifies the Hugging Face copy as MIT-licensed; the Zenodo page does not expose a license in its record metadata.
- The benchmark describes 735 injected-fault cases over Online Boutique, Sock Shop, and Train Ticket, with 11 fault types and root-cause annotations. Full telemetry archives total about 5.2 GB and are not needed for this qualification.
- The compact case index has 735 rows and fields for case/system/fault/root-cause service/injection boundary and telemetry slice counts. This qualification does not inspect per-case root-cause indicator files. It reports 496,203 pre-injection normal timesteps and 494,823 at/after-injection faulty timesteps.
- 733 cases have both sides; one has normal timesteps only and one has faulty timesteps only. Every indexed case is associated with an injected fault. The index does not provide independently collected fault-free operating cases.
- The binary candidate is limited to pre-injection baseline versus post/at-injection fault timesteps within a case. It is not an independent healthy-versus-faulty run label and is not linked to commits or deployments.
- Verification uses an explicit local JSON export of the compact Hugging Face `cases` view. The verifier does not fetch network data or parse Parquet, avoiding a new dependency.
- The official [Dataset Viewer rows API documentation](https://huggingface.co/docs/dataset-viewer/rows) lists `dataset`, `config`, `split`, `offset`, and `length`; it does not provide a revision selector. An online probe returned the same rows for the pinned and invalid `revision` query values. The acquisition command therefore uses the manifest's canonical rows digest as the enforceable content pin and preserves any previous export on mismatch; the commit revision remains provenance metadata.

## Evidence boundary and implementation decisions

- GADFPD represents source-specific CI execution outcomes; RCAEval represents within-case injected-fault telemetry states. Their events, observation processes, and time units differ, so use existing commensurability checks and preserve the pooling denial.
- Neither dataset supplies same-system commit-to-deployment-to-operational-outcome lineage. Public incident postmortem prose does not repair the missing observation join.
- Keep downloaded CSV, index exports, and full telemetry outside the repository. Manifests pin source identity and the required local export shape, not a vendored copy.
- This is a source/label qualification, not a calibration experiment. It cannot show that pooling empirically harms calibration or establish predictive efficacy, Semantic Conformance, or Full Conformance.
- The project-owned Stage 2 replay remains the positive-control path for shared observations. The full suite and synthetic demo passed, including replay and Stage 2 tests; this feature did not launch a fresh commit-to-deployment replay or establish a real operational positive control.

## Verification snapshot (2026-09-30)

- GADFPD CLI: verified the exact 194,638,363-byte artifact and published SHA-256; all 303,079 rows are accounted for. It reports 145,839 explicit GitHub Actions success/failure candidates, 21,224 TravisTorrent passed/failed candidates, 91,030 unclassified rows, 18,888 commits with multiple GHA run identities, and 10,614 with multiple conclusions.
- RCAEval CLI: verified the author-hosted 735-case index against source metadata and canonical row digest. It reports 733 paired cases, one baseline-only, one fault-only, 496,203 normal timesteps, 494,823 faulty timesteps, 11 fault types, and zero independent fault-free cases.
- Focused feature tests: 24 passed; both new production modules have 97% branch-aware coverage.
- Full repository suite in the CI-aligned `gpu` extra environment: 640 passed, 4 skipped; total branch-aware coverage was 97.96%, and every production module met the 95% gate. Ruff and formatting checks passed. The documented synthetic demo passed.
- `make check` reached its dependency-audit step after lint, formatting, tests, and coverage; the audit exited nonzero for 10 known vulnerabilities in locked `pyjwt`, `urllib3`, and `virtualenv` versions, and because the local `isoprax-reference` package is not available from PyPI for audit. This feature changes no dependencies, so those unrelated lockfile findings were not changed here.

## Post-fix local artifact recheck (2026-10-01)

- Downloaded the canonical version-1 CSV into the gitignored
  `data/gadfpd/` directory and verified its exact 194,638,363-byte size and
  SHA-256 `b6a89418e39e6144f4ac71496256474c7bc27651e099557fe074d7798da1e73e`.
- Re-ran `uv run python scripts/verify_public_dataset.py gadfpd data/gadfpd/final_research_dataset_MASTER.csv --json` after T017. It verified all 303,079 rows with no errors or warnings; the 16 queued and one in-progress rows remain excluded from the 145,839 GHA binary candidates.
- The file is local-only and ignored by Git. For another checkout, acquire it from the canonical [Mendeley Data version 1 record](https://data.mendeley.com/datasets/mggwn7rj9f/1), place it at the documented path, and run the same verifier.
- Added `scripts/fetch_rcaeval_index.py` to fetch the manifest-pinned `cases` view, normalize its paginated dataset-server response, and atomically store it under ignored `data/rcaeval/` only after the existing verifier accepts its canonical row digest. `uv run python scripts/fetch_rcaeval_index.py` fetched the 491,748-byte JSON index; the offline verifier confirmed 735 cases, 733 paired cases, one case on each one-sided boundary, 11 fault types, and no errors or warnings.
- Both local artifacts are ignored by the existing `/data/` rule. Focused tests for both verifiers and the RCAEval page normalizer passed (31 tests); Ruff check and formatting passed.
- Rechecked the actual outcome-definition pairs: GitHub Actions vs RCAEval and TravisTorrent vs RCAEval both return irreducible non-commensurability (`event`, `observation_process`, `window`, and `thresholds` differ; `pooling_allowed=false`). This verifies the project's pooling denial. It does not estimate empirical calibration harm; no valid pooled-versus-per-family comparison exists for these labels.
