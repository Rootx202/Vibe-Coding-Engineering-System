---
name: concurrency-distributed-systems
description: Prevents race conditions, deadlocks, lost updates, and non-idempotent side effects. Don't use for single-threaded static scripts.
---

# concurrency-distributed-systems

**Domain:** Security, Quality & Reliability

## Scope & Responsibility
Prevents race conditions, deadlocks, lost updates, and non-idempotent side effects. Don't use for single-threaded static scripts.

## Required Inputs
- Async/threaded/DB-write code

## Workflow Steps
1. Inspect shared state and read-modify-write sequences.
2. Require locks, atomic SQL updates, or SELECT FOR UPDATE.
3. Check async task cancellation, timeouts, and queue idempotency.
4. Verify retry safety under duplicate delivery.

## Verification Mechanism
- Execute the matching check tier via `python3 engine/cli.py check --tier <fast|targeted|full|security|release>`.
- Read detailed checklist only when needed: `references/checklist.md`.

## Success & Failure Conditions
- **Passed:** Evidence confirms checks completed with zero blocking defects.
- **Failed / Blocked:** Unresolved critical/high defect, syntax error, or policy block.
- **Not Tested / Not Applicable:** State explicitly when a tool or target is absent; never fake a pass.

## Permission Boundaries
Never assume in-memory locks work across multiple instances.

## Related Skills (Invoke Only When Needed)
- `database-engineering`
- `reliability-engineering`
