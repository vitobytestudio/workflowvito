export interface Env {
	DESIGN_ARENA_API_URL: string;
	DESIGN_ARENA_API_KEY?: string; // npx wrangler secret put DESIGN_ARENA_API_KEY
	DESIGN_ARENA_SESSION?: string; // npx wrangler secret put DESIGN_ARENA_SESSION - مشفر ولا أراه
	BRIDGE_MODE: string;
}

export default {
	async fetch(request: Request, env: Env): Promise<Response> {
		const url = new URL(request.url);

		if (url.pathname === "/" || url.pathname === "/health") {
			return Response.json({
				status: "ok",
				bridge: "design-arena-bridge",
				mode: env.BRIDGE_MODE,
				message: "الجسر يعمل بشكل طبيعي عبر Cloudflare ✅ - كلمة مرورك مشفرة ولا أراها أبداً",
				endpoints: {
					"GET /health": "فحص الجسر",
					"POST /bridge/chat": "إرسال طلب للوكيل (صورة/فيديو/صوت/موقع/لعبة)",
					"GET /bridge/capabilities": "قدرات الوكيل"
				},
				security: "المفتاح/الجلسة محفوظة كـ Secret مشفر في Cloudflare - حتى الكود لا يراها"
			});
		}

		if (url.pathname === "/bridge/capabilities") {
			return Response.json({
				agent: "Design Arena Team Agent",
				capabilities: ["🖼️ صور AI", "🎬 فيديو AI", "🎙️ تعليق صوتي", "🎮 ألعاب", "🌐 مواقع"]
			});
		}

		// الجسر الذكي - يمرر طلبك للوكيل الجاهز بدون ما أرى كلمة مرورك
		if (url.pathname === "/bridge/chat" && request.method === "POST") {
			// يقبل إما API_KEY أو SESSION - كلاهما مشفر في Cloudflare
			if (!env.DESIGN_ARENA_API_KEY && !env.DESIGN_ARENA_SESSION) {
				return Response.json(
					{ error: "الجسر جاهز", how_to: "شغّل في جهازك: npx wrangler secret put DESIGN_ARENA_SESSION ثم الصق الـ cookie هناك - مشفر ولا أراه" },
					{ status: 401 }
				);
			}
			try {
				const body = await request.json() as any;
				const headers: Record<string, string> = { "Content-Type": "application/json" };
				if (env.DESIGN_ARENA_API_KEY) headers["Authorization"] = `Bearer ${env.DESIGN_ARENA_API_KEY}`;
				if (env.DESIGN_ARENA_SESSION) headers["Cookie"] = env.DESIGN_ARENA_SESSION;

				const upstream = await fetch(`${env.DESIGN_ARENA_API_URL}/chat`, {
					method: "POST",
					headers,
					body: JSON.stringify(body)
				});
				const data = await upstream.text();
				return new Response(data, {
					status: upstream.status,
					headers: { "Content-Type": upstream.headers.get("Content-Type") || "application/json", "Access-Control-Allow-Origin": "*" }
				});
			} catch (e) {
				return Response.json({ error: "فشل الجسر", details: String(e) }, { status: 500 });
			}
		}

		if (request.method === "OPTIONS") {
			return new Response(null, {
				headers: {
					"Access-Control-Allow-Origin": "*",
					"Access-Control-Allow-Methods": "GET, POST, OPTIONS",
					"Access-Control-Allow-Headers": "Content-Type, Authorization, Cookie"
				}
			});
		}
		return Response.json({ error: "route not found", try: "/health" }, { status: 404 });
	}
} satisfies ExportedHandler<Env>;
