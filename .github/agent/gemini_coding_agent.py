#!/usr/bin/env python3
"""
Autonomous Gemini Web Coding Agent for GitHub Actions & Cloudflare.

- Uses your FREE Google Gemini web account (`gemini.google.com`) via `gemini-webapi`
  so all conversations appear naturally in your Gemini chat history!
- Automatically refreshes cookies (`__Secure-1PSIDTS`) and persists them back to
  GitHub Actions Secrets via `GH_TOKEN` so the session NEVER expires.
- Automatically falls back to GitHub Models (`GITHUB_TOKEN`) only if Gemini cookies
  are not configured yet or temporarily unreachable.
- Equipped with Coding & Deployment "Hands" (Tools):
  * read_file / write_file / edit_file / list_files / search_code
  * run_bash (run tests, npm/pnpm, python, git, wrangler deploy, etc.)
  * deploy_cloudflare (deploy any Worker/project using `CF_API_TOKEN`)
  * fetch_url (read docs/APIs from the web)
"""

from __future__ import annotations

import asyncio
import contextlib
import json
import os
import re
import subprocess
import sys
import traceback
from datetime import UTC, datetime
from pathlib import Path
from typing import Any
from urllib import request as urllib_request
from urllib.error import HTTPError, URLError

WORKSPACE_ROOT = Path(os.getenv("AGENT_WORKSPACE", os.getcwd())).resolve()
MAX_STEPS = int(os.getenv("AGENT_MAX_STEPS", "18"))
TOOL_BLOCK_RE = re.compile(r"```tool_call\s*(\{.*?\})\s*```", re.DOTALL)


SYSTEM_PROMPT = """أنت وكيل برمجي ذكي ومستقل (Autonomous Coding & DevOps Agent) يعمل داخل بيئة GitHub Actions Linux متكاملة ومتصل بمنصة المستخدم وحساب Cloudflare.

لديك "أيدي" حقيقية (Tools) لتنفيذ المهام البرمجية كاملة من الألف إلى الياء: إنشاء المشاريع والملفات، تعديل الأكواد، فحص الأخطاء وتشغيل الاختبارات، التعامل مع Git، والنشر المباشر على Cloudflare عبر `CF_API_TOKEN`.

### كيف تستدعي أداة (Tool Call)؟
عندما تحتاج لتنفيذ إجراء عملي، اكتب كتلة كود بصيغة `tool_call` تحتوي على JSON صالح فقط بهذا الشكل الدقيق (يمكنك استدعاء أداة واحدة أو أكثر في نفس الرد، ثم توقف وانتظر النتيجة):

```tool_call
{"tool": "list_files", "args": {"path": "."}}
```

### الأدوات المتاحة لك (Your Hands):
1. `list_files`
   - الوصف: عرض الملفات والمجلدات داخل مسار معين.
   - المعاملات: `{"path": "."}`
2. `read_file`
   - الوصف: قراءة محتوى ملف نصي أو برمجي.
   - المعاملات: `{"path": "path/to/file", "start_line": 1, "end_line": 250}`
3. `write_file`
   - الوصف: إنشاء ملف جديد أو استبدال محتوى ملف بالكامل (ينشئ المجلدات تلقائياً).
   - المعاملات: `{"path": "path/to/file", "content": "...full code..."}`
4. `edit_file`
   - الوصف: تعديل جزء محدد من ملف موجود باستبدال `old_text` بـ `new_text`.
   - المعاملات: `{"path": "path/to/file", "old_text": "...", "new_text": "..."}`
5. `search_code`
   - الوصف: البحث النصي السريع (grep/rg) داخل ملفات المستودع.
   - المعاملات: `{"pattern": "search term", "path": "."}`
6. `run_bash`
   - الوصف: تنفيذ أي أمر طرفية Linux (مثل `npm`, `pnpm`, `python3`, `git`, `npx wrangler`, اختبارات البناء، إلخ).
   - المعاملات: `{"command": "npm test", "cwd": "."}`
7. `deploy_cloudflare`
   - الوصف: نشر تطبيق Cloudflare Worker / Pages مباشرة باستخدام `CF_API_TOKEN` المجهز في البيئة وإرجاع رابط النشر الحي.
   - المعاملات: `{"project_dir": "path/to/worker"}`
8. `fetch_url`
   - الوصف: جلب محتوى صفحة ويب أو وثيقة API خارجية.
   - المعاملات: `{"url": "https://example.com"}`

### قواعد العمل الصارمة:
- استكشف الملفات أولاً عند الحاجة، ثم أنشئ أو عدّل الملفات بدقة وجودة إنتاجية عالية.
- بعد كتابة الكود، استخدم `run_bash` للتحقق من صحته (تشغيل البناء أو فحص الأخطاء إن وُجد).
- لا تضع كتلة ```tool_call``` عندما تنتهي من كل الخطوات؛ بل قدّم في النهاية ملخصاً واضحاً ومنظماً باللغة العربية (أو لغة طلب المستخدم) يشرح ما أنجزته والملفات التي أنشأتها أو نشرتها.
"""


