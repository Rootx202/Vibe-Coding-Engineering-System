---
name: data-engineering
description: Builds validated ETL/ELT pipelines with schema contracts and idempotent backfills. Don't use for single REST CRUD endpoints.
---

# data-engineering

**Domain:** Security, Quality & Reliability

## Scope & Responsibility
Builds validated ETL/ELT pipelines with schema contracts and idempotent backfills. Don't use for single REST CRUD endpoints.

## Required Inputs
- Pipeline scripts / data schemas

## Workflow Steps
1. Validate input/output schemas and nullability.
2. Make pipeline stages idempotent and resumable.
3. Track lineage, freshness, and anomaly checks.
4. Separate raw, curated, and serving layers.

## Verification Mechanism
- Execute the matching check tier via `python3 engine/cli.py check --tier <fast|targeted|full|security|release>`.
- Read detailed checklist only when needed: `references/checklist.md`.

## Success & Failure Conditions
- **Passed:** Evidence confirms checks completed with zero blocking defects.
- **Failed / Blocked:** Unresolved critical/high defect, syntax error, or policy block.
- **Not Tested / Not Applicable:** State explicitly when a tool or target is absent; never fake a pass.

## Permission Boundaries
Never overwrite raw source datasets destructively.

## Related Skills (Invoke Only When Needed)
- `database-engineering`
- `privacy-data-protection`
