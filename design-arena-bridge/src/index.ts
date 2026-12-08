export interface Env { DESIGN_ARENA_API_URL: string; DESIGN_ARENA_API_KEY?: string; BRIDGE_MODE: string; }
export default {
	async fetch(request: Request, env: Env): Promise<Response> {
		const url = new URL(request.url);
		if (url.pathname === "/" || url.pathname === "/health") {
			return Response.json({ status: "ok", bridge: "design-arena-bridge", mode: env.BRIDGE_MODE, message: "الجسر يعمل بشكل طبيعي عبر Cloudflare ✅", endpoints: { "GET /health": "فحص الجسر", "POST /bridge/chat": "إرسال رسالة للوكيل", "GET /bridge/capabilities": "قدرات الوكيل" }, setup: "ضع مفتاحك عبر: npx wrangler secret put DESIGN_ARENA_API_KEY" });
		}
		if (url.pathname === "/bridge/capabilities") {
			return Response.json({ agent: "Design Arena Team Agent", capabilities: ["🖼️ صور بالذكاء الاصطناعي", "🎬 فيديوهات", "🎙️ تعليق صوتي", "🎮 ألعاب", "🌐 مواقع"] });
		}
		if (url.pathname === "/bridge/chat" && request.method === "POST") {
			if (!env.DESIGN_ARENA_API_KEY) return Response.json({ error: "الجسر جاهز لكن يحتاج مفتاح API", how_to: "npx wrangler secret put DESIGN_ARENA_API_KEY" }, { status: 401 });
			try {
				const body = await request.json();
				const upstream = await fetch(`${env.DESIGN_ARENA_API_URL}/chat`, { method: "POST", headers: { "Content-Type": "application/json", "Authorization": `Bearer ${env.DESIGN_ARENA_API_KEY}` }, body: JSON.stringify(body) });
				const data = await upstream.text();
				return new Response(data, { status: upstream.status, headers: { "Content-Type": upstream.headers.get("Content-Type") || "application/json", "Access-Control-Allow-Origin": "*" } });
			} catch (e) { return Response.json({ error: "فشل الجسر", details: String(e) }, { status: 500 }); }
		}
		if (request.method === "OPTIONS") return new Response(null, { headers: { "Access-Control-Allow-Origin": "*", "Access-Control-Allow-Methods": "GET, POST, OPTIONS", "Access-Control-Allow-Headers": "Content-Type, Authorization" } });
		return Response.json({ error: "route not found", try: "/health" }, { status: 404 });
	}
} satisfies ExportedHandler<Env>;
