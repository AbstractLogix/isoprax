# Feature 048: Operational security environment and immutable flagship archive

**Created**: 2026-12-24
**Status**: Draft implementation and review
**Scope**: Security-maintained developer/research tooling, not a new scientific result.

## Requirements

- **FR-001**: The historical flagship evidence remains byte-identical to the reviewed main snapshot e4460b77c24388163734f64b9f93b03a68c0c507. Its original integrity lock, claim registry, source code, protocol, tests, and historic dependency files remain authoritative for the historical result.
- **FR-002**: The root dependency lock is an operational environment. A separate full-history detached archive verification must resolve the exact pinned commit, compare archive metadata and bytes, verify the original pinned file hashes, then run the unchanged historical verifier and all its tamper tests. Never rewrite old hashes or silently treat current dependencies as original inputs.
- **FR-003**: Maintain the original evidence test as a required check rather than ignoring failures: the current test suite routes it through the isolated archive and tests the archive boundary. No archive coverage is included in current production-code coverage.
- **FR-004**: Drop EOL Python 3.10 and the older 3.11 scientific dependency resolution branch. Support Python 3.12 through 3.15, subject to a successful stable wheel resolution and CI verification, with 3.15 the preferred current interpreter. Retain ordinary base/GPU/notebook/workbench extras; do not suppress security audits.
- **FR-005**: Document all-extras residual vulnerabilities and distinguish deterministic replay under patched dependencies from exact historical environment replay. No new claims of independent replication, GPU efficacy, or security-complete status.

- **FR-006**: In addition to the immutable replay, separately check the current checkout's original manifest, claim registry, all 18 non-environment pinned files, all three selected result sections and both previously check-compared generated outputs against original identities. Only the reviewed operational `pyproject.toml` and `uv.lock` may diverge among the manifest's file pins. Retain selected-section scope rather than treating unrelated source JSON fields as evidence. Ensure byte-exact checkout line endings for frozen paths.
- **FR-007**: Preserve nonzero dependency-audit gates without suppressions. The full-extras exported-lock audit runs independently; the matrix environment audit follows structural/lint/test/coverage checks rather than preventing them from running. Resolve patched advisories before publication and separately document the unavoidable residual risk.

- **FR-008**: Native Windows runs the live evidence guard and explicit fail-closed replay boundary. The unchanged historical runner requires POSIX path semantics. Execute its complete required verifier and eight original tests in a separate POSIX environment (Linux/WSL or Ubuntu CI), never normalize or monkeypatch frozen code or imply that native live guard success constitutes archive replay.

## Acceptance

1. Current lock differs, historic lock hashes match; the archive verifier fails for tampered or missing metadata or source bytes.
2. Full operational test suite retains >=95% branch coverage; the separate archived verifier and its original 8 tests pass, including mutation rejection.
3. Test and notebook CI cover maintained Python versions, strict typing remains enabled at minimum version, and current dependency audit runs without suppression.
4. Original scientific records and all previously hashed non-environment files remain untouched.
5. Runtime/typing/notebook support amendments supersede Feature 041 SC-005 and Feature 043's historical Python 3.10 target for the operational environment only.
6. Independent live drift tests reject changed manifest/registry, manuscript, scientific source, verifier, test, generated outputs, each used result section and missing files, while allowing separate operational dependency bytes and unrelated result fields.
7. Full-extras exported-lock audit and universal package/version evidence are disclosed individually; neither a passing narrower audit nor a failed all-extras audit is concealed by matrix test results.

8. Native Windows live guard and tamper tests pass; native default archive replay rejects with a clear POSIX requirement. The unchanged historical suite passes on required Ubuntu CI.
