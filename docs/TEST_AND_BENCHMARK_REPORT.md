# Test & Benchmark Report (Real Measured Results) / تقرير الاختبارات والقياس

[العربية](#ar) | [English](#en)

<a id="ar"></a>
## العربية

تم إنتاج اللقطة المحفوظة في `docs/BENCHMARK_RESULTS.json` بتشغيل `python3 tests/test_system.py --write-report` بتاريخ **2026-12-25** على تطبيق اختبار واحد معيب عمداً وآخر نظيف صغير. القياسات تخص هذين التطبيقين فقط وليست تقديرات لمعدلات الكشف أو الإنذارات الكاذبة في مشاريع حقيقية. أعد التشغيل مع `--write-report` فقط عند الرغبة في تحديث اللقطة المحفوظة عمداً.

### التحقق الوظيفي

| حالة الاختبار | الحالة |
| :--- | :--- |
| جميع المهارات الـ29 صالحة ومحدودة الحجم | **Passed** |
| دقة موجّه المهارات الذكي | **Passed** |
| Hooks الخاصة بـ Antigravity CLI وبوابة fail-closed | **Passed** |
| جسر إضافة OpenCode V2 | **Passed** |
| رسم خرائط ذكاء المشروع (10 خرائط) | **Passed** |
| كشف تطبيق الاختبار المعيب | **Passed** |
| عدم وجود إنذارات كاذبة + Cache تزايدي | **Passed** |

### مقاييس الأداء والجودة المقاسة

| المقياس | القيمة المقاسة |
| :--- | :--- |
| مطابقة الفئات المعروفة في التطبيق المعيب (10 فئات متوقعة) | **100%** (10/10) |
| الفئات المتوقعة المفقودة في ذلك التطبيق | **0** |
| النتائج في التطبيق النظيف الوحيد | **0** |
| إجمالي النتائج (التطبيق المعيب) | **14** |
| حجم فهرس المهارات (أوصاف الـ29 مهارة) | **~1068 توكن** (~5.3% من ميزانية 20k) |
| توفير توكنز الموجّه (أفضل 4 من 29) | **86%** |
| متوسط زمن تنفيذ الـ hook | **74.72 ms** |
| زمن توليد خرائط ذكاء المشروع (10 خرائط) | **6.93 ms** |
| زمن التحقق (بدون Cache ← مع Cache) | **1.73 ms ← 0.95 ms** (إصابة Cache: **True**) |

### ملاحظات النطاق الصادقة
- الاختبارات الوحدية تغطي السياسات والخرائط والـ hooks بمدخلات اصطناعية، ولا تشغّل بالضرورة جلسة كاملة داخل كل منصة؛ تم التحقق من تحميل إعداد OpenCode وتشغيل الإضافة فعلياً على OpenCode v2.6.7، بينما يبقى التحقق الحي من جلسة Antigravity الكاملة مطلوباً على جهاز المستخدم.
- الحدود الأمنية في Antigravity تعتمد على منع الاستثناءات الداخلية؛ فشل تشغيل العملية من المنصة نفسه (غياب Python أو timeout) يبقى fail-open بحكم المنصة.

---

<a id="en"></a>
## English

The recorded snapshot in `docs/BENCHMARK_RESULTS.json` was produced by running `python3 tests/test_system.py --write-report` on **2026-12-25** against one intentionally vulnerable fixture and one small clean fixture. The metrics are measurements of those fixtures only; they are not estimates of detection or false-positive rates across real projects. Re-run with `--write-report` only when intentionally refreshing the checked-in snapshot.

### Functional Verification

| Test Case                                | Status     |
| :--------------------------------------- | :--------- |
| All 29 skills valid & bounded            | **Passed** |
| Smart skill router accuracy              | **Passed** |
| Antigravity CLI hooks & fail-closed gate | **Passed** |
| OpenCode V2 plugin bridge                | **Passed** |
| Project Intelligence Mapping (10 maps)   | **Passed** |
| Vulnerable fixture detection             | **Passed** |
| Clean fixture FP & incremental cache     | **Passed** |

### Measured Performance & Quality Metrics

| Metric                                                              | Measured Value                              |
| :------------------------------------------------------------------ | :------------------------------------------ |
| Known-category match on vulnerable fixture (10 expected categories) | **100%** (10/10)                            |
| Expected categories missed in that fixture                          | **0**                                       |
| Findings on the single clean fixture                                | **0**                                       |
| Total Findings (vulnerable fixture)                                 | **14**                                      |
| Skill Index Footprint (all 29 descriptions)                         | **~1068 tokens** (~5.3% of 20k budget)      |
| Router Token Savings (top 4 vs all 29)                              | **86%**                                     |
| Average Hook Execution Time                                         | **74.72 ms**                                |
| Project Intelligence Map Generation Time (10 maps)                  | **6.93 ms**                                 |
| Validation Time (uncached → cached)                                 | **1.73 ms → 0.95 ms** (cache hit: **True**) |

### Honest Scope Notes
- Unit tests cover policies, maps, and hooks with synthetic payloads and do not necessarily run a full session inside each host; OpenCode config parsing and live plugin loading were verified on OpenCode v2.6.7, while a full live Antigravity session still needs confirmation on the user's machine.
- Antigravity safety gates guard internal errors; host-level execution failures (missing Python or timeout) remain fail-open by platform design.
