# Setup Guide — Google Antigravity CLI

**English** | [العربية](SETUP_ANTIGRAVITY.ar.md)

1. Copy or place in your project root:
   - `AGENTS.md` and `GEMINI.md`
   - `.agents/skills/` (all 29 skills)
   - `.agents/rules/auto-engineering.md`
   - `.agents/hooks.json`
   - `.agents/skills.json`
   - `engine/`
2. Trust the workspace in Antigravity CLI (untrusted/Restricted Mode blocks workspace `.agents/hooks.json`).
3. Verify loaded hooks inside the TUI using `/hooks`, and reload skills with `/skills reload`.
4. Confirm `PreToolUse` safety gate blocks `.env` reads and `rm -rf /` with `exit 0` and `{"decision": "deny"}`.

Note: global installation (`init --global`) writes hooks with absolute command paths to `~/.gemini/config/hooks.json`, installs skills into `~/.agents/skills/`, and registers the MCP server in `~/.gemini/config/mcp_config.json`.
