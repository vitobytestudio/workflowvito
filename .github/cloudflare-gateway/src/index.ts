import { DurableObject } from "cloudflare:workers";

export interface Env {
	TASK_STORE: DurableObjectNamespace<AgentTaskStore>;
	GH_TOKEN: string;
	GITHUB_REPO?: string; // default: "vitobytestudio/workflowvito"
	GATEWAY_API_KEY?: string; // optional auth token for your platform
}

export interface TaskRecord {
	task_id: string;
	status: "queued" | "running" | "completed" | "failed";
	prompt: string;
	gemini_chat_id?: string;
	gemini_chat_url?: string;
	target_branch?: string;
	answer?: string;
	git?: {
		committed: boolean;
		files: string[];
		branch: string;
		commit_sha: string;
	};
	run_url?: string;
	created_at: string;
	updated_at: string;
}

const CORS_HEADERS: Record<string, string> = {
	"Access-Control-Allow-Origin": "*",
	"Access-Control-Allow-Methods": "GET, POST, OPTIONS",
	"Access-Control-Allow-Headers": "Content-Type, Authorization",
};

function jsonResponse(data: unknown, status = 200): Response {
	return new Response(JSON.stringify(data, null, 2), {
		status,
		headers: {
			"Content-Type": "application/json; charset=utf-8",
			...CORS_HEADERS,
		},
	});
}

export class AgentTaskStore extends DurableObject<Env> {
	constructor(ctx: DurableObjectState, env: Env) {
		super(ctx, env);
		this.ctx.storage.sql.exec(`
			CREATE TABLE IF NOT EXISTS tasks (
				task_id TEXT PRIMARY KEY,
				payload TEXT NOT NULL,
				updated_at TEXT NOT NULL
			)
		`);
	}

	async saveTask(task: TaskRecord): Promise<void> {
		this.ctx.storage.sql.exec(
			`INSERT OR REPLACE INTO tasks (task_id, payload, updated_at) VALUES (?, ?, ?)`,
			task.task_id,
			JSON.stringify(task),
			task.updated_at,
		);
	}

	async getTask(taskId: string): Promise<TaskRecord | null> {
		const cursor = this.ctx.storage.sql.exec(
			`SELECT payload FROM tasks WHERE task_id = ?`,
			taskId,
		);
		const rows = cursor.toArray();
		if (rows.length === 0) return null;
		return JSON.parse(String(rows[0].payload)) as TaskRecord;
	}

	async listRecentTasks(): Promise<TaskRecord[]> {
		const cursor = this.ctx.storage.sql.exec(
			`SELECT payload FROM tasks ORDER BY updated_at DESC LIMIT 30`,
		);
		return cursor.toArray().map((r) => JSON.parse(String(r.payload)) as TaskRecord);
	}

	async setFirefoxLoginState(state: { status: string; firefox_url?: string }): Promise<void> {
		await this.ctx.storage.put("firefox_login_state", state);
	}

	async getFirefoxLoginState(): Promise<{ status: string; firefox_url?: string }> {
		return (
			(await this.ctx.storage.get<{ status: string; firefox_url?: string }>(
				"firefox_login_state",
			)) || { status: "idle", firefox_url: "" }
		);
	}
}

