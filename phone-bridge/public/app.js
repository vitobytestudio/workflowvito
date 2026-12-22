// The page on the phone. It takes no decisions: once a board is connected it
// flashes whatever the agent pushes and reports everything back.
import {
	BOARDS,
	detectBoard,
	UnknownBoard,
	UnsupportedBoard,
} from "./boards.js";
import { CyberPi } from "./cyberpi.js";
import { ByteQueue, parseIntelHex, Stk500 } from "./stk500.js";
import {
	ClaimError,
	grantedTransports,
	requestTransport,
	WebSerialTransport,
	WebUsbTransport,
} from "./usb.js";

const $ = (id) => document.getElementById(id);
const sleep = (ms) => new Promise((resolve) => setTimeout(resolve, ms));
const state = {
	link: null,
	board: null,
	job: null, // latest code from the agent
	triedJob: null, // the job already uploaded (or failed) on this connection
	send: null, // id of the last serial input delivered
	busy: false, // connecting or uploading
};

// ---- talking to the agent -------------------------------------------------

const outbox = [];
let serial = "";
let flushing = false;
let pendingPoll = null;
let online = false;

async function api(name, body, signal) {
	const response = await fetch(`api/${name}`, {
		method: "POST",
		headers: { "content-type": "application/json" },
		body: JSON.stringify(body),
		signal,
	});
	if (!response.ok) throw new Error(`server ${response.status}`);
	return response.json();
}

/** Send what has been collected. Unfinished serial lines wait, unless `all`. */
async function sendLog(all = false) {
	const lines = outbox.splice(0, 100);
	const end =
		all || serial.length > 200 ? serial.length : serial.lastIndexOf("\n") + 1;
	for (const line of serial.slice(0, end).split("\n").slice(-60)) {
		if (line.trim()) lines.push({ kind: "serial", text: line.trimEnd() });
	}
	serial = serial.slice(end);
	if (lines.length) await api("log", { lines }).catch(() => {});
}

async function flush() {
	if (flushing) return;
	flushing = true;
	do {
		await sleep(700);
		await sendLog();
	} while (outbox.length || serial.includes("\n"));
	flushing = false;
}

function note(text, kind = "info") {
	outbox.push({ kind, text });
	if (outbox.length > 300) outbox.splice(0, outbox.length - 300);
	flush();
}

/** A message for the person holding the phone, also sent to the agent. */
function say(text, kind = "info") {
	$("status").textContent = text;
	note(text, kind);
}

function appendSerial(text) {
	const view = $("serial");
	view.textContent = (view.textContent + text.replace(/\r/g, "")).slice(-4000);
	view.scrollTop = view.scrollHeight;
	serial = (serial + text).slice(-6000);
	flush();
}

/** Make the waiting request report the new state now. */
const changed = () => pendingPoll?.abort();

async function poll() {
	for (;;) {
		pendingPoll = new AbortController();
		const usb = state.link?.info;
		try {
			const reply = await api(
				"poll",
				{
					board: state.board,
					usb:
						usb &&
						`${usb.vid?.toString(16)}:${usb.pid?.toString(16)} ${usb.name} (${state.link.kind})`,
					busy: state.busy,
					triedJob: state.triedJob,
					hello: !online, // answer at once, so that the page shows it is online
					haveJob: state.job?.id,
					haveSend: state.send,
					agent: `${navigator.userAgent} usb=${!!navigator.usb} serial=${!!navigator.serial} framed=${framed}`,
				},
				pendingPoll.signal,
			);
			online = true;
			$("server").textContent = "متصل بالمساعد";
			if (reply.job) {
				state.job = reply.job;
				$("code").textContent = [
					...new Set(Object.values(reply.job.targets).map((t) => t.source)),
				].join("\n\n");
			}
			if (reply.send) await deliver(reply.send);
			work();
			await sendLog(true);
		} catch (error) {
			if (error.name !== "AbortError") {
				online = false;
				$("server").textContent = "المساعد غير متصل";
				await sleep(2000);
			}
		}
	}
}

