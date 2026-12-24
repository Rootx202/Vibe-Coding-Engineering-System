# Setup Guide — OpenCode (V2)

1. Copy or place this repository root files in your project:
   - `AGENTS.md`
   - `opencode.jsonc`
   - `.agents/skills/` (all 29 skills)
   - `.opencode/plugins/vibe-engineering/`
   - `.opencode/agents/reviewer.md`
   - `engine/`
2. Ensure Python 3 (`python3`) and Node.js are available on `PATH`.
3. OpenCode auto-discovers the plugin from `.opencode/plugins/`; it is intentionally not listed again in `opencode.jsonc`. The dependency `@opencode/plugin@2.6.7` is declared in its `package.json`; OpenCode v2.6.7 loads the plugin directly, and you only need to run `npm install` inside that folder if your local OpenCode build requires explicit dependency resolution.
4. Confirm in OpenCode that:
   - `vibe.engineering` plugin is listed as active.
   - Reading/editing `.env` and `.env.*` is denied by both `opencode.jsonc` permissions and the `execute.before` hook.
   - Running `python3 engine/cli.py map .` produces `.vibe/maps/project_intelligence_map.json`.
