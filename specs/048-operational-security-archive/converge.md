# Feature 048 convergence — 2026-12-24

**Status:** drafted; local validation complete within the limits below. Do not merge until independent provenance/compatibility review and hosted matrix results.

## Verified contracts

- Historical archive uses the full PR #56 merge commit `e4460b77c24388163734f64b9f93b03a68c0c507`, unchanged old manifest, 20 source hashes, and three selected result sections. Original lock is 1,054,586 raw bytes, SHA-256 `9b2fe76cd8827b7143e81d18af9551761f8ad346e677606806b496b17af5d2bd`. It remains at the immutable Git blob identified by the archive manifest, rather than a duplicate raw file exceeding the 1024 KiB pre-commit limit. The original runner, its eight tests, claims, research files and historical evidence have not changed. Checked all 20 live manifest paths: only operational `pyproject.toml` and `uv.lock` differ.
- Archive checkout runs the old verifier and all eight old tests using the current interpreter/dependencies, and fails on wrong identity, missing/tampered archive metadata or altered bytes. Python imports must resolve inside the archive. This is deterministic replay under the patched environment, not proof of original environment execution or independent scientific replication. Operational tests invoke that required archived test lane without including historical code in live coverage.
- Current Python default pin: CPython 3.15.3. Supported range: >=3.12,<3.16; 3.10 is EOL and forced vulnerable branches, 3.11 retained older scientific resolution branches (including NumPy and SciPy). Latest compatible stable wheels used where necessary: scikit-learn 1.10.0, PyArrow 26.0.1, PyYAML 6.0.5, Pydantic 2.14.4/core 2.50.5, cryptography 51.0.1, MarkupSafe 3.0.4, pywinpty 3.1.2, setproctitle 1.3.8. pip-api 0.0.35 replaces 0.0.34 because old vendored code imports removed `sre_constants` on CPython 3.15. No source-build or advisory override was used to force new Python support.
- Locked exact all-extras binary wheel dry runs succeeded on Linux 3.12, 3.13, 3.14; Windows 3.12 and 3.15. Actual Linux CPython 3.15.3 full-extras installation succeeded without binary source builds. Torch 2.16.0+cu132 imports on Linux; CUDA hardware was not available. Upstream CPU and CUDA 13.2 Windows and Linux cp315 wheels exist; actual Windows/GPU runtime remains unverified.
- Original workbench AppTest form cases failed identically on the old #57 head (3.12, its same Streamlit 1.69.0). According to [Streamlit's forms documentation](https://docs.streamlit.io/develop/concepts/architecture/forms) and [AppTest API](https://docs.streamlit.io/develop/api-reference/app-testing/st.testing.v1.apptest), widgets in a form are staged and values sent in a single submit. The test now stages values, asserts no verification before submit, then submits once and retains original exact path and diagnostic assertions. No UI/application behavior changed; all 17 workbench tests passed. Added hosted workbench test job so optional extras are no longer omitted.
- CI selects the explicit supported matrix despite the default pin. Operational rules supersede the old runtime target in Feature 043 and notebook matrix in Feature 041; the historical specifications and evidence are untouched.

## Local verification

| Check | Result |
|---|---|
| CPython 3.15.3 all-extras installation and package imports | Passed, including Torch CPU; no GPU hardware |
| CPython 3.15.3 full operational suite | 647 passed, 2 skipped; 98.06% branch coverage |
| Every production module ≥95% branch-aware coverage | Passed |
| Diff coverage gate | Passed; no changed production lines in coverage report |
| Original historical verifier + historical tamper suite | PASS; 8/8 on 3.15.3 and 3.12.16 |
| Python 3.12.16 base/dev/notebooks/workbench binary install | Passed |
| Python 3.12.16 strict mypy | Passed, four source files |
| Python 3.12.16 focused archive, research and semantic type tests | 15 passed |
| Ruff lint and format | Passed |
| Operational lock check and synthetic structural-conformance demo | Passed |
| 3.15 notebook helper tests | 10 passed |
| 3.15 notebook cell smoke | All 5 notebooks executed in-process, required missing-data statuses verified, no saved outputs |
| Official Jupyter headless notebook checker | Blocked in cloud before execution: local interface discovery and ZeroMQ kernel transport denied by sandbox. Hosted notebook matrix required. |
| Fresh 3.15 all-extras pip-audit | 204 package records; one advisory remaining, Pillow CVE-2026-137940, no patched upstream version. Local unpublished IsoPrax distribution not auditable via PyPI. Exit 1, no suppression. |

