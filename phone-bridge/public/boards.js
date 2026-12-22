// Which board is plugged in? Official USB IDs answer it directly; boards that
// share a USB-serial chip (CH340: CyberPi and Uno/Nano clones) are probed.

import { CyberPi } from "./cyberpi.js";
import { ByteQueue, Stk500 } from "./stk500.js";

export const BOARDS = {
	cyberpi: { name: "CyberPi / mBot2", target: "cyberpi", baud: 115200 },
	uno: {
		name: "Arduino Uno / Nano",
		target: "arduino",
		baud: 115200,
		hex: "uno",
	},
	nano: { name: "Arduino Nano", target: "arduino", baud: 115200, hex: "nano" },
	nanoOld: {
		name: "Arduino Nano (bootloader قديم)",
		target: "arduino",
		baud: 57600,
		hex: "nano",
	},
};

export class UnsupportedBoard extends Error {}
export class UnknownBoard extends Error {}

/** { board } | { unsupported: name } | { probe: ["cyberpi", "arduino"] } */
export function classifyUsb(vid, pid) {
	if (vid === 0x2341 || vid === 0x2a03) {
		if ([0x0043, 0x0001, 0x0243].includes(pid)) return { board: "uno" };
		return { unsupported: `Arduino (USB ${pid.toString(16)})` };
	}
	if (vid === 0x303a) return { unsupported: "ESP32 (native USB)" };
	if (vid === 0x2e8a) return { unsupported: "Raspberry Pi Pico" };
	if (vid === 0x0403) return { probe: ["arduino"] };
	return { probe: ["cyberpi", "arduino"] };
}

/** Returns a BOARDS key. Uses `link.onData`. */
export async function detectBoard(link, { log = () => {} } = {}) {
	const { vid, pid } = link.info;
	const usb = classifyUsb(vid ?? 0, pid ?? 0);
	if (usb.board) return usb.board;
	if (usb.unsupported) throw new UnsupportedBoard(usb.unsupported);

	if (usb.probe.includes("cyberpi")) {
		log("probing for a CyberPi");
		const pi = new CyberPi(link);
		link.onData = pi.handle;
		if (await pi.probe(7)) return "cyberpi";
	}
	const queue = new ByteQueue();
	link.onData = queue.push;
	for (const board of ["uno", "nanoOld"]) {
		const { baud } = BOARDS[board];
		log(`probing for an Arduino bootloader at ${baud}`);
		await link.setBaudRate(baud);
		if (await new Stk500(link, queue).connect()) return board;
	}
	await link.setBaudRate(115200);
	throw new UnknownBoard("no answer from the board");
}
