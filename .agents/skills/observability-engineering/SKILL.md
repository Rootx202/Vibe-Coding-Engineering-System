---
name: observability-engineering
description: Adds structured logs, metrics, and tracing without leaking PII or secrets. Don't use for ad-hoc print debugging left in production.
---

# observability-engineering

**Domain:** Security, Quality & Reliability

## Scope & Responsibility
Adds structured logs, metrics, and tracing without leaking PII or secrets. Don't use for ad-hoc print debugging left in production.

## Required Inputs
- Service entrypoints
- Error handling paths

## Workflow Steps
1. Use structured JSON logging with correlation IDs.
2. Ensure secret/PII redaction on all log sinks.
3. Define actionable error metrics and health checks.
4. Avoid high-cardinality metric explosions.

## Verification Mechanism
- Execute the matching check tier via `python3 engine/cli.py check --tier <fast|targeted|full|security|release>`.
- Read detailed checklist only when needed: `references/checklist.md`.

## Success & Failure Conditions
- **Passed:** Evidence confirms checks completed with zero blocking defects.
- **Failed / Blocked:** Unresolved critical/high defect, syntax error, or policy block.
- **Not Tested / Not Applicable:** State explicitly when a tool or target is absent; never fake a pass.

## Permission Boundaries
Never log raw tokens, passwords, or full env dumps.

## Related Skills (Invoke Only When Needed)
- `privacy-data-protection`
- `reliability-engineering`
