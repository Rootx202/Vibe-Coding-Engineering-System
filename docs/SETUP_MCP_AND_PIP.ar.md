# دليل خادم MCP والتثبيت عبر `pip`

[English](SETUP_MCP_AND_PIP.md) | **العربية**

### 1. التثبيت عبر `pip`

اسم الحزمة على PyPI هو **`vibe-eng`**:

```bash
# التثبيت من PyPI
pip install vibe-eng
```

أو من داخل مجلد المشروع المستخرج:

```bash
# تثبيت قابل للتعديل (مستحسن أثناء التخصيص)
pip install -e .

# أو تثبيت قياسي
pip install .
```

يُثبّت ثلاثة أوامر عامة:

- `vibe-eng` — الأمر الرئيسي (`map`, `route`, `check`, `init`, `mcp`)
- `vibe-mcp` — خادم MCP عبر stdio JSON-RPC 2.0 بدون أي تبعيات خارجية
- `vibe-init` — يهيّئ `AGENTS.md` و`GEMINI.md` و`opencode.jsonc` و`.agents/` و`.opencode/` في أي مشروع

تتضمن الحزمة (wheel) ملفات التعليمات والمهارات والإضافة. كما ينسخ `vibe-init` سكربتات `engine/` المحلية المطلوبة للـ hooks وإعداد OpenCode. تُدمج المجلدات الموجودة دون استبدال ملفات المستخدم، ويبلّغ الأمر عن أي `AGENTS.md` أو `opencode.jsonc` قديم يحتاج دمجاً يدوياً.

#### تهيئة أي مشروع قائم

```bash
cd /path/to/your-project
vibe-init .
vibe-eng map .
```

#### التثبيت العام (لكل المشاريع للمستخدم الحالي)

```bash
vibe-init --global
# أو دون تثبيت pip:
python3 engine/cli.py init --global
```

يثبّت هذا المهارات المشتركة في `~/.agents/skills`، والمحرك في `~/.local/share/vibe-coding-engineering-system/engine`، وقواعد/hooks/MCP الخاصة بـ Antigravity في `~/.gemini/config/`، وإضافة/تعليمات OpenCode في `~/.config/opencode/`. تُدمج إعدادات المنصات الموجودة؛ وإذا كان لديك إعداد OpenCode عام فسيُترك كما هو مع ملاحظة للدمج اليدوي.

### 2. تشغيل خادم MCP

يطبّق الخادم MCP JSON-RPC 2.0 عبر `stdio` **بدون أي تبعيات خارجية**.

#### أدوات MCP المتاحة

1. `vibe_map_project` — يبني خرائط ذكاء المشروع الـ10.
2. `vibe_route_skills` — يوجّه المهمة إلى أقل مجموعة مهارات مناسبة.
3. `vibe_run_checks` — يشغّل فحوصات `fast` / `targeted` / `full` / `security` / `release`.
4. `vibe_check_safety_policy` — يقيّم `allow` / `ask` / `deny` قبل تنفيذ أداة.
5. `vibe_list_skills` — يعرض المهارات الـ29.
6. `vibe_get_skill` — يعيد محتوى `SKILL.md` لمعرّف مهارة محدد.

### 3. Google Antigravity CLI (`.agents/mcp_config.json`)

جاهز بمدخل خادم محلي واحد (`python3 engine/mcp_server.py`) يعمل دون تثبيت. ويبقى `vibe-mcp` (بعد `pip install`) متاحاً إن فضّلت الأمر المثبّت. يتفاوض الخادم على إصدار بروتوكول MCP المطلوب بين `2026-07-28` و`2025-11-25` و`2025-06-18` و`2025-03-26` و`2024-11-05`، مع الرجوع إلى `2025-11-25` عند عدم الدعم.

### 4. OpenCode (`opencode.jsonc`)

مهيّأ مسبقاً ضمن كتلة `"mcp"` باستخدام `"type": "local"` و`["python3", "engine/mcp_server.py"]`.
