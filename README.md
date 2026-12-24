# Vibe Coding Engineering System

**English** | [العربية](README.ar.md)

An integrated engineering system for improving software development quality and security with AI coding agents. Natively compatible with:

- **OpenCode (V2)**
- **Google Antigravity CLI**

Last official-docs review: **2026-12-25** — Current release: **v1.2.3**.

### Highlights

- **29 specialized skills (`/.agents/skills/`)** following the open Agent Skills specification, with negative triggers and separate `references/checklist.md` files to keep token usage low (~**1068 tokens** for the whole index).
- **Default AUTO-ENGINEERING MODE** through `AGENTS.md`, `.agents/rules/auto-engineering.md`, and the smart router in `engine/core/router.py`, saving **86%–96%** of skill-description tokens per request (computed from real skill descriptions).
- **Project intelligence mapping (`project-intelligence-mapping`)** generates **10 evidence-based maps** from real AST and code analysis (`engine/core/project_mapper.py`).
- **Real hooks for each platform**:
  - **Antigravity CLI:** `.agents/hooks.json` → `engine/hooks/antigravity_adapter.py` (fail-closed via `exit 0` and `{"decision":"deny"}`, with `continuationActive` Stop-loop protection).
  - **OpenCode V2:** `.opencode/plugins/vibe-engineering/index.ts` → `engine/hooks/opencode_bridge.py` using `@opencode/plugin` (`Plugin.define` and `setup(ctx)`).
- **Multi-tier validation engine (`Fast`, `Targeted`, `Full`, `Security Gate`, `Release Gate`)** with a cache that invalidates on file, config, or dependency changes.

### Quick Start

```bash
# 1. Build all 10 project intelligence maps
python3 engine/cli.py map .

# 2. Route a task to the minimal relevant skill set
python3 engine/cli.py route "fix SQL injection and IDOR in user route"

# 3. Run multi-tier checks
python3 engine/cli.py check --tier fast
python3 engine/cli.py check --tier security
python3 engine/cli.py check --tier full

# 4. Run regression tests and local benchmarks
python3 -m unittest discover -s tests
python3 tests/test_mcp_and_pip.py
python3 tests/test_system.py
```

### Repository Layout

- `AGENTS.md` / `GEMINI.md`: lightweight central instruction files.
- `.agents/skills/`: the 29 shared skills.
- `.agents/rules/auto-engineering.md`: Antigravity automatic rule.
- `.agents/hooks.json`: official Antigravity CLI hooks definition.
- `opencode.jsonc`: OpenCode V2 settings (permissions, policies, MCP; plugin is auto-discovered).
- `.opencode/plugins/vibe-engineering/`: the OpenCode V2 plugin.
- `.opencode/agents/reviewer.md`: read-only reviewer subagent (denies `edit`, `shell`, and `.env` reads).
- `engine/`: core Python engine (routing, maps, security scanning, cache, logs, hooks).
- `docs/`: English and Arabic documentation (separate files), compatibility matrix, and measured benchmark report.
- `tests/`: intentionally vulnerable/clean fixtures and `test_system.py`.

### Install via pip and Run MCP

```bash
# Install from PyPI
pip install vibe-eng

# Or editable local install from the repository
pip install -e .

# Run the MCP stdio JSON-RPC 2.0 server (zero external dependencies)
vibe-mcp
# Or without installing:
python3 engine/mcp_server.py
```

`.agents/mcp_config.json` is provided for Google Antigravity CLI, and the `"mcp"` block is configured in `opencode.jsonc` for OpenCode. See `docs/SETUP_MCP_AND_PIP.md` for details.

### Download and Installation — Local or Global

Official repository: `https://github.com/Rootx202/Vibe-Coding-Engineering-System`

#### 1) Download

```bash
git clone https://github.com/Rootx202/Vibe-Coding-Engineering-System.git
cd Vibe-Coding-Engineering-System

# Optional: install CLI commands from PyPI or from the repository
pip install vibe-eng
# Or: pip install -e .
```

#### 2) Project-Local Installation

Copies skills, hooks, plugin, MCP config, and engine into the target project, merging only missing files without overwriting your files:

