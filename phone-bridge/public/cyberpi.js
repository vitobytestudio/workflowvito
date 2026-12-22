// Upload a MicroPython program to a Makeblock CyberPi / mBot2 over USB serial.
// The frame format and upload sequence follow weare2plus3/cyberpi-uploader (MIT)
// and Coletronix/mbot2-ble (MIT), both decoded from mBlock 5.
// Runs in the browser and in Node (tests).

const CHUNK = 80;
export const STAGING_PATH = "/flash/_xx_main.py";
const encoder = new TextEncoder();
const sleep = (ms) => new Promise((resolve) => setTimeout(resolve, ms));

export function concat(...parts) {
	const out = new Uint8Array(parts.reduce((n, p) => n + p.length, 0));
	let at = 0;
	for (const part of parts) {
		out.set(part, at);
		at += part.length;
	}
	return out;
}

const u16 = (v) => Uint8Array.of(v & 0xff, (v >>> 8) & 0xff);
const u32 = (v) =>
	Uint8Array.of(v & 0xff, (v >>> 8) & 0xff, (v >>> 16) & 0xff, v >>> 24);
const sum8 = (bytes) => bytes.reduce((a, b) => (a + b) & 0xff, 0);

/** F3 hdr len_lo len_hi body... checksum F4 */
export function frame(body) {
	const [lo, hi] = u16(body.length);
	return concat(
		Uint8Array.of(0xf3, (0xf3 + lo + hi) & 0xff, lo, hi),
		body,
		Uint8Array.of(sum8(body), 0xf4),
	);
}

export const PING = frame(Uint8Array.of(0x0d, 0x00, 0x00));

export function execFrame(code) {
	const src = encoder.encode(code);
	return frame(
		concat(Uint8Array.of(0x28, 0x04, 0x00, 0x00), u16(src.length), src),
	);
}

export const EXEC_IMPORT_CONFIG = execFrame(
	"try:\n    import config\nexcept:\n    pass",
);
export const EXEC_REPL_OFF = execFrame(
	'try:\n    config.write_config("repl_enable", False)\nexcept:\n    pass',
);
export const EXEC_RESET = execFrame("import machine\nmachine.reset()");

/** XOR of little-endian 32-bit words, zero padded (mBlock's file checksum). */
export function xor32(data) {
	let x = 0;
	for (let i = 0; i < data.length; i += 4) {
		const word =
			(data[i] ?? 0) |
			((data[i + 1] ?? 0) << 8) |
			((data[i + 2] ?? 0) << 16) |
			((data[i + 3] ?? 0) << 24);
		x = (x ^ word) >>> 0;
	}
	return x;
}

function fileService(command, payload) {
	return frame(
		concat(
			Uint8Array.of(0x01, 0x00, 0x5e, command),
			u16(payload.length),
			payload,
		),
	);
}

export function fileHeaderFrame(data, path = STAGING_PATH) {
	return fileService(
		0x01,
		concat(
			Uint8Array.of(0),
			u32(data.length),
			u32(xor32(data)),
			encoder.encode(path),
		),
	);
}

export function fileBlockFrame(offset, chunk) {
	return fileService(0x02, concat(u32(offset), chunk));
}

/** Pad with newlines so that size % 80 == 4, the block shape mBlock sends. */
export function padForWire(data) {
	const pad = (4 - (data.length % CHUNK) + CHUNK) % CHUNK;
	return pad ? concat(data, new Uint8Array(pad).fill(0x0a)) : data;
}

/** [0, size-4) in 80-byte blocks, then the last 4 bytes. */
export function blocks(data) {
	if (data.length <= 4) return [{ offset: 0, chunk: data }];
	const out = [];
	const end = data.length - 4;
	for (let offset = 0; offset < end; offset += CHUNK) {
		out.push({
			offset,
			chunk: data.subarray(offset, Math.min(offset + CHUNK, end)),
		});
	}
	out.push({ offset: end, chunk: data.subarray(end) });
	return out;
}

/** Splits the byte stream into F3..F4 frames and plain program output. */
export class FrameReader {
	constructor(onFrame, onText) {
		this.onFrame = onFrame;
		this.onText = onText;
		this.buf = new Uint8Array(0);
	}

	push(chunk) {
		this.buf = concat(this.buf, chunk);
		for (;;) {
			const start = this.buf.indexOf(0xf3);
			if (start < 0) return this.emitText(this.buf.length);
			if (start > 0) this.emitText(start);
			if (this.buf.length < 4) return;
			const [, header, lo, hi] = this.buf;
			const length = lo | (hi << 8);
			if (((0xf3 + lo + hi) & 0xff) !== header || length > 4096) {
				this.emitText(1);
				continue;
			}
			if (this.buf.length < length + 6) return;
			const body = this.buf.slice(4, 4 + length);
			if (
				this.buf[4 + length] !== sum8(body) ||
				this.buf[5 + length] !== 0xf4
			) {
				this.emitText(1);
				continue;
			}
			this.buf = this.buf.slice(length + 6);
			this.onFrame(body);
		}
	}

