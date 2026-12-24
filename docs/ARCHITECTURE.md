# System Architecture & AUTO-ENGINEERING MODE

**English** | [العربية](ARCHITECTURE.ar.md)

### 1. Core Principles
- **Shared Skills, Native Hooks:** All 29 skills live once in `.agents/skills/` (discovered natively by both OpenCode V2 and Antigravity CLI). Platform-specific hooks wrap the **same** Python policy/scanner/mapping engine (`engine/`).
- **Minimal Token Footprint:** Rather than loading all 29 skills on every turn, `engine/core/router.py` selects 1–4 task-relevant skills using word-boundary matching (measured **86%–96%** description-token savings depending on the task). Skill descriptions across all 29 skills total ~**1068 tokens** (well under Antigravity's 20,000-token customization budget).
- **Fail-Closed Safety:** Destructive commands and protected paths (`.env`, private keys, `.git/`) are blocked before execution. On Antigravity CLI, internal hook errors still return `exit 0` with `{"decision": "deny"}` (note that the platform itself fails open if the hook process cannot be started).

### 2. Multi-Tier Validation Pipeline
1. **Fast Checks (`fast`)** — Syntax check + static security/quality scan on modified files only.
2. **Targeted Checks (`targeted`)** — Same checks scoped to git-changed files and affected components.
3. **Full Validation (`full`)** — Full repository scan with content-hashed incremental caching (invalidated on file, config, or dependency changes).
4. **Security Gate (`security`)** — Fails hard on any `critical` or `high` finding.
5. **Release Gate (`release`)** — Full repository gate blocking release on unresolved `critical`/`high` defects or syntax errors.

### 3. Project Intelligence Maps (10 Evidence-Based Maps)
Generated via `python3 engine/cli.py map <path>` into `.vibe/maps/project_intelligence_map.json`:
1. `project_structure_map`
2. `architecture_map`
3. `dependency_map` (Python AST imports + external manifests)
4. `data_flow_map`
5. `api_map`
6. `database_map`
7. `auth_authorization_map`
8. `feature_to_code_map`
9. `test_coverage_map`
10. `security_risk_map`