# ============================================================================
# Cookie & Secret Management (Zero-Downtime Auto-Refresh)
# ============================================================================


def parse_cookies_env() -> dict[str, str]:
    """Load Gemini cookies from GEMINI_COOKIES (JSON or header string) or GEMINI_1PSID / GEMINI_1PSIDTS."""
    cookies: dict[str, str] = {}
    raw = (os.getenv("GEMINI_COOKIES") or "").strip()

    if raw:
        if raw.startswith("{") or raw.startswith("["):
            with contextlib.suppress(Exception):
                data = json.loads(raw)
                if isinstance(data, dict):
                    inner = data.get("cookies", data)
                    if isinstance(inner, dict):
                        for k, v in inner.items():
                            if isinstance(k, str) and isinstance(v, str) and v:
                                cookies[k] = v
                    elif isinstance(inner, list):
                        for item in inner:
                            if isinstance(item, dict) and item.get("name") and item.get("value"):
                                cookies[str(item["name"])] = str(item["value"])
                elif isinstance(data, list):
                    for item in data:
                        if isinstance(item, dict) and item.get("name") and item.get("value"):
                            cookies[str(item["name"])] = str(item["value"])
        else:
            # Raw Cookie header format: "SID=...; __Secure-1PSID=...; __Secure-1PSIDTS=..."
            for part in raw.split(";"):
                if "=" in part:
                    k, v = part.split("=", 1)
                    k, v = k.strip(), v.strip()
                    if k and v:
                        cookies[k] = v

    psid = (os.getenv("GEMINI_1PSID") or os.getenv("GEMINI_SECURE_1PSID") or "").strip()
    psidts = (os.getenv("GEMINI_1PSIDTS") or os.getenv("GEMINI_SECURE_1PSIDTS") or "").strip()
    if psid and "__Secure-1PSID" not in cookies:
        cookies["__Secure-1PSID"] = psid
    if psidts and "__Secure-1PSIDTS" not in cookies:
        cookies["__Secure-1PSIDTS"] = psidts

    return cookies


def save_secret_to_github(secret_name: str, secret_value: str) -> bool:
    """Persist refreshed cookies into GitHub Actions Secrets using GH_TOKEN so sessions never expire."""
    gh_token = (os.getenv("GH_TOKEN") or "").strip()
    repo = (os.getenv("GITHUB_REPOSITORY") or "").strip()
    if not gh_token or not repo or not secret_value:
        return False

    env = dict(os.environ)
    env["GH_TOKEN"] = gh_token
    try:
        proc = subprocess.run(
            ["gh", "secret", "set", secret_name, "--repo", repo],
            input=secret_value,
            text=True,
            capture_output=True,
            env=env,
            timeout=30,
        )
        if proc.returncode == 0:
            print(f"[keepalive] Updated GitHub Secret '{secret_name}' successfully.")
            return True
        print(f"[keepalive] Could not update secret '{secret_name}': {proc.stderr.strip()}")
    except Exception as exc:
        print(f"[keepalive] Error updating GitHub Secret '{secret_name}': {exc}")
    return False


