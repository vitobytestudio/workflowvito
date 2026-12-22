// Build the program in program/ into state/job.json, which worker.js bundles and
// the page flashes. The deploy workflow runs it; run it locally to check a build.
//   node push.mjs
// program/meta.json: title, only ("arduino" | "cyberpi" | null), board ("uno" |
// "nano" | "nanoOld" | "cyberpi", or null to detect it), rev (raise it to have
// the same code uploaded again).
import { execFileSync } from "node:child_process";
import { createHash } from "node:crypto";
import { mkdir, readdir, readFile, writeFile } from "node:fs/promises";
import { fileURLToPath } from "node:url";
import { createAvrGcc } from "@silinx/avr-gcc";
import { BOARDS } from "./public/boards.js";

const root = (path) => fileURLToPath(new URL(path, import.meta.url));

export async function buildArduino(dir) {
	const files = {};
	for (const name of await readdir(dir)) {
		if (/\.(ino|h|hpp|c|cpp|S)$/.test(name)) {
			files[name] = await readFile(`${dir}/${name}`, "utf8");
		}
	}
	const gcc = await createAvrGcc({
		read: (p) => readFile(root(`node_modules/@silinx/avr-gcc/dist/${p}`)),
	});
	const targets = {};
	const source = Object.entries(files)
		.map(([name, text]) => `// ${name}\n${text}`)
		.join("\n");
	for (const board of ["uno", "nano"]) {
		const built = await gcc.buildSketch({
			files,
			board: `arduino-${board}`,
			debug: false,
		});
		if (!built.ok)
			throw new Error(`Arduino build (${board}) failed:\n${built.log}`);
		targets[board] = {
			hex: built.hex,
			source,
			size: built.size,
			ram: built.data,
		};
	}
	targets.nanoOld = targets.nano;
	const baud = Number(source.match(/Serial\.begin\(\s*(\d+)/)?.[1]) || 9600;
	return { targets, baud };
}

export async function buildCyberPi(path) {
	// CPython accepts the MicroPython used here, so this catches syntax errors.
	execFileSync(
		"python3",
		[
			"-c",
			"import sys; compile(open(sys.argv[1], 'rb').read(), 'main.py', 'exec')",
			path,
		],
		{
			stdio: ["ignore", "ignore", "pipe"],
		},
	);
	return { source: await readFile(path, "utf8") };
}

export async function buildJob({
	title,
	only = null,
	board = null,
	rev = 1,
	program = root("program"),
}) {
	if (only && !["arduino", "cyberpi"].includes(only)) {
		throw new Error("only must be arduino, cyberpi or null");
	}
	// `board` overrides the detection on the phone.
	if (board && !Object.hasOwn(BOARDS, board)) {
		throw new Error(`board must be one of ${Object.keys(BOARDS).join(", ")}`);
	}
	const targets = {};
	let baud = 9600;
	if (only !== "cyberpi") {
		const arduino = await buildArduino(`${program}/arduino`);
		Object.assign(targets, arduino.targets);
		baud = arduino.baud;
	}
	if (only !== "arduino")
		targets.cyberpi = await buildCyberPi(`${program}/cyberpi/main.py`);
	const job = { title, baud, targets, ...(board && { board }) };
	// The same code keeps its id, so deploying again does not flash again.
	const digest = createHash("sha256").update(JSON.stringify([rev, job]));
	return { id: parseInt(digest.digest("hex").slice(0, 12), 16), ...job };
}

if (process.argv[1] === fileURLToPath(import.meta.url)) {
	const meta = JSON.parse(await readFile(root("program/meta.json"), "utf8"));
	const job = await buildJob(meta);
	await mkdir(root("state"), { recursive: true });
	await writeFile(root("state/job.json"), JSON.stringify(job));
	const sizes = Object.entries(job.targets)
		.map(([name, t]) => `${name}: ${t.size ?? t.source.length} B`)
		.join(", ");
	console.log(`job ${job.id} «${job.title}» (${sizes})`);
}