const DASHBOARD_HTML = `<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>بوابة الوكيل البرمجي الذكي (Gemini + GitHub Actions)</title>
  <style>
    :root { --bg: #0b1120; --card: #131c31; --border: #243252; --accent: #38bdf8; --text: #f1f5f9; --muted: #94a3b8; }
    * { box-sizing: border-box; font-family: system-ui, -apple-system, Segoe UI, Tahoma, sans-serif; }
    body { margin: 0; background: var(--bg); color: var(--text); padding: 24px; max-width: 960px; margin-inline: auto; }
    h1 { font-size: 1.5rem; margin-bottom: 6px; color: var(--accent); }
    p.sub { color: var(--muted); margin-top: 0; font-size: 0.95rem; }
    .card { background: var(--card); border: 1px solid var(--border); border-radius: 14px; padding: 20px; margin-bottom: 20px; }
    label { display: block; margin-bottom: 6px; font-weight: 600; font-size: 0.9rem; }
    textarea, input { width: 100%; background: #090e1a; border: 1px solid var(--border); color: var(--text); border-radius: 10px; padding: 12px; margin-bottom: 14px; font-size: 0.95rem; }
    button { background: var(--accent); color: #061224; border: none; border-radius: 10px; padding: 12px 22px; font-weight: 700; cursor: pointer; font-size: 0.95rem; }
    button:disabled { opacity: 0.5; cursor: wait; }
    pre { background: #070b14; border: 1px solid var(--border); padding: 14px; border-radius: 10px; overflow-x: auto; white-space: pre-wrap; line-height: 1.6; }
    .badge { display: inline-block; padding: 4px 10px; border-radius: 999px; font-size: 0.8rem; background: #1e293b; color: var(--accent); }
  </style>
</head>
<body>
  <h1>🤖 بوابة الوكيل البرمجي الذكي (Gemini Web + GitHub Actions)</h1>
  <p class="sub">أرسل أي مهمة برمجية مباشرة أو اربط منصتك بنقطة <code>POST /api/tasks</code> أو <code>POST /v1/chat/completions</code>.</p>

  <div class="card">
    <label>مفتاح حماية البوابة الاختياري (إن قمت بتعيين GATEWAY_API_KEY)</label>
    <input id="apiKey" type="password" placeholder="اتركه فارغاً إذا لم تعيّن مفتاح حماية" />

    <label>معرّف محادثة جيميني السابقة (اختياري لإكمال نفس المحادثة في حسابك)</label>
    <input id="chatId" type="text" placeholder="مثال: c_xxxxxxxx" />

    <label>المهمة البرمجية المطلوبة من الوكيل</label>
    <textarea id="prompt" rows="4" placeholder="مثال: أنشئ مجلداً جديداً باسم demo-app وبداخله ملف index.html احترافي ثم ارفع التغييرات للمستودع"></textarea>

    <button id="sendBtn" onclick="submitTask()">🚀 إرسال المهمة للوكيل الآن</button>
    <button id="firefoxBtn" onclick="startFirefoxLogin()" style="background:#f97316; color:#fff; margin-right:10px;">🦊 ربط حساب جيميني عبر Firefox المرئي</button>
  </div>

  <div class="card" id="firefoxCard" style="display:none; border-color:#f97316;">
    <strong>🦊 تسليم القيادة لمتصفح Firefox عن بُعد:</strong>
    <p id="firefoxMsg" style="color:var(--muted); margin:8px 0;">جاري تشغيل Firefox في GitHub Actions وتجهيز شاشة البث المشفرة (حوالي 30-45 ثانية)...</p>
    <div id="firefoxLinkBox"></div>
  </div>

  <div class="card" id="statusCard" style="display:none;">
    <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:10px;">
      <strong>حالة المهمة: <span class="badge" id="statusBadge">queued</span></strong>
      <span id="chatLink"></span>
    </div>
    <pre id="outputBox">جاري إرسال المهمة إلى GitHub Actions وانتظار الوكيل البرمجي...</pre>
  </div>

  <script>
    async function submitTask() {
      const prompt = document.getElementById('prompt').value.trim();
      const chatId = document.getElementById('chatId').value.trim();
      const apiKey = document.getElementById('apiKey').value.trim();
      if (!prompt) return alert('يرجى كتابة المهمة أولاً');

      const btn = document.getElementById('sendBtn');
      btn.disabled = true;
      document.getElementById('statusCard').style.display = 'block';
      document.getElementById('statusBadge').textContent = 'running';
      document.getElementById('outputBox').textContent = 'تم إيقاظ الوكيل في GitHub Actions... يقرأ حسابك في جيميني وينفذ الكود الآن...';

      const headers = { 'Content-Type': 'application/json' };
      if (apiKey) headers['Authorization'] = 'Bearer ' + apiKey;

      const res = await fetch('/api/tasks', {
        method: 'POST',
        headers,
        body: JSON.stringify({ prompt, gemini_chat_id: chatId })
      });
      const data = await res.json();
      if (!res.ok) {
        btn.disabled = false;
        document.getElementById('statusBadge').textContent = 'error';
        document.getElementById('outputBox').textContent = JSON.stringify(data, null, 2);
        return;
      }

      const taskId = data.task_id;
      const timer = setInterval(async () => {
        const poll = await fetch('/api/tasks/' + taskId, { headers });
        const task = await poll.json();
        document.getElementById('statusBadge').textContent = task.status;
        if (task.status === 'completed' || task.status === 'failed') {
          clearInterval(timer);
          btn.disabled = false;
          if (task.gemini_chat_id) document.getElementById('chatId').value = task.gemini_chat_id;
          if (task.gemini_chat_url) {
            document.getElementById('chatLink').innerHTML = '<a href="' + task.gemini_chat_url + '" target="_blank" style="color:#38bdf8;">فتح المحادثة في Gemini ↗</a>';
          }
          let summary = task.answer || '';
          if (task.git && task.git.committed) {
            summary += '\\n\\n---\\n📁 الملفات المنشأة/المعدلة: ' + task.git.files.join(', ') + '\\n🌿 الفرع: ' + task.git.branch + ' (' + task.git.commit_sha.slice(0, 7) + ')';
          }
          document.getElementById('outputBox').textContent = summary;
        }
      }, 4000);
    }

    async function startFirefoxLogin() {
      const apiKey = document.getElementById('apiKey').value.trim();
      const headers = { 'Content-Type': 'application/json' };
      if (apiKey) headers['Authorization'] = 'Bearer ' + apiKey;

      const btn = document.getElementById('firefoxBtn');
      btn.disabled = true;
      document.getElementById('firefoxCard').style.display = 'block';
      document.getElementById('firefoxMsg').textContent = 'جاري تشغيل متصفح Firefox في السحابة وتجهيز رابط التحكم...';
      document.getElementById('firefoxLinkBox').innerHTML = '';

      const res = await fetch('/api/firefox-login', { method: 'POST', headers });
      if (!res.ok) {
        btn.disabled = false;
        document.getElementById('firefoxMsg').textContent = 'تعذر بدء جلسة Firefox. تأكد من إعداد GH_TOKEN.';
        return;
      }

      const poll = setInterval(async () => {
        const stRes = await fetch('/api/firefox-login', { headers });
        const st = await stRes.json();
        if (st.status === 'waiting_for_user' && st.firefox_url) {
          document.getElementById('firefoxMsg').textContent = '✅ المتصفح جاهز! اضغط الزر أدناه لتسجيل الدخول في جيميني، وسيُحفظ تلقائياً فور دخولك:';
          document.getElementById('firefoxLinkBox').innerHTML =
            '<a href="' + st.firefox_url + '" target="_blank" style="display:inline-block; background:#f97316; color:#fff; padding:10px 18px; border-radius:8px; text-decoration:none; font-weight:700;">🖥️ افتح شاشة Firefox الآن واستلم القيادة ↗</a>';
        } else if (st.status === 'authenticated') {
          clearInterval(poll);
          btn.disabled = false;
          document.getElementById('firefoxMsg').textContent = '🎉 تم تسجيل الدخول وحفظ الكوكيز تلقائياً في GitHub Secrets وإغلاق المتصفح بأمان!';
          document.getElementById('firefoxLinkBox').innerHTML = '';
        }
      }, 3500);
    }
  </script>
</body>
</html>`;

