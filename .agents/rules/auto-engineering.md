---
trigger: always_on
description: Activates AUTO-ENGINEERING MODE by default with least-privilege, minimal skill routing, and tiered verification.
---

# AUTO-ENGINEERING MODE Rule

1. Always check `.vibe/maps/project_intelligence_map.json` before non-trivial edits.
2. Load only task-relevant skills from `.agents/skills/` (never load all 29 skills at once).
3. Safety gates in `.agents/hooks.json` fail closed (`exit 0` with `{"decision": "deny"}`); never bypass them.
4. Report exact check statuses: `Passed`, `Failed`, `Blocked`, `Needs Review`, `Not Applicable`, `Not Tested`.
