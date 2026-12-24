# نظام هندسة البرمجة Vibe Coding

[English](README.md) | **العربية**

منظومة هندسية متكاملة لتحسين جودة وأمان تطوير البرمجيات باستخدام وكلاء الذكاء الاصطناعي، متوافقة أصلياً مع:

- **OpenCode (V2)**
- **Google Antigravity CLI**

آخر مراجعة للوثائق الرسمية: **2026-12-25** — الإصدار الحالي: **v1.2.3**.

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
- `docs/`: التوثيق بالإنجليزية والعربية (ملفات منفصلة)، جدول التوافق، وتقرير القياس الفعلي.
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

تم إضافة `.agents/mcp_config.json` لـ Google Antigravity CLI، وكتلة `"mcp"` داخل `opencode.jsonc` لـ OpenCode. التفاصيل الكاملة في `docs/SETUP_MCP_AND_PIP.ar.md`.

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

### التثبيت ببرومبت واحد للوكلاء

انسخ هذا البرومبت إلى وكيل البرمجة لديك (OpenCode أو Antigravity أو أي وكيل يملك صلاحية تنفيذ الأوامر):

> ثبّت وأعدّ نظام Vibe Coding Engineering System في هذا المشروع تلقائياً:
> 1. شغّل `pip install vibe-eng` (وإذا لم يتوفر على PyPI شغّل `pip install "git+https://github.com/Rootx202/Vibe-Coding-Engineering-System.git@main"`).
> 2. من جذر المشروع شغّل `vibe-init .` لتثبيت المهارات والـ hooks والإضافة وإعداد MCP والمحرك (دمج فقط دون الكتابة فوق الملفات الموجودة).
> 3. شغّل `vibe-eng map .` لتوليد خرائط ذكاء المشروع العشر.
> 4. تحقق من `vibe-eng --help` و`vibe-mcp` و`.vibe/maps/project_intelligence_map.json`، ثم أبلغ عن أي ملفات تحتاج دمجاً يدوياً.

للتثبيت العام لكل المشاريع على الجهاز استبدل الخطوة 2 بـ `vibe-init --global`.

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
git tag -a v1.2.3 -m "Release v1.2.3"
git push origin main --tags
```

### CI والنشر على PyPI عبر GitHub Actions

- `.github/workflows/ci.yml` يشغّل الاختبارات ويبني الحزمة عند كل دفع إلى `main` وكل Pull Request.
- `.github/workflows/publish.yml` يبني الحزمة وينشرها إلى PyPI عند نشر GitHub Release (أو يدوياً من **Actions → Publish to PyPI → Run workflow**) باستخدام PyPI Trusted Publishing (عبر OIDC دون تخزين أي مفاتيح).

الإعداد الأولي في PyPI: أضف Trusted Publisher للمشروع `vibe-eng` بالمالك `Rootx202` والمستودع `Vibe-Coding-Engineering-System` وسير العمل `publish.yml` والبيئة `pypi`، ثم أنشئ GitHub Release من وسم مثل `v1.2.3`.

### روابط التوثيق

- [المعمارية](docs/ARCHITECTURE.ar.md)
- [جدول التوافق](docs/COMPATIBILITY_MATRIX.ar.md)
- [دليل OpenCode](docs/SETUP_OPENCODE.ar.md)
- [دليل Antigravity](docs/SETUP_ANTIGRAVITY.ar.md)
- [MCP و pip](docs/SETUP_MCP_AND_PIP.ar.md)
- [فهرس المهارات](docs/SKILLS_CATALOG.ar.md)
- [تقرير الاختبارات والقياس](docs/TEST_AND_BENCHMARK_REPORT.ar.md)
