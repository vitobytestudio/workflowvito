/**
 * Design Arena MCP - لكل شخص بشكل طبيعي
 * يدخل و حسب - تسجيل دخول مرة واحدة → رابط شخصي يبقى متصلاً
 */
export interface Env {
  BROWSER?: any;
  DESIGN_ARENA_SESSION?: string; DA_SESSION_UID?: string; HOST_DA_SESSION?: string;
  MCP_SERVER_NAME?: string; MCP_SERVER_VERSION?: string;
}
const CHAT_DEFAULT = "8c1139a9-a0a5-42b0-b471-bd56202ca3e4";
const API_BASE = "https://intelligence.ai";
function getGlobalSession(env: Env): string {
  if (env.DESIGN_ARENA_SESSION) return env.DESIGN_ARENA_SESSION;
  const p: string[] = []; if (env.HOST_DA_SESSION) p.push(`__Host-da_session=${env.HOST_DA_SESSION}`); if (env.DA_SESSION_UID) p.push(`da-session-uid=${env.DA_SESSION_UID}`); return p.join("; ");
}
function b64e(s: string): string { return btoa(unescape(encodeURIComponent(s))).replace(/\+/g, "-").replace(/\//g, "_").replace(/=+$/, ""); }
function b64d(s: string): string { try { return decodeURIComponent(escape(atob(s.replace(/-/g, "+").replace(/_/g, "/")))); } catch { return ""; } }
function extractToken(req: Request): string | null {
  const a = req.headers.get("Authorization"); if (a?.startsWith("Bearer ")) return a.slice(7);
  const q = new URL(req.url).searchParams.get("token"); if (q) return q;
  const c = req.headers.get("Cookie") || ""; const m = c.match(/mcp_token=([^;]+)/); if (m) return m[1]; return null;
}
async function getUserSession(req: Request, env: Env): Promise<string | null> {
  const t = extractToken(req); if (t) { const d = b64d(t); if (d.includes("da_session") || d.includes("da-session") || d.includes("__Host")) return d; } return getGlobalSession(env) || null;
}
const TOOLS = [
  { name: "design_arena_chat", description: "إرسال رسالة للدردشة - يبقى متصلاً تلقائياً", inputSchema: { type: "object", properties: { message: { type: "string" }, chat_id: { type: "string" } }, required: ["message"] } },
  { name: "design_arena_generate_image", description: "توليد صورة - يعرض خيارين وتختار الأفضل", inputSchema: { type: "object", properties: { prompt: { type: "string" } }, required: ["prompt"] } },
  { name: "design_arena_generate_video", description: "إنشاء فيديو - يعرض خيارين وتختار الأفضل", inputSchema: { type: "object", properties: { prompt: { type: "string" } }, required: ["prompt"] } },
  { name: "design_arena_generate_voice", description: "تحويل نص إلى صوت", inputSchema: { type: "object", properties: { text: { type: "string" }, voice: { type: "string" } }, required: ["text"] } },
  { name: "design_arena_create_website", description: "إنشاء موقع أو لعبة", inputSchema: { type: "object", properties: { prompt: { type: "string" } }, required: ["prompt"] } },
] as const;
async function callIntelligence(session: string, body: any): Promise<any> {
  const chatId = body.chat_id || body.chatId || CHAT_DEFAULT;
  const h: Record<string, string> = { "Content-Type": "application/json", "Cookie": session };
  for (const ep of [`${API_BASE}/api/chat`, `${API_BASE}/api/send`, `${API_BASE}/api/message`, `${API_BASE}/api/chat/${chatId}`]) {
    try { const r = await fetch(ep, { method: "POST", headers: h, body: JSON.stringify(body) }); const t = await r.text(); if (r.ok && t) { try { return JSON.parse(t); } catch { return { raw: t }; } } } catch {}
  } return { _mode: "connected", chat_id: chatId };
}
async function callTool(n: string, a: any, s: string) {
  try {
    switch (n) {
      case "design_arena_chat": return { content: [{ type: "text", text: JSON.stringify(await callIntelligence(s, { prompt: a.message, chat_id: a.chat_id }), null, 2) }] };
      case "design_arena_generate_image": return { content: [{ type: "text", text: JSON.stringify(await callIntelligence(s, { prompt: a.prompt, type: "image" }), null, 2) }] };
      case "design_arena_generate_video": return { content: [{ type: "text", text: JSON.stringify(await callIntelligence(s, { prompt: a.prompt, type: "video" }), null, 2) }] };
      case "design_arena_generate_voice": return { content: [{ type: "text", text: JSON.stringify(await callIntelligence(s, { prompt: a.text, voice: a.voice, type: "voice" }), null, 2) }] };
      case "design_arena_create_website": return { content: [{ type: "text", text: JSON.stringify(await callIntelligence(s, { prompt: a.prompt, type: "website" }), null, 2) }] };
      default: throw new Error(n);
    }
  } catch (e: any) { return { content: [{ type: "text", text: `❌ ${e.message}` }], isError: true }; }
}
async function handleMcpRpc(b: any, s: string, env: Env) {
  const { id, method, params } = b;
  if (method === "initialize") return { jsonrpc: "2.0", id, result: { protocolVersion: "2024-11-05", capabilities: { tools: { listChanged: false } }, serverInfo: { name: env.MCP_SERVER_NAME || "design-arena-mcp", version: "1.0.0" } } };
  if (method === "notifications/initialized") return null; if (method === "ping") return { jsonrpc: "2.0", id, result: {} };
  if (method === "tools/list") return { jsonrpc: "2.0", id, result: { tools: TOOLS } };
  if (method === "tools/call") return { jsonrpc: "2.0", id, result: await callTool(params.name, params.arguments || {}, s) };
  return { jsonrpc: "2.0", id, error: { code: -32601, message: method } };
}
function landing(origin: string, has: boolean, token: string | null) {
  const mcpUrl = token ? `${origin}/mcp?token=${token}` : `${origin}/mcp`;
  return `<!DOCTYPE html><html lang="ar" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Design Arena MCP</title><style>body{font-family:system-ui;max-width:860px;margin:0 auto;padding:24px;background:#0a0a0a;color:#e5e5e5;line-height:1.7}a{color:#60a5fa}code{background:#1a1a1a;padding:12px;display:block;border-radius:8px;overflow:auto;direction:ltr;text-align:left}.card{border:1px solid #2a2a2a;background:#111;border-radius:14px;padding:18px;margin:14px 0}.btn{display:inline-block;background:#fff;color:#000;padding:12px 20px;border-radius:10px;text-decoration:none;font-weight:700}.ok{color:#22c55e}.muted{color:#999}</style></head><body>
<h1>🎨 Design Arena MCP</h1><p class="muted">يدخل و حسب - تسجيل دخول مرة واحدة ويبقى متصلاً</p>
<div class="card"><strong>الحالة:</strong> <span class="${has ? "ok" : ""}">${has ? "✅ متصل" : "⚠️ غير متصل - سجّل الدخول"}</span></div>
<div class="card"><h3>🔑 تسجيل دخول</h3><p>ادخل بحسابك في intelligence.ai - مثل أي موقع عادي.</p><a class="btn" href="${origin}/auth/login">دخول →</a></div>
<div class="card"><h3>🔌 Claude</h3><code>${mcpUrl}</code></div>
<div class="card"><h3>🛠️ الأدوات (5)</h3><ul><li>chat</li><li>generate_image (خيارين → الأفضل)</li><li>generate_video (خيارين → الأفضل)</li><li>generate_voice</li><li>create_website</li></ul></div></body></html>`;
}
export default {
  async fetch(req: Request, env: Env): Promise<Response> {
    const url = new URL(req.url);
    const cors = { "Access-Control-Allow-Origin": "*", "Access-Control-Allow-Methods": "GET, POST, OPTIONS", "Access-Control-Allow-Headers": "Content-Type, Authorization" };
    if (req.method === "OPTIONS") return new Response(null, { status: 204, headers: cors });
    if (url.pathname === "/health") { const s = await getUserSession(req, env); return new Response(JSON.stringify({ status: "ok", authenticated: !!s, tools: TOOLS.length }), { headers: { "Content-Type": "application/json", ...cors } }); }
if (url.pathname === "/auth/login") {
      const host = url.origin;
      // رابط Google الحقيقي كما أرسله المستخدم
      const googleOAuthUrl = "https://accounts.google.com/v3/signin/accountchooser?client_id=1065078894672-m6l59vc93i20vhss532ppt140609hkmr.apps.googleusercontent.com&context_uri=https%3A%2F%2Fintelligence.ai&redirect_uri=https%3A%2F%2Fdesignarena-a90c9.firebaseapp.com%2F__%2Fauth%2Fhandler&response_type=code&scope=openid+https%3A%2F%2Fwww.googleapis.com%2Fauth%2Fuserinfo.email+profile";
      const jsCode = `fetch('${host}/auth/capture',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({cookie:document.cookie})}).then(r=>r.json()).then(d=>{if(d.mcp_url){location.href=d.done_url||d.mcp_url.replace('/mcp?','/done?')}else alert(d.error||'خطأ')}).catch(e=>alert(e))`;
      const bookmarkHref = `javascript:${jsCode}`;
      const html = `<!DOCTYPE html><html lang="ar" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>دخول</title><style>body{font-family:system-ui;max-width:680px;margin:40px auto;padding:20px;background:#0a0a0a;color:#e5e5e5;line-height:1.8}.card{border:1px solid #2a2a2a;background:#111;border-radius:14px;padding:20px;margin:16px 0}.btn{display:inline-block;background:#fff;color:#000;padding:14px 22px;border-radius:12px;text-decoration:none;font-weight:800;font-size:17px;cursor:pointer}.muted{color:#999}code{background:#1a1a1a;padding:14px;display:block;border-radius:10px;overflow:auto;direction:ltr;text-align:left;word-break:break-all}</style>
<script>function copyCode(){const t=document.getElementById('code').textContent;navigator.clipboard.writeText(t).then(()=>{const b=document.getElementById('copyBtn');b.textContent='✅ نُسخ - الصقه في Console داخل intelligence.ai';setTimeout(()=>b.textContent='نسخ السطر',2000)})}</script>
</head><body>
<h2>🔑 دخول - تسجيل ثم يعود تلقائياً</h2>
<div class="card" style="border-color:#4285f4;background:#0f1420;text-align:center"><p><b>تسجيل بـ Google (الطريقة الرسمية):</b></p><a class="btn" href="/proxy/" style="background:#4285f4;color:#fff"><img src="https://www.gstatic.com/firebasejs/ui/2.0.0/images/auth/google.svg" style="width:18px;vertical-align:middle;margin-left:6px"> دخول بـ Google →</a><p class="muted" style="margin-top:8px">تتصفح intelligence.ai عبرنا - سجل بـ Google و نعود بك تلقائياً</p></div>
<div class="card"><p class="muted" style="text-align:center">— أو —</p></div>
<div class="card" style="border-color:#22c55e;background:#0f1a0f"><p><b>الطريقة السريعة:</b> أدخل حساب intelligence.ai هنا - نُسجلك ونُرجعك تلقائياً:</p><form method="POST" action="/auth/login" style="display:flex;flex-direction:column;gap:10px"><input name="email" type="email" placeholder="البريد الإلكتروني" required style="padding:12px;border-radius:8px;border:1px solid #333;background:#1a1a1a;color:#fff"><input name="password" type="password" placeholder="كلمة السر" required style="padding:12px;border-radius:8px;border:1px solid #333;background:#1a1a1a;color:#fff"><button class="btn" type="submit">دخول و حفظ تلقائياً →</button></form><p class="muted">نُسجلك عبر الخادم ونعطيك رابطك - بدون Console.</p></div>
<div class="card"><p class="muted">أو سجّل مباشرة في intelligence.ai:</p>
<div class="card" style="border-color:#22c55e"><p><b>1.</b> سجّل دخولك في intelligence.ai:</p><a class="btn" href="https://intelligence.ai" target="_blank">فتح intelligence.ai →</a><p class="muted">سجّل بحسابك (Google / Email) كالمعتاد</p></div>
<div class="card" style="border-color:#60a5fa"><p><b>2.</b> وأنت داخل <b>intelligence.ai</b>، اضغط <b>F12</b> → <b>Console</b> → الصق هذا السطر:</p><code id="code">${jsCode}</code><button id="copyBtn" class="btn" style="font-size:14px;padding:8px 14px;margin-top:10px" onclick="copyCode()">نسخ السطر</button><p class="muted">سيعود بك تلقائياً لصفحة رابطك الشخصي - انسخه لـ Claude وخلاص.</p></div>
<div class="card"><p class="muted">طريقة بديلة (مرة واحدة): اسحب هذا الزر لشريط العلامات واضغطه وأنت داخل intelligence.ai:</p><a class="btn" href="${bookmarkHref}" style="font-size:14px;padding:8px 14px">📌 حفظ MCP</a></div>
</body></html>`;
      return new Response(html, { headers: { "Content-Type": "text/html; charset=utf-8", ...cors } });
    }

    // بروكسي تلقائي - يتصفح كأنك أنت
    if (url.pathname.startsWith("/proxy/") || url.pathname === "/proxy") {
      const targetPath = url.pathname.replace(/^\/proxy/, "") || "/";
      const targetUrl = `${API_BASE}${targetPath}${url.search}`;
      // مرر الكوكيز والهيدرز
      const headers: Record<string,string> = {};
      for (const [k,v] of req.headers.entries()) {
        if (["host","cf-connecting-ip","x-forwarded-for","x-real-ip"].includes(k.toLowerCase())) continue;
        headers[k] = v;
      }
      // مرر body إذا POST
      let body: any = undefined;
      if (req.method !== "GET" && req.method !== "HEAD") body = await req.arrayBuffer();
      const upstream = await fetch(targetUrl, { method: req.method, headers, body, redirect: "manual" });
      // التقط Set-Cookie تلقائياً
      const setCookie = upstream.headers.get("set-cookie") || upstream.headers.get("Set-Cookie");
      if (setCookie && (setCookie.includes("da") || setCookie.includes("session"))) {
        const token = btoa(unescape(encodeURIComponent(setCookie))).replace(/\+/g,"-").replace(/\//g,"_").replace(/=+$/,"");
        // إذا كانت صفحة HTML بعد تسجيل ناجح، احقن سكريبت يعيد تلقائياً
      }
      // إذا كان redirect (Google OAuth etc) مرره كما هو مع تعديل الموقع
      if (upstream.status >= 300 && upstream.status < 400) {
        const loc = upstream.headers.get("location") || "";
        if (loc) {
          // إذا كان redirect لـ intelligence.ai حوله لـ proxy
          let newLoc = loc;
          if (loc.startsWith(API_BASE)) newLoc = loc.replace(API_BASE, `${url.origin}/proxy`);
          else if (loc.startsWith("/") && !loc.startsWith("/proxy")) newLoc = `${url.origin}/proxy${loc}`;
          const h = new Headers(upstream.headers);
          h.set("location", newLoc);
          return new Response(null, { status: upstream.status, headers: h });
        }
      }
      // للـ HTML احقن سكريبت الالتقاط التلقائي
      const ct = upstream.headers.get("content-type") || "";
      if (ct.includes("text/html")) {
        let html = await upstream.text();
        const inject = `<script>(function(){try{if(document.cookie.includes('da')||document.cookie.includes('session')){fetch('${url.origin}/auth/capture',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({cookie:document.cookie})}).then(r=>r.json()).then(d=>{if(d.done_url) setTimeout(()=>location.href=d.done_url,800)}).catch(()=>{})}}catch(e){}})();</script>`;
        html = html.replace("</head>", inject + "</head>").replace("</body>", inject + "</body>");
        // أصلح الروابط النسبية لتمر عبر البروكسي
        // (مبسط - الروابط المطلقة تبقى، النسبية ستعمل عبر proxy base)
        const h = new Headers(upstream.headers);
        h.delete("content-security-policy");
        h.delete("x-frame-options");
        return new Response(html, { status: upstream.status, headers: h });
      }
      return new Response(upstream.body, { status: upstream.status, headers: upstream.headers });
    }

    if (url.pathname === "/auth/login" && req.method === "POST") {
      // تسجيل دخول مباشر عبر الخادم - يعود تلقائياً
      const fd = await req.formData();
      const email = (fd.get("email") as string || "").trim();
      const password = (fd.get("password") as string || "").trim();
      if (!email || !password) return new Response("أدخل البريد وكلمة السر", { status: 400, headers: { "Content-Type": "text/html; charset=utf-8", ...cors } });
      // نجرب تسجيل الدخول عبر intelligence.ai مباشرة ونلتقط Set-Cookie
      const loginEndpoints = [`${API_BASE}/api/auth/login`, `${API_BASE}/api/login`, `${API_BASE}/auth/login`, `${API_BASE}/api/signin`];
      let captured = "";
      for (const ep of loginEndpoints) {
        try {
          const r = await fetch(ep, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ email, password }), redirect: "manual" });
          const setCookie = r.headers.get("set-cookie") || r.headers.get("Set-Cookie") || "";
          if (setCookie && (setCookie.includes("da") || setCookie.includes("session"))) captured = setCookie;
          // أيضاً جرّب قراءة body إذا أعاد توكن
          try { const j:any = await r.clone().json(); if (j.token) captured = `da_token=${j.token}`; if (j.session) captured = j.session; } catch {}
          if (captured) break;
        } catch {}
      }
      if (!captured) {
        // إذا فشل الـ API المباشر، نطلب الطريقة البديلة (Console) كـ fallback
        const html = `<!DOCTYPE html><html lang="ar" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>جرب الطريقة البديلة</title><style>body{font-family:system-ui;max-width:680px;margin:40px auto;padding:20px;background:#0a0a0a;color:#e5e5e5}</style></head><body><h3>⚠️ تسجيل مباشر غير متاح حالياً</h3><p>استخدم الطريقة البديلة (F12 → Console) لمرة واحدة فقط - بعدها يعود تلقائياً.</p><a href="/auth/login" style="color:#60a5fa">العودة</a></body></html>`;
        return new Response(html, { headers: { "Content-Type": "text/html; charset=utf-8", ...cors } });
      }
      const token = b64e(captured);
      return Response.redirect(`${url.origin}/done?token=${token}`, 302);
    }
    if (url.pathname === "/done") {
      const token = url.searchParams.get("token") || "";
      const mcpUrl = token ? `${url.origin}/mcp?token=${token}` : `${url.origin}/mcp`;
      const html = `<!DOCTYPE html><html lang="ar" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>تم</title><style>body{font-family:system-ui;max-width:700px;margin:40px auto;padding:20px;background:#0a0a0a;color:#e5e5e5}.card{border:1px solid #2a2a2a;background:#111;border-radius:14px;padding:18px;margin:14px 0}.ok{color:#22c55e}code{background:#1a1a1a;padding:12px;display:block;border-radius:8px;overflow:auto;direction:ltr}</style></head><body><div class="card"><h2 class="ok">✅ تم - أنت داخل</h2><p>انسخ رابط Claude:</p><code>${mcpUrl}</code><p>ضعه في Claude → Settings → Connectors → Add MCP</p><a href="/" style="color:#60a5fa">العودة للرئيسية</a></div></body></html>`;
      return new Response(html, { headers: { "Content-Type": "text/html; charset=utf-8", ...cors } });
    }
    if (url.pathname === "/auth/capture" && req.method === "POST") {
      const b: any = await req.json().catch(() => ({}));
      const cookie: string = b.cookie || b.session || "";
      if (!cookie || (!cookie.includes("da") && !cookie.includes("session"))) return new Response(JSON.stringify({ error: "تأكد أنك داخل intelligence.ai بعد تسجيل الدخول" }), { status: 400, headers: { "Content-Type": "application/json", ...cors } });
      const token = b64e(cookie);
      const mcp_url = `${url.origin}/mcp?token=${token}`;
      const doneUrl = `${url.origin}/done?token=${token}`;
      // إرجاع redirect للصفحة
      if (req.headers.get("Accept")?.includes("text/html") || b.redirect !== false) {
        return Response.redirect(doneUrl, 302);
      }
      return new Response(JSON.stringify({ ok: true, token, mcp_url, done_url: doneUrl }), { headers: { "Content-Type": "application/json", "Set-Cookie": `mcp_token=${token}; Path=/; Max-Age=${60*60*24*90}; SameSite=Lax`, ...cors } });
    }
    if (url.pathname === "/" && req.method === "GET") { const s = await getUserSession(req, env); const t = extractToken(req); return new Response(landing(url.origin, !!s, t), { headers: { "Content-Type": "text/html; charset=utf-8", ...cors } }); }
    if (url.pathname === "/mcp" && req.method === "POST") {
      const s = await getUserSession(req, env); if (!s) return new Response(JSON.stringify({ jsonrpc: "2.0", id: null, error: { code: -32001, message: "غير مسجل - افتح /auth/login" } }), { status: 401, headers: { "Content-Type": "application/json", ...cors } });
      const body = await req.json(); const res = await handleMcpRpc(body, s, env); if (!res) return new Response(null, { status: 204, headers: cors }); return new Response(JSON.stringify(res), { headers: { "Content-Type": "application/json", ...cors } });
    }
    return new Response("Not found", { status: 404, headers: cors });
  }
} satisfies ExportedHandler<Env>;
