---
name: reliability-engineering
description: Hardens services with timeouts, bounded retries, idempotency, and graceful degradation. Don't use for static copy edits.
---

# reliability-engineering

**Domain:** Security, Quality & Reliability

## Scope & Responsibility
Hardens services with timeouts, bounded retries, idempotency, and graceful degradation. Don't use for static copy edits.

## Required Inputs
- External I/O and DB write paths

## Workflow Steps
1. Verify every external call has explicit timeout and error handling.
2. Ensure retry loops use backoff and jitter only on idempotent ops.
3. Verify transaction rollback and circuit breaker behavior.
4. Document degraded-mode behavior.

## Verification Mechanism
- Execute the matching check tier via `python3 engine/cli.py check --tier <fast|targeted|full|security|release>`.
- Read detailed checklist only when needed: `references/checklist.md`.

## Success & Failure Conditions
- **Passed:** Evidence confirms checks completed with zero blocking defects.
- **Failed / Blocked:** Unresolved critical/high defect, syntax error, or policy block.
- **Not Tested / Not Applicable:** State explicitly when a tool or target is absent; never fake a pass.

## Permission Boundaries
Never swallow exceptions silently.

## Related Skills (Invoke Only When Needed)
- `concurrency-distributed-systems`
- `incident-response`
