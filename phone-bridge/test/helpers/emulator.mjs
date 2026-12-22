// An ATmega328P running a real bootloader in avr8js, wired to the same "link"
// interface the flasher uses on the phone. Modelled as on the board, because the
// flasher depends on it: SPM (missing from avr8js), the two byte receive buffer
// with its overrun, the start up delay after reset, and baud rate mismatch.
import {
	AVRIOPort,
	AVRTimer,
	AVRUSART,
	AVRWatchdog,
	avrInstruction,
	AVRClock,
	CPU,
	clockConfig,
	portBConfig,
	portCConfig,
	portDConfig,
	timer0Config,
	timer1Config,
	timer2Config,
	usart0Config,
	watchdogConfig,
} from "avr8js";
import { parseIntelHex } from "../../public/stk500.js";

const SPM = 0x95e8;
const SPMCSR = 0x57;
const MCUSR = 0x54;
const EXTRF = 1 << 1;
const WDRF = 1 << 3;
const CLOCK = 16_000_000;
const UDR = 0xc6;
const UCSRA = 0xc0;
const RXC = 0x80;
const STARTUP_CYCLES = 0.065 * CLOCK; // fuses of Uno / Nano
const GARBAGE = 0xfc; // what a baud rate mismatch looks like

export class EmulatedArduino {
	constructor(bootloaderHex) {
		this.flash = new Uint16Array(0x4000);
		const bytes = new Uint8Array(this.flash.buffer);
		bytes.fill(0xff);
		const image = parseIntelHex(bootloaderHex, 0x8000);
		this.bootAddress = image.findIndex((b) => b !== 0xff) & ~0x1ff;
		bytes.set(image.subarray(this.bootAddress), this.bootAddress);
		this.pageBuffer = new Uint8Array(128).fill(0xff);
		this.line = []; // bytes on their way from the host
		this.nextArrival = 0;
		this.hostBaud = 115200;
		this.signals = { dtr: false, rts: false };
		this.onData = () => {};
		this.info = { vid: 0x1a86, pid: 0x7523, name: "emulator" };
		this.boot(EXTRF);
		this.schedule();
	}

	boot(reason) {
		const cpu = new CPU(this.flash, 2048);
		cpu.data[MCUSR] = reason;
		cpu.pc = this.bootAddress >> 1;
		new AVRTimer(cpu, timer0Config);
		new AVRTimer(cpu, timer1Config);
		new AVRTimer(cpu, timer2Config);
		this.portB = new AVRIOPort(cpu, portBConfig);
		new AVRIOPort(cpu, portCConfig);
		new AVRIOPort(cpu, portDConfig);
		this.usart = new AVRUSART(cpu, usart0Config, CLOCK);
		this.usart.onByteTransmit = (b) =>
			this.onData(Uint8Array.of(this.sameBaud() ? b : GARBAGE));
		this.fifo = []; // behind UDR: one byte, plus the shift register
		const readUdr = cpu.readHooks[UDR];
		cpu.readHooks[UDR] = (address) => {
			const value = readUdr(address);
			if (this.fifo.length) this.usart.writeByte(this.fifo.shift(), true);
			return value;
		};
		new AVRWatchdog(cpu, watchdogConfig, new AVRClock(cpu, CLOCK, clockConfig));
		cpu.reset = () => {
			this.pendingReset = WDRF; // only the watchdog calls reset()
		};
		this.cpu = cpu;
		this.pendingReset = null;
		this.hold = reason === EXTRF ? STARTUP_CYCLES : 0;
		this.nextArrival = 0;
	}

	/** DTR going active pulses RESET through the capacitor, as on a Nano. */
	setSignals({ dtr, rts }) {
		if (dtr && !this.signals.dtr) this.boot(EXTRF);
		this.signals = { dtr, rts };
		return Promise.resolve();
	}

	setBaudRate(baud) {
		this.hostBaud = baud;
		return Promise.resolve();
	}

	get firmwareBaud() {
		return Math.round(CLOCK / (this.usart.cyclesPerChar / 10));
	}

	sameBaud() {
		return Math.abs(this.hostBaud / this.firmwareBaud - 1) < 0.04;
	}

	write(bytes) {
		this.line.push(...bytes);
		return Promise.resolve();
	}

	/** One byte reaches the RX pin. */
	arrive(byte) {
		if (!this.usart.rxEnable) return;
		const value = this.sameBaud() ? byte : GARBAGE;
		if (!(this.cpu.data[UCSRA] & RXC)) this.usart.writeByte(value, true);
		else if (this.fifo.length < 2) this.fifo.push(value);
		else this.fifo[1] = value; // data overrun
	}

	spm() {
		const { data, dataView } = this.cpu;
		const flags = data[SPMCSR] & 0x1f;
		const z = dataView.getUint16(30, true);
		const page = z & ~127;
		const bytes = new Uint8Array(this.flash.buffer);
		if (flags === 0x01) {
			this.pageBuffer.set([data[0], data[1]], z & 126);
		} else if (flags === 0x03) {
			bytes.fill(0xff, page, page + 128);
		} else if (flags === 0x05) {
			bytes.set(this.pageBuffer, page);
			this.pageBuffer.fill(0xff);
		}
		data[SPMCSR] &= ~0x1f;
	}

	run(cycles) {
		if (this.hold > 0) {
			this.hold -= cycles;
			this.line.length = 0; // nobody is listening yet
			return;
		}
		let left = cycles;
		while (left > 0) {
			const cpu = this.cpu;
			const before = cpu.cycles;
			if (cpu.progMem[cpu.pc] === SPM) this.spm();
			avrInstruction(cpu);
			cpu.tick();
			left -= cpu.cycles - before;
			if (this.line.length && cpu.cycles >= this.nextArrival) {
				this.arrive(this.line.shift());
				this.nextArrival = cpu.cycles + (CLOCK * 10) / this.hostBaud;
			}
			if (this.pendingReset) {
				this.boot(this.pendingReset);
				if (this.hold > 0) return;
			}
		}
	}

	/** Runs in step with the wall clock, like the real chip. */
	schedule() {
		let last = performance.now();
		this.timer = setInterval(() => {
			const now = performance.now();
			const elapsed = Math.min(now - last, 20);
			last = now;
			this.run(Math.round((elapsed * CLOCK) / 1000));
		}, 2);
	}

	stop() {
		clearInterval(this.timer);
	}
}
