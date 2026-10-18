# Feature Specification: Public Dataset Lane Qualification

**Feature Branch**: `044-public-dataset-lane-qualification`

**Created**: 2026-09-30

**Status**: Complete

**Input**: User description: Qualify the GitHub Actions/TravisTorrent and RCAEval datasets as separate Isoprax Change and Operational evidence lanes; test their label semantics, whether both classes are available, whether pooling is rejected, and whether they share the commit-to-deployment-to-operational observation lineage required by the project's replay thesis.

## User Scenarios & Testing

### User Story 1 - Inspect commit-to-CI outcomes (Priority: P1)

As a researcher, I need a reproducible summary of the pinned GitHub Actions/TravisTorrent artifact so I can see which records have attributable CI outcomes and which must remain unclassified.

**Why this priority**: The Change lane is only useful when a commit is linked to an identifiable CI execution and its native outcome semantics are preserved.

**Independent Test**: Supply the versioned CSV and receive a deterministic report after its published byte count, SHA-256, schema, row count, and platform-specific outcome fields have been checked.

**Acceptance Scenarios**:

1. **Given** the pinned dataset artifact, **When** it is verified, **Then** the report distinguishes workflow records, TravisTorrent records, and records whose source or outcome cannot be established from their fields. A non-empty `workflow_id` after trimming identifies GitHub Actions, the trimmed, case-insensitive `author=archival@travistorrent.org` marker identifies TravisTorrent, and rows containing both markers remain unclassified as conflicting.
2. **Given** successful, failed, skipped, canceled, errored, queued, or incomplete records, **When** labels are summarized, **Then** the report preserves those categories and does not turn missing or nonterminal outcomes into negatives. For GitHub Actions, a success/failure conclusion is a binary candidate only when `status` is empty or `completed`; any other non-empty status censors it even if the conclusion says success/failure.
3. **Given** multiple workflow records for one commit, **When** the report is assembled, **Then** it retains run-level counts and does not silently collapse them into a single commit label.

### User Story 2 - Inspect fault-injection telemetry labels (Priority: P1)

As a researcher, I need to know whether RCAEval contains independent healthy cases or only normal and faulty time slices within injected-fault cases.

**Why this priority**: A pre-injection baseline is not an independently observed healthy operational run; confusing these units would overstate the evidence.

**Independent Test**: Supply the compact author-hosted case-index response and receive deterministic case counts of normal and faulty timesteps, including one-sided cases.

**Acceptance Scenarios**:

1. **Given** the complete 735-case index, **When** it is verified, **Then** the report preserves each fault type, root-cause service, injection boundary, and supplied normal/faulty timestep counts. Per the source definition, normal timesteps precede `inject_time`, faulty timesteps include `inject_time` and later times, and the verifier checks that the counts sum to the case's total timesteps.
2. **Given** a case with no pre-injection or no post-injection timesteps, **When** cases eligible for within-case comparison are counted, **Then** that case is reported as one-sided and is not silently treated as a negative-only or positive-only independent run.
3. **Given** all index rows describe injected-fault cases, **When** the report describes label availability, **Then** it identifies pre-injection slices as within-case baselines and reports that no independent fault-free runs are present in the case index.
4. **Given** the source index view changes or cannot be fetched, **When** the explicit acquisition command runs, **Then** it rejects content whose normalized rows do not match the manifest digest and preserves any existing output artifact.

### User Story 3 - Preserve family and lineage boundaries (Priority: P1)

As an evaluator, I need the dataset-specific outcome definitions to remain distinct and the missing shared-observation link to be explicit, so I do not report pooled calibration or replay evidence that these datasets cannot support.

**Why this priority**: The pair joins different systems and outcome processes; using numeric labels or probabilities does not create a common event definition.

**Independent Test**: Compare the Change and Operational outcome definitions through the existing commensurability contract and verify that pooling is denied and shared deployment-observation lineage is absent.

**Acceptance Scenarios**:

1. **Given** GitHub Actions, Travis CI, and RCAEval outcome definitions, **When** commensurability is checked, **Then** platform-specific CI outcomes and injected-fault telemetry outcomes remain non-poolable.
2. **Given** the two source manifests, **When** shared lineage is reviewed, **Then** the report states that neither source pair supplies commit-to-deployment-to-operational-outcome linkage on the same system.
3. **Given** the qualification report, **When** it is read, **Then** it makes no claim that pooling measurably harms calibration, predicts production failures, or establishes Semantic/Full Conformance.

### Edge Cases

- A dataset record has a commit SHA and run ID but no platform-attribution field or native conclusion.
- A record has both the GitHub Actions workflow marker and the TravisTorrent archive marker.
- A workflow has a terminal lifecycle status but a skipped, canceled, startup-failure, or action-required conclusion.
- A GitHub Actions row has a queued or in-progress status paired with a success/failure conclusion.
- A commit has multiple CI runs or attempts with differing outcomes.
- A fault-injection case has no normal timesteps or no faulty timesteps.
- The compact RCAEval index is incomplete, duplicated, or changes its count fields or injection boundary.
- The current index view differs from the manifest's canonical row digest, or an acquisition failure occurs while a verified local export already exists.
- A file has the expected name but an unexpected hash, size, header, or label vocabulary.

