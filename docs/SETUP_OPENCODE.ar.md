# دليل الإعداد — OpenCode (V2)

[English](SETUP_OPENCODE.md) | **العربية**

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