def persist_refreshed_cookies(original: dict[str, str], client_cookies: Any) -> None:
    """Extract updated cookies from GeminiClient jar and push to GitHub Secrets if changed."""
    merged = dict(original)
    with contextlib.suppress(Exception):
        jar = getattr(client_cookies, "jar", None)
        if jar is not None:
            for c in jar:
                name = getattr(c, "name", None)
                value = getattr(c, "value", None)
                if isinstance(name, str) and isinstance(value, str) and value:
                    merged[name] = value
        elif isinstance(client_cookies, dict):
            for k, v in client_cookies.items():
                if isinstance(k, str) and isinstance(v, str) and v:
                    merged[k] = v

    if not merged.get("__Secure-1PSID"):
        return

    if merged != original or os.getenv("FORCE_SECRET_SYNC") == "true":
        payload = json.dumps(
            {
                "updated_at": datetime.now(tz=UTC).isoformat(),
                "cookies": merged,
            },
            ensure_ascii=False,
        )
        save_secret_to_github("GEMINI_COOKIES", payload)
        if (
            merged.get("__Secure-1PSIDTS")
            and merged.get("__Secure-1PSIDTS") != original.get("__Secure-1PSIDTS")
            and os.getenv("GEMINI_1PSIDTS")
        ):
            save_secret_to_github("GEMINI_1PSIDTS", merged["__Secure-1PSIDTS"])


# ============================================================================
# Agent Tools ("Hands")
# ============================================================================


def _resolve_safe_path(rel_path: str) -> Path:
    target = (WORKSPACE_ROOT / rel_path).resolve()
    if not str(target).startswith(str(WORKSPACE_ROOT)):
        raise ValueError(f"Path '{rel_path}' escapes workspace root '{WORKSPACE_ROOT}'.")
    return target


def tool_list_files(args: dict[str, Any]) -> str:
    rel = args.get("path", ".")
    target = _resolve_safe_path(rel)
    if not target.exists():
        return f"Error: Path '{rel}' does not exist."
    if target.is_file():
        return f"File: {rel} ({target.stat().st_size} bytes)"

    entries = []
    for item in sorted(target.iterdir(), key=lambda p: (not p.is_dir(), p.name.lower())):
        if item.name in {".git", "node_modules", ".wrangler", "__pycache__", ".venv"}:
            continue
        suffix = "/" if item.is_dir() else f" ({item.stat().st_size} B)"
        entries.append(f"{item.name}{suffix}")
    return "\n".join(entries[:300]) or "(empty directory)"


def tool_read_file(args: dict[str, Any]) -> str:
    rel = args["path"]
    target = _resolve_safe_path(rel)
    if not target.exists() or not target.is_file():
        return f"Error: File '{rel}' not found."
    text = target.read_text(encoding="utf-8", errors="replace")
    lines = text.splitlines()
    start = max(1, int(args.get("start_line", 1)))
    end = min(len(lines), int(args.get("end_line", start + 250)))
    numbered = [f"{idx}: {lines[idx - 1]}" for idx in range(start, end + 1)]
    header = f"File: {rel} (lines {start}-{end} of {len(lines)})\n"
    return header + "\n".join(numbered)


def tool_write_file(args: dict[str, Any]) -> str:
    rel = args["path"]
    content = args["content"]
    target = _resolve_safe_path(rel)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content, encoding="utf-8")
    return f"Successfully wrote {len(content)} characters to '{rel}'."


def tool_edit_file(args: dict[str, Any]) -> str:
    rel = args["path"]
    old_text = args["old_text"]
    new_text = args["new_text"]
    target = _resolve_safe_path(rel)
    if not target.exists():
        return f"Error: File '{rel}' does not exist."
    content = target.read_text(encoding="utf-8")
    count = content.count(old_text)
    if count == 0:
        return f"Error: `old_text` not found in '{rel}'."
    if count > 1:
        return f"Error: `old_text` matched {count} locations in '{rel}'; include more surrounding context."
    updated = content.replace(old_text, new_text, 1)
    target.write_text(updated, encoding="utf-8")
    return f"Successfully edited '{rel}'."


def tool_search_code(args: dict[str, Any]) -> str:
    pattern = args["pattern"]
    rel = args.get("path", ".")
    target = _resolve_safe_path(rel)
    proc = subprocess.run(
        [
            "grep",
            "-RIn",
            "--exclude-dir=.git",
            "--exclude-dir=node_modules",
            "--exclude-dir=.wrangler",
            pattern,
            str(target),
        ],
        text=True,
        capture_output=True,
        timeout=30,
    )
    out = (proc.stdout or "").strip()
    if not out:
        return "No matches found."
    return out[:12000]


