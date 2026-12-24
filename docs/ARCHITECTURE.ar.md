# معمارية النظام ووضع AUTO-ENGINEERING MODE

[English](ARCHITECTURE.md) | **العربية**

### 1. المبادئ الأساسية
- **مهارات مشتركة وHooks أصلية:** جميع المهارات الـ29 موجودة مرة واحدة في `.agents/skills/` (تكتشفها المنصتان OpenCode V2 وAntigravity CLI بشكل أصلي). Hooks كل منصة تستدعي **نفس** محرك Python للسياسات والفحص الأمني والخرائط (`engine/`).
- **استهلاك توكنز منخفض:** بدلاً من تحميل 29 مهارة في كل دورة، يختار `engine/core/router.py` عدد 1–4 مهارات مرتبطة بالمهمة باستخدام مطابقة حدود الكلمات (توفير مقاس **86%–96%** من توكنز الأوصاف حسب المهمة). مجموع أوصاف المهارات الـ29 نحو **1068 توكن** (أقل بكثير من ميزانية Antigravity البالغة 20,000 توكن).
- **أمان Fail-Closed:** تُمنع الأوامر المدمّرة والمسارات المحمية (`.env` والمفاتيح الخاصة و`.git/`) قبل التنفيذ. في Antigravity CLI تُعيد أخطاء الـ hook الداخلية `exit 0` مع `{"decision": "deny"}` (مع ملاحظة أن المنصة نفسها fail-open عند فشل تشغيل العملية).

### 2. خط فحوصات متعدد المستويات
1. **فحوصات سريعة (`fast`)** — فحص syntax + فحص أمني/جودة ثابت للملفات المعدّلة فقط.
2. **فحوصات موجّهة (`targeted`)** — نفس الفحوصات على ملفات git المتغيرة والمكونات المتأثرة.
3. **تحقق كامل (`full`)** — فحص كامل للمستودع مع Cache تزايدي مبني على hash المحتوى (يُبطل عند تغير الملفات أو الإعدادات أو التبعيات).
4. **بوابة الأمان (`security`)** — تفشل عند أي finding بدرجة `critical` أو `high`.
5. **بوابة الإصدار (`release`)** — بوابة كاملة تمنع الإصدار عند وجود عيوب `critical`/`high` أو أخطاء syntax.

### 3. خرائط ذكاء المشروع (10 خرائط مبنية على الأدلة)
تُولَّد عبر `python3 engine/cli.py map <path>` إلى `.vibe/maps/project_intelligence_map.json`:
1. `project_structure_map`
2. `architecture_map`
3. `dependency_map` (واردات Python عبر AST + manifests خارجية)
4. `data_flow_map`
5. `api_map`
6. `database_map`
7. `auth_authorization_map`
8. `feature_to_code_map`
9. `test_coverage_map`
10. `security_risk_map`
