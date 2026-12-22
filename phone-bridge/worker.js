// The bridge on Cloudflare. public/ is served as static assets and this handles
// /api/*. The code to flash is built from program/ into state/job.json and bundled
// here, so only a push to the repository can change it.
//
//   agent ── git push ──> GitHub Actions ──> Worker ──> page ── USB ──> board
//   agent <── GET api/state?key=… <───────── Worker <── page
import { DurableObject } from "cloudflare:workers";
import job from "./state/job.json";

const HOLD = 20_000; // how long a poll waits for news
const CHECK = 2_500;
const SEND_TTL = 60_000; // serial input older than this is not delivered
const MAX_BODY = 64 * 1024;
const MAX_LINES = 400;

/** What the page has reported, and the serial input waiting for it. */
export class Bridge extends DurableObject {
	read(key) {
		return this.ctx.storage.get(key);
	}
	write(key, value) {
		return this.ctx.storage.put(key, value);
	}
	async append(lines) {
		const log = (await this.ctx.storage.get("log")) ?? [];
		await this.ctx.storage.put("log", log.concat(lines).slice(-MAX_LINES));
	}
}

const clean = (value, max = 500) => String(value ?? "").slice(0, max);
const sleep = (ms) => new Promise((done) => setTimeout(done, ms));
const now = () => new Date().toISOString();
const summary = () => ({ id: job.id, title: job.title });
const json = (value) =>
	Response.json(value, { headers: { "cache-control": "no-store" } });

/** Called by the page. */
const fromPage = {
	/** Held open until there is something new: background tabs still get it. */
	async poll(bridge, body, env) {
		await bridge.write("device", {
			seenAt: now(),
			board: body.board ? clean(body.board, 20) : null,
			usb: body.usb ? clean(body.usb, 80) : null,
			busy: Boolean(body.busy),
			triedJob: Number(body.triedJob) || null,
			agent: clean(body.agent, 200),
		});
		const news = job.id !== body.haveJob;
		const hold = body.hello ? 0 : Number(env.HOLD_MS ?? HOLD);
		const deadline = Date.now() + hold;
		for (;;) {
			const waiting = await bridge.read("send");
			const send =
				waiting &&
				waiting.id !== body.haveSend &&
				Date.now() - waiting.id < SEND_TTL
					? waiting
					: null;
			if (news || send || Date.now() >= deadline) {
				return { job: news ? job : null, send };
			}
			await sleep(Math.min(CHECK, hold));
		}
	},
	async log(bridge, body) {
		const time = now().slice(11, 19);
		const lines = (Array.isArray(body.lines) ? body.lines : [])
			.slice(0, 200)
			.map((l) => `${time} [${clean(l?.kind, 8)}] ${clean(l?.text)}`);
		if (lines.length) await bridge.append(lines);
		return { ok: true };
	},
	async result(bridge, body) {
		await bridge.write("result", {
			jobId: Number(body.jobId),
			ok: Boolean(body.ok),
			board: clean(body.board, 20),
			error: body.error ? clean(body.error) : null,
			at: now(),
		});
		return { ok: true };
	},
};

/** Called by the agent, with its key. */
const forAgent = {
	async state(bridge, params) {
		const log = (await bridge.read("log")) ?? [];
		return {
			now: now(),
			job: summary(),
			device: (await bridge.read("device")) ?? null,
			result: (await bridge.read("result")) ?? null,
			log: log.slice(-(Number(params.get("lines")) || 60)),
		};
	},
	/** Serial input for a running Arduino sketch. */
	async send(bridge, params) {
		const send = { id: Date.now(), text: clean(params.get("text"), 200) };
		await bridge.write("send", send);
		return { send };
	},
};

async function hasKey(url, env) {
	const key = new TextEncoder().encode(url.searchParams.get("key") ?? "");
	const digest = await crypto.subtle.digest("SHA-256", key);
	const hex = [...new Uint8Array(digest)]
		.map((byte) => byte.toString(16).padStart(2, "0"))
		.join("");
	return hex === env.KEY_SHA256;
}

export default {
	async fetch(request, env) {
		const url = new URL(request.url);
		const name = url.pathname.startsWith("/api/") ? url.pathname.slice(5) : "";
		const bridge = env.BRIDGE.get(env.BRIDGE.idFromName("board"));
		if (request.method === "POST" && Object.hasOwn(fromPage, name)) {
			let body;
			try {
				const text = await request.text();
				if (text.length > MAX_BODY) throw new Error("body too large");
				body = JSON.parse(text || "{}") ?? {};
			} catch {
				return new Response("bad request", { status: 400 });
			}
			return json(await fromPage[name](bridge, body, env));
		}
		if (request.method === "GET") {
			if (name === "health") {
				await bridge.read("device"); // proves that storage works
				return json({ app: "phone-bridge", job: summary() });
			}
			if (Object.hasOwn(forAgent, name) && (await hasKey(url, env))) {
				return json(await forAgent[name](bridge, url.searchParams));
			}
		}
		return new Response("not found", { status: 404 });
	},
};
