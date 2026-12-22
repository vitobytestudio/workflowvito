// The cyberpi-uploader mock firmware (a pseudo-terminal), as a "link".
import { spawn } from "node:child_process";
import { closeSync, constants, openSync, write } from "node:fs";
import { mkdtemp, readFile, rm } from "node:fs/promises";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { ReadStream } from "node:tty";
import { fileURLToPath } from "node:url";

const MOCK = fileURLToPath(
	new URL("../fixtures/cyberpi-uploader/mock_cyberpi.py", import.meta.url),
);

export async function openMock(mode = "ok") {
	const dir = await mkdtemp(join(tmpdir(), "cyberpi-"));
	const tty = join(dir, "tty");
	const out = join(dir, "received.json");
	const mock = spawn("python3", ["-I", MOCK, tty, out, mode]);
	await new Promise((resolve, reject) => {
		mock.stdout.once("data", resolve);
		mock.once("exit", (code) => reject(new Error(`mock exited ${code}`)));
	});
	const fd = openSync(tty, constants.O_RDWR | constants.O_NOCTTY);
	const reader = new ReadStream(fd);
	const link = {
		info: { vid: 0x1a86, pid: 0x7523, name: "mock" },
		signals: [],
		onData: () => {},
		write: (bytes) =>
			new Promise((resolve, reject) => {
				write(fd, bytes, (error) => (error ? reject(error) : resolve()));
			}),
		setSignals: (s) => Promise.resolve(link.signals.push(s)),
		setBaudRate: () => Promise.resolve(),
		received: () => readFile(out, "utf8").then(JSON.parse),
		async close() {
			mock.removeAllListeners("exit");
			mock.kill();
			reader.destroy();
			try {
				closeSync(fd);
			} catch {
				// the stream already closed it
			}
			await rm(dir, { recursive: true, force: true });
		},
	};
	reader.on("data", (chunk) => link.onData(new Uint8Array(chunk)));
	reader.on("error", () => {});
	return link;
}
