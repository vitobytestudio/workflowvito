// USB serial transports for the bridge page.
//
// - WebUSB with our own chip drivers: the reliable way to reach CH340 / CP210x /
//   FTDI boards from Android, where Web Serial does not list those bridges.
// - Web Serial: desktop browsers, and boards the phone's own USB stack holds.
//
// Both offer: open(baud), close(), write(bytes), setBaudRate(baud),
// setSignals({ dtr, rts }), onData, onDisconnect, info.
//
// Chip initialisation follows mik3y/usb-serial-for-android (MIT).

export class ClaimError extends Error {}

const le32 = (v) =>
	Uint8Array.of(v & 0xff, (v >>> 8) & 0xff, (v >>> 16) & 0xff, v >>> 24);

class Driver {
	constructor(device) {
		this.device = device;
		this.claimed = [];
	}

	interfaces() {
		return this.device.configuration.interfaces;
	}

	async claim(iface) {
		try {
			await this.device.claimInterface(iface.interfaceNumber);
		} catch (error) {
			throw new ClaimError(error.message);
		}
		this.claimed.push(iface.interfaceNumber);
	}

	bulkEndpoints(iface) {
		const endpoints = iface.alternate.endpoints.filter(
			(e) => e.type === "bulk",
		);
		this.in = endpoints.find((e) => e.direction === "in");
		this.out = endpoints.find((e) => e.direction === "out");
		if (!this.in || !this.out) throw new Error("no bulk endpoints");
	}

	async control(requestType, recipient, request, value, index, data) {
		const result = await this.device.controlTransferOut(
			{ requestType, recipient, request, value, index },
			data,
		);
		if (result.status !== "ok") {
			throw new Error(`USB request ${request} failed (${result.status})`);
		}
	}

	/** Bytes of one received packet. */
	decode(view) {
		return new Uint8Array(
			view.buffer,
			view.byteOffset,
			view.byteLength,
		).slice();
	}

	async release() {
		for (const number of this.claimed) {
			await this.device.releaseInterface(number).catch(() => {});
		}
		this.claimed = [];
	}
}

/** WCH CH340 / CH341: CyberPi and most Uno/Nano clones. */
export class Ch34x extends Driver {
	async open(baud) {
		const list = this.interfaces();
		for (const iface of list) await this.claim(iface);
		this.bulkEndpoints(list[list.length - 1]);
		await this.vendorIn(0x5f, 0, 2);
		await this.vendorOut(0xa1, 0, 0);
		await this.setBaudRate(baud);
		await this.vendorIn(0x95, 0x2518, 2);
		await this.vendorOut(0x9a, 0x2518, 0x80 | 0x40 | 0x03); // RX, TX, 8N1
		await this.vendorIn(0x95, 0x0706, 2);
		await this.vendorOut(0xa1, 0x501f, 0xd90a);
		await this.setBaudRate(baud);
		await this.setSignals(false, false);
	}

	vendorOut(request, value, index) {
		return this.control("vendor", "device", request, value, index);
	}

	async vendorIn(request, value, length) {
		const result = await this.device.controlTransferIn(
			{ requestType: "vendor", recipient: "device", request, value, index: 0 },
			length,
		);
		if (result.status !== "ok")
			throw new Error(`CH340 request ${request} failed`);
		return result;
	}

	async setBaudRate(baud) {
		let factor = Math.floor(1532620800 / baud);
		let divisor = 3;
		while (factor > 0xfff0 && divisor > 0) {
			factor >>= 3;
			divisor--;
		}
		if (factor > 0xfff0) throw new Error(`unsupported baud rate ${baud}`);
		factor = 0x10000 - factor;
		divisor |= 0x80;
		await this.vendorOut(0x9a, 0x1312, (factor & 0xff00) | divisor);
		await this.vendorOut(0x9a, 0x0f2c, factor & 0xff);
	}

	setSignals(dtr, rts) {
		const bits = (dtr ? 0x20 : 0) | (rts ? 0x40 : 0);
		return this.vendorOut(0xa4, ~bits & 0xffff, 0);
	}
}

