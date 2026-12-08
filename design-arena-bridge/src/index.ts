export interface Env {
	BROWSER?: any;
	DESIGN_ARENA_API_URL: string;
	DESIGN_ARENA_API_KEY?: string;
	DESIGN_ARENA_SESSION?: string;
	DA_SESSION_UID?: string;
	HOST_DA_SESSION?: string;
	ENCRYPTION_KEY: string;
	BRIDGE_MODE: string;
}

async function getKey(env: Env) {
	const raw = new TextEncoder().encode(env.ENCRYPTION_KEY);
	const keyData = new Uint8Array(32);
	for (let i = 0; i < 32; i++) keyData[i] = raw[i % raw.length];
	return await crypto.subtle.importKey("raw", keyData, { name: "AES-GCM" }, false, ["encrypt", "decrypt"]);
}
async function encrypt(text: string, env: Env): Promise<string> {
	const key = await getKey(env);
	const iv = crypto.getRandomValues(new Uint8Array(12));
	const encoded = new TextEncoder().encode(text);
	const ciphertext = await crypto.subtle.encrypt({ name: "AES-GCM", iv }, key, encoded);
	const combined = new Uint8Array(iv.length + ciphertext.byteLength);
	combined.set(iv, 0);
	combined.set(new Uint8Array(ciphertext), iv.length);
	return btoa(String.fromCharCode(...combined));
}
async function decrypt(token: string, env: Env): Promise<string> {
	const key = await getKey(env);
	const combined = Uint8Array.from(atob(token), c => c.charCodeAt(0));
	const iv = combined.slice(0, 12);
	const ciphertext = combined.slice(12);
	const decrypted = await crypto.subtle.decrypt({ name: "AES-GCM", iv }, key, ciphertext);
	return new TextDecoder().decode(decrypted);
}

function loginPageHTML(): string {
	return `<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Design Arena Bridge - تسجيل دخول آمن</title>
<style>
  body { font-family: 'Segoe UI', Tahoma, sans-serif; background: #f8f9fb; color: #1B2A4A; margin:0; padding:0; display:flex; justify-content:center; align-items:center; min-height:100vh; }
  .card { background: white; border-radius: 16px; box-shadow: 0 8px 32px rgba(27,42,74,0.12); max-width: 480px; width: 90%; padding: 32px; border-top: 4px solid #1B2A4A; }
  h1 { color: #1B2A4A; font-size: 22px; margin: 0 0 8px; text-align:center; }
  .subtitle { color: #64748b; font-size: 13px; text-align:center; margin-bottom: 24px; }
  .badge { background: #E8EEF6; color: #1B2A4A; padding: 6px 12px; border-radius: 20px; font-size: 11px; display:inline-block; margin-bottom: 16px; }
  label { display:block; font-size: 13px; font-weight: 700; margin: 16px 0 6px; }
  input { width: 100%; padding: 12px; border: 1.5px solid #D4DAE6; border-radius: 10px; font-size: 14px; box-sizing:border-box; direction:ltr; }
  input:focus { outline:none; border-color: #1B2A4A; }
  .hint { font-size: 11px; color: #64748b; margin-top: 6px; line-height:1.5; }
  button { width: 100%; background: #1B2A4A; color: white; border:none; padding: 14px; border-radius: 10px; font-size: 15px; font-weight: 700; margin-top: 20px; cursor:pointer; }
  button:hover { background: #2C3E63; }
  .oauth { background: white; color: #1B2A4A; border: 1.5px solid #D4DAE6; margin-top: 12px; display:flex; align-items:center; justify-content:center; gap:8px; }
  .footer { text-align:center; font-size: 11px; color: #8FA8C8; margin-top: 20px; }
  .secure { background: #f0fdf4; border: 1px solid #bbf7d0; color: #166534; padding: 10px; border-radius: 8px; font-size: 12px; margin: 16px 0; text-align:center; }
  .auto { background: #eef2ff; border: 1px solid #c7d2fe; color: #3730a3; padding: 14px; border-radius: 10px; font-size: 13px; margin: 16px 0; text-align:center; line-height:1.6; }
</style>
</head>
<body>
  <div class="card">
    <div style="text-align:center"><span class="badge">🔒 مشفر وآمن - تلقائي</span></div>
    <h1>مرحباً بك في جسر Design Arena</h1>
    <p class="subtitle">سجل دخولك بشكل طبيعي — أنا آخذ الكوكيز تلقائياً ومشفرة</p>
    
    <div class="auto">✨ <b>جديد: دخول تلقائي</b><br>اضغط الزر بالأسفل → سجل ببصمتك في Google → الكوكيز تُلتقط وحدها وتُشفّر<br>بدون نسخ يدوي</div>

    <a href="/proxy/chat/505f6d2e-3b54-4416-8f72-1e66bba3e013" style="display:block; text-align:center; background:#1B2A4A; color:white; padding:14px; border-radius:10px; text-decoration:none; font-weight:700; margin-top:10px;">🚀 دخول تلقائي عبر Google - اضغط هنا</a>
    <div class="hint" style="text-align:center">يفتح intelligence.ai داخل الجسر - تسجل ببصمتك و أنا ألتقط الجلسة تلقائياً</div>

    <div class="secure" style="margin-top:20px">✅ أو الصق الرمز يدوياً (للاحتياط)<br>يُشفّر فوراً بـ AES-256</div>

    <form method="POST" action="/login">
      <label>🔑 الرمز السري (اختياري)</label>
      <input type="password" name="token" placeholder="الصق هنا إذا أردت يدوياً">
      <button type="submit">حفظ مشفر 🔐</button>
    </form>

    <div class="footer">
      Design Arena Bridge • Cloudflare Workers<br>
      أنا مرتبط بهذه الصفحة — تسجل هنا وأنا أتولى الباقي
    </div>
  </div>
</body>
</html>`;
}

