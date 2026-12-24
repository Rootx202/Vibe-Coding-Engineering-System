# دليل الإعداد — Google Antigravity CLI

[English](SETUP_ANTIGRAVITY.md) | **العربية**

1. انسخ أو ضع في جذر مشروعك:
   - `AGENTS.md` و`GEMINI.md`
   - `.agents/skills/` (جميع المهارات الـ29)
   - `.agents/rules/auto-engineering.md`
   - `.agents/hooks.json`
   - `.agents/skills.json`
   - `engine/`
2. فعّل الثقة بالمشروع (Workspace Trust) في Antigravity CLI؛ لأن وضع Restricted Mode يمنع `.agents/hooks.json` الخاص بالمشروع.
3. تحقق من الـ hooks المحمّلة داخل TUI عبر `/hooks`، وأعد تحميل المهارات عبر `/skills reload`.
4. تأكد أن بوابة `PreToolUse` تمنع قراءة `.env` وأمر `rm -rf /` بـ `exit 0` و`{"decision": "deny"}`.

ملاحظة: التثبيت العام (`init --global`) يضع hooks بأوامر مسارات مطلقة في `~/.gemini/config/hooks.json` ويضع المهارات في `~/.agents/skills/` وخادم MCP في `~/.gemini/config/mcp_config.json`.
