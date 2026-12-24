---
name: cost-optimization
description: Reduces cloud, compute, DB, and AI token spend without sacrificing correctness. Don't use for emergency security containment.
---

# cost-optimization

**Domain:** Operations & Infrastructure

## Scope & Responsibility
Reduces cloud, compute, DB, and AI token spend without sacrificing correctness. Don't use for emergency security containment.

## Required Inputs
- Infra configs / telemetry / token metrics

## Workflow Steps
1. Identify wasted compute, unbounded queries, and bloated contexts.
2. Recommend caching, incremental validation, and right-sizing.
3. Estimate savings qualitatively unless real billing data exists.
4. Never trade away security gates for marginal cost savings.

## Verification Mechanism
- Execute the matching check tier via `python3 engine/cli.py check --tier <fast|targeted|full|security|release>`.
- Read detailed checklist only when needed: `references/checklist.md`.

## Success & Failure Conditions
- **Passed:** Evidence confirms checks completed with zero blocking defects.
- **Failed / Blocked:** Unresolved critical/high defect, syntax error, or policy block.
- **Not Tested / Not Applicable:** State explicitly when a tool or target is absent; never fake a pass.

## Permission Boundaries
Do not fabricate billing figures.

## Related Skills (Invoke Only When Needed)
- `performance-engineering`
- `ai-output-evaluation`