/** Silicon Labs CP210x. */
export class Cp210x extends Driver {
	async open(baud) {
		const iface = this.interfaces()[0];
		await this.claim(iface);
		this.number = iface.interfaceNumber;
		this.bulkEndpoints(iface);
		await this.request(0x00, 0x0001); // enable UART
		await this.setBaudRate(baud);
		await this.request(0x03, 0x0800); // 8N1
		await this.setSignals(false, false);
	}

	request(code, value, data) {
		return this.control("vendor", "interface", code, value, this.number, data);
	}

	setBaudRate(baud) {
		return this.request(0x1e, 0, le32(baud));
	}

	setSignals(dtr, rts) {
		return this.request(0x07, (dtr ? 0x101 : 0x100) | (rts ? 0x202 : 0x200));
	}
}

/** FTDI FT232: classic Arduino Nano. */
export class Ftdi extends Driver {
	async open(baud) {
		const iface = this.interfaces()[0];
		await this.claim(iface);
		this.bulkEndpoints(iface);
		await this.request(0x00, 0, 1); // reset
		await this.request(0x04, 0x0008, 1); // 8N1
		await this.request(0x09, 1, 1); // 1 ms latency timer
		await this.setBaudRate(baud);
		await this.setSignals(false, false);
	}

	request(code, value, index) {
		return this.control("vendor", "device", code, value, index);
	}

	setBaudRate(baud) {
		let divisor = Math.floor(48000000 / baud);
		divisor = (divisor + 1) >> 1;
		const sub = divisor & 7;
		divisor >>= 3;
		const bits = [0, 0xc000, 0x8000, 0x0000, 0x4000, 0x4000, 0x8000, 0xc000];
		const index = sub === 3 || sub >= 5 ? 1 : 0;
		return this.request(0x03, divisor | bits[sub], index);
	}

	setSignals(dtr, rts) {
		return this.request(0x01, (dtr ? 0x101 : 0x100) | (rts ? 0x202 : 0x200), 1);
	}

	/** FTDI prefixes every packet with two status bytes. */
	decode(view) {
		return super.decode(view).slice(2);
	}
}

/** USB CDC-ACM: genuine Uno (ATmega16U2), CH9102, native USB boards. */
export class CdcAcm extends Driver {
	static find(device) {
		const list = device.configuration.interfaces;
		const control = list.find(
			(i) =>
				i.alternate.interfaceClass === 2 && i.alternate.interfaceSubclass === 2,
		);
		const data = list.find((i) => i.alternate.interfaceClass === 0x0a);
		return control && data ? { control, data } : null;
	}

	async open(baud) {
		const { control, data } = CdcAcm.find(this.device);
		await this.claim(control);
		await this.claim(data);
		this.number = control.interfaceNumber;
		this.bulkEndpoints(data);
		await this.setBaudRate(baud);
		await this.setSignals(false, false);
	}

	setBaudRate(baud) {
		const coding = new Uint8Array([...le32(baud), 0, 0, 8]);
		return this.control("class", "interface", 0x20, 0, this.number, coding);
	}

	setSignals(dtr, rts) {
		const value = (dtr ? 1 : 0) | (rts ? 2 : 0);
		return this.control("class", "interface", 0x22, value, this.number);
	}
}

export function createDriver(device) {
	const { vendorId, productId } = device;
	if (vendorId === 0x1a86 && [0x7523, 0x7522, 0x5523].includes(productId)) {
		return new Ch34x(device);
	}
	if (vendorId === 0x0403) return new Ftdi(device);
	if (vendorId === 0x10c4) return new Cp210x(device);
	if (CdcAcm.find(device)) return new CdcAcm(device);
	throw new Error("unsupported USB device");
}

export class WebUsbTransport {
	constructor(device) {
		this.kind = "webusb";
		this.device = device;
		this.onData = () => {};
		this.onDisconnect = () => {};
		this.open_ = false;
	}

	get info() {
		return {
			vid: this.device.vendorId,
			pid: this.device.productId,
			name: this.device.productName || "USB",
		};
	}

	async open(baud) {
		await this.device.open();
		if (!this.device.configuration) await this.device.selectConfiguration(1);
		this.driver = createDriver(this.device);
		try {
			await this.driver.open(baud);
		} catch (error) {
			await this.close();
			throw error;
		}
		this.open_ = true;
		this.readLoop();
	}