export default {
	async fetch(request: Request, env: Env): Promise<Response> {
		const url = new URL(request.url);

		// --- Proxy تلقائي: يلتقط الكوكيز بدون نسخ يدوي ---
		if (url.pathname.startsWith("/proxy")) {
			const targetBase = "https://intelligence.ai";
			let targetPath = url.pathname.replace(/^\/proxy/, "") || "/"; if(targetPath=="") targetPath="/";
			const targetUrl = targetBase + targetPath + url.search;

			// نبني طلب جديد للوجهة مع تمرير الكوكيز الأصلية
			const headers = new Headers(request.headers);
			headers.delete("host");
			headers.delete("cf-connecting-ip");
			// نحتاج نحتفظ بكوكيز الجسر نفسها
			const bridgeCookie = request.headers.get("Cookie") || "";

			let upstream: Response | null = null;
			let currentUrl = targetUrl;
			let method = request.method;
			let body: ArrayBuffer | undefined = request.method !== "GET" && request.method !== "HEAD" ? await request.arrayBuffer() : undefined;
			for (let i=0; i<5; i++) {
				const proxyReq = new Request(currentUrl, { method, headers, body, redirect: "manual" });
				upstream = await fetch(proxyReq);
				// capture cookies each hop
				let sc: string[] = [];
				try { sc = (upstream.headers as any).getSetCookie?.() || []; } catch {}
				if (sc.length===0) { const s=upstream.headers.get("set-cookie"); if(s) sc=[s]; }
				if (sc.length>0) {
					try { const enc=await encrypt(sc.join("; "), env); headers.set("Cookie", (headers.get("Cookie")? headers.get("Cookie")+"; ":"")+`bridge_session=${enc}`); } catch {}
				}
				const loc = upstream.headers.get("Location");
				if (loc && upstream.status>=300 && upstream.status<400) {
					if (loc.startsWith(targetBase)) currentUrl = loc;
					else if (loc.startsWith("/")) currentUrl = targetBase + loc;
					else if (loc.startsWith("http")) { // external like accounts.google.com - redirect client there directly
						const rh=new Headers(upstream.headers);
						rh.set("Location", loc);
						return new Response(null, {status: 302, headers: rh});
					} else currentUrl = loc;
					method="GET"; body=undefined; continue;
				}
				break;
			}
			if (!upstream) return new Response("proxy error", {status:502});
			const respHeaders = new Headers(upstream.headers);

			// التقاط نهائي إن بقي
			let setCookies: string[] = [];
			try { setCookies = (upstream.headers as any).getSetCookie?.() || []; } catch {}
			if (setCookies.length===0) { const s=upstream.headers.get("set-cookie"); if(s) setCookies=[s]; }
			if (setCookies.length>0) {
				try { const enc=await encrypt(setCookies.join("; "), env); respHeaders.append("Set-Cookie", `bridge_session=${enc}; HttpOnly; Secure; SameSite=None; Path=/; Max-Age=2592000`); } catch {}
			}

			// إصلاح إعادة التوجيه لتبقى داخل /proxy
			const location = respHeaders.get("Location");
			if (location) {
				if (location.startsWith(targetBase)) {
					respHeaders.set("Location", location.replace(targetBase, url.origin + "/proxy"));
				} else if (location.startsWith("/")) {
					respHeaders.set("Location", url.origin + "/proxy" + location);
				}
			}

			// إزالة هيدر يمنع الـ iframe إن وجد
			respHeaders.delete("content-security-policy");
			respHeaders.delete("content-security-policy-report-only");
			respHeaders.delete("x-frame-options");

			return new Response(upstream.body, {
				status: upstream.status,
				statusText: upstream.statusText,
				headers: respHeaders
			});
		}

		if (url.pathname === "/login" && request.method === "GET") {
			return new Response(loginPageHTML(), { headers: { "Content-Type": "text/html; charset=utf-8" } });
		}

		if (url.pathname === "/login" && request.method === "POST") {
			const formData = await request.formData();
			const token = formData.get("token")?.toString();
			if (!token) return new Response("الرمز مطلوب", { status: 400 });
			const encrypted = await encrypt(token, env);
			return new Response('<html dir="rtl" style="font-family:sans-serif;text-align:center;padding:50px"><h2 style="color:#1B2A4A">✅ تم حفظ الجلسة مشفرة</h2><p>يمكنك الآن استخدام الجسر.</p><p><a href="/health" style="color:#1B2A4A;font-weight:700">الذهاب للجسر →</a></p><p><a href="/proxy/chat/505f6d2e-3b54-4416-8f72-1e66bba3e013">أو جرب الدخول التلقائي</a></p></html>', {
				headers: {
					"Content-Type": "text/html; charset=utf-8",
					"Set-Cookie": `bridge_session=${encrypted}; HttpOnly; Secure; SameSite=None; Path=/; Max-Age=2592000`
				}
			});
		}

		if (url.pathname === "/" || url.pathname === "/health") {
			const hasSession = !!(env.DESIGN_ARENA_SESSION || env.DA_SESSION_UID || env.HOST_DA_SESSION);
			return Response.json({
				status: "ok",
				bridge: "design-arena-bridge",
				mode: env.BRIDGE_MODE,
				authenticated: hasSession,
				session_source: hasSession ? "Cloudflare Secret ✅" : "Browser cookie only",
				message: hasSession ? "الجسر متصل فعلاً بالوكيل كعضو فريق ✅" : "الجسر يعمل عبر Cloudflare ✅ - دخول تلقائي مفعل",
				login: url.origin + "/login",
				auto_login: url.origin + "/proxy/login",
				endpoints: {
					"GET /login": "صفحة تسجيل الدخول - تلقائي + يدوي",
					"GET /proxy/*": "وكيل تلقائي يلتقط الكوكيز مشفرة",
					"POST /bridge/chat": "إرسال طلب للوكيل"
				},
				security: "الرمز يُشفّر بـ AES-GCM ويُحفظ كـ HttpOnly Secure Cookie"
			});
		}

		if (url.pathname === "/bridge/capabilities") {
			return Response.json({
				agent: "Design Arena Team Agent",
				capabilities: ["🖼️ صور AI", "🎬 فيديو AI", "🎙️ تعليق صوتي", "🎮 ألعاب", "🌐 مواقع"],
				note: "دخول تلقائي عبر /proxy/login"
			});
		}

		if (url.pathname === "/bridge/chat" && request.method === "POST") {
			let sessionToken: string | null = null;
			const cookieHeader = request.headers.get("Cookie");
			if (cookieHeader) {
				const match = cookieHeader.match(/bridge_session=([^;]+)/);
				if (match) {
					try { sessionToken = await decrypt(match[1], env); } catch {}
				}
			}
			// If sessionToken is JSON export from Cookie Editor, convert to Cookie header
			// Combine two separate Cloudflare Secrets if provided
			if (env.DA_SESSION_UID || env.HOST_DA_SESSION) {
				const parts=[];
				if (env.HOST_DA_SESSION) parts.push(`__Host-da_session=${env.HOST_DA_SESSION}`);
				if (env.DA_SESSION_UID) parts.push(`da-session-uid=${env.DA_SESSION_UID}`);
				if (parts.length) sessionToken = parts.join("; ") + (sessionToken ? "; "+sessionToken : "");
			}
			let sessionCookie = sessionToken;
			if (sessionToken) {
				const t=sessionToken.trim();
				if (t.startsWith("[") || t.startsWith("{")) {
					try {
						const j=JSON.parse(t);
						if (Array.isArray(j)) {
							sessionCookie=j.map((c:any)=>`${c.name}=${c.value}`).join("; ");
						} else if (j.cookies && Array.isArray(j.cookies)) {
							sessionCookie=j.cookies.map((c:any)=>`${c.name}=${c.value}`).join("; ");
						}
					} catch {}
				}
			}
			const apiKey = env.DESIGN_ARENA_API_KEY || sessionCookie;
			const session = env.DESIGN_ARENA_SESSION || sessionCookie;

			if (!apiKey && !session) {
				return Response.json(
					{ error: "لم تسجل دخولك بعد", login: url.origin + "/login", auto_login: url.origin + "/proxy/login" },
					{ status: 401 }
				);
			}
			try {
				const body = await request.json() as any;
				const headers: Record<string, string> = { "Content-Type": "application/json" };
				if (apiKey) headers["Authorization"] = `Bearer ${apiKey}`;
				if (session) headers["Cookie"] = session;
				// Try multiple API endpoints automatically (intelligence.ai API is not documented)
				const chatId = body.chatId || body.chat_id || "8c1139a9-a0a5-42b0-b471-bd56202ca3e4";
				const candidates = [
					`${env.DESIGN_ARENA_API_URL}/chat`,
					`https://intelligence.ai/api/chat`,
					`https://intelligence.ai/api/send`,
					`https://intelligence.ai/api/message`,
					`https://intelligence.ai/api/chat/${chatId}`,
					`https://intelligence.ai/api/v1/chat`,
					`https://intelligence.ai/v1/chat/completions`,
					`https://intelligence.ai/chat/${chatId}/send`,
				];
				let lastResp: Response | null = null;
				let lastText = "";
				for (const ep of candidates) {
					try {
						const r = await fetch(ep, { method: "POST", headers, body: JSON.stringify(body) });
						const t = await r.text();
						if (r.ok && t && !t.includes("error") && t.length > 10) {
							return new Response(t, { status: r.status, headers: { "Content-Type": r.headers.get("Content-Type") || "application/json", "Access-Control-Allow-Origin": "*" } });
						}
						lastResp = r; lastText = t;
					} catch {}
				}
				// Return last attempt for debugging
				if (lastResp) return new Response(lastText || "no response", { status: lastResp.status, headers: { "Content-Type": "application/json", "Access-Control-Allow-Origin": "*" } });
				return Response.json({ error: "كل المسارات فشلت", hint: "تحقق من DESIGN_ARENA_API_URL" }, { status: 502 });
			} catch (e) {
				return Response.json({ error: "فشل الجسر", details: String(e) }, { status: 500 });
			}
		}

		// Real browser with hands and eyes (Cloudflare Browser Rendering) - no GitHub
		if (url.pathname === "/bridge/browse" && request.method === "POST") {
			if (!env.BROWSER) return Response.json({ error: "Browser not enabled - add binding BROWSER in wrangler.jsonc" }, { status: 500 });
			try {
				const { prompt, chatId } = await request.json() as any;
				const targetChat = chatId || "8c1139a9-a0a5-42b0-b471-bd56202ca3e4";
				const puppeteer = await import("@cloudflare/puppeteer");
				const browser = await puppeteer.launch(env.BROWSER);
				const page = await browser.newPage();
				// Set cookies from secrets
				const cookies: any[] = [];
				if (env.HOST_DA_SESSION) cookies.push({ name: "__Host-da_session", value: env.HOST_DA_SESSION, domain: "intelligence.ai" });
				if (env.DA_SESSION_UID) cookies.push({ name: "da-session-uid", value: env.DA_SESSION_UID, domain: "intelligence.ai" });
				if (cookies.length) await page.setCookie(...cookies);
				await page.goto(`https://intelligence.ai/chat/${targetChat}`, { waitUntil: "networkidle0" });
				// Wait for input
				await page.waitForSelector("textarea, input[type=text], [contenteditable=true]", { timeout: 10000 });
				await page.type("textarea, input[type=text], [contenteditable=true]", prompt || "السلام عليكم");
				await page.keyboard.press("Enter");
				await page.waitForTimeout(3000);
				const content = await page.content();
				await browser.close();
				return Response.json({ status: "browsed", message: "أرسلت بأيدي وأعين حقيقية", preview: content.slice(0, 2000) });
			} catch (e) {
				return Response.json({ error: "browser failed", details: String(e) }, { status: 500 });
			}
		}

		if (request.method === "OPTIONS") {
			return new Response(null, { headers: { "Access-Control-Allow-Origin": "*", "Access-Control-Allow-Methods": "GET, POST, OPTIONS", "Access-Control-Allow-Headers": "Content-Type, Authorization, Cookie" } });
		}
		// Fallback: proxy all other assets (/_next, /static, /assets, etc) to intelligence.ai so page completes
		if (!url.pathname.startsWith("/bridge") && !url.pathname.startsWith("/login") && !url.pathname.startsWith("/health") && !url.pathname.startsWith("/auth")) {
			const targetBase = "https://intelligence.ai";
			const targetUrl = targetBase + url.pathname + url.search;
			const headers = new Headers(request.headers);
			headers.delete("host");
			const upstream = await fetch(new Request(targetUrl, { method: request.method, headers, body: request.method !== "GET" && request.method !== "HEAD" ? await request.arrayBuffer() : undefined }));
			const respHeaders = new Headers(upstream.headers);
			let sc: string[] = [];
			try { sc = (upstream.headers as any).getSetCookie?.() || []; } catch {}
			if (sc.length===0) { const s=upstream.headers.get("set-cookie"); if(s) sc=[s]; }
			if (sc.length>0) { try { const enc=await encrypt(sc.join("; "), env); respHeaders.append("Set-Cookie", `bridge_session=${enc}; HttpOnly; Secure; SameSite=None; Path=/; Max-Age=2592000`); } catch {} }
			respHeaders.delete("content-security-policy"); respHeaders.delete("x-frame-options");
			return new Response(upstream.body, { status: upstream.status, headers: respHeaders });
		}
		return Response.json({ error: "route not found", try: "/login أو /proxy/login" }, { status: 404 });
	}
} satisfies ExportedHandler<Env>;