	emitText(n) {
		if (n === 0) return;
		this.onText(this.buf.slice(0, n));
		this.buf = this.buf.slice(n);
	}
}

const isPingReply = (b) => b.length === 3 && b[0] === 0x0d;
const isScriptReply = (b) => b[0] === 0x28;
const isFileAck = (b) =>
	b.length >= 3 && b[0] === 0x01 && b[1] === 0x00 && b[2] === 0x5e;

export class CyberPiError extends Error {}

/**
 * Talks to a CyberPi through `link` ({ write(bytes), setSignals({ dtr, rts }) }).
 * The caller feeds received bytes to `handle`.
 */
export class CyberPi {
	constructor(
		link,
		{ onText = () => {}, log = () => {}, timeout = 3000 } = {},
	) {
		this.link = link;
		this.onText = onText;
		this.log = log;
		this.timeout = timeout;
		this.waiters = [];
		this.rebootSeen = false;
		this.rebootWaiter = null;
		this.recentText = "";
		this.decoder = new TextDecoder();
		this.reader = new FrameReader(
			(body) => this.onFrame(body),
			(bytes) => this.onBytes(bytes),
		);
		this.handle = (chunk) => this.reader.push(chunk);
	}

	onFrame(body) {
		if (body[0] === 0x08) this.noteReboot(); // "ready" hello after boot
		const index = this.waiters.findIndex((w) => w.match(body));
		if (index >= 0) this.waiters.splice(index, 1)[0].resolve(body);
	}

	onBytes(bytes) {
		const text = this.decoder.decode(bytes, { stream: true });
		if (!text) return;
		this.recentText = (this.recentText + text).slice(-200);
		if (/PYB:[^\n]*reboot|rst:0x|CyberOS/.test(this.recentText)) {
			this.recentText = "";
			this.noteReboot();
		}
		this.onText(text);
	}

	noteReboot() {
		this.rebootSeen = true;
		this.rebootWaiter?.();
	}

	waitReboot(ms) {
		if (this.rebootSeen) return Promise.resolve(true);
		return new Promise((resolve) => {
			const timer = setTimeout(() => {
				this.rebootWaiter = null;
				resolve(false);
			}, ms);
			this.rebootWaiter = () => {
				clearTimeout(timer);
				this.rebootWaiter = null;
				resolve(true);
			};
		});
	}

	waitFor(match, ms) {
		return new Promise((resolve) => {
			const waiter = {
				match,
				resolve: (body) => {
					clearTimeout(timer);
					resolve(body);
				},
			};
			const timer = setTimeout(() => {
				this.waiters = this.waiters.filter((w) => w !== waiter);
				resolve(null);
			}, ms);
			this.waiters.push(waiter);
		});
	}

	async transact(data, match, label, retries = 3) {
		for (let attempt = 1; attempt <= retries; attempt++) {
			const reply = this.waitFor(match, this.timeout);
			await this.link.write(data);
			const body = await reply;
			if (body) return body;
			this.log(`${label}: no reply (${attempt}/${retries})`);
		}
		throw new CyberPiError(`no reply from the CyberPi (${label})`);
	}

	async ping(ms = 700) {
		const reply = this.waitFor(isPingReply, ms);
		await this.link.write(PING);
		return (await reply) !== null;
	}

	/** True if a CyberPi answers. It may need a few seconds to boot. */
	async probe(attempts = 8, ms = 700) {
		for (let i = 0; i < attempts; i++) {
			if (await this.ping(ms)) return true;
		}
		return false;
	}

	async prepare(label) {
		await this.transact(PING, isPingReply, `${label}: upload mode`);
		await this.transact(EXEC_IMPORT_CONFIG, isScriptReply, label);
		await this.transact(EXEC_REPL_OFF, isScriptReply, label);
	}

	/** Upload `source` (bytes) as main.py. Call restart() afterwards. */
	async upload(source, { onProgress = () => {} } = {}) {
		const data = padForWire(source);
		const parts = blocks(data);
		const total = parts.length + 3;
		let done = 0;
		const step = () => onProgress(++done / total);

		for (let pass = 0; pass < 2; pass++) await this.prepare("prepare");
		step();
		await this.transact(fileHeaderFrame(data), isFileAck, "file header");
		step();
		for (const { offset, chunk } of parts) {
			await this.transact(
				fileBlockFrame(offset, chunk),
				isFileAck,
				`block ${offset}`,
			);
			step();
		}
		// Only a restart from here on loads the new file (it is swapped in at boot).
		this.rebootSeen = false;
		await this.prepare("finish");
		step();
		return data.length;
	}

	/** Restart the board so that the uploaded program runs. */
	async restart({ selfMs = 1500, softMs = 3000 } = {}) {
		if (await this.waitReboot(selfMs)) return "self";
		const reset = this.waitReboot(softMs);
		await this.link.write(EXEC_RESET);
		if (await reset) return "soft";
		// CH340 auto-reset circuit: pulse RTS with DTR released.
		await this.link.setSignals({ dtr: false, rts: true });
		await sleep(120);
		await this.link.setSignals({ dtr: false, rts: false });
		return "hard";
	}
}