def tool_run_bash(args: dict[str, Any]) -> str:
    command = args["command"]
    cwd = _resolve_safe_path(args.get("cwd", "."))
    env = dict(os.environ)
    if env.get("CF_API_TOKEN") and not env.get("CLOUDFLARE_API_TOKEN"):
        env["CLOUDFLARE_API_TOKEN"] = env["CF_API_TOKEN"]

    try:
        proc = subprocess.run(
            command,
            shell=True,
            cwd=str(cwd),
            env=env,
            text=True,
            capture_output=True,
            timeout=int(args.get("timeout", 180)),
        )
        combined = f"Exit code: {proc.returncode}\n"
        if proc.stdout:
            combined += f"--- STDOUT ---\n{proc.stdout[-8000:]}\n"
        if proc.stderr:
            combined += f"--- STDERR ---\n{proc.stderr[-6000:]}\n"
        return combined.strip()
    except subprocess.TimeoutExpired:
        return "Error: Command timed out."


def tool_deploy_cloudflare(args: dict[str, Any]) -> str:
    cf_token = (os.getenv("CF_API_TOKEN") or os.getenv("CLOUDFLARE_API_TOKEN") or "").strip()
    if not cf_token:
        return "Error: CF_API_TOKEN is not set in GitHub Secrets."
    project_dir = _resolve_safe_path(args.get("project_dir", "."))
    env = dict(os.environ)
    env["CLOUDFLARE_API_TOKEN"] = cf_token
    proc = subprocess.run(
        "npx wrangler deploy",
        shell=True,
        cwd=str(project_dir),
        env=env,
        text=True,
        capture_output=True,
        timeout=240,
    )
    return (
        f"Exit code: {proc.returncode}\n"
        f"STDOUT:\n{proc.stdout[-6000:]}\n"
        f"STDERR:\n{proc.stderr[-4000:]}"
    )


def tool_fetch_url(args: dict[str, Any]) -> str:
    url = args["url"]
    req = urllib_request.Request(
        url,
        headers={"User-Agent": "Mozilla/5.0 (compatible; GeminiCodingAgent/1.0)"},
    )
    try:
        with urllib_request.urlopen(req, timeout=25) as resp:
            body = resp.read(30000).decode("utf-8", errors="replace")
            return f"HTTP {resp.status}\n{body[:10000]}"
    except HTTPError as exc:
        body = exc.read(10000).decode("utf-8", errors="replace")
        return f"HTTP {exc.code}\n{body[:5000]}"
    except URLError as exc:
        return f"URL Error: {exc}"


TOOLS_DISPATCH = {
    "list_files": tool_list_files,
    "read_file": tool_read_file,
    "write_file": tool_write_file,
    "edit_file": tool_edit_file,
    "search_code": tool_search_code,
    "run_bash": tool_run_bash,
    "deploy_cloudflare": tool_deploy_cloudflare,
    "fetch_url": tool_fetch_url,
}


def execute_tool_call(call_obj: dict[str, Any]) -> str:
    name = call_obj.get("tool") or call_obj.get("name")
    args = call_obj.get("args") or call_obj.get("arguments") or {}
    fn = TOOLS_DISPATCH.get(str(name))
    if not fn:
        return f"Error: Unknown tool '{name}'. Available tools: {', '.join(TOOLS_DISPATCH)}"
    try:
        return fn(args)
    except Exception as exc:
        return f"Error executing '{name}': {exc}"


def extract_tool_calls(text: str) -> list[dict[str, Any]]:
    calls: list[dict[str, Any]] = []
    for match in TOOL_BLOCK_RE.finditer(text or ""):
        raw_json = match.group(1).strip()
        with contextlib.suppress(Exception):
            parsed = json.loads(raw_json)
            if isinstance(parsed, dict) and ("tool" in parsed or "name" in parsed):
                calls.append(parsed)
    return calls


# ============================================================================
# Brains: Natural Gemini Web Session + Emergency GitHub Models Fallback
# ============================================================================


