# 🤖 الوكيل البرمجي الذكي عبر GitHub Actions و Cloudflare (بدون API مدفوع وبدون محلي)

هذا النظام يحوّل **حسابك المجاني في Google Gemini (`gemini.google.com`)** إلى **وكيل برمجي متكامل ذي أيدٍ حقيقية (Autonomous Coding & DevOps Agent)** يعمل بالكامل على سحابة **GitHub Actions** ومتصل بمنصتك وبحسابك في **Cloudflare**:

* 💬 **محادثات طبيعية 100% في حسابك:** كل مهمة يبرمجها الوكيل تظهر كمحادثة طبيعية داخل سجل محادثاتك في موقع وتطبيق Gemini، ويمكنك تمرير `gemini_chat_id` لإكمال نفس المحادثة في المرات القادمة.
* 🔄 **لا ينقطع أبداً (Zero Downtime):**
  1. ملف `gemini-keepalive.yml` ينعش تذكرة `__Secure-1PSIDTS` دورياً ويحفظ التحديث تلقائياً في **GitHub Secrets** باستخدام `GH_TOKEN`.
  2. في حال غياب الكوكيز مؤقتاً، ينتقل الوكيل تلقائياً في نفس اللحظة إلى محرك الطوارئ المدمج مجاناً في GitHub Actions (`GitHub Models`) فلا تتوقف منصتك أبداً.
* 🦾 **أيدي برمجية كاملة (Agent Hands):**
  * إنشاء وتعديل الملفات والمشاريع (`write_file`, `edit_file`, `read_file`, `list_files`, `search_code`).
  * تنفيذ أوامر لينكس والاختبارات والبناء (`run_bash` مع Node.js 22 و pnpm و Python 3.12).
  * حفظ الكود ودفع التغييرات إلى المستودع تلقائياً (`git commit & push`) عبر `GH_TOKEN`.
  * نشر المشاريع مباشرة إلى Cloudflare Workers عبر `CF_API_TOKEN` (`deploy_cloudflare`).

---

## ⚙️ إعداد الـ Secrets في GitHub (مرة واحدة فقط)

اذهب في مستودعك إلى: **Settings** ⬅️ **Secrets and variables** ⬅️ **Actions** ⬅️ **New repository secret** وأضف:

| اسم الـ Secret | الوظيفة |
| :--- | :--- |
| **`GH_TOKEN`** | مفتاح GitHub Personal Access Token (صلاحيات `repo` و `workflow` أو Fine-grained مع `Contents`, `Actions`, `Secrets`, `Issues` بصلاحية Read/Write) — يسمح للوكيل بدفع الكود وتجديد كوكيز جيميني تلقائياً ومناداته من منصتك. |
| **`CF_API_TOKEN`** | مفتاح Cloudflare API Token — يمنح الوكيل القدرة على نشر المشاريع والـ Workers مباشرة عبر `wrangler deploy`. |

### 🦊 كيف تربط حساب جيميني المجاني تلقائياً (بدون F12 وبدون نسخ كوكيز بيدك!)؟
وفّرنا لك ميزة **تسليم قيادة متصفح Firefox عن بُعد (`Gemini Remote Firefox Login`)**:
1. اضغط على زر **"🦊 ربط حساب جيميني عبر Firefox المرئي"** من واجهة بوابة Cloudflare الخاصة بك (أو شغّل Workflow المسمى `Gemini Remote Firefox Login` من تبويب Actions في GitHub).
2. خلال 30 ثانية سيظهر لك **رابط مشفّر لمرة واحدة** يفتح أمامك شاشة **متصفح Firefox حقيقية** على موقع تسجيل الدخول في Google/Gemini.
3. **استلم القيادة بنفسك:** اكتب إيميلك وكلمة مرورك وتأكيد الدخول (2FA) بشكل طبيعي تماماً من هاتفك أو متصفحك.
4. بمجرد فتح صفحة محادثة `gemini.google.com`، سيكتشف السكربت نجاح دخولك **تلقائياً**، ويسحب الكوكيز النظيفة ويُشفّرها داخل `GitHub Secrets` (`GEMINI_COOKIES`، `GEMINI_1PSID`، `GEMINI_1PSIDTS`)، ثم يغلق المتصفح والنفق فوراً بأمان تام!

---

## 🚀 3 طرق لتشغيل الوكيل وربطه بمنصتك

### الطريقة 1: الربط البرمجي المباشر مع منصتكم (API / Webhook)
ترسل منصتكم طلب `POST` بسيط إلى GitHub API لإيقاظ الوكيل وتمرير المهمة ورابط استلام النتيجة (`callback_url`):

```bash
curl -X POST \
  -H "Accept: application/vnd.github+json" \
  -H "Authorization: Bearer YOUR_GH_TOKEN" \
  https://api.github.com/repos/vitobytestudio/workflowvito/dispatches \
  -d '{
    "event_type": "agent_task",
    "client_payload": {
      "task_id": "task-101",
      "prompt": "أنشئ مجلد مشروع جديد وبداخله صفحة ويب تفاعلية حديثة ثم ارفع التغييرات",
      "gemini_chat_id": "",
      "target_branch": "main",
      "callback_url": "https://your-platform.com/api/agent-webhook"
    }
  }'
```

وعندما ينتهي الوكيل من البرمجة والرفع، سيرسل تلقائياً إلى `callback_url` في منصتكم JSON يحتوي على:
* `answer`: شرح الوكيل ونتيجة جيميني الكاملة.
* `gemini_chat_id` و `gemini_chat_url`: رقم ورابط المحادثة في حسابك بجيميني (لإكمال الحوار لاحقاً بنفس السياق).
* `git`: قائمة الملفات التي أنشأها أو عدّلها الوكيل + رقم الـ `commit_sha` والفرع.

### الطريقة 2: التشغيل المباشر بضغطة زر من GitHub
1. افتح تبويب **Actions** في المستودع.
2. اختر **Gemini Autonomous Coding Agent** ثم اضغط **Run workflow**.
3. اكتب المهمة البرمجية التي تريدها واضغط تشغيل!

### الطريقة 3: المحادثة عبر GitHub Issues (نمط GitClaw)
افتح أي **Issue** جديد في المستودع وضع عليه الوسم (Label) المسمى `agent` — سيقرأ الوكيل طلبك، يبرمج الملفات المطلوبة، يرفعها للمستودع، ويرد عليك بتعليق مفصل داخل نفس الـ Issue!