## Requirements

### Functional Requirements

- **FR-001**: The system MUST identify each source by canonical record, version, license, artifact identity, and evidence boundary without storing raw third-party dataset files in the repository.
- **FR-002**: The system MUST verify the pinned GADFPD artifact's expected filename, size, SHA-256, schema, and observed row count before reporting its contents.
- **FR-003**: The system MUST classify a row with a non-empty `workflow_id` after trimming as GitHub Actions and a row whose trimmed, case-insensitive `author` equals `archival@travistorrent.org` as TravisTorrent. Rows with both markers or neither marker MUST remain unclassified with explicit reasons (`conflicting_source_identifiers` or `missing_source_identifier`); the report MUST retain source and unclassified counts.
- **FR-004**: The system MUST preserve native outcome categories and report only explicit success/failure or passed/failed classes as binary candidates. For GitHub Actions, success/failure is a binary candidate only when `status` is empty or `completed`; any other non-empty status MUST censor the row even when its conclusion says success/failure. Skipped, canceled, errored, startup-failure, action-required, nonterminal, and missing outcomes MUST remain separate or censored.
- **FR-005**: The system MUST preserve workflow-run identity and report repeated commit-to-run relationships without collapsing run outcomes into a single commit label.
- **FR-006**: The system MUST validate the compact RCAEval case index's complete case count, unique case identities, fault/root-cause fields, injection boundary, and per-case non-negative integer timestep counts. It MUST interpret `normal_timesteps` as the source-defined count strictly before `inject_time` and `faulty_timesteps` as the count at or after it; the two counts MUST equal `n_timesteps`.
- **FR-007**: The system MUST report cases with both pre- and post-injection data separately from one-sided cases and MUST describe pre-injection timesteps only as within-case baselines, not independent healthy runs.
- **FR-008**: The system MUST represent GitHub Actions, Travis CI, and RCAEval with distinct outcome definitions and MUST verify that Change-to-Operational pooling is denied by the existing commensurability contract.
- **FR-009**: The system MUST report the absence of shared commit-to-deployment-to-operational-observation lineage and MUST keep these datasets outside replay-derived corpus admission.
- **FR-010**: The system MUST make no empirical calibration-harm, predictive-efficacy, Semantic Conformance, or Full Conformance claim from this qualification.
- **FR-011**: Verification MUST be reproducible from explicitly supplied local artifacts and MUST NOT fetch datasets implicitly or require network access in the verifier or tests.
- **FR-012**: The project MUST provide an explicit acquisition command that fetches and normalizes only the RCAEval case index into the gitignored `data/` directory. The manifest's canonical rows SHA-256 MUST be the enforceable content pin: the command MUST reject content with a different digest and MUST preserve any existing output artifact when fetching or verification fails. A source revision recorded in the manifest is provenance; it MUST NOT be treated as proof that a dataset-viewer response came from that revision unless the source API confirms it.

### Key Entities

- **Dataset Artifact**: A versioned source file identified by its canonical source, license, size, digest, and evidence scope.
- **CI Run Record**: A workflow/build execution linked to a commit, with source-specific run identity and native terminal outcome.
- **RCAEval Case**: An injected-fault case with a system, fault, root-cause annotation, injection time, and normal/faulty telemetry counts.
- **Lane Qualification Report**: Deterministic source and label findings, excluded/unclassified counts, outcome definitions, and explicit claim limits.

## Success Criteria

### Measurable Outcomes

- **SC-001**: The pinned GADFPD version-1 file passes its published 194,638,363-byte and SHA-256 identity checks and its complete 303,079-row count is reproduced.
- **SC-002**: The report accounts for every GADFPD row in an attributable source/outcome group or an explicit unclassified group, with native outcome counts preserved.
- **SC-003**: The complete RCAEval case index yields 735 unique cases, reports paired and one-sided timestep coverage, and identifies that no independent fault-free cases appear in the index.
- **SC-004**: Both supported Change-to-Operational pairings (GitHub Actions/RCAEval and Travis CI/RCAEval) are rejected by the existing commensurability contract, while source-specific outcomes remain available for separate analysis.
- **SC-005**: The qualification is reproducible from local artifacts with no implicit data download, no vendored telemetry, and no unsupported performance or conformance claim.

## Assumptions

- GADFPD is pinned to Mendeley Data version 1; the combined release contains a sampled TravisTorrent slice and GitHub Actions data, not the complete historical TravisTorrent corpus.
- The compact RCAEval index is obtained from the author's Hugging Face dataset view; full metric/log/trace archives are not needed for this label-unit qualification. The dataset-viewer rows API has no revision selector, so its canonical row digest—not the revision query—is the enforceable content pin.
- The eligible RCAEval binary task is limited to pre-injection baseline versus at-or-after-injection fault telemetry at the timestep unit, with case-wise separation and explicit handling of one-sided cases.
- This feature qualifies public datasets and existing evidence boundaries; it does not select a predictive model, train or calibrate one, or replace the project's replay capture and corpus-admission requirements.