The residual Pillow advisory is a moderate availability issue in ImageMath integer operations (see [upstream advisory](https://github.com/advisories/GHSA-rr9w-vmjp-9cg9)). A code search did not find direct ImageMath usage in IsoPrax; that does not establish transitively unreachable exploitation. Do not claim the full environment is vulnerability-free. Scope remains synthetic and deterministic; no new real-world, Semantic, or Full Conformance claims arise from these checks.

## Review blockers

- Hosted maintained-runtime test, workbench, and notebook matrix; GPU/device runtime verification where required.
- Separate provenance review of the archive/evidence boundary; no new result or original environment replay claim.
- Explicit review of the unresolved Pillow advisory/optional dependency exposure. No audit failure is waived.


## Independent review follow-up (December 24)

The first amended head `72d5daa60340162c5d9a64a9a2557bd9c6cf2cc6` passed both hosted CI runs, including all 12 matrix test, workbench and real headless notebook jobs (Ubuntu 3.12–3.15; Windows 3.12 and 3.15 notebook jobs). The semantic oracle was still running when checked. This is evidence for that exact head only.

- The archive lane by itself was insufficient to detect drift in the current checkout. Added a required independent live guard, validating the current original manifest/claim registry, all 18 non-environment manifest files, all three selected result pointers (original canonical JSON), and the two generated result/table files which the old live checker also compared. The operational environment files are the only allowed divergence among original manifest paths; unrelated source-result fields still lie outside the declared evidence scope. Negative tests exercise exact source/metadata/runner/test/output tampering, all three result sections, missing source, and approved separate environment bytes.
- Added explicit LF attributes for frozen paths and the original manifest, verified byte identity in a simulated `core.autocrlf=true` checkout. Archived evidence and original protocol/tests remain unchanged.
- The hosted matrix now runs the prior installed base/GPU audit even after independent test/coverage work (when dependency sync succeeded). A separate full-extras hashed export audit is required on default Python 3.15.3. It checks exact resolved packages with no dependency re-resolution and no vulnerability suppression, and returns nonzero on known advisories.
- Universal OSV surfaced nbconvert 7.17.1 (single unmarked lock entry) and [high CVE-2026-114140](https://github.com/advisories/GHSA-pjvx-prjx-h659), even though the PyPI pip-audit feed did not return it. Applied the minimal upstream-fixed release 7.17.2, retaining its existing dependency family (avoiding the broader 7.18 migration). Imports and lock checks pass under 3.12 and 3.15.
- Rescanned **209 distinct registry package/version pairs** in the universal lock via OSV, including every marker/version branch: only GHSA-rr9w-vmjp-9cg9 (Pillow 13.0.0, no fix). The independent hashed full-extras export pip-audit on 3.15 evaluated 203 applicable exact package records and found the same single Pillow CVE-2026-137940, returning exit 1; no suppression. OSV and PyPI advisory feeds have distinct coverage and update timing, so both results are reported.

Final local follow-up: 3.15.3 all-extras suite **660 passed, 2 skipped**, 98.06% branch coverage, every production module >=95%, diff gate passed, lint and format passed. Focused archive guard suite 19/19 (which runs the original historical suite internally). 3.12 focused guard/research/typing suite passed 26 tests before the final two generated-output negative cases; strict mypy passed and nbconvert 7.17.2 imported. All eight final binary-only resolutions (Linux and Windows, Python 3.12 through 3.15) succeeded. No historical evidence, input hashes, original tests or protocol were modified. Retain the draft until the updated hosted gates and the residual/security/provenance review are complete.

## Native Windows archive boundary amendment

The native Windows CPython 3.15.3 device test at `ed2178c27ce48ac47dc9af3e06e92254d83e1401` failed the original historical verifier's reviewed dependency-set comparison because two original `str(Path)` keys use backslashes natively, unlike the immutable POSIX manifest. This is a platform contract mismatch; no historical code, manifests, hashes, or results are rewritten. The native `--live-only` mode validates the current evidence and explicitly reports that historical replay did not run. Default historical replay rejects non-POSIX platforms. Required Ubuntu test jobs still run the unchanged verifier and all eight original tests; native Windows jobs run the independent drift/negative checks and the explicit fail-closed contract. A Windows operational test result is not a historical replay result; replay must occur in a separate full-history Linux/WSL checkout using patched dependencies. This is not a new scientific result or GPU validation claim.
