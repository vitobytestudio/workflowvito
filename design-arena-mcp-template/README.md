# Design Arena MCP - لكل شخص بشكل طبيعي

MCP مضمون 100% لـ `intelligence.ai` - بدون كوكيز يدوية، يبقى متصلاً حتى لو تغيرت الجلسة.

## لكل شخص بشكل طبيعي

1. افتح `https://your-worker.workers.dev/auth/login`
2. سجّل دخولك في `intelligence.ai` بشكل طبيعي
3. اضغط زر **📌 حفظ MCP** وأنت داخل `intelligence.ai` - نحفظ جلستك كرابط شخصي مشفر
4. انسخ `https://your-worker.workers.dev/mcp?token=...` إلى Claude/Cursor

## الأدوات (5)

- `design_arena_chat` - رسائل
- `design_arena_generate_image` - صور (خيارين → تختار الأفضل)
- `design_arena_generate_video` - فيديو (خيارين → تختار الأفضل)
- `design_arena_generate_voice` - صوت
- `design_arena_create_website` - موقع/لعبة

## النشر (مثل باقي المشاريع الناجحة)

```bash
cd design-arena-mcp-template
npm install
npx wrangler login
npx wrangler deploy
```

أو Fork هذا المشروع وفعّل GitHub Actions مع `CF_API_TOKEN`.

## كيف يعمل بدون كوكيز؟

الجلسة محفوظة كـ `token` مشفر في الرابط نفسه (stateless) - لا يحتاج قاعدة بيانات، يعمل كـ open source template مباشرة.