/** Serial input typed by the agent. */
async function deliver({ id, text }) {
	state.send = id;
	if (state.busy || !state.board || BOARDS[state.board].target !== "arduino")
		return;
	await state.link.write(new TextEncoder().encode(`${text}\n`)).then(
		() => note(`sent: ${text}`),
		(error) => note(`send failed: ${error.message}`, "error"),
	);
}

// ---- the board ----------------------------------------------------------------

function render() {
	$("connect").hidden = !!state.link;
	if (state.link) $("serialConnect").hidden = true;
	$("board").textContent = state.board ? BOARDS[state.board].name : "";
	$("help").hidden = !!state.board;
}

/** Upload the latest code if the connected board does not have it yet. */
function work() {
	const { link, job } = state;
	if (!link || state.busy || !job || state.triedJob === job.id) return;
	if (job.board) state.board = job.board; // the agent overrides the detection
	if (state.board) flash();
}

/** Forward what the running program prints. */
async function listen() {
	const { link, board } = state;
	if (!link || !board) return;
	if (BOARDS[board].target === "cyberpi") {
		link.onData = new CyberPi(link, { onText: appendSerial }).handle;
		await link.setBaudRate(BOARDS[board].baud);
	} else {
		const decoder = new TextDecoder();
		link.onData = (bytes) =>
			appendSerial(decoder.decode(bytes, { stream: true }));
		await link.setBaudRate(state.job?.baud ?? 9600);
	}
}

async function upload(link, board, target) {
	const bar = $("progress");
	const onProgress = (value) => (bar.value = value);
	bar.value = 0;
	bar.hidden = false;
	if (BOARDS[board].target === "cyberpi") {
		const pi = new CyberPi(link, { onText: appendSerial, log: note });
		link.onData = pi.handle;
		await link.setBaudRate(BOARDS[board].baud);
		if (!(await pi.probe(8))) throw new Error("CyberPi لا يرد");
		await pi.upload(new TextEncoder().encode(target.source), { onProgress });
		note(`restart: ${await pi.restart()}`);
	} else {
		await link.setBaudRate(BOARDS[board].baud);
		const queue = new ByteQueue();
		link.onData = queue.push;
		const stk = new Stk500(link, queue);
		if (!(await stk.connect())) throw new Error("اللوحة لا ترد (bootloader)");
		note(`chip: ${await stk.signature()}`);
		await stk.program(parseIntelHex(target.hex), { onProgress });
	}
}

async function flash() {
	const { link, board, job } = state;
	state.triedJob = job.id;
	state.busy = true;
	changed();
	let error = null;
	try {
		const target =
			job.targets[BOARDS[board].target === "cyberpi" ? "cyberpi" : board];
		if (!target) throw new Error(`لا يوجد كود لهذه اللوحة (${board})`);
		say(`جارٍ رفع «${job.title}»… لا تفصل الكابل.`);
		await upload(link, board, target);
	} catch (e) {
		error = e.message;
	}
	$("progress").hidden = true;
	// Unless the cable was pulled meanwhile (detach has then reset everything).
	if (state.link === link) {
		await listen().catch(() => {});
		if (error)
			say(
				`فشل الرفع: ${error}. وصل الخبر إلى المساعد، أبقِ اللوحة موصولة.`,
				"error",
			);
		else say("تم الرفع ✓ ارجع إلى المحادثة، ولا تغلق هذه الصفحة.", "ok");
		state.busy = false;
		render();
	}
	await sendLog(true);
	await api("result", { jobId: job.id, ok: !error, board, error }).catch(
		() => {},
	);
	changed();
	work();
}

async function detach(message) {
	const { link } = state;
	state.link = null;
	state.board = null;
	state.triedJob = null;
	state.busy = false;
	if (message) say(message);
	render();
	changed();
	await link?.close().catch(() => {});
}

