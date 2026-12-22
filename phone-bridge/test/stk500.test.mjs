// Compiles the sketch in program/arduino, flashes it with the same code the
// phone runs, into an emulated ATmega328P running the genuine bootloaders.
// The bootloader images are not committed; see test/.cache below.
import assert from "node:assert/strict";
import { existsSync } from "node:fs";
import { readFile } from "node:fs/promises";
import { fileURLToPath } from "node:url";
import { test } from "node:test";
import { detectBoard } from "../public/boards.js";
import { ByteQueue, parseIntelHex, Stk500 } from "../public/stk500.js";
import { buildArduino } from "../push.mjs";
import { EmulatedArduino } from "./helpers/emulator.mjs";

const cache = (name) =>
	fileURLToPath(new URL(`.cache/${name}`, import.meta.url));
const sketch = fileURLToPath(new URL("../program/arduino", import.meta.url));
const sleep = (ms) => new Promise((resolve) => setTimeout(resolve, ms));
const skip = (name) =>
	existsSync(cache(name))
		? false
		: `download ${name} from github.com/arduino/ArduinoCore-avr/bootloaders into test/.cache`;

test("parseIntelHex rejects a corrupted line", () => {
	assert.throws(() => parseIntelHex(":0400000001020304F3\n"), /checksum/);
	assert.deepEqual([...parseIntelHex(":0400000001020304F2\n")], [1, 2, 3, 4]);
});

async function flashAndRun(board, bootloader, { expectDetected }) {
	const { targets, baud } = await buildArduino(sketch);
	const chip = new EmulatedArduino(await readFile(cache(bootloader), "utf8"));
	try {
		assert.equal(await detectBoard(chip), expectDetected);

		for (let round = 0; round < 2; round++) {
			const queue = new ByteQueue();
			chip.onData = queue.push;
			const stk = new Stk500(chip, queue);
			assert.ok(await stk.connect(), "bootloader answers");
			assert.equal(await stk.signature(), "ATmega328P");
			const image = parseIntelHex(targets[board].hex);
			const progress = [];
			await stk.program(image, { onProgress: (p) => progress.push(p) });
			assert.equal(progress.at(-1), 1);
			assert.deepEqual(
				new Uint8Array(chip.flash.buffer, 0, image.length),
				image,
				"flash holds the program",
			);
		}

		await chip.setBaudRate(baud);
		let serial = [];
		chip.onData = (bytes) => serial.push(...bytes);
		const text = () => new TextDecoder().decode(Uint8Array.from(serial));
		// ATmegaBOOT starts the sketch after its own timeout.
		for (let i = 0; i < 100 && !text().includes("نبضة 1"); i++)
			await sleep(100);
		assert.match(text(), /مرحبا من Arduino/);
		assert.match(text(), /نبضة 1/);
		assert.equal(
			chip.firmwareBaud > baud * 0.97 && chip.firmwareBaud < baud * 1.03,
			true,
		);

		await chip.write(new TextEncoder().encode("1"));
		await sleep(1800);
		serial = [];
		await sleep(1500);
		assert.equal(serial.length, 0, "'1' stops the blinking counter");
		assert.equal(chip.cpu.data[0x25] & 0x20, 0x20, "LED (PB5) stays on");
	} finally {
		chip.stop();
	}
}

test(
	"Uno: detect, flash twice and run through optiboot",
	{ skip: skip("optiboot_atmega328.hex"), timeout: 60000 },
	() => flashAndRun("uno", "optiboot_atmega328.hex", { expectDetected: "uno" }),
);

test(
	"old Nano: detect, flash twice and run through ATmegaBOOT",
	{ skip: skip("ATmegaBOOT_168_atmega328.hex"), timeout: 90000 },
	() =>
		flashAndRun("nanoOld", "ATmegaBOOT_168_atmega328.hex", {
			expectDetected: "nanoOld",
		}),
);
