// Flash an ATmega328P (Arduino Uno / Nano) through its serial bootloader, using
// STK500v1 as spoken by optiboot (Uno, new Nano, 115200) and ATmegaBOOT
// (old Nano, 57600). Runs in the browser and in Node (tests).

const OK = 0x10;
const IN_SYNC = 0x14;
const END = 0x20;
const PAGE = 128;
const SIGNATURES = new Map([
	["1e950f", "ATmega328P"],
	["1e9514", "ATmega328"],
	["1e9516", "ATmega328PB"],
]);
const sleep = (ms) => new Promise((resolve) => setTimeout(resolve, ms));

export class StkError extends Error {}

/** Flash image (from address 0) of an Intel HEX file. */
export function parseIntelHex(text, size = 0x8000) {
	const image = new Uint8Array(size).fill(0xff);
	let base = 0;
	let end = 0;
	for (const raw of text.split(/\r?\n/)) {
		const line = raw.trim();
		if (!line) continue;
		if (!/^:([0-9a-f]{2}){5,}$/i.test(line)) {
			throw new StkError("bad Intel HEX line");
		}
		const bytes = line
			.slice(1)
			.match(/../g)
			.map((h) => parseInt(h, 16));
		if (bytes.reduce((a, b) => a + b, 0) & 0xff) {
			throw new StkError("bad Intel HEX checksum");
		}
		const [length, high, low, type] = bytes;
		const data = bytes.slice(4, 4 + length);
		if (type === 0x00) {
			const address = base + ((high << 8) | low);
			if (address + length > size) throw new StkError("program too big");
			image.set(data, address);
			end = Math.max(end, address + length);
		} else if (type === 0x01) {
			break;
		} else if (type === 0x02) {
			base = ((data[0] << 8) | data[1]) << 4;
		} else if (type === 0x04) {
			base = ((data[0] << 8) | data[1]) << 16;
		}
	}
	return image.subarray(0, end);
}

/** Received bytes, readable in exact counts with a timeout. */
export class ByteQueue {
	constructor() {
		this.bytes = [];
		this.wake = null;
		this.push = (chunk) => {
			for (const b of chunk) this.bytes.push(b);
			this.wake?.();
		};
	}

	clear() {
		this.bytes.length = 0;
	}

	async read(n, timeout) {
		const deadline = Date.now() + timeout;
		while (this.bytes.length < n) {
			const left = deadline - Date.now();
			if (left <= 0) return null;
			await new Promise((resolve) => {
				const timer = setTimeout(resolve, left);
				this.wake = () => {
					clearTimeout(timer);
					resolve();
				};
			});
			this.wake = null;
		}
		return Uint8Array.from(this.bytes.splice(0, n));
	}
}

export class Stk500 {
	/** `link`: { write(bytes), setSignals({ dtr, rts }) }; `queue` receives its bytes. */
	constructor(link, queue) {
		this.link = link;
		this.queue = queue;
	}

	async command(bytes, replyLength = 0, timeout = 2000) {
		this.queue.clear();
		await this.link.write(Uint8Array.from([...bytes, END]));
		const head = await this.queue.read(1, timeout);
		if (!head) throw new StkError("bootloader timeout");
		if (head[0] !== IN_SYNC) throw new StkError("bootloader out of sync");
		const reply = await this.queue.read(replyLength + 1, timeout);
		if (!reply || reply[replyLength] !== OK) {
			throw new StkError("bootloader did not confirm");
		}
		return reply.slice(0, replyLength);
	}

	/**
	 * Restart the board. DTR and RTS move together: Arduino boards reset on the
	 * DTR edge, ESP32-style auto-reset circuits (CyberPi) ignore it.
	 */
	async reset() {
		await this.link.setSignals({ dtr: false, rts: false });
		await sleep(250);
		await this.link.setSignals({ dtr: true, rts: true });
		await sleep(50);
	}

	/**
	 * Like avrdude: two requests only flush the line. The chip is still starting
	 * or flashing its LED, and buffers no more than two or three bytes.
	 */
	async sync(attempts = 6) {
		for (let i = 0; i < 2; i++) {
			await this.link.write(Uint8Array.of(0x30, END));
			await sleep(250);
		}
		for (let i = 0; i < attempts; i++) {
			try {
				await this.command([0x30], 0, 250);
				return true;
			} catch {
				// bootloader not listening yet
			}
		}
		return false;
	}

	/** Reset into the bootloader and synchronise. */
	async connect() {
		await this.reset();
		return this.sync();
	}

	async signature() {
		const bytes = await this.command([0x75], 3);
		const hex = [...bytes].map((b) => b.toString(16).padStart(2, "0")).join("");
		const chip = SIGNATURES.get(hex);
		if (!chip) throw new StkError(`unsupported chip (signature ${hex})`);
		return chip;
	}

	async program(image, { onProgress = () => {} } = {}) {
		const pages = [];
		for (let address = 0; address < image.length; address += PAGE) {
			const page = new Uint8Array(PAGE).fill(0xff);
			page.set(image.subarray(address, address + PAGE));
			pages.push({ address, page });
		}
		const total = pages.length * 2;
		let done = 0;
		const loadAddress = (address) => {
			const word = address >> 1;
			return this.command([0x55, word & 0xff, word >> 8]);
		};

		await this.command([0x50]); // enter programming mode
		for (const { address, page } of pages) {
			await loadAddress(address);
			await this.command([0x64, PAGE >> 8, PAGE & 0xff, 0x46, ...page]);
			onProgress(++done / total);
		}
		for (const { address, page } of pages) {
			await loadAddress(address);
			const got = await this.command(
				[0x74, PAGE >> 8, PAGE & 0xff, 0x46],
				PAGE,
			);
			if (got.some((b, i) => b !== page[i])) {
				throw new StkError(`verification failed at ${address}`);
			}
			onProgress(++done / total);
		}
		await this.command([0x51]); // leave: the sketch starts
	}
}
