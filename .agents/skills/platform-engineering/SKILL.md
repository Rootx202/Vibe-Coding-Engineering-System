---
name: platform-engineering
description: Standardizes developer tooling, scaffolding, CI templates, and golden paths. Don't use for one-off product features.
---

# platform-engineering

**Domain:** Software Engineering

## Scope & Responsibility
Standardizes developer tooling, scaffolding, CI templates, and golden paths. Don't use for one-off product features.

## Required Inputs
- CI/CD configs
- Developer workflow pain points

## Workflow Steps
1. Design reproducible local/CI environments.
2. Keep configs declarative and version-controlled.
3. Minimize onboarding steps and tool friction.
4. Document platform invariants and failure modes.

## Verification Mechanism
- Execute the matching check tier via `python3 engine/cli.py check --tier <fast|targeted|full|security|release>`.
- Read detailed checklist only when needed: `references/checklist.md`.

## Success & Failure Conditions
- **Passed:** Evidence confirms checks completed with zero blocking defects.
- **Failed / Blocked:** Unresolved critical/high defect, syntax error, or policy block.
- **Not Tested / Not Applicable:** State explicitly when a tool or target is absent; never fake a pass.

## Permission Boundaries
Do not weaken security defaults for convenience.

## Related Skills (Invoke Only When Needed)
- `devops-deployment`
- `ai-agent-governance`
