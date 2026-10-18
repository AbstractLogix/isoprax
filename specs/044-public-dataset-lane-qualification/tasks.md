# Tasks: Public Dataset Lane Qualification

**Input**: Design documents from `/specs/044-public-dataset-lane-qualification/`

**Prerequisites**: `plan.md`, `spec.md`, `research.md`, `data-model.md`, `contracts/verification-report.md`, `quickstart.md`

**Tests**: Included because the user requested testing; synthetic fixtures remain structural checks, with exact artifact verification performed separately against local files.

## Phase 1: Setup

No project initialization is needed; Python packaging, pytest, offline CLI, and shared hash helpers already exist.

## Phase 2: Foundational

No shared infrastructure change is required. Both stories can use the existing explicit-path CLI and `sha256_path` helper.

---

## Phase 3: User Story 1 - Inspect commit-to-CI outcomes (Priority: P1)

**Goal**: Verify the exact GADFPD artifact and account for source-specific run outcomes without collapsing runs to commits.

**Independent Test**: A synthetic small CSV exercises parsing and failure paths; the pinned local artifact reproduces expected identity, row count, and label totals.

### Tests for User Story 1

- [x] T001 [US1] Add GADFPD success, attribution, multi-run, malformed-header, wrong-digest, and unclassified-row tests in `tests/test_public_dataset_lane_qualification.py`.

### Implementation for User Story 1

- [x] T002 [P] [US1] Implement streaming CSV identity, run-ID and commit-to-run accounting, native categories, and explicit binary-candidate counts while excluding row-level personal fields from reports in `isoprax/gadfpd.py`.
- [x] T003 [US1] Add `gadfpd` command dispatch and JSON/text report output in `scripts/verify_public_dataset.py`.
- [x] T004 [US1] Pin source URL, version, license, file name, size, digest, and evidence limits in `examples/gadfpd/manifest.json`.
- [x] T005 [US1] Add GitHub Actions and Travis CI `OutcomeDefinition` factories with their native events and windows in `isoprax/gadfpd.py`.

**Checkpoint**: Focused GADFPD tests pass; exact local artifact verification accounts for all rows and preserves run-level outcomes.

---

## Phase 4: User Story 2 - Inspect fault-injection telemetry labels (Priority: P1)

**Goal**: Verify the complete RCAEval case index while treating pre-injection data only as within-case baseline.

**Independent Test**: A synthetic JSON index exercises paired, one-sided, duplicate, missing-field, and invalid-count cases; the complete local index reproduces 735 unique cases and timestep totals.

### Tests for User Story 2

- [x] T006 [US2] Add RCAEval paired, baseline-only, fault-only, duplicate-case, invalid-count, and independent-control-boundary tests in `tests/test_public_dataset_lane_qualification.py`.

### Implementation for User Story 2

- [x] T007 [P] [US2] Implement offline JSON case-index validation, sorted per-case annotation and slice summaries, coverage groups, and injected-fault outcome definition in `isoprax/rcaeval.py`.
- [x] T008 [US2] Add `rcaeval-index` command dispatch and JSON/text report output in `scripts/verify_public_dataset.py`.
- [x] T009 [US2] Pin the RCAEval source, index scope, expected case count, and no-independent-healthy-case limitation in `examples/rcaeval/manifest.json`.

**Checkpoint**: Focused RCAEval tests pass; case counts distinguish paired from one-sided data and do not claim independent healthy cases.

---

## Phase 5: User Story 3 - Preserve family and lineage boundaries (Priority: P1)

**Goal**: Keep source outcome definitions non-poolable and make the shared-observation/replay gap explicit.

**Independent Test**: The three outcome definitions produce denied Change-to-Operational pooling; manifests and decision ledger state that no commit-to-deployment-to-operational join exists.

### Tests for User Story 3

- [x] T010 [US3] Assert cross-family pooling is denied and the two manifests and decision-ledger entry preserve the lineage and claim limits in `tests/test_public_dataset_lane_qualification.py`.

### Implementation for User Story 3

- [x] T011 [US3] Add both datasets as non-admitted qualification candidates with distinct outcome semantics and explicit replay limits in `examples/public-datasets/decision-ledger.json`.
- [x] T012 [US3] Ensure report diagnostics state the missing shared lineage and disallow calibration-harm, efficacy, Semantic, and Full claims in `isoprax/gadfpd.py` and `isoprax/rcaeval.py`.
- [x] T013 [US3] Document explicit local artifact acquisition and both offline commands in `specs/044-public-dataset-lane-qualification/quickstart.md`.

**Checkpoint**: Cross-family pooling denial and shared-lineage absence are covered in tests and artifact reports.

---

## Phase 6: Polish & Cross-Cutting Concerns

- [x] T014 [P] Validate feature task/spec traceability and source-specific claims in `specs/044-public-dataset-lane-qualification/`.
- [x] T015 Run focused pytest, both CLI verifiers against the acquired exact artifacts, lint, and applicable coverage checks for `tests/test_public_dataset_lane_qualification.py` and `isoprax/`.
- [x] T016 Record obtained artifact verification results and remaining evidence limits in `specs/044-public-dataset-lane-qualification/research.md` and update completion checkboxes in `specs/044-public-dataset-lane-qualification/tasks.md`.

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: Existing repository setup is sufficient; no task is required.
- **Foundational (Phase 2)**: Existing CLI, hash helper, and commensurability implementation are sufficient; no task is required.
- **User Stories**: US1 and US2 can proceed independently; US3 depends on outcome definitions from both.
- **Polish**: Depends on all three user stories.

### User Story Dependencies

- **User Story 1 (P1)**: Independent; GADFPD tests precede its verifier and CLI integration.
- **User Story 2 (P1)**: Independent; RCAEval tests precede its verifier and CLI integration.
- **User Story 3 (P1)**: Depends on US1 and US2 outcome definitions; updates admission and lineage reporting.

### Parallel Opportunities

- T001 and T006 edit the same test file and should be done sequentially by one implementer.
- US1 and US2 can be implemented in parallel after their test scaffolds, provided shared CLI edits are serialized.
- T010 can be written independently after the outcome factory API is fixed.

## Implementation Strategy

Deliver US1 and US2 as independent, offline-verifiable lanes, then finish the cross-family pooling/lineage assertions. Do not admit either dataset to replay evaluation. Run focused tests first, then repository lint and coverage checks needed to validate new production modules.

## Phase 7: Convergence

- [x] T017 Make GitHub Actions binary-candidate classification honor nonterminal lifecycle statuses and add a contradictory status/conclusion regression case per FR-004 (partial).
- [x] T018 Add an explicit RCAEval case-index fetch/export command for gitignored `data/`, enforce the manifest's canonical row digest before atomic replacement, and test supported page parameters, normalization, and preservation of existing output on digest rejection per FR-012.
