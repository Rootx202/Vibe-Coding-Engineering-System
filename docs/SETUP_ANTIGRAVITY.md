# Setup Guide — Google Antigravity CLI / دليل الإعداد

[العربية](#ar) | [English](#en)

<a id="ar"></a>
## العربية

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

---

<a id="en"></a>
## English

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
