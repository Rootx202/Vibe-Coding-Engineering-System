---
name: secure-development
description: Prevents and remediates IDOR, SQLi, XSS, auth bypass, secret leaks, and unsafe exec. Don't use for pure CSS styling or docs.
---

# secure-development

**Domain:** Security, Quality & Reliability

## Scope & Responsibility
Prevents and remediates IDOR, SQLi, XSS, auth bypass, secret leaks, and unsafe exec. Don't use for pure CSS styling or docs.

## Required Inputs
- Target files
- Auth & Security maps

## Workflow Steps
1. Run static security scan on changed and affected files.
2. Verify server-side authn/authz and ownership on every endpoint.
3. Enforce parameterized SQL, safe deserialization, and shell=False.
4. Redact/rotate any detected hardcoded secret immediately.

## Verification Mechanism
- Execute the matching check tier via `python3 engine/cli.py check --tier <fast|targeted|full|security|release>`.
- Read detailed checklist only when needed: `references/checklist.md`.

## Success & Failure Conditions
- **Passed:** Evidence confirms checks completed with zero blocking defects.
- **Failed / Blocked:** Unresolved critical/high defect, syntax error, or policy block.
- **Not Tested / Not Applicable:** State explicitly when a tool or target is absent; never fake a pass.

## Permission Boundaries
Fail-closed: never waive critical/high findings without explicit review.

## Related Skills (Invoke Only When Needed)
- `code-review-audit`
- `privacy-data-protection`
