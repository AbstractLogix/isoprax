# IsoPrax Reference Implementation

Licensed under [Apache-2.0](LICENSE). See [CONTRIBUTING.md](CONTRIBUTING.md)
and [AGENTS.md](AGENTS.md) before contributing.

## Research mission

IsoPrax is an open research and reference framework for measurement validity,
calibration, outcome semantics, and valid operations on predictions and other
evidence. Its central question is: **What does each result measure, and which
operations on those results does the evidence support?**

Calibration for each predictor does not prove that the predictors refer to the
same event or support the same operation. IsoPrax studies these limits with
explicit outcome definitions, reproducible evidence, and bounded claims. It
does not choose beliefs, plans, or actions. See the
[research map](docs/research/README.md) for the current scope and research path.

## Current reference implementation

This repository contains the runnable Stage 0 reference implementation of the
authoritative IsoPrax v0.3 POC, plus Stage 1 public-data evidence and a bounded
Stage 2 deterministic-replay feasibility reducer. It demonstrates shared
event, signal, knowledge-base, feedback, calibration, and commensurability
mechanics for the Change and Operational families.

The repository also includes the bounded JEPA unified-predictor reference slice in
[`specs/036-jepa-unified-predictor/`](specs/036-jepa-unified-predictor/). It uses a
deterministic offline latent backend to emit both existing family Signal types from
one shared model identity; it is research PoC evidence, not an efficacy claim.

An optional EB-JEPA-style PyTorch backend is available through the `gpu` extra. It
supports explicit CPU/CUDA execution, reports the actual runtime device, and fails
closed when the installed wheel lacks the host GPU architecture. Install a
host-appropriate PyTorch build before using it; the base package remains usable
without PyTorch. The accompanying efficacy evaluator requires disjoint held-out
labeled data, a named baseline, frozen per-family thresholds, a validated completed
training report, canonical run configuration, and a digest-backed independently
verified provenance artifact. Claimable profiles preserve the 800/50/50 per-family
evidence floor. GPU execution or synthetic smoke tests cannot produce an efficacy
claim.

This backend was tested locally on an NVIDIA GeForce RTX 5070 (`sm_120`) using
PyTorch 2.14.0+cu130 with CUDA available; the CUDA smoke test passed. That runtime
validation establishes GPU execution only, not predictive efficacy.

The implementation declares **Cross-Family Conformance (Structural)** only.
Its baseline Outcome Definitions are deliberately non-commensurable, so it
withholds pooled scores and makes no Semantic or Full Conformance claim.

## Where the specification and POC are

- **Stage 0 feature spec (in this repo):**
  `specs/001-cross-family-kernel/spec.md`
- **Stage 1 admission extension spec (in this repo):**
  `specs/002-stage1-corpus-admission/spec.md`
- **Authoritative IsoPrax v0.3 POC reference:**
  Vendored at [`docs/isoprax-v0.3-poc.md`](docs/isoprax-v0.3-poc.md), with
  source provenance recorded in
  [`docs/isoprax-v0.3-poc-provenance.md`](docs/isoprax-v0.3-poc-provenance.md).
  Normative implementation citations are checked against that document.

In this repository, the runnable POC-aligned implementation is the code under
`isoprax/` plus `examples/demo_cross_family.py` and
`tests/test_conformance.py`.

## Why Stage 1 matters

Stage 1 is one evidence-quality lane in the wider research program. It enforces
admission-before-acquisition checks that make public corpus work inspectable:

- lineage completeness from change → deployment → observation,
- prediction-time leakage rejection,
- single-system corpus boundaries with cross-system pooling rejected,
- no private third-party production data or privileged telemetry requirements,
- deterministic reporting that keeps admission as evidence infrastructure only.

These checks support measurement and reproducibility research. They do not make
separate outcome definitions equivalent or establish model efficacy.

## What this proves

Running `examples/demo_cross_family.py` demonstrates, on synthetic data:

1. **Cross-Family Conformance (spec §3.3):** both families emit `Signal`
  objects through one interface and persist through one `KnowledgeBase`.
2. **Calibration keystone (spec §5.3):** both families' raw heuristic scores
  can be calibrated through the same mechanism; diagnostics include ECE,
  Brier score, reliability bins, and sample size.
