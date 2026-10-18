# Data Model: Public Dataset Lane Qualification

## Dataset artifact identity

| Field | GADFPD | RCAEval index |
|---|---|---|
| Canonical source | Mendeley dataset `mggwn7rj9f`, version 1 | Author-hosted Hugging Face RCAEval `cases` index |
| Local input | Exact CSV filename | Dataset-server JSON response for the `cases`/`train` view |
| Identity | Published byte size, SHA-256, header, row count | Source provenance: Hugging Face revision and upstream `cases.parquet` digest. Enforced local export identity: canonical row digest, expected 735 cases, unique case keys, and required field/count validation |
| Stored in repository | Manifest only | Manifest only |

## GADFPD row groups

- **GitHub Actions run**: non-empty `workflow_id` with no TravisTorrent archive marker; run-level record with native conclusion and commit SHA where present.
- **TravisTorrent build**: case-insensitive `author=archival@travistorrent.org` marker with no `workflow_id`; native Travis conclusion category.
- **Unclassified row**: neither marker is present, or both conflicting markers are present; remains excluded from platform and binary outcome summaries with a reason.
- **Outcome**: native source category; binary candidate only for GHA `success`/`failure` with empty or `completed` status and TravisTorrent `passed`/`failed`.
- **Commit association**: a run can refer to a commit; repeated/mixed runs remain multiple observations.

## RCAEval case

- **Identity**: unique case key.
- **Context**: system, fault type, root-cause service, injection timestamp/boundary.
- **Within-case baseline count**: source-defined normal timesteps strictly before `inject_time`.
- **Within-case fault count**: faulty timesteps at or after `inject_time`; baseline and fault counts sum to `n_timesteps`.
- **Coverage class**: paired, baseline-only, or fault-only; zero-sided cases do not become independent class-only runs.

## Lane qualification report

Each report carries dataset identifier, artifact identity, verified status, observed row/case counts, preserved native category counts, warnings/errors, and an explicit scope statement. The RCAEval report retains a sorted per-case label summary, without telemetry values. GADFPD reports omit row-level personal names/emails.
