// The Worker, run locally by wrangler. `npm test` builds state/job.json first.
import assert from "node:assert/strict";
import { createHash } from "node:crypto";
import { mkdtemp, readFile, rm } from "node:fs/promises";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { after, before, test } from "node:test";
import { fileURLToPath } from "node:url";
import { unstable_dev } from "wrangler";

const root = (path) => fileURLToPath(new URL(`../${path}`, import.meta.url));
const KEY = "test-key";
let worker, dir, origin, job;

before(async () => {
	job = JSON.parse(await readFile(root("state/job.json"), "utf8"));
	dir = await mkdtemp(join(tmpdir(), "bridge-"));
	worker = await unstable_dev(root("worker.js"), {
		config: root("wrangler.jsonc"),
		ip: "127.0.0.1",
		logLevel: "error",
		persistTo: dir,
		vars: {
			KEY_SHA256: createHash("sha256").update(KEY).digest("hex"),
			HOLD_MS: "1500",
		},
		experimental: { disableExperimentalWarning: true },
	});
	origin = `http://127.0.0.1:${worker.port}`;
});

after(async () => {
	await worker.stop();
	await rm(dir, { recursive: true, force: true });
});

const post = async (name, body) => {
	const response = await fetch(`${origin}/api/${name}`, {
		method: "POST",
		body: typeof body === "string" ? body : JSON.stringify(body),
	});
	return {
		status: response.status,
		body: await response.json().catch(() => null),
	};
};
const agent = async (name, params = {}, key = KEY) => {
	const query = new URLSearchParams({ key, ...params });
	const response = await fetch(`${origin}/api/${name}?${query}`);
	return {
		status: response.status,
		body: await response.json().catch(() => null),
	};
};
const timed = async (promise) => {
	const start = Date.now();
	const value = await promise;
	return [value, Date.now() - start];
};

test("serves the page, and nothing from outside public/", async () => {
	const page = await fetch(origin);
	assert.match(page.headers.get("content-type"), /text\/html/);
	const script = await fetch(`${origin}/app.js`);
	assert.match(script.headers.get("content-type"), /javascript/);
	for (const path of ["worker.js", "state/key.txt", "program/meta.json"]) {
		assert.equal((await fetch(`${origin}/${path}`)).status, 404, path);
	}
});

test("a greeting is answered at once with the code", async () => {
	const [reply, ms] = await timed(post("poll", { hello: true, board: "uno" }));
	assert.equal(reply.body.job.id, job.id);
	assert.ok(reply.body.job.targets.uno.hex.startsWith(":"));
	assert.equal(reply.body.send, null);
	assert.ok(ms < 1400, `${ms} ms`);
});

test("a page that has the code is kept waiting", async () => {
	const [reply, ms] = await timed(post("poll", { haveJob: job.id }));
	assert.deepEqual(reply.body, { job: null, send: null });
	assert.ok(ms >= 1400, `${ms} ms`);
});

test("serial input from the agent reaches a waiting page once", async () => {
	const waiting = timed(post("poll", { haveJob: job.id }));
	await new Promise((resolve) => setTimeout(resolve, 200));
	const { body } = await agent("send", { text: "1" });
	const [reply, ms] = await waiting;
	assert.equal(reply.body.send.text, "1");
	assert.ok(ms < 2500, `${ms} ms`);
	const again = await post("poll", {
		hello: true,
		haveJob: job.id,
		haveSend: body.send.id,
	});
	assert.equal(again.body.send, null);
});

test("the agent reads what the page reports, and only with the key", async () => {
	await post("poll", { hello: true, board: "uno", usb: "1a86:7523" });
	await post("log", { lines: [{ kind: "serial", text: "نبضة 1" }] });
	await post("result", { jobId: job.id, ok: true, board: "uno" });
	const { body } = await agent("state");
	assert.equal(body.device.usb, "1a86:7523");
	assert.equal(body.result.jobId, job.id);
	assert.match(body.log.at(-1), /\[serial\] نبضة 1$/);
	assert.equal((await agent("state", {}, "wrong")).status, 404);
	assert.equal((await agent("send", { text: "0" }, "")).status, 404);
});

test("rejects other requests", async () => {
	assert.equal((await post("constructor", {})).status, 404);
	assert.equal((await post("state", {})).status, 404);
	assert.equal((await post("log", "{")).status, 400);
	assert.equal((await post("log", "x".repeat(70_000))).status, 400);
	assert.equal((await fetch(`${origin}/api/poll`)).status, 404);
	assert.equal((await fetch(`${origin}/api/health`)).status, 200);
});