3. **Commensurability keystone (spec §5.6):** calibrated probabilities are
  still not jointly comparable when Outcome Definitions differ in event,
  observation process, window, or thresholds.
4. **Evaluation discipline (spec §8):** time-sliced train/test handling and
  paired score-error comparison utilities are exercised in the demo flow.

The result is intentionally narrow: a reproducible structural contract proof
that rejects overclaiming.

## Run

The operational development environment targets maintained Python 3.12–3.15
(default pin: CPython 3.15.3; hosted platform gates remain required). This does not
change the original flagship research environment or results. The immutable
flagship archive and its original test suite are verified separately under
the patched operational interpreter; this is a replay, not exact historical
environment reproduction or independent scientific replication. See
[Feature 048](specs/048-operational-security-archive/spec.md) and
[archive record](docs/research/archives/flagship-2026-12-21.json).

For the native live evidence drift guard (including Windows):

```sh
uv run --locked python -m scripts.replay_flagship_archive --live-only
```

For the combined live guard and required historical replay, use a POSIX
checkout and interpreter (Linux, including WSL; full Git history and
byte-exact LF checkout for frozen files):

```sh
uv run --locked python -m scripts.replay_flagship_archive
```

The unchanged historical verifier uses POSIX path strings in its pinned
manifest; native Windows replay fails closed rather than rewriting that
contract. A successful native Windows live guard or operational test run
does **not** establish historical replay. Run the combined command separately
from a full-history Linux/WSL checkout with the current operational dependencies
(`uv sync --locked --group dev`). Required Ubuntu CI executes the original
historical verifier and all eight historical tests; Windows CI checks the
native live guard, mutation tests, and explicit rejection of native replay.

The old flagship replication commands in the unchanged
[historical replication notes](docs/research/flagship-replication-2026-10-10.md)
refer to the immutable PR #56 snapshot, not the current root checkout. Use the
wrapper above for patched-environment replay; if an exact historical replay
is needed, use a separate pinned checkout and reviewed isolated environment.
Do not run the historical integrity command directly against the operational
lock or install the known-vulnerable archived dependencies as your live
environment. The wrapper also checks all live frozen source/result hashes,
allowing only the operational dependency files to change.

```sh
make sync
make test
make demo
make hooks
```

Run `make help` to list quick developer actions. `make check` runs lint,
format verification, the coverage-enforced test suite, and the demo.

## Guardrails

- `AGENTS.md` makes the POC and its evidence boundaries authoritative.
- Spec Kit artifacts under `specs/` record intent, implementation planning,
  tasks, and convergence evidence.
- Pre-commit blocks malformed source, merge conflicts, oversized additions,
  private keys, lint/format drift, and runs contract tests before push.
- The project is offline by default; remote adapters and automatic remediation
  are outside this Stage 0 reference scope.

## What this is not

- Not a real-world performance claim: Stage 0 evidence is synthetic and
  structural.
- Not a Semantic cross-family claim: commensurability must be satisfied first;
  calibration alone cannot bridge non-commensurable definitions.
- Not Full Conformance: the repository still withholds Semantic and Full
  Conformance claims; Stage 2 feasibility does not substitute for corpus and
  evaluation evidence.

## Existing evaluation roadmap

The existing Stage 1 and Stage 2 work remains part of the research program.
See the [research map](docs/research/README.md) for the broader questions and
their evidence status.

1. Repeat one frozen lane before selecting a scalar outcome threshold.
2. Run a predeclared 30-50 revision pilot with repeated lanes and both outcome
   classes.
3. Publish a bootstrapped outcome-yield estimate with its implied corpus size.
4. Build the 800-row-per-family predeclared corpus with 50 outcomes of each
   class.
5. Run Stage 2 corpus evaluation with non-degenerate per-family scores.
6. Evaluate public VCS/CI and operational telemetry adapters when they support
   a predeclared measurement question and retain source-specific outcomes.

These gates remain evidence work: passing them does not by itself establish
Semantic or Full Conformance.

## Stage 1 status (admission extension)