```bash
# From the repository checkout
python3 engine/cli.py init /path/to/your-project
# Or after pip install
vibe-init /path/to/your-project

# Then from inside the project
cd /path/to/your-project
python3 engine/cli.py map .
```

Creates/merges: `AGENTS.md`, `GEMINI.md`, `opencode.jsonc`, `.agents/`, `.opencode/`, `engine/`.

#### 3) Global Installation (all projects for the current user)

```bash
python3 engine/cli.py init --global
# Or after pip install
vibe-init --global
```

What gets installed?

| Path | Platform / Purpose |
| :--- | :--- |
| `~/.agents/skills/` | 29 shared global skills for OpenCode and Antigravity |
| `~/.local/share/vibe-coding-engineering-system/engine/` | Python engine, hooks, and MCP server (global runtime path) |
| `~/.gemini/config/rules/auto-engineering.md` | Antigravity automatic rule |
| `~/.gemini/config/hooks.json` | Global hooks with absolute commands (merged with existing) |
| `~/.gemini/config/mcp_config.json` | Global `vibe-engineering` MCP server (merged with existing) |
| `~/.config/opencode/plugins/vibe-engineering/` | Global OpenCode V2 plugin |
| `~/.config/opencode/AGENTS.md` | Global OpenCode instructions (created or appended) |
| `~/.config/opencode/opencode.jsonc` | Only created if no global OpenCode config exists |

Global installation does not overwrite existing platform configuration; it merges its own keys and prints `notes` when manual merging is required.

### One-Prompt Installation for AI Agents

Copy this prompt into your coding agent (OpenCode, Antigravity, or any agent with shell access):

> Install and configure the Vibe Coding Engineering System in this project automatically:
> 1. Run `pip install vibe-eng` (if PyPI is unavailable, run `pip install "git+https://github.com/Rootx202/Vibe-Coding-Engineering-System.git@main"`).
> 2. From the project root run `vibe-init .` to install skills, hooks, plugin, MCP config, and engine (merge only; do not overwrite existing files).
> 3. Run `vibe-eng map .` to generate the 10 project intelligence maps.
> 4. Verify `vibe-eng --help`, `vibe-mcp`, and `.vibe/maps/project_intelligence_map.json`, then report any files that need manual merging.

For all projects on the machine, replace step 2 with `vibe-init --global`.

### Branching and Versioning Strategy

- `main`: stable released versions.
- `feature/<name>` for each new feature or change.
- `fix/<name>` for each bug fix.
- `docs/<name>` for documentation updates.
- `release/vX.Y.Z` + `vX.Y.Z` tag for each release.

Example workflow:

```bash
git checkout main && git pull
git checkout -b feature/my-change
# ... make changes and test ...
python3 -m unittest discover -s tests
python3 tests/test_mcp_and_pip.py
python3 tests/test_system.py
git add . && git commit -m "feat: describe the change"
git push -u origin feature/my-change
# After merging into main, tag the release
git tag -a v1.2.3 -m "Release v1.2.3"
git push origin main --tags
```

### CI and PyPI Publishing (GitHub Actions)

- `.github/workflows/ci.yml` runs tests and builds the package on every push to `main` and every pull request.
- `.github/workflows/publish.yml` builds and publishes to PyPI when a GitHub Release is published (or manually via **Actions → Publish to PyPI → Run workflow**), using PyPI Trusted Publishing (OIDC, no stored tokens).

First-time setup on PyPI: add a Trusted Publisher for project `vibe-eng` with owner `Rootx202`, repository `Vibe-Coding-Engineering-System`, workflow `publish.yml`, and environment `pypi`. Then publish a GitHub Release from a tag such as `v1.2.3`.

### Documentation Links

- [Architecture](docs/ARCHITECTURE.md)
- [Compatibility Matrix](docs/COMPATIBILITY_MATRIX.md)
- [OpenCode Setup](docs/SETUP_OPENCODE.md)
- [Antigravity Setup](docs/SETUP_ANTIGRAVITY.md)
- [MCP & pip Guide](docs/SETUP_MCP_AND_PIP.md)
- [Skills Catalog](docs/SKILLS_CATALOG.md)
- [Test & Benchmark Report](docs/TEST_AND_BENCHMARK_REPORT.md)
