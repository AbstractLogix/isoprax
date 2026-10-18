# Implementation Plan: Public Dataset Lane Qualification

**Branch**: `044-public-dataset-lane-qualification` | **Date**: 2026-09-30 | **Spec**: [spec.md](spec.md)

**Input**: `/specs/044-public-dataset-lane-qualification/spec.md`

## Summary

Add offline, dataset-specific verifiers for the pinned GADFPD CSV and compact RCAEval case-index JSON export. Provide an explicit acquisition command for the small RCAEval index in ignored local storage; keep verification and tests offline. Preserve each source's native labels and identities, expose outcome definitions for the existing commensurability check, and document why the pair cannot support pooled Change-to-Operational scoring or shared-observation replay claims.

## Technical Context

**Language/Version**: Python 3.10+

**Primary Dependencies**: Standard library and existing Isoprax commensurability/public-dataset helpers

**Storage**: Explicit local source artifacts; no vendored dataset payloads

**Testing**: pytest focused on identity checks, parsing, label accounting, and non-pooling

**Target Platform**: Offline local CLI on supported Python platforms

**Project Type**: Python library and command-line verifier

**Performance Goals**: Stream the 194 MB CSV; process the 735-row case index directly

**Constraints**: No implicit network access, new runtime dependencies, source/label inference for unclassified rows, or raw row PII in reports

**Scale/Scope**: Two data-specific verifiers, three outcome definitions, manifests, ledger entry, and focused tests

## Constitution Check

- **Evidence boundaries**: PASS. CI outcomes, injected-fault telemetry slices, and replay outcomes remain distinct.
- **No unsupported conformance/effectiveness claims**: PASS. Qualification reports source/label facts only.
- **Smallest safe change**: PASS. Extend the existing CLI and hash helper; add no generic adapter or dependency.
- **Reproducibility**: PASS. Commands accept explicit local files, verify identity, and do not download data.
- **Data handling**: PASS. Raw third-party artifacts and telemetry remain outside Git.

## Project Structure

```text
specs/044-public-dataset-lane-qualification/
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/verification-report.md
└── tasks.md
isoprax/
├── gadfpd.py
├── rcaeval.py
└── public_dataset.py                 # existing SHA-256 helper
scripts/
├── fetch_rcaeval_index.py
└── verify_public_dataset.py          # existing CLI, extended with two commands
examples/
├── gadfpd/manifest.json
├── rcaeval/manifest.json
└── public-datasets/decision-ledger.json
tests/
├── test_fetch_rcaeval_index.py
└── test_public_dataset_lane_qualification.py
```

**Structure Decision**: Follow the existing single-project layout and public-dataset verifier pattern. Keep source-specific parsing and outcome definitions in separate modules; share only CLI dispatch and existing hash utilities.

## Complexity Tracking

No constitution violations identified.