This repository includes a Stage 1 admission-gate module
(`isoprax/admission.py`), per-family evaluation, and a reproducible public-data
run over ApacheJIT Apache Ignite and Google Cluster Trace v1. The generated
aggregate evidence is checked in at
[`docs/stage1/stage1-public-validation.json`](docs/stage1/stage1-public-validation.json),
with the frozen inputs and rerun command documented in
[`specs/016-stage1-public-validation/quickstart.md`](specs/016-stage1-public-validation/quickstart.md).

The completed run passes admission for both single-system families and records
calibrated per-family gate results. Apache Ignite reports 1,750 calibration-gate
events with ECE 0.0443 and AUC 0.8434; Google Trace reports 556 events with ECE
0.0429 and AUC 0.7522. These are scoped evaluation diagnostics, not a pooled
metric or a cross-family efficacy claim.

Passing Stage 1 admission gates is **not** a conformance-class upgrade by
itself; it is evidence infrastructure only.

Stage 1 freezes split boundaries and change-group isolation, and the completed
public-data run records the calibration procedure and source identities. It
does not claim to capture adaptive model-retraining policy, model-version
lineage, or interpretation-stability evidence. Any future real-data
evaluation that adapts models over time must record those policies and versions
explicitly; adaptation and interpretability evidence do not establish outcome
commensurability.

The deterministic evidence-reporting module (`isoprax/evidence_reporting.py`)
can publish a bounded summary of assembled corpus, replay-capture, and
admission evidence. Its reports expose only safe identifiers, hashes, counts,
gate summaries, and explicit unavailable evidence; they do not expose replay
payloads or upgrade an admission result to Semantic or Full Conformance.

### Stage 2 status (replay feasibility)

`isoprax/stage2_feasibility.py` provides the next evidence gate. It validates a
predeclared pilot profile, normalizes every selected revision into one terminal
record, preserves censored and blocked-before-compilation outcomes, compares
repeat runs, and emits only `feasible`, `inconclusive`, or `blocked`.

Stage 2 feasibility is not a Semantic result. The reducer does not acquire a
full corpus, publish pooled cross-family metrics, or claim model efficacy. A
future corpus/evaluation stage must consume a feasible pilot and independently
establish those claims.

The pilot tooling also reports a deterministic bootstrap estimate of usable
positive/negative outcome yield and an implied planning size. The current
whoami measurements have no positive events, so the report publishes no finite
corpus-size estimate and remains unsuitable for corpus evaluation.

The feasibility acquisition target is at least five positive and five negative
events; the later evidence-scale corpus target is 800 test rows with 50 of
each class per family.

The injected end-to-end path is exercised by
`tests/test_stage2_pilot_integration.py`. It runs synthetic build qualification,
injected-runner evidence, replay capture, and feasibility reporting. This
verifies pipeline wiring only; the reference module does not launch a container
engine, and a real feasibility result still requires a public project adapter
and a predeclared pilot run.

The first bounded public pilot is recorded under `docs/stage2/` for
`traefik/whoami`: three immutable revisions were built locally and each was
observed with a 60-second, 120-request `/bench` workload. The checked-in
report is intentionally `inconclusive` until a Sigstore DSSE bundle with a
verified Rekor inclusion proof is supplied. All three observed outcomes were
negative, so even an anchored report would be replay-feasibility evidence
only; it would not establish positive-event yield, model efficacy, Semantic
conformance, or full-corpus adequacy. Its yield estimate is explicitly
`no_positive_events` with no finite implied corpus size.

Regenerate the report from the committed measurements with:

```bash
uv run python scripts/run_stage2_whoami_pilot.py \
  --output docs/stage2/whoami-pilot-report-v2.json
```

Pass `--attestation-bundle`, `--attestation-identity`, and
`--attestation-issuer` to enable the independently verified anchor path.

### Stage 2 corpus evaluation gate

The next reducer is `isoprax/stage2_corpus_evaluation.py`. It admits only a
predeclared corpus with complete replay lineage, usable positive and negative
label yield, time-safe rows, and non-degenerate per-family scores. Calibration
alone is insufficient: constant-score predictors remain inconclusive. Change
and Operational evaluation stays separate, and pooled/Semantic claims remain
withheld.

The production corpus defaults require 800 labeled test rows per family,
including at least 50 positive and 50 negative outcomes, with maximum ECE
`0.05`. Smaller values are permitted only when explicitly declared by a
structural smoke test; they are not evidence-scale defaults.

