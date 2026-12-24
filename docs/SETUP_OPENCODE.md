# Setup Guide — OpenCode (V2) / دليل الإعداد

[العربية](#ar) | [English](#en)

<a id="ar"></a>
## العربية

1. انسخ أو ضع ملفات جذر المستودع في مشروعك:
   - `AGENTS.md`
   - `opencode.jsonc`
   - `.agents/skills/` (جميع المهارات الـ29)
   - `.opencode/plugins/vibe-engineering/`
   - `.opencode/agents/reviewer.md`
   - `engine/`
2. تأكد من توفر Python 3 (`python3`) وNode.js على `PATH`.
3. يكتشف OpenCode الإضافة تلقائياً من `.opencode/plugins/`؛ لذلك لا تُذكر مرة أخرى في `opencode.jsonc`. الاعتمادية `@opencode/plugin@2.6.7` معلنة في `package.json` الخاص بها؛ OpenCode v2.6.7 يحمّل الإضافة مباشرة، وتحتاج فقط إلى `npm install` داخل المجلد إذا كان إصدار OpenCode لديك يتطلب حل التبعيات صراحةً.
4. تأكد داخل OpenCode من:
   - ظهور الإضافة `vibe.engineering` كإضافة نشطة.
   - رفض قراءة/تعديل `.env` و`.env.*` بواسطة صلاحيات `opencode.jsonc` وhook `execute.before` معاً.
   - تشغيل `python3 engine/cli.py map .` ينتج `.vibe/maps/project_intelligence_map.json`.

### التثبيت السريع
```bash
# داخل مشروع معين
python3 engine/cli.py init /path/to/your-project
# أو بعد pip install
vibe-init /path/to/your-project

# تثبيت عام لكل المشاريع
python3 engine/cli.py init --global
# أو
vibe-init --global
```

---

<a id="en"></a>
## English

1. Copy or place this repository's root files in your project:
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

### Quick Install
```bash
# Into a specific project (project-local)
python3 engine/cli.py init /path/to/your-project
# Or after pip install
vibe-init /path/to/your-project

# Global install for all projects
python3 engine/cli.py init --global
# Or
vibe-init --global
```
