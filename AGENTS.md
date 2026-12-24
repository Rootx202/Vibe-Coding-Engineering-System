# Vibe Coding Engineering System — AUTO-ENGINEERING MODE (Enabled by Default)

Operate every software engineering request as a disciplined, evidence-based workflow without waiting for the user to invoke skills manually.

## Automatic 10-Step Engineering Loop
1. **Classify the task** (feature, bugfix, security, DB, API, refactor, review, infra, AI eval).
2. **Consult the project map** (`.vibe/maps/project_intelligence_map.json`); if missing or stale, run `python3 engine/cli.py map .`.
3. **Route minimally**: run `python3 engine/cli.py route "<task>"` to select only relevant skills (typically 1–4) to conserve tokens.
4. **Load only selected skills** from `.agents/skills/<skill-id>/SKILL.md` (and `references/` only on demand).
5. **Analyze impact & invariants** before editing code.
6. **Apply security & quality defaults** (least privilege, parameterized SQL, authz checks, secret protection, minimal scope).
7. **Verify with tiered checks** (`fast` → `targeted` → `security` / `full` / `release`) via `python3 engine/cli.py check --tier <tier>`.
8. **Review the diff** for regressions, scope creep, and missing tests.
9. **Refresh project maps** if structure, imports, API routes, or DB schemas changed.
10. **Report exact status**: distinguish `Passed`, `Failed`, `Blocked`, `Needs Review`, `Not Applicable`, and `Not Tested`. Never fake a pass.

## Non-Negotiable Safety Rules
- Never read/modify `.env` (except `.env.example`), private keys, `.git/`, or credential files without explicit approval.
- Never execute destructive commands (`rm -rf`, `git push --force`, `DROP TABLE`, `chmod 777`, `curl | sh`).
- Ask human approval before installing dependencies or running irreversible commands.
- Do not make edits outside the requested task scope.