class GeminiWebBrain:
    """Connects directly to your free gemini.google.com account and keeps natural chat threads."""

    def __init__(self, cookies: dict[str, str], chat_id: str | None = None, model: str | None = None):
        self.original_cookies = dict(cookies)
        self.cookies = dict(cookies)
        self.chat_id = (chat_id or "").strip() or None
        self.model = (model or "").strip() or None
        self.client: Any = None
        self.chat: Any = None
        self._first_turn = True

    async def start(self) -> None:
        from gemini_webapi import GeminiClient

        psid = self.cookies.get("__Secure-1PSID", "")
        psidts = self.cookies.get("__Secure-1PSIDTS", "")
        extra = {
            k: v
            for k, v in self.cookies.items()
            if k not in {"__Secure-1PSID", "__Secure-1PSIDTS"}
        }

        kwargs: dict[str, Any] = {}
        if extra:
            kwargs["cookies"] = extra

        try:
            self.client = GeminiClient(
                secure_1psid=psid,
                secure_1psidts=psidts,
                **kwargs,
            )
        except TypeError:
            self.client = GeminiClient(psid, psidts)
            if extra:
                self.client.cookies = extra

        await self.client.init(timeout=120, auto_close=False, auto_refresh=True)

        if self.chat_id:
            latest = None
            if hasattr(self.client, "fetch_latest_chat_response"):
                with contextlib.suppress(Exception):
                    latest = await self.client.fetch_latest_chat_response(self.chat_id)
            if latest and getattr(latest, "metadata", None):
                self.chat = self.client.start_chat(
                    metadata=list(latest.metadata),
                    cid=self.chat_id,
                    rcid=getattr(latest, "rcid", None),
                    model=self.model,
                )
            else:
                self.chat = self.client.start_chat(cid=self.chat_id, model=self.model)
        else:
            self.chat = self.client.start_chat(model=self.model)

    async def ask(self, message: str) -> str:
        if self._first_turn and not self.chat_id:
            prompt = f"{SYSTEM_PROMPT}\n\n---\n### المطلوب تنفيذه الآن:\n{message}"
        else:
            prompt = message
        self._first_turn = False

        output = await self.chat.send_message(prompt)
        if getattr(output, "metadata", None):
            cid = output.metadata[0] if len(output.metadata) > 0 else None
            if cid:
                self.chat_id = cid
        elif getattr(self.chat, "cid", None):
            self.chat_id = self.chat.cid
        return output.text or ""

    async def close(self) -> None:
        if self.client is not None:
            persist_refreshed_cookies(self.original_cookies, self.client.cookies)
            with contextlib.suppress(Exception):
                await self.client.close()


class GitHubModelsFallbackBrain:
    """Zero-downtime official emergency fallback using built-in GITHUB_TOKEN / GH_TOKEN."""

    def __init__(self) -> None:
        self.token = (os.getenv("GITHUB_TOKEN") or os.getenv("GH_TOKEN") or "").strip()
        self.messages: list[dict[str, str]] = [{"role": "system", "content": SYSTEM_PROMPT}]
        self.chat_id = "github-models-fallback"

    async def ask(self, message: str) -> str:
        if not self.token:
            raise RuntimeError("Neither GEMINI_COOKIES nor GITHUB_TOKEN is available.")
        self.messages.append({"role": "user", "content": message})

        def _call_sync() -> str:
            payload = json.dumps(
                {
                    "model": os.getenv("FALLBACK_MODEL", "gpt-4o"),
                    "messages": self.messages,
                    "temperature": 0.2,
                }
            ).encode("utf-8")
            req = urllib_request.Request(
                "https://models.inference.ai.azure.com/chat/completions",
                data=payload,
                headers={
                    "Authorization": f"Bearer {self.token}",
                    "Content-Type": "application/json",
                },
                method="POST",
            )
            with urllib_request.urlopen(req, timeout=120) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                return data["choices"][0]["message"]["content"]

        reply = await asyncio.to_thread(_call_sync)
        self.messages.append({"role": "assistant", "content": reply})
        return reply

    async def close(self) -> None:
        return None


# ============================================================================
# Main Agent Execution Loop + Git Commit/Push + Platform Webhook Callback
# ============================================================================


def get_changed_files() -> list[str]:
    proc = subprocess.run(
        ["git", "status", "--porcelain"],
        cwd=str(WORKSPACE_ROOT),
        text=True,
        capture_output=True,
    )
    files = []
    for line in (proc.stdout or "").splitlines():
        if line.strip():
            files.append(line[3:].strip())
    return files


