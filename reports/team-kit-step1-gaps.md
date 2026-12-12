# team-kit — الخطوة 1: ما عندنا، ما ينقص، وما زال مربوطًا ببيان

التاريخ: 2026-12-11. المصدر: قراءة فقط من بيان (`F:\ZatProj\ClaudeCode\Bayan\Bayan`)، ولم يُغيَّر فيه شيء.

## 1. جاهز وعام ويعمل

| الجزء | الحالة |
|---|---|
| `CLAUDE.md` + `docs/rules/` (9 ملفات) | عامة، بجدول «Project values» و«Words» |
| `AGENTS.md` | قواعد Codex، 41 سطرًا |
| `.claude/agents/` (12 وكيلًا) | عامة، لا اسم لبيان فيها |
| `.claude/skills/` | 73 مهارة مبنية، و41 موصوفة فقط في `NOT-BUILT.md` |
| `tools/hooks` + `tools/guards` | الحارسان يعملان: 30/30 و 463/463 |
| `tools/factory` (المحرك) | 163/163 اختبارًا؛ 17 مهارة تستدعيه |

## 2. ما زال مربوطًا ببيان داخل team-kit

| # | المكان | المشكلة |
|---|---|---|
| 1 | `tools/pipeline/` (50 سكربتًا، 52 فحصًا) | نسخة من محرك بيان: تفترض `backend/` و`frontend/` (11 سكربتًا)، `.slnx`، أسماء `CR-` و`sprint/`، وأداة Boards الخاصة ببيان (10 سكربتات). فحص `lane-state`: 91 ينجح، 36 يفشل |
| 2 | `tools/pipeline/lane-run.js` السطران 526 و633 | تعليمات المبرمج تقول «Project (بيان)» |
| 3 | `tools/pipeline/bayan_names.py` | اسم الملف ما زال باسم بيان |
| 4 | `tools/hooks/prompt_guard.README.md` السطران 64–65 | يقول إن الحارس يعمل «داخل مستودع بيان» |
| 5 | `docs/RULES-RATIONALE.md` | تاريخ قرارات بيان كله، لا مكان له في قالب عام |
| 6 | `tools/db/Add-Migration*.ps1` | أداة قاعدة بيانات بيان (EF + Oracle/SQL Server) |
| 7 | مرجع ميت | `tools/pipeline/command_guard.py` مذكور، والملف الآن في `tools/hooks/` |

## 3. محركان لنفس العمل — يحتاج قرارك

في team-kit محركان يفعلان الشيء نفسه (المسار، البوابة، الـ PR، Boards، اختيار الاختبارات، فحص الـ spec):

| | `tools/factory` | `tools/pipeline` |
|---|---|---|
| اللغة | Python | Bash + JS + Python |
| عام؟ | نعم، 163/163 | لا، تخطيط بيان |
| من يستدعيه | 17 مهارة | 6 مهارات/وكلاء (أهمها `lane-run.js`، `common.sh`، `task_pr.sh`) |

**المستحسن**: `tools/factory` هو المحرك الوحيد. نأخذ من `tools/pipeline` فقط ما لا يملكه المحرك
(تشغيل الجدال والصيد مع Codex، فحص الحزم الضعيفة، `lane-run.js` إن لزم)، ونحذف الباقي. هذا يجعل الخطوتين 3 و4
من الخطة أصغر بكثير من «إصلاح 50 سكربتًا».

## 4. في بيان وليس في team-kit — يستحق التعلم منه

| ما في بيان | ماذا يفعل | الاقتراح |
|---|---|---|
| `tools/dev-pc` (`Setup-DevPc.ps1` + manifest) | يجهز جهاز مطوّر جديد | نسخة عامة في team-kit |
| `tools/claude-marketplace` | سوق plugins لمشاركة المهارات بين الأجهزة | نموذج عام: team-kit كـ plugin marketplace |
| `tools/Bayan.MockServer` | خادم وهمي للأنظمة الخارجية | نمط موصوف فقط؛ يُبنى لكل مشروع |
| مهارة `ui-ux-pro-max` | تصميم الواجهات | تُنسخ إن أردت |
| `icode`، `bayan-react-rtl`، `bayan-schema-change` | دليل الخط، شاشات RTL، تغيير الجداول | موجودة في الكيت بأسماء عامة: `pipeline-manual`، `react-rtl-screen`، `schema-change` |
| فحوص `kit-text`، `text-206`، `text-224`، `rules-moved`، `l199-*` | تفحص نصوص بيان | لا تُنقل |
| `built-in-browser`، `chrome-browser` | مهارات التطبيق | لا تُنقل؛ يوفرها Claude |

## 5. ما لم يُفحص بعد

- `pipelines/*.yml` (Azure Pipelines) لم تُقرأ سطرًا سطرًا.
- المهارات الـ 73 فُحصت بالبحث عن اسم بيان فقط، لا بقراءة كل واحدة.
