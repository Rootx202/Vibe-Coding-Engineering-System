# Vibe Coding Engineering System

منظومة هندسية متكاملة لتحسين جودة وأمان تطوير البرمجيات باستخدام وكلاء الذكاء الاصطناعي، متوافقة أصلياً مع:

- **OpenCode (V2)**
- **Google Antigravity CLI**

آخر مراجعة للوثائق الرسمية: **2026-12-24**.

## أبرز المكونات

- **29 مهارة متخصصة (`/.agents/skills/`)** متوافقة مع معيار Agent Skills المفتوح، مع `negative triggers` ومراجع `references/checklist.md` منفصلة لتقليل استهلاك التوكنز (نحو **1068** token فقط لكامل الفهرس).
- **وضع التشغيل التلقائي الافتراضي (`AUTO-ENGINEERING MODE`)** عبر `AGENTS.md` و`.agents/rules/auto-engineering.md` ونظام التوجيه الذكي `engine/core/router.py` الذي يوفر **86%–96%** من توكنز المهارات في الطلب الواحد (يُحسب من أوصاف المهارات الفعلية).
- **محرك فهم المشاريع وتحليلها (`project-intelligence-mapping`)** يولّد **10 خرائط هندسية** فعلية مبنية على تحليل AST والكود الحقيقي (`engine/core/project_mapper.py`).
- **Hooks حقيقية ومتوافقة مع كل منصة بشكل مستقل**:
  - **Antigravity CLI:** `.agents/hooks.json` → `engine/hooks/antigravity_adapter.py` (يدعم `fail-closed` عبر `exit 0` و`{"decision":"deny"}` ومنع حلقات `Stop` عبر `continuationActive`).
  - **OpenCode V2:** `.opencode/plugins/vibe-engineering/index.ts` → `engine/hooks/opencode_bridge.py` باستخدام `@opencode/plugin` (`Plugin.define` و`setup(ctx)`).
- **محرك فحوصات متعدد المستويات (`Fast`, `Targeted`, `Full`, `Security Gate`, `Release Gate`)** مع Cache يبطل تلقائياً عند تغير الملفات أو الإعدادات أو التبعيات.

## البدء السريع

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

## هيكل المجلدات

- `AGENTS.md` / `GEMINI.md`: ملفات التوجيه المركزية الخفيفة.
- `.agents/skills/`: المهارات الـ 29 المشتركة.
- `.agents/rules/auto-engineering.md`: قاعدة Antigravity التلقائية.
- `.agents/hooks.json`: تعريف Hooks الرسمي لمنصة Antigravity CLI.
- `opencode.jsonc`: إعدادات OpenCode V2 (الصلاحيات، السياسات، MCP، وربط الإضافة المُرحّلة للاكتشاف التلقائي).
- `.opencode/plugins/vibe-engineering/`: إضافة OpenCode V2 الفعلية.
- `.opencode/agents/reviewer.md`: وكيل مراجعة فرعي للقراءة فقط (يمنع `edit` و`shell` وقراءة `.env`).
- `engine/`: المحرك الأساسي بلغة Python (التوجيه، الخرائط، الفحص الأمني، الـ Cache، السجلات، الـ Hooks).
- `docs/`: التوثيق، جدول التوافق، وتقرير القياس الفعلي.
- `tests/`: تطبيقات اختبار (معيبة ونظيفة) + `test_system.py`.

## التثبيت عبر pip وتشغيل MCP (جديد في v1.1.0)

```bash
# التثبيت المحلي عبر pip
pip install -e .

# تهيئة أي مشروع جديد أو قائم
vibe-init /path/to/your-project

# تشغيل خادم MCP مباشرة (stdio JSON-RPC 2.0 دون أي تبعيات خارجية)
vibe-mcp
# أو دون تثبيت:
python3 engine/mcp_server.py
```

تم إضافة `.agents/mcp_config.json` لـ Google Antigravity CLI، وكتلة `"mcp"` داخل `opencode.jsonc` لـ OpenCode. التفاصيل الكاملة في `docs/SETUP_MCP_AND_PIP.md`.
