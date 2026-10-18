# Offline Verifier Contract

## Inputs

- `gadfpd`: caller supplies the exact local `final_research_dataset_MASTER.csv` file.
- `rcaeval-index`: caller supplies the UTF-8 dataset-server response object from the author-hosted RCAEval source, with `dataset=phamquiluan/RCAEval`, `config=cases`, `split=train`, `num_rows_total`, and `rows`. Each row retains case identity, system, fault, root-cause service, injection boundary, and normal/faulty timestep counts; the declared total must match the row count.
- Neither verifier command accesses the network, follows a URL, or modifies its supplied artifact.

## Explicit acquisition command

The separate RCAEval acquisition command accesses the Hugging Face dataset-viewer rows API only when explicitly invoked. That API does not support a revision selector, so the manifest's canonical rows digest is the enforceable content pin. The command MUST reject a digest mismatch and MUST leave any existing output artifact unchanged unless the complete fetched index passes verification.

## Output

Both commands return a deterministic JSON report when `--json` is supplied:

- `dataset` or `dataset_id`, `verified`, artifact path and digest
- `observed` source/category counts and per-case RCAEval identity, fault, root-cause service, injection boundary, and slice counts
- `diagnostics` with explicit label scope and lineage limits
- `errors` and `warnings`

Exit status is zero only when all pinned identity and structural checks pass. The RCAEval verifier pins canonicalized index-row content as well as checking response source metadata and row count. Content that cannot be attributed remains explicitly unclassified. Invalid or missing required fields fail closed.

## Outcome definitions

- GitHub Actions: CI run conclusion, explicit `success` vs `failure`; nonbinary states remain separate.
- Travis CI: build conclusion, explicit `passed` vs `failed`; `errored` and `canceled` remain separate.
- RCAEval: telemetry timestep state before versus at/after an injected-fault boundary, compared only within a case.

Each definition is passed through `check_commensurable`; Change-to-Operational pooling must be denied. These definitions do not encode a shared observation process or a commit-to-deployment link.