async function attach(link) {
	if (state.link || state.busy) return;
	state.link = link;
	state.busy = true;
	render();
	try {
		await link.open(115200);
		link.onDisconnect = () => detach("انقطع الاتصال. أعد توصيل اللوحة.");
		const { vid, pid, name } = link.info;
		note(
			`usb ${vid?.toString(16)}:${pid?.toString(16)} ${name} via ${link.kind}`,
		);
		say("جارٍ التعرف على اللوحة… (بضع ثوانٍ)");
		try {
			state.board = await detectBoard(link, { log: note });
			await listen();
			say(
				`متصل: ${BOARDS[state.board].name} ✓ ارجع إلى المحادثة، ولا تغلق هذه الصفحة.`,
				"ok",
			);
		} catch (error) {
			// Stay connected: the agent can still name the board.
			if (!(error instanceof UnknownBoard)) throw error;
			say(
				"لم أتعرف على نوع اللوحة. وصل الخبر إلى المساعد، أبقِها موصولة.",
				"error",
			);
		}
	} catch (error) {
		await detach();
		note(`connect: ${error.name}: ${error.message}`, "error");
		if (
			error instanceof ClaimError &&
			navigator.serial &&
			link.kind === "webusb"
		) {
			$("serialConnect").hidden = false;
			say("الهاتف يحجز هذا المنفذ. اضغط «طريقة اتصال بديلة».", "error");
		} else if (error.name === "NetworkError" && link.kind === "webserial") {
			say(
				"المنفذ مشغول. أغلق تبويب mBlock وأي برنامج يستعمل اللوحة، ثم اضغط الزر.",
				"error",
			);
		} else if (error instanceof UnsupportedBoard) {
			say(
				`هذه اللوحة (${error.message}) غير مدعومة بعد. أخبر المساعد.`,
				"error",
			);
		} else {
			say(`تعذّر الاتصال: ${error.message}`, "error");
		}
	}
	state.busy = false;
	render();
	changed();
	work();
}

async function choose(kind) {
	try {
		await attach(await requestTransport(kind, { all: allPorts }));
	} catch (error) {
		note(`choose: ${error.name}: ${error.message}`, "error");
		if (error.name === "SecurityError" && framed) $("framed").hidden = false;
		if (error.name === "NotFoundError") {
			allPorts = true;
			say("لم تختر جهازاً. إن لم تظهر اللوحة فاضغط الزر مرة أخرى.", "error");
		} else {
			say(`تعذّر الاتصال: ${error.message}`, "error");
		}
	}
}

/** A board this page was allowed to use before needs no tap. */
async function reconnect() {
	for (const kind of serialFirst
		? ["webserial", "webusb"]
		: ["webusb", "webserial"]) {
		const [link] = await grantedTransports(kind).catch(() => []);
		if (link) return attach(link);
	}
}

// On a computer the system's driver holds the USB chip, so Web Serial is the way
// in. On Android it is WebUSB.
const serialFirst =
	!!navigator.serial &&
	(!navigator.usb || !/Android/i.test(navigator.userAgent));
let allPorts = false;

// Inside the chat's preview USB only works if the frame is allowed to use it.
const framed = window.top !== window.self;
const blocked = framed && !document.featurePolicy?.allowsFeature("usb");
$("framed").hidden = !blocked;
$("openTab").href = location.href;
$("address").textContent = location.href;
$("unsupported").hidden = !!(navigator.usb || navigator.serial);

$("connect").onclick = () => choose(serialFirst ? "webserial" : "webusb");
$("serialConnect").onclick = () => choose("webserial");

navigator.usb?.addEventListener("connect", ({ device }) => {
	attach(new WebUsbTransport(device));
});
navigator.usb?.addEventListener("disconnect", ({ device }) => {
	if (state.link?.device === device) detach("انقطع الاتصال. أعد توصيل اللوحة.");
});
navigator.serial?.addEventListener("connect", (event) => {
	attach(new WebSerialTransport(event.target));
});
navigator.serial?.addEventListener("disconnect", (event) => {
	if (state.link?.port === event.target)
		detach("انقطع الاتصال. أعد توصيل اللوحة.");
});

render();
if (!blocked) reconnect();
poll();
