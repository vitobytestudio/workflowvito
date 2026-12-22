// The CyberPi protocol against the reference frames and the mock firmware of
// weare2plus3/cyberpi-uploader (MIT, see fixtures/cyberpi-uploader/LICENSE).
import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";
import { fileURLToPath } from "node:url";
import { test } from "node:test";
import { detectBoard } from "../public/boards.js";
import {
	blocks,
	CyberPi,
	EXEC_IMPORT_CONFIG,
	EXEC_REPL_OFF,
	fileBlockFrame,
	fileHeaderFrame,
	FrameReader,
	frame,
	padForWire,
	PING,
} from "../public/cyberpi.js";
import { openMock } from "./helpers/mock-link.mjs";

const read = (path) => readFile(fileURLToPath(new URL(path, import.meta.url)));
const reference = JSON.parse(
	await read("fixtures/cyberpi-uploader/expected.json"),
);
const hex = (bytes) => Buffer.from(bytes).toString("hex");

test("frames match the reference", () => {
	assert.equal(hex(PING), reference.PING);
	assert.equal(hex(EXEC_IMPORT_CONFIG), reference.EXEC1);
	assert.equal(hex(EXEC_REPL_OFF), reference.EXEC2);
	const files = Object.entries(reference.files);
	assert.ok(files.length >= 5);
	for (const [name, { source, frames }] of files) {
		const data = padForWire(new Uint8Array(Buffer.from(source, "hex")));
		const ours = [
			fileHeaderFrame(data),
			...blocks(data).map((b) => fileBlockFrame(b.offset, b.chunk)),
		].map(hex);
		assert.deepEqual(ours, frames, name);
	}
});

test("frame reader separates frames from program output", () => {
	const frames = [];
	let text = "";
	const reader = new FrameReader(
		(body) => frames.push(hex(body)),
		(bytes) => (text += Buffer.from(bytes).toString("latin1")),
	);
	const stream = Buffer.concat([
		Buffer.from("boot\xf3junk", "latin1"),
		frame(Uint8Array.of(0x0d, 0, 0)),
		Buffer.from("tick 1\n"),
		frame(Uint8Array.of(1, 0, 0x5e, 0xf0, 1, 0, 0)),
	]);
	for (const byte of stream) reader.push(Uint8Array.of(byte));
	assert.deepEqual(frames, ["0d0000", "01005ef0010000"]);
	assert.equal(text, "boot\xf3junktick 1\n");
});

async function upload(mode) {
	const link = await openMock(mode);
	const source = await read("../program/cyberpi/main.py");
	let output = "";
	const log = [];
	try {
		assert.equal(await detectBoard(link), "cyberpi");
		const pi = new CyberPi(link, {
			onText: (t) => (output += t),
			log: (l) => log.push(l),
			timeout: 500,
		});
		link.onData = pi.handle;
		const progress = [];
		await pi.upload(source, { onProgress: (p) => progress.push(p) });
		assert.equal(progress.at(-1), 1);
		await new Promise((resolve) => setTimeout(resolve, 200));

		const got = await link.received();
		assert.equal(got.path, "/flash/_xx_main.py");
		assert.equal(got.ck_ok, true, "file checksum accepted");
		assert.equal(got.bad, 0, "no malformed frames");
		assert.deepEqual(
			Buffer.from(got.data, "hex"),
			Buffer.from(padForWire(source)),
		);
		assert.match(output, /hello from the new upload/);
		return { log, pi, link };
	} finally {
		await link.close();
	}
}

test("uploads program/cyberpi/main.py to the mock firmware", async () => {
	const { log } = await upload("ok");
	assert.deepEqual(log, []);
});

test("sends a block again when an acknowledgement is lost", async () => {
	const { log } = await upload("drop");
	assert.match(log.join("\n"), /no reply \(1\/3\)/);
});

test("restart falls back to a soft, then a hardware reset", async () => {
	const written = [];
	const signals = [];
	const pi = new CyberPi({
		write: async (b) => written.push(b),
		setSignals: async (s) => signals.push(s),
	});
	assert.equal(await pi.restart({ selfMs: 20, softMs: 20 }), "hard");
	assert.equal(written.length, 1);
	assert.deepEqual(signals, [
		{ dtr: false, rts: true },
		{ dtr: false, rts: false },
	]);

	const self = new CyberPi({});
	self.handle(Buffer.from("PYB: fast reboot\r\n"));
	assert.equal(await self.restart({ selfMs: 20 }), "self");
});
