# MCP Server & `pip install` Guide

**English** | [العربية](SETUP_MCP_AND_PIP.ar.md)

### 1. Installation via `pip`

The PyPI package name is **`vibe-eng`**:

```bash
# Install from PyPI
pip install vibe-eng
```

Or from inside the extracted project folder:

```bash
# Editable install (recommended during customization)
pip install -e .

# Or standard install
pip install .
```

This installs three global commands:

- `vibe-eng` — Main CLI (`map`, `route`, `check`, `init`, `mcp`)
- `vibe-mcp` — Zero-dependency MCP stdio JSON-RPC 2.0 server
- `vibe-init` — Scaffolds `AGENTS.md`, `GEMINI.md`, `opencode.jsonc`, `.agents/`, and `.opencode/` into any project

The wheel includes the instruction, skill, and plugin assets. `vibe-init` also copies the local `engine/` scripts required by the generated hooks and OpenCode configuration. Existing directories are merged without overwriting user files, and the command reports any pre-existing `AGENTS.md` or `opencode.jsonc` that needs manual merging.

#### Initialize any existing project

```bash
cd /path/to/your-project
vibe-init .
vibe-eng map .
```

#### Install globally (all projects for the current user)

```bash
vibe-init --global
# or without pip install:
python3 engine/cli.py init --global
```

This installs shared skills in `~/.agents/skills`, the engine under `~/.local/share/vibe-coding-engineering-system/engine`, Antigravity global rules/hooks/MCP config under `~/.gemini/config/`, and the OpenCode global plugin/instructions under `~/.config/opencode/`. Existing platform configs are merged; existing global OpenCode config is left untouched with a note.

### 2. Running as an MCP Server

The server implements MCP JSON-RPC 2.0 over `stdio` with **zero external dependencies**.

#### Available MCP Tools

1. `vibe_map_project` — Builds all 10 project intelligence maps.
2. `vibe_route_skills` — Routes a task to the minimal set of relevant skills.
3. `vibe_run_checks` — Runs `fast` / `targeted` / `full` / `security` / `release` checks.
4. `vibe_check_safety_policy` — Checks `allow` / `ask` / `deny` before a tool call.
5. `vibe_list_skills` — Lists all 29 skills.
6. `vibe_get_skill` — Returns `SKILL.md` for a requested skill ID.

### 3. Google Antigravity CLI (`.agents/mcp_config.json`)

Already included with a single local server entry (`python3 engine/mcp_server.py`) that works without installing. `vibe-mcp` (after `pip install`) remains available if you prefer the installed entrypoint. The server negotiates the requested MCP protocol version against `2026-07-28`, `2025-11-25`, `2025-06-18`, `2025-03-26`, and `2024-11-05`, falling back to `2025-11-25`.

### 4. OpenCode (`opencode.jsonc`)

Already configured under the `"mcp"` block using `"type": "local"` and `["python3", "engine/mcp_server.py"]`.