async function dispatchGitHubAgent(
	env: Env,
	originUrl: string,
	params: {
		task_id: string;
		prompt: string;
		gemini_chat_id?: string;
		target_branch?: string;
		user_callback_url?: string;
	},
): Promise<{ ok: boolean; error?: string }> {
	const repo = env.GITHUB_REPO || "vitobytestudio/workflowvito";
	if (!env.GH_TOKEN) {
		return { ok: false, error: "GH_TOKEN is missing in Worker secrets." };
	}

	const callbackUrl = `${originUrl}/api/webhook/github?forward=${encodeURIComponent(params.user_callback_url || "")}`;

	const ghResp = await fetch(`https://api.github.com/repos/${repo}/dispatches`, {
		method: "POST",
		headers: {
			Accept: "application/vnd.github+json",
			Authorization: `Bearer ${env.GH_TOKEN}`,
			"User-Agent": "Gemini-Agent-Cloudflare-Gateway",
			"Content-Type": "application/json",
		},
		body: JSON.stringify({
			event_type: "agent_task",
			client_payload: {
				task_id: params.task_id,
				prompt: params.prompt,
				gemini_chat_id: params.gemini_chat_id || "",
				target_branch: params.target_branch || "",
				callback_url: callbackUrl,
			},
		}),
	});

	if (!ghResp.ok) {
		const txt = await ghResp.text();
		return { ok: false, error: `GitHub API HTTP ${ghResp.status}: ${txt}` };
	}
	return { ok: true };
}