### Dataset examples and validation

The repository now presents multiple evidence-bounded examples under one
contract: each has its own provenance, schema, outcome semantics, and local
verification path. They are complementary validation cases, not a common
benchmark or a claim that their labels can be pooled. The overview and
implementation boundaries are in
[`specs/039-public-dataset-validation/spec.md`](specs/039-public-dataset-validation/spec.md);
candidate-screening decisions are in
[`examples/public-datasets/decision-ledger.json`](examples/public-datasets/decision-ledger.json).

| Example | What it exercises | Provenance and details |
|---|---|---|
| AI4I 2020 | Synthetic process-cycle snapshot; composite machine-failure and five mode labels, including label-semantics discrepancies | [Manifest](examples/ai4i2020/manifest.json), [example notes](examples/ai4i2020/README.md), [Feature 038 quickstart](specs/038-ai4i-structural-fixture/quickstart.md) |
| ApacheJIT | Repository-derived bug-inducing commit labels and project distribution; these are not runtime-failure labels | [Manifest](examples/apachejit/manifest.json), [Feature 039 quickstart](specs/039-public-dataset-validation/quickstart.md#apachejit) |
| NASA C-MAPSS | Simulated run-to-failure trajectories, held-out units, and remaining-useful-life alignment | [Manifest](examples/cmapss/manifest.json), [Feature 039 quickstart](specs/039-public-dataset-validation/quickstart.md#nasa-c-mapss) |
| MetroPT-3 | Compressor observations with externally reported air-leak intervals; observations outside anchors remain censored | [Manifest](examples/metropt3/manifest.json), [intervals](examples/metropt3/failure_intervals.json), [Feature 039 quickstart](specs/039-public-dataset-validation/quickstart.md#metropt-3) |

The verifiers accept local files only; the repository does not download or
vendor these datasets. Example commands:

```bash
uv run python scripts/verify_ai4i2020.py /path/to/ai4i2020.csv
uv run python scripts/verify_public_dataset.py apachejit /path/to/apachejit_total.csv --json
uv run python scripts/verify_public_dataset.py cmapss --dataset FD001 \
  --train /path/to/train_FD001.txt --test /path/to/test_FD001.txt \
  --rul /path/to/RUL_FD001.txt --json
uv run python scripts/verify_public_dataset.py metropt3 /path/to/MetroPT3.csv \
  --intervals examples/metropt3/failure_intervals.json --json
```

These checks establish only the declared artifact identity, structure, label
semantics, and anchor coverage. AI4I is synthetic; C-MAPSS is simulated;
ApacheJIT labels are repository-derived; and MetroPT-3 labels depend on
external anchors. Their outcome definitions remain distinct and
non-poolable. None of these examples establishes predictive efficacy,
production performance, Semantic Conformance, or Full Conformance.

For a local visual review of all four examples, run `make workbench`. It opens
an optional loopback-only UI with verifier-backed, dataset-specific charts and
a separate Repository Review page for an explicitly triggered coverage gate
and a bounded Graphify neighborhood. Missing or stale artifacts stay visibly
unknown; the UI does not fetch or upload dataset files. See the
[Feature 040 spec and quickstart](specs/040-evidence-workbench/quickstart.md)
for the workflow and its evidence limits.

### Research notebooks

For portable notebook-based review, run `make notebooks`. It launches JupyterLab
from the lockfile in an isolated environment, leaving the shared project `.venv`
unchanged. Alongside outcome commensurability, the four dataset notebooks now
provide verified label/sensor audits and fixed, dataset-local baselines where
labels support them: AI4I, ApacheJIT, and each C-MAPSS subset. MetroPT-3 remains
descriptive because its external failure anchors do not label the rest of the
stream. They use local dataset files only; set `ISOPRAX_DATA_DIR` to use a data
folder outside the checkout. Run `make notebook-check` to execute them headlessly
without saving outputs. Setup, expected filenames, methodology, and evidence
boundaries are documented in the
[notebooks guide](notebooks/README.md).

### Stage 1 independence constraints

- No private third-party production data is required by the admission layer.
- Cross-system pooling is rejected for a single admitted corpus.
- Release-scope and threshold-freeze metadata are required in admission
  manifests.
