# Plan: operational security archive

1. Pin archive metadata to original merged PR #56 commit/tree, raw Git lock blob/hash and original manifest/registry hashes. Materialize in an owned temporary Git worktree (full history and no line-ending conversion).
2. Verify archived file bytes against the unchanged integrity manifest; run the unchanged integrity runner and historical tests in subprocesses with the current patched interpreter. Confirm imports resolve to the historical checkout, isolate coverage/environment variables and avoid installing historical vulnerable dependencies.
3. Route the old test module into the archive wrapper from operational tests; preserve its bytes. Add archive metadata, tamper and integration tests. Keep a separately named CI archive step and existing coverage gates.
4. Regenerate the current lock for Python >=3.12,<3.16, adjust minimum typing/Ruff and test/notebook matrices, choose default Python 3.15 if stable wheel availability is confirmed. Historical docs, historical Python metadata in notebooks, and scientific commitment hashes are not rewritten.
5. Run lock validation, fresh audits, lint/format, strict typing, focused archive tests, operational coverage, demo and notebook checks as available. State exact GPU/platform/runtime conditions not tested before review.

6. Independent review amendment: enforce the live evidence hash guard before archive replay, preserve original derivative output checks, pin LF conversion for those tracked evidence paths, and add a separate full-extras exported-lock audit plus a non-suppressing post-test matrix audit. Compare universal OSV package/version pairs as additional security evidence.

7. Separate native-platform live verification from the POSIX historical replay boundary. Keep Ubuntu mandatory replay; add native Windows 3.12/3.15 drift and fail-closed tests, and document the separate WSL/Linux checkout requirement.
