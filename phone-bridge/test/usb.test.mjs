// The WebUSB drivers against a recording fake USBDevice. The expected control
// transfers are those of mik3y/usb-serial-for-android.
import assert from "node:assert/strict";
import { test } from "node:test";
import { ClaimError, WebUsbTransport } from "../public/usb.js";

const bulk = (direction, endpointNumber) => ({
	type: "bulk",
	direction,
	endpointNumber,
	packetSize: 32,
});
const iface = (interfaceNumber, interfaceClass, endpoints, subclass = 0) => ({
	interfaceNumber,
	alternate: { interfaceClass, interfaceSubclass: subclass, endpoints },
});

function fakeDevice(vendorId, productId, interfaces, { busy = false } = {}) {
	const calls = [];
	const pending = [];
	const hex = (n) => n.toString(16);
	const record = (dir, s, data) =>
		calls.push(
			[
				dir,
				hex(s.request),
				hex(s.value),
				hex(s.index),
				data ? [...data].join(".") : "",
			]
				.join(" ")
				.trim(),
		);
	return {
		vendorId,
		productId,
		productName: "fake",
		calls,
		written: [],
		configuration: { interfaces },
		open: async () => {},
		close: async () =>
			pending.splice(0).forEach((p) => p.reject(new Error("closed"))),
		claimInterface: async () => {
			if (busy) throw new Error("Unable to claim interface.");
		},
		releaseInterface: async () => {},
		controlTransferOut: async (setup, data) => {
			record("out", setup, data);
			return { status: "ok" };
		},
		controlTransferIn: async (setup) => {
			record("in", setup);
			return { status: "ok", data: new DataView(new ArrayBuffer(2)) };
		},
		transferIn: () =>
			new Promise((resolve, reject) => pending.push({ resolve, reject })),
		transferOut: async function (endpoint, data) {
			this.written.push([endpoint, [...data]]);
			return { status: "ok" };
		},
		receive: (bytes) =>
			pending.shift().resolve({
				status: "ok",
				data: new DataView(Uint8Array.from(bytes).buffer),
			}),
	};
}

const tick = () => new Promise((resolve) => setImmediate(resolve));
const ch340 = (options) =>
	fakeDevice(
		0x1a86,
		0x7523,
		[iface(0, 0xff, [bulk("in", 2), bulk("out", 2)])],
		options,
	);

test("CH340: initialisation, baud rates, DTR/RTS and data", async () => {
	const device = ch340();
	const link = new WebUsbTransport(device);
	const got = [];
	link.onData = (bytes) => got.push(...bytes);
	await link.open(115200);
	assert.deepEqual(device.calls, [
		"in 5f 0 0",
		"out a1 0 0",
		"out 9a 1312 cc83",
		"out 9a f2c 8",
		"in 95 2518 0",
		"out 9a 2518 c3",
		"in 95 706 0",
		"out a1 501f d90a",
		"out 9a 1312 cc83",
		"out 9a f2c 8",
		"out a4 ffff 0",
	]);
	device.calls.length = 0;
	await link.setBaudRate(57600);
	await link.setBaudRate(9600);
	await link.setSignals({ dtr: true, rts: true });
	await link.setSignals({ dtr: false, rts: true });
	assert.deepEqual(device.calls, [
		"out 9a 1312 9883",
		"out 9a f2c 10",
		"out 9a 1312 b282",
		"out 9a f2c c",
		"out a4 ff9f 0",
		"out a4 ffbf 0",
	]);
	device.receive([1, 2, 3]);
	await tick();
	device.receive([4]);
	await tick();
	assert.deepEqual(got, [1, 2, 3, 4]);
	await link.write(Uint8Array.of(9, 8));
	assert.deepEqual(device.written, [[2, [9, 8]]]);
	await link.close();
});

test("CDC-ACM (genuine Uno): line coding and control line state", async () => {
	const device = fakeDevice(0x2341, 0x0043, [
		iface(0, 2, [], 2),
		iface(1, 0x0a, [bulk("in", 3), bulk("out", 4)]),
	]);
	const link = new WebUsbTransport(device);
	await link.open(115200);
	assert.deepEqual(device.calls, ["out 20 0 0 0.194.1.0.0.0.8", "out 22 0 0"]);
	await link.setSignals({ dtr: true, rts: true });
	assert.equal(device.calls.at(-1), "out 22 3 0");
	await link.write(Uint8Array.of(1));
	assert.deepEqual(device.written, [[4, [1]]]);
	await link.close();
});

test("FTDI: strips the two status bytes of each packet", async () => {
	const device = fakeDevice(0x0403, 0x6001, [
		iface(0, 0xff, [bulk("in", 1), bulk("out", 2)]),
	]);
	const link = new WebUsbTransport(device);
	const got = [];
	link.onData = (bytes) => got.push(...bytes);
	await link.open(115200);
	// 115200: divisor 0x1a, as in FTDI's AN232B-05
	assert.ok(device.calls.includes("out 3 1a 0"), device.calls.join("\n"));
	device.receive([0x01, 0x60]);
	await tick();
	device.receive([0x01, 0x60, 65]);
	await tick();
	assert.deepEqual(got, [65]);
	await link.close();
});

test("reports an interface held by the phone as ClaimError", async () => {
	const link = new WebUsbTransport(ch340({ busy: true }));
	await assert.rejects(link.open(115200), ClaimError);
});