export default {
	async fetch(request: Request, env: Env): Promise<Response> {
		if (request.method === "OPTIONS") {
			return new Response(null, { status: 204, headers: CORS_HEADERS });
		}

		const url = new URL(request.url);
		const store = env.TASK_STORE.get(env.TASK_STORE.idFromName("global-agent-store"));

		// Public UI
		if (request.method === "GET" && url.pathname === "/") {
			return new Response(DASHBOARD_HTML, {
				headers: { "Content-Type": "text/html; charset=utf-8" },
			});
		}

		// Webhook callback from GitHub Actions when task finishes
		if (request.method === "POST" && url.pathname === "/api/webhook/github") {
			const payload = (await request.json()) as Record<string, unknown>;
			const taskId = String(payload.task_id || "");
			if (!taskId) return jsonResponse({ error: "Missing task_id" }, 400);

			const existing = await store.getTask(taskId);
			const now = new Date().toISOString();
			const updated: TaskRecord = {
				task_id: taskId,
				status: "completed",
				prompt: existing?.prompt || "",
				gemini_chat_id: (payload.gemini_chat_id as string) || existing?.gemini_chat_id,
				gemini_chat_url: (payload.gemini_chat_url as string) || "",
				answer: String(payload.answer || ""),
				git: payload.git as TaskRecord["git"],
				run_url: String(payload.run_url || ""),
				created_at: existing?.created_at || now,
				updated_at: now,
			};
			await store.saveTask(updated);

			const forwardUrl = url.searchParams.get("forward");
			if (forwardUrl) {
				await fetch(forwardUrl, {
					method: "POST",
					headers: { "Content-Type": "application/json" },
					body: JSON.stringify(updated),
				}).catch(() => null);
			}
			return jsonResponse({ ok: true });
		}

		// Webhook callback from Remote Firefox Login Action
		if (request.method === "POST" && url.pathname === "/api/webhook/firefox-login") {
			const body = (await request.json()) as { status?: string; firefox_url?: string };
			await store.setFirefoxLoginState({
				status: body.status || "idle",
				firefox_url: body.firefox_url || "",
			});
			return jsonResponse({ ok: true });
		}

		// Optional Bearer key check for platform endpoints
		if (env.GATEWAY_API_KEY) {
			const auth = request.headers.get("Authorization") || "";
			if (auth !== `Bearer ${env.GATEWAY_API_KEY}`) {
				return jsonResponse({ error: "Unauthorized" }, 401);
			}
		}

		// Trigger or poll Remote Firefox Login Takeover
		if (url.pathname === "/api/firefox-login") {
			if (request.method === "GET") {
				return jsonResponse(await store.getFirefoxLoginState());
			}
			if (request.method === "POST") {
				const repo = env.GITHUB_REPO || "vitobytestudio/workflowvito";
				await store.setFirefoxLoginState({ status: "starting", firefox_url: "" });
				const ghResp = await fetch(`https://api.github.com/repos/${repo}/dispatches`, {
					method: "POST",
					headers: {
						Accept: "application/vnd.github+json",
						Authorization: `Bearer ${env.GH_TOKEN}`,
						"User-Agent": "Gemini-Agent-Cloudflare-Gateway",
						"Content-Type": "application/json",
					},
					body: JSON.stringify({
						event_type: "firefox_login",
						client_payload: {
							timeout_minutes: "12",
							callback_url: `${url.origin}/api/webhook/firefox-login`,
						},
					}),
				});
				if (!ghResp.ok) {
					const errText = await ghResp.text();
					return jsonResponse({ error: errText }, 502);
				}
				return jsonResponse({ status: "starting" });
			}
		}

		// List models (OpenAI compatible)
		if (request.method === "GET" && url.pathname === "/v1/models") {
			return jsonResponse({
				object: "list",
				data: [
					{ id: "gemini-coding-agent", object: "model", owned_by: "gemini-web-github-actions" },
				],
			});
		}

		// Create async coding task from your platform
		if (request.method === "POST" && url.pathname === "/api/tasks") {
			const body = (await request.json()) as {
				prompt?: string;
				gemini_chat_id?: string;
				target_branch?: string;
				callback_url?: string;
			};
			if (!body.prompt?.trim()) {
				return jsonResponse({ error: "Field 'prompt' is required." }, 400);
			}

			const taskId = `task-${crypto.randomUUID().slice(0, 12)}`;
			const now = new Date().toISOString();
			const record: TaskRecord = {
				task_id: taskId,
				status: "running",
				prompt: body.prompt.trim(),
				gemini_chat_id: body.gemini_chat_id,
				target_branch: body.target_branch,
				created_at: now,
				updated_at: now,
			};
			await store.saveTask(record);

			const dispatched = await dispatchGitHubAgent(env, url.origin, {
				task_id: taskId,
				prompt: record.prompt,
				gemini_chat_id: body.gemini_chat_id,
				target_branch: body.target_branch,
				user_callback_url: body.callback_url,
			});

			if (!dispatched.ok) {
				record.status = "failed";
				record.answer = dispatched.error;
				await store.saveTask(record);
				return jsonResponse({ error: dispatched.error }, 502);
			}

			return jsonResponse({
				task_id: taskId,
				status: "running",
				poll_url: `${url.origin}/api/tasks/${taskId}`,
			});
		}

		// Poll task status or list tasks
		if (request.method === "GET" && url.pathname === "/api/tasks") {
			const tasks = await store.listRecentTasks();
			return jsonResponse({ tasks });
		}

		if (request.method === "GET" && url.pathname.startsWith("/api/tasks/")) {
			const taskId = url.pathname.replace("/api/tasks/", "");
			const task = await store.getTask(taskId);
			if (!task) return jsonResponse({ error: "Task not found" }, 404);
			return jsonResponse(task);
		}

		// OpenAI-compatible POST /v1/chat/completions (waits up to ~90s or returns task_id if still running)
		if (request.method === "POST" && url.pathname === "/v1/chat/completions") {
			const body = (await request.json()) as {
				messages?: Array<{ role: string; content: string }>;
				gemini_chat_id?: string;
			};
			const lastUserMsg = [...(body.messages || [])]
				.reverse()
				.find((m) => m.role === "user")?.content;
			if (!lastUserMsg) {
				return jsonResponse({ error: "No user message provided." }, 400);
			}

			const taskId = `chat-${crypto.randomUUID().slice(0, 12)}`;
			const now = new Date().toISOString();
			await store.saveTask({
				task_id: taskId,
				status: "running",
				prompt: lastUserMsg,
				gemini_chat_id: body.gemini_chat_id,
				created_at: now,
				updated_at: now,
			});

			const dispatched = await dispatchGitHubAgent(env, url.origin, {
				task_id: taskId,
				prompt: lastUserMsg,
				gemini_chat_id: body.gemini_chat_id,
			});
			if (!dispatched.ok) {
				return jsonResponse({ error: dispatched.error }, 502);
			}

			// Wait up to 90 seconds for GitHub Actions callback
			const deadline = Date.now() + 90_000;
			while (Date.now() < deadline) {
				await new Promise((r) => setTimeout(r, 3000));
				const current = await store.getTask(taskId);
				if (current && current.status === "completed") {
					return jsonResponse({
						id: taskId,
						object: "chat.completion",
						created: Math.floor(Date.now() / 1000),
						model: "gemini-coding-agent",
						gemini_chat_id: current.gemini_chat_id,
						git: current.git,
						choices: [
							{
								index: 0,
								message: { role: "assistant", content: current.answer || "" },
								finish_reason: "stop",
							},
						],
					});
				}
			}

			return jsonResponse({
				id: taskId,
				object: "chat.completion",
				created: Math.floor(Date.now() / 1000),
				model: "gemini-coding-agent",
				choices: [
					{
						index: 0,
						message: {
							role: "assistant",
							content: `المهمة لا تزال قيد التنفيذ في GitHub Actions. يمكنك متابعة النتيجة عبر: ${url.origin}/api/tasks/${taskId}`,
						},
						finish_reason: "length",
					},
				],
			});
		}

		return jsonResponse({ error: "Not found" }, 404);
	},
};
