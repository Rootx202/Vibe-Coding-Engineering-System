---
name: accessibility-engineering
description: Ensures WCAG contrast, semantic HTML, keyboard navigation, and ARIA correctness. Don't use for backend SQL debugging.
---

# accessibility-engineering

**Domain:** Security, Quality & Reliability

## Scope & Responsibility
Ensures WCAG contrast, semantic HTML, keyboard navigation, and ARIA correctness. Don't use for backend SQL debugging.

## Required Inputs
- UI components (.html, .tsx, .jsx, .css)

## Workflow Steps
1. Check semantic elements, labels, and heading order.
2. Verify keyboard focus and accessible names.
3. Validate text contrast ratio (>=4.5:1 body).
4. Test RTL/LTR directionality when multilingual.

## Verification Mechanism
- Execute the matching check tier via `python3 engine/cli.py check --tier <fast|targeted|full|security|release>`.
- Read detailed checklist only when needed: `references/checklist.md`.

## Success & Failure Conditions
- **Passed:** Evidence confirms checks completed with zero blocking defects.
- **Failed / Blocked:** Unresolved critical/high defect, syntax error, or policy block.
- **Not Tested / Not Applicable:** State explicitly when a tool or target is absent; never fake a pass.

## Permission Boundaries
UI-scoped changes only.

## Related Skills (Invoke Only When Needed)
- `code-review-audit`
