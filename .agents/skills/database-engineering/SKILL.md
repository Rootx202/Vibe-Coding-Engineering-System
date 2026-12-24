---
name: database-engineering
description: Designs schemas, safe migrations, indexes, and parameterized ACID transactions. Don't use for non-DB API contract design (use api-engineering).
---

# database-engineering

**Domain:** Software Engineering

## Scope & Responsibility
Designs schemas, safe migrations, indexes, and parameterized ACID transactions. Don't use for non-DB API contract design (use api-engineering).

## Required Inputs
- Schema/migration files
- Database map

## Workflow Steps
1. Review schema, indexes, and foreign keys.
2. Require parameterized queries and explicit transaction rollback.
3. Verify migrations are reversible and lock-safe.
4. Check for N+1 and unbounded SELECT * queries.

## Verification Mechanism
- Execute the matching check tier via `python3 engine/cli.py check --tier <fast|targeted|full|security|release>`.
- Read detailed checklist only when needed: `references/checklist.md`.

## Success & Failure Conditions
- **Passed:** Evidence confirms checks completed with zero blocking defects.
- **Failed / Blocked:** Unresolved critical/high defect, syntax error, or policy block.
- **Not Tested / Not Applicable:** State explicitly when a tool or target is absent; never fake a pass.

## Permission Boundaries
Never run DROP TABLE/DATABASE or destructive migrations automatically.

## Related Skills (Invoke Only When Needed)
- `performance-engineering`
- `secure-development`
