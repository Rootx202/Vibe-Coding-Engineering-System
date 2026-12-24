# Vibe Coding Engineering System

[العربية](#ar) | [English](#en)

<a id="ar"></a>
## العربية

منظومة هندسية متكاملة لتحسين جودة وأمان تطوير البرمجيات باستخدام وكلاء الذكاء الاصطناعي، متوافقة أصلياً مع:

- **OpenCode (V2)**
- **Google Antigravity CLI**

آخر مراجعة للوثائق الرسمية: **2026-12-25** — الإصدار الحالي: **v1.2.2**.

### أبرز المكونات

- **29 مهارة متخصصة (`/.agents/skills/`)** متوافقة مع معيار Agent Skills المفتوح، مع `negative triggers` ومراجع `references/checklist.md` منفصلة لتقليل استهلاك التوكنز (نحو **1068** token فقط لكامل الفهرس).
- **وضع التشغيل التلقائي الافتراضي (`AUTO-ENGINEERING MODE`)** عبر `AGENTS.md` و`.agents/rules/auto-engineering.md` ونظام التوجيه الذكي `engine/core/router.py` الذي يوفر **86%–96%** من توكنز المهارات في الطلب الواحد (يُحسب من أوصاف المهارات الفعلية).
- **محرك فهم المشاريع وتحليلها (`project-intelligence-mapping`)** يولّد **10 خرائط هندسية** فعلية مبنية على تحليل AST والكود الحقيقي (`engine/core/project_mapper.py`).
- **Hooks حقيقية ومتوافقة مع كل منصة بشكل مستقل**:
  - **Antigravity CLI:** `.agents/hooks.json` → `engine/hooks/antigravity_adapter.py` (يدعم `fail-closed` عبر `exit 0` و`{"decision":"deny"}` ومنع حلقات `Stop` عبر `continuationActive`).
  - **OpenCode V2:** `.opencode/plugins/vibe-engineering/index.ts` → `engine/hooks/opencode_bridge.py` باستخدام `@opencode/plugin` (`Plugin.define` و`setup(ctx)`).
- **محرك فحوصات متعدد المستويات (`Fast`, `Targeted`, `Full`, `Security Gate`, `Release Gate`)** مع Cache يبطل تلقائياً عند تغير الملفات أو الإعدادات أو التبعيات.

### البدء السريع

```bash
# 1. بناء خرائط المشروع الـ 10
python3 engine/cli.py map .

# 2. توجيه مهمة إلى أقل مجموعة مهارات لازمة
python3 engine/cli.py route "fix SQL injection and IDOR in user route"

# 3. تشغيل الفحوصات متعددة المستويات
python3 engine/cli.py check --tier fast
python3 engine/cli.py check --tier security
python3 engine/cli.py check --tier full

# 4. تشغيل اختبارات الانحدار والقياس المحلي
python3 -m unittest discover -s tests
python3 tests/test_mcp_and_pip.py
python3 tests/test_system.py
```

### هيكل المجلدات

- `AGENTS.md` / `GEMINI.md`: ملفات التوجيه المركزية الخفيفة.
- `.agents/skills/`: المهارات الـ 29 المشتركة.
- `.agents/rules/auto-engineering.md`: قاعدة Antigravity التلقائية.
- `.agents/hooks.json`: تعريف Hooks الرسمي لمنصة Antigravity CLI.
- `opencode.jsonc`: إعدادات OpenCode V2 (الصلاحيات، السياسات، MCP، والإضافة المكتشفة تلقائياً).
- `.opencode/plugins/vibe-engineering/`: إضافة OpenCode V2 الفعلية.
- `.opencode/agents/reviewer.md`: وكيل مراجعة فرعي للقراءة فقط (يمنع `edit` و`shell` وقراءة `.env`).
- `engine/`: المحرك الأساسي بلغة Python (التوجيه، الخرائط، الفحص الأمني، الـ Cache، السجلات، الـ Hooks).
- `docs/`: التوثيق ثنائي اللغة، جدول التوافق، وتقرير القياس الفعلي.
- `tests/`: تطبيقات اختبار (معيبة ونظيفة) + `test_system.py`.

### التثبيت عبر pip وتشغيل MCP

```bash
# التثبيت من PyPI
pip install vibe-eng

# أو التثبيت المحلي من المستودع
pip install -e .

# تشغيل خادم MCP مباشرة (stdio JSON-RPC 2.0 دون أي تبعيات خارجية)
vibe-mcp
# أو دون تثبيت:
python3 engine/mcp_server.py
```

تم إضافة `.agents/mcp_config.json` لـ Google Antigravity CLI، وكتلة `"mcp"` داخل `opencode.jsonc` لـ OpenCode. التفاصيل الكاملة في `docs/SETUP_MCP_AND_PIP.md`.

### التحميل والتثبيت — محلياً أو بشكل عام

المستودع الرسمي: `https://github.com/Rootx202/Vibe-Coding-Engineering-System`

#### 1) تحميل المشروع

```bash
git clone https://github.com/Rootx202/Vibe-Coding-Engineering-System.git
cd Vibe-Coding-Engineering-System

# اختياري: تثبيت أوامر CLI من PyPI أو من المستودع
pip install vibe-eng
# أو: pip install -e .
```

#### 2) التثبيت داخل مشروع معين (Project-Local)

ينسخ المهارات والـ hooks والإضافة والـ MCP والإعدادات داخل جذر المشروع الذي تختاره، ويدمج الملفات الناقصة دون حذف ملفاتك:

```bash
# من مستودع المشروع مباشرة
python3 engine/cli.py init /path/to/your-project
# أو بعد pip install
vibe-init /path/to/your-project

# ثم من داخل المشروع
cd /path/to/your-project
python3 engine/cli.py map .
```

ينشئ/يكمل: `AGENTS.md`, `GEMINI.md`, `opencode.jsonc`, `.agents/`, `.opencode/`, `engine/`.

#### 3) التثبيت العام على الوكيل (Global — لكل المشاريع)

```bash
python3 engine/cli.py init --global
# أو بعد pip install
vibe-init --global
```

ماذا يثبّت؟

| المسار | المنصة / الغرض |
| :--- | :--- |
| `~/.agents/skills/` | المهارات الـ29 مشتركة عالمياً لـ OpenCode وAntigravity |
| `~/.local/share/vibe-coding-engineering-system/engine/` | محرك Python والـ hooks والـ MCP (المسار العام) |
| `~/.gemini/config/rules/auto-engineering.md` | قاعدة Antigravity التلقائية |
| `~/.gemini/config/hooks.json` | Hooks عالمية بأوامر مطلقة (يدمج مع الموجود) |
| `~/.gemini/config/mcp_config.json` | خادم `vibe-engineering` عالمي (يدمج مع الموجود) |
| `~/.config/opencode/plugins/vibe-engineering/` | إضافة OpenCode V2 عالمية |
| `~/.config/opencode/AGENTS.md` | تعليمات OpenCode العالمية (إن لم توجد أو تُضاف إليها إشارة) |
| `~/.config/opencode/opencode.jsonc` | فقط إذا لم يكن لديك إعداد OpenCode عالمي (لتفادي الكتابة فوق إعداداتك) |

ملاحظة: التثبيت العام لا يكتب فوق إعدادات المنصات الموجودة بل يدمج مفاتيحه ويطبع `notes` عند الحاجة إلى دمج يدوي.

### استراتيجية الفروع والإصدارات (Branch per Change / Version)

- `main`: الإصدارات المستقرة المنشورة.
- `feature/<name>` لكل تعديل أو ميزة جديدة.
- `fix/<name>` لكل إصلاح.
- `docs/<name>` لتحديثات التوثيق.
- `release/vX.Y.Z` + وسم `vX.Y.Z` لكل إصدار.

مثال سير العمل:

```bash
git checkout main && git pull
git checkout -b feature/my-change
# ... تعديلاتك واختباراتك ...
python3 -m unittest discover -s tests
python3 tests/test_mcp_and_pip.py
python3 tests/test_system.py
git add . && git commit -m "feat: describe the change"
git push -u origin feature/my-change
# بعد الدمج في main: إنشاء وسم للإصدار
git tag -a v1.2.2 -m "Release v1.2.2"
git push origin main --tags
```

### روابط التوثيق

- [المعمارية](docs/ARCHITECTURE.md)
- [جدول التوافق](docs/COMPATIBILITY_MATRIX.md)
- [دليل OpenCode](docs/SETUP_OPENCODE.md)
- [دليل Antigravity](docs/SETUP_ANTIGRAVITY.md)
- [MCP و pip](docs/SETUP_MCP_AND_PIP.md)
- [فهرس المهارات](docs/SKILLS_CATALOG.md)
- [تقرير الاختبارات والقياس](docs/TEST_AND_BENCHMARK_REPORT.md)

---

<a id="en"></a>
## English

An integrated engineering system for improving software development quality and security with AI coding agents. Natively compatible with:

- **OpenCode (V2)**
- **Google Antigravity CLI**

Last official-docs review: **2026-12-25** — Current release: **v1.2.2**.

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
- `docs/`: bilingual documentation, compatibility matrix, and measured benchmark report.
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
git tag -a v1.2.2 -m "Release v1.2.2"
git push origin main --tags
```

### Documentation Links

- [Architecture](docs/ARCHITECTURE.md)
- [Compatibility Matrix](docs/COMPATIBILITY_MATRIX.md)
- [OpenCode Setup](docs/SETUP_OPENCODE.md)
- [Antigravity Setup](docs/SETUP_ANTIGRAVITY.md)
- [MCP & pip Guide](docs/SETUP_MCP_AND_PIP.md)
- [Skills Catalog](docs/SKILLS_CATALOG.md)
- [Test & Benchmark Report](docs/TEST_AND_BENCHMARK_REPORT.md)
