---
name: compliance-governance
description: Audits licenses, policies, audit trails, and least-privilege governance controls. Don't use for general algorithmic debugging.
---

# compliance-governance

**Domain:** Security, Quality & Reliability

## Scope & Responsibility
Audits licenses, policies, audit trails, and least-privilege governance controls. Don't use for general algorithmic debugging.

## Required Inputs
- Configs, licenses, audit logs

## Workflow Steps
1. Verify dependency licenses and attribution requirements.
2. Check audit logging completeness for sensitive actions.
3. Ensure policy-as-code matches organizational rules.
4. Flag compliance gaps with evidence.

## Verification Mechanism
- Execute the matching check tier via `python3 engine/cli.py check --tier <fast|targeted|full|security|release>`.
- Read detailed checklist only when needed: `references/checklist.md`.

## Success & Failure Conditions
- **Passed:** Evidence confirms checks completed with zero blocking defects.
- **Failed / Blocked:** Unresolved critical/high defect, syntax error, or policy block.
- **Not Tested / Not Applicable:** State explicitly when a tool or target is absent; never fake a pass.

## Permission Boundaries
Informational compliance check; not formal legal advice.

## Related Skills (Invoke Only When Needed)
- `dependency-management`
- `secure-development`
