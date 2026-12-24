---
name: api-engineering
description: Designs and validates REST/GraphQL endpoints, schemas, status codes, and versioning. Don't use for UI accessibility checks (use accessibility-engineering).
---

# api-engineering

**Domain:** Software Engineering

## Scope & Responsibility
Designs and validates REST/GraphQL endpoints, schemas, status codes, and versioning. Don't use for UI accessibility checks (use accessibility-engineering).

## Required Inputs
- API routes / OpenAPI specs
- API map

## Workflow Steps
1. Verify request/response schema validation and error codes.
2. Enforce authentication and ownership checks on every route.
3. Check pagination, rate limits, and idempotency keys.
4. Update API map/OpenAPI docs on contract change.

## Verification Mechanism
- Execute the matching check tier via `python3 engine/cli.py check --tier <fast|targeted|full|security|release>`.
- Read detailed checklist only when needed: `references/checklist.md`.

## Success & Failure Conditions
- **Passed:** Evidence confirms checks completed with zero blocking defects.
- **Failed / Blocked:** Unresolved critical/high defect, syntax error, or policy block.
- **Not Tested / Not Applicable:** State explicitly when a tool or target is absent; never fake a pass.

## Permission Boundaries
Never introduce breaking contract changes silently.

## Related Skills (Invoke Only When Needed)
- `secure-development`
- `documentation-engineering`