def commit_and_push_changes(task_id: str, target_branch: str | None) -> dict[str, Any]:
    changed = get_changed_files()
    if not changed:
        return {"committed": False, "files": [], "branch": target_branch or "", "commit_sha": ""}

    subprocess.run(["git", "config", "user.name", "Gemini Coding Agent"], cwd=str(WORKSPACE_ROOT), check=False)
    subprocess.run(
        ["git", "config", "user.email", "gemini-agent@users.noreply.github.com"],
        cwd=str(WORKSPACE_ROOT),
        check=False,
    )

    current_branch = (
        subprocess.run(
            ["git", "rev-parse", "--abbrev-ref", "HEAD"],
            cwd=str(WORKSPACE_ROOT),
            text=True,
            capture_output=True,
        ).stdout.strip()
        or "main"
    )
    branch = (target_branch or "").strip() or current_branch
    if branch != current_branch:
        subprocess.run(["git", "checkout", "-B", branch], cwd=str(WORKSPACE_ROOT), check=True)

    subprocess.run(["git", "add", "-A"], cwd=str(WORKSPACE_ROOT), check=True)
    msg = f"feat(agent): complete coding task {task_id}"
    subprocess.run(["git", "commit", "-m", msg], cwd=str(WORKSPACE_ROOT), check=False)

    sha = subprocess.run(
        ["git", "rev-parse", "HEAD"],
        cwd=str(WORKSPACE_ROOT),
        text=True,
        capture_output=True,
    ).stdout.strip()

    if os.getenv("AGENT_AUTO_PUSH", "true").lower() == "true":
        push_proc = subprocess.run(
            ["git", "push", "-u", "origin", branch],
            cwd=str(WORKSPACE_ROOT),
            text=True,
            capture_output=True,
        )
        if push_proc.returncode != 0:
            print(f"[git] Warning during push: {push_proc.stderr}")

    return {
        "committed": True,
        "files": changed,
        "branch": branch,
        "commit_sha": sha,
    }


def post_issue_comment(issue_number: str, body: str) -> None:
    token = (os.getenv("GH_TOKEN") or os.getenv("GITHUB_TOKEN") or "").strip()
    repo = (os.getenv("GITHUB_REPOSITORY") or "").strip()
    if not token or not repo or not issue_number:
        return
    env = dict(os.environ)
    env["GH_TOKEN"] = token
    subprocess.run(
        ["gh", "issue", "comment", str(issue_number), "--repo", repo, "--body", body],
        env=env,
        check=False,
    )


def send_webhook_callback(callback_url: str, payload: dict[str, Any]) -> None:
    if not callback_url:
        return
    headers = {"Content-Type": "application/json"}
    webhook_secret = (os.getenv("PLATFORM_WEBHOOK_SECRET") or "").strip()
    if webhook_secret:
        headers["Authorization"] = f"Bearer {webhook_secret}"
    try:
        raw_data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        req = urllib_request.Request(callback_url, data=raw_data, headers=headers, method="POST")
        with urllib_request.urlopen(req, timeout=30) as resp:
            print(f"[webhook] Delivered result to {callback_url} -> HTTP {resp.status}")
    except Exception as exc:
        print(f"[webhook] Failed to deliver callback: {exc}")


async def run_keepalive_only() -> int:
    cookies = parse_cookies_env()
    if not cookies.get("__Secure-1PSID"):
        print("[keepalive] GEMINI_COOKIES / GEMINI_1PSID not set yet; skipping.")
        return 0
    os.environ["FORCE_SECRET_SYNC"] = "true"
    brain = GeminiWebBrain(cookies=cookies)
    try:
        await brain.start()
        print("[keepalive] Gemini Web session initialized & refreshed successfully.")
        return 0
    finally:
        await brain.close()


