# Quickstart

The verifiers are offline. The GADFPD CSV is acquired separately from its canonical source; the explicit RCAEval fetch helper downloads only its compact case index. Do not commit raw artifacts into this repository.

By convention, keep local copies under the root `data/` directory, which is
gitignored. Create the dataset-specific directories with:

```bash
mkdir -p data/gadfpd data/rcaeval
```

For storage outside the checkout, use any local directory and pass its full file
path to the verifier.

## Verify the pinned Change artifact

Download the version-1 artifact from [Mendeley Data](https://data.mendeley.com/datasets/mggwn7rj9f/1) and save the CSV as `data/gadfpd/final_research_dataset_MASTER.csv`.

```bash
uv run python scripts/verify_public_dataset.py gadfpd data/gadfpd/final_research_dataset_MASTER.csv --json
```

The command checks the version-1 filename, byte size, SHA-256, schema, and complete row count before emitting counts. It preserves source-specific conclusions and leaves unattributed rows unclassified.

## Export and verify the RCAEval case index

Fetch the 735-case index from the Hugging Face dataset-viewer rows API. The
manifest records the inspected source revision for provenance; because the
rows API does not support a revision selector, the helper accepts only pages
whose normalized rows match the manifest's canonical digest. It writes the
compact index under the gitignored `data/` directory only after verification
and leaves an existing export unchanged on failure. It does not fetch telemetry
files:

```bash
uv run python scripts/fetch_rcaeval_index.py
uv run python scripts/verify_public_dataset.py rcaeval-index data/rcaeval/cases.json --json
```

The report checks all 735 unique indexed cases and separates paired from one-sided cases. It does not download or inspect full metrics, logs, or trace archives.

## Focused tests

```bash
uv run pytest --no-cov tests/test_public_dataset_lane_qualification.py tests/test_fetch_rcaeval_index.py
```

The fixture tests are synthetic structural checks. Only verification against the exact pinned local artifacts reproduces the observed dataset counts; neither result is replay or production evidence.
