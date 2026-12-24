---
name: performance-engineering
description: Identifies and fixes slow DB queries, N+1 loops, blocking I/O, and memory bottlenecks. Don't use for purely cosmetic refactors.
---

# performance-engineering

**Domain:** Security, Quality & Reliability

## Scope & Responsibility
Identifies and fixes slow DB queries, N+1 loops, blocking I/O, and memory bottlenecks. Don't use for purely cosmetic refactors.

## Required Inputs
- Code paths / SQL queries
- Profiling or benchmark data

## Workflow Steps
1. Locate hot paths and DB queries inside loops.
2. Replace SELECT * / N+1 with targeted JOINs, indexes, and pagination.
3. Avoid premature optimization without measurement.
4. Benchmark before and after when runnable.

## Verification Mechanism
- Execute the matching check tier via `python3 engine/cli.py check --tier <fast|targeted|full|security|release>`.
- Read detailed checklist only when needed: `references/checklist.md`.

## Success & Failure Conditions
- **Passed:** Evidence confirms checks completed with zero blocking defects.
- **Failed / Blocked:** Unresolved critical/high defect, syntax error, or policy block.
- **Not Tested / Not Applicable:** State explicitly when a tool or target is absent; never fake a pass.

## Permission Boundaries
Do not fabricate latency numbers.

## Related Skills (Invoke Only When Needed)
- `database-engineering`
- `observability-engineering`