async def run_agent() -> int:
    mode = (os.getenv("AGENT_MODE") or "task").strip().lower()
    if mode == "keepalive":
        return await run_keepalive_only()

    prompt = (os.getenv("AGENT_PROMPT") or "").strip()
    if not prompt:
        print("Error: AGENT_PROMPT is empty.")
        return 1

    task_id = (os.getenv("AGENT_TASK_ID") or datetime.now(tz=UTC).strftime("task-%Y%m%d-%H%M%S")).strip()
    chat_id = (os.getenv("AGENT_GEMINI_CHAT_ID") or "").strip() or None
    model = (os.getenv("AGENT_GEMINI_MODEL") or "").strip() or None
    target_branch = (os.getenv("AGENT_TARGET_BRANCH") or "").strip() or None
    callback_url = (os.getenv("AGENT_CALLBACK_URL") or "").strip()
    issue_number = (os.getenv("AGENT_ISSUE_NUMBER") or "").strip()

    cookies = parse_cookies_env()
    brain: Any = None
    provider_used = "gemini-web"

    if cookies.get("__Secure-1PSID"):
        try:
            brain = GeminiWebBrain(cookies=cookies, chat_id=chat_id, model=model)
            await brain.start()
            print(f"[agent] Connected to your free Gemini Web account! (resuming chat_id={chat_id or 'new'})")
        except Exception as exc:
            print(f"[agent] Gemini Web connection failed ({exc}); activating zero-downtime fallback...")
            brain = None

    if brain is None:
        provider_used = "github-models-fallback"
        brain = GitHubModelsFallbackBrain()
        print("[agent] Using built-in GitHub Models fallback so execution never stops.")

    final_answer = ""
    steps_log: list[dict[str, Any]] = []

    try:
        next_message = prompt
        for step in range(1, MAX_STEPS + 1):
            print(f"\n========== [Step {step}/{MAX_STEPS}] Thinking... ==========")
            reply = await brain.ask(next_message)
            print(reply)

            tool_calls = extract_tool_calls(reply)
            if not tool_calls:
                final_answer = reply
                break

            observations = []
            for idx, call in enumerate(tool_calls, start=1):
                tool_name = call.get("tool") or call.get("name")
                print(f"--> [Hand #{idx}] Executing tool: {tool_name}")
                result = execute_tool_call(call)
                steps_log.append({"step": step, "tool": tool_name, "args": call.get("args")})
                observations.append(
                    f"### Tool Result `{tool_name}`:\n```\n{result[:10000]}\n```"
                )

            next_message = (
                "تم تنفيذ الأدوات بنجاح، إليك المخرجات الحقيقية من النظام:\n\n"
                + "\n\n".join(observations)
                + "\n\nأكمل المهمة (استدعِ أداة أخرى بصيغة ```tool_call``` إن لزم، أو قدّم الملخص النهائي إذا اكتمل كل شيء)."
            )
        else:
            final_answer = "وصل الوكيل للحد الأقصى من الخطوات وأنهى العمليات المنفذة أعلاه."
    except Exception as exc:
        traceback.print_exc()
        final_answer = f"حدث خطأ أثناء التنفيذ: {exc}"
    finally:
        await brain.close()

    git_result = commit_and_push_changes(task_id=task_id, target_branch=target_branch)
    gemini_chat_url = (
        f"https://gemini.google.com/app/{brain.chat_id.lstrip('c_')}"
        if provider_used == "gemini-web" and getattr(brain, "chat_id", None)
        else ""
    )

    result_payload = {
        "status": "completed",
        "task_id": task_id,
        "provider": provider_used,
        "gemini_chat_id": getattr(brain, "chat_id", None),
        "gemini_chat_url": gemini_chat_url,
        "answer": final_answer,
        "git": git_result,
        "steps_executed": len(steps_log),
        "run_url": f"{os.getenv('GITHUB_SERVER_URL', 'https://github.com')}/{os.getenv('GITHUB_REPOSITORY', '')}/actions/runs/{os.getenv('GITHUB_RUN_ID', '')}",
    }

    output_file = Path("/tmp/agent_result.json")
    output_file.write_text(json.dumps(result_payload, ensure_ascii=False, indent=2), encoding="utf-8")

    if issue_number:
        comment_md = f"{final_answer}\n\n---\n"
        if getattr(brain, "chat_id", None) and provider_used == "gemini-web":
            comment_md += f"- 💬 **معرّف محادثة جيميني في حسابك:** `{brain.chat_id}`\n"
        if git_result["committed"]:
            comment_md += (
                f"- 📁 **الملفات البرمجية المعدّلة/المنشأة ({len(git_result['files'])}):** "
                + ", ".join(f"`{f}`" for f in git_result["files"][:15])
                + f"\n- 🌿 **الفرع (Branch):** `{git_result['branch']}` (`{git_result['commit_sha'][:7]}`)\n"
            )
        post_issue_comment(issue_number, comment_md)

    send_webhook_callback(callback_url, result_payload)
    print("\n[agent] Finished! Summary:")
    print(json.dumps({k: v for k, v in result_payload.items() if k != "answer"}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(asyncio.run(run_agent()))