	/** Keeps a few reads queued so that the small chip buffer never overflows. */
	async readLoop() {
		const { endpointNumber, packetSize } = this.driver.in;
		const read = () => {
			const transfer = this.device.transferIn(endpointNumber, packetSize);
			transfer.catch(() => {});
			return transfer;
		};
		const queue = [read(), read(), read(), read()];
		while (this.open_) {
			try {
				const result = await queue.shift();
				if (!this.open_) break;
				if (result.status === "stall") {
					await this.device.clearHalt("in", endpointNumber);
				} else if (result.data?.byteLength) {
					const bytes = this.driver.decode(result.data);
					if (bytes.length) this.onData(bytes);
				}
				queue.push(read());
			} catch (error) {
				if (this.open_) {
					this.open_ = false;
					this.onDisconnect(error);
				}
			}
		}
	}

	async write(bytes) {
		const result = await this.device.transferOut(
			this.driver.out.endpointNumber,
			bytes,
		);
		if (result.status !== "ok") throw new Error(`USB write ${result.status}`);
	}

	setBaudRate(baud) {
		return this.driver.setBaudRate(baud);
	}

	setSignals({ dtr, rts }) {
		return this.driver.setSignals(dtr, rts);
	}

	async close() {
		this.open_ = false;
		await this.driver?.release().catch(() => {});
		await this.device.close().catch(() => {});
	}
}

export class WebSerialTransport {
	constructor(port) {
		this.kind = "webserial";
		this.port = port;
		this.onData = () => {};
		this.onDisconnect = () => {};
		this.baud = 0;
	}

	get info() {
		const { usbVendorId, usbProductId } = this.port.getInfo();
		return { vid: usbVendorId, pid: usbProductId, name: "Serial" };
	}

	async open(baud) {
		await this.port.open({ baudRate: baud, bufferSize: 4096 });
		this.baud = baud;
		this.closing = false;
		this.writer = this.port.writable.getWriter();
		this.reading = this.readLoop();
	}

	async readLoop() {
		while (this.port.readable && !this.closing) {
			this.reader = this.port.readable.getReader();
			try {
				for (;;) {
					const { value, done } = await this.reader.read();
					if (done) break;
					this.onData(value);
				}
			} catch (error) {
				if (!this.closing && !this.port.readable) this.onDisconnect(error);
			} finally {
				this.reader.releaseLock();
			}
		}
	}

	write(bytes) {
		return this.writer.write(bytes);
	}

	async setBaudRate(baud) {
		if (baud === this.baud) return;
		await this.close();
		await this.open(baud);
	}

	setSignals({ dtr, rts }) {
		return this.port.setSignals({ dataTerminalReady: dtr, requestToSend: rts });
	}

	async close() {
		this.closing = true;
		await this.reader?.cancel().catch(() => {});
		await this.reading;
		this.writer?.releaseLock();
		this.writer = null;
		await this.port.close().catch(() => {});
	}
}

/** USB vendors of the boards and serial chips this page can program. */
const VENDORS = [0x1a86, 0x10c4, 0x0403, 0x2341, 0x2a03];

/**
 * Shows the browser's device chooser. Must be called from a tap. Serial ports
 * are narrowed to USB boards (no Bluetooth ports to pick from) unless `all`.
 */
export async function requestTransport(kind, { all = false } = {}) {
	if (kind === "webusb") {
		return new WebUsbTransport(
			await navigator.usb.requestDevice({ filters: [] }),
		);
	}
	const filters = VENDORS.map((usbVendorId) => ({ usbVendorId }));
	return new WebSerialTransport(
		await navigator.serial.requestPort(all ? {} : { filters }),
	);
}

/** Devices this page was already allowed to use. */
export async function grantedTransports(kind) {
	if (kind === "webusb" && navigator.usb) {
		return (await navigator.usb.getDevices()).map(
			(d) => new WebUsbTransport(d),
		);
	}
	if (kind === "webserial" && navigator.serial) {
		return (await navigator.serial.getPorts()).map(
			(p) => new WebSerialTransport(p),
		);
	}
	return [];
}
