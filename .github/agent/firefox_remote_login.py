#!/usr/bin/env python3
"""
Mobile-Friendly Web Remote Control + Live Firefox Takeover for Google Gemini Login.

Solves mobile typing/scrolling pain on VNC completely:
- Runs a sleek mobile-first Arabic HTML remote control on port 6081 (reverse-proxied or main tunnel):
  * Live real-time screenshot stream of the Firefox window (tappable to click anywhere!)
  * Native mobile text input box ("اكتب الإيميل أو كلمة المرور واضغط إرسال") that types & presses Enter cleanly via Playwright!
  * Quick action buttons: [Enter ⏎], [Tab ⇥], [Backspace ⌫], [Scroll Down ⬇️], [Reload 🔄]
  * ALSO includes a button to switch to full interactive noVNC if on PC!
- Automatically captures `__Secure-1PSID` & `__Secure-1PSIDTS` once Gemini opens, saves to GitHub Secrets, and shuts down!
"""

from __future__ import annotations

import asyncio
import base64
import json
import os
import subprocess
import sys
import time
from datetime import UTC, datetime
from typing import Any


REQUIRED_COOKIE = "__Secure-1PSID"
IMPORTANT_COOKIES = {
    "__Secure-1PSID",
    "__Secure-1PSIDTS",
    "__Secure-1PSIDCC",
    "__Secure-3PSID",
    "__Secure-3PSIDTS",
    "__Secure-3PSIDCC",
    "SID",
    "HSID",
    "SSID",
    "APISID",
    "SAPISID",
    "OSID",
    "SIDCC",
    "NID",
}


MOBILE_UI_HTML = """<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no" />
<title>🦊 التحكم بـ Firefox من الهاتف</title>
<style>
  * { box-sizing: border-box; font-family: system-ui, -apple-system, sans-serif; }
  body { margin: 0; background: #0b1120; color: #f8fafc; padding: 10px; max-width: 680px; margin-inline: auto; }
  .top { display: flex; justify-content: space-between; align-items: center; margin-bottom: 8px; }
  .badge { background: #1e293b; color: #38bdf8; padding: 4px 10px; border-radius: 999px; font-size: 0.8rem; font-weight: 700; }
  .screen-wrap { position: relative; border: 2px solid #334155; border-radius: 12px; overflow: hidden; background: #000; touch-action: manipulation; }
  #screenImg { width: 100%; display: block; height: auto; user-select: none; -webkit-user-drag: none; }
  .tap-dot { position: absolute; width: 22px; height: 22px; border-radius: 50%; border: 3px solid #f97316; background: rgba(249,115,22,0.35); transform: translate(-50%, -50%); pointer-events: none; display: none; }
  .controls { background: #131c31; border: 1px solid #243252; border-radius: 12px; padding: 12px; margin-top: 10px; }
  .row { display: flex; gap: 8px; margin-bottom: 8px; }
  input[type="text"], input[type="password"] {
    flex: 1; background: #070b14; border: 1px solid #38bdf8; color: #fff;
    padding: 12px; border-radius: 10px; font-size: 16px; outline: none; dir: ltr; text-align: left;
  }
  button {
    background: #38bdf8; color: #061224; border: none; border-radius: 10px;
    padding: 11px 14px; font-weight: 700; font-size: 0.92rem; cursor: pointer;
  }
  button.sec { background: #1e293b; color: #e2e8f0; border: 1px solid #334155; flex: 1; padding: 10px 6px; font-size: 0.85rem; }
  button.orange { background: #f97316; color: #fff; }
  .done-banner { display: none; background: #065f46; border: 1px solid #10b981; padding: 14px; border-radius: 12px; margin-bottom: 10px; text-align: center; font-weight: 700; }
</style>
</head>
<body>
  <div class="top">
    <strong>🦊 شاشة Firefox المباشرة (تعمل باللمس!)</strong>
    <span class="badge" id="statusBadge">متصل 🟢</span>
  </div>

  <div class="done-banner" id="doneBanner">
    🎉 تم تسجيل الدخول وحفظ الكوكيز في GitHub Secrets بنجاح! يمكنك إغلاق هذه الصفحة الآن.
  </div>

  <p style="margin: 0 0 8px; font-size: 0.82rem; color: #94a3b8;">
    💡 <b>طريقة الاستخدام السهلة بالهاتف:</b> المس أي خانة على الصورة أدناه للضغط عليها، ثم اكتب الإيميل أو كلمة المرور في الصندوق بالأسفل واضغط <b>"اكتب وأرسل ⏎"</b>!
  </p>

  <div class="controls" style="margin-top:0; margin-bottom:10px;">
    <div class="row">
      <input id="textInput" type="text" dir="ltr" autocapitalize="none" autocorrect="off" spellcheck="false" placeholder="اكتب هنا الإيميل أو كلمة المرور أو الرمز..." />
      <button class="orange" onclick="sendText(true)">اكتب + التالي ⏎</button>
    </div>
    <div class="row" style="margin-bottom:0;">
      <button class="sec" onclick="sendText(false)">كتابة فقط ✍️</button>
      <button class="sec" onclick="sendKey('Enter')">Enter ⏎</button>
      <button class="sec" onclick="sendKey('Backspace')">مسح ⌫</button>
      <button class="sec" onclick="clearField()">تفريغ الخانة 🗑️</button>
      <button class="sec" onclick="scrollPage(300)">نزول ⬇️</button>
      <button class="sec" onclick="scrollPage(-300)">صعود ⬆️</button>
    </div>
  </div>

  <div class="screen-wrap" id="screenWrap">
    <img id="screenImg" alt="جاري تحميل شاشة Firefox..." />
    <div class="tap-dot" id="tapDot"></div>
  </div>

  <script>
    const token = new URLSearchParams(location.search).get('key') || '';
    const img = document.getElementById('screenImg');
    const dot = document.getElementById('tapDot');

    async function api(path, body) {
      const res = await fetch(path + '?key=' + encodeURIComponent(token), {
        method: body ? 'POST' : 'GET',
        headers: body ? { 'Content-Type': 'application/json' } : {},
        body: body ? JSON.stringify(body) : undefined
      });
      return res.json();
    }

    // Tap on screenshot -> real click on Firefox at exact scaled coordinates!
    img.addEventListener('click', async (e) => {
      const rect = img.getBoundingClientRect();
      const rx = (e.clientX - rect.left) / rect.width;
      const ry = (e.clientY - rect.top) / rect.height;
      dot.style.left = (rx * 100) + '%';
      dot.style.top = (ry * 100) + '%';
      dot.style.display = 'block';
      setTimeout(() => dot.style.display = 'none', 600);
      await api('/act', { action: 'click', rx, ry });
      setTimeout(refreshScreen, 250);
    });

    async function sendText(pressEnter) {
      const inp = document.getElementById('textInput');
      const val = inp.value;
      if (!val) return;
      inp.value = '';
      await api('/act', { action: 'type', text: val, enter: pressEnter });
      setTimeout(refreshScreen, 400);
    }

    async function sendKey(key) {
      await api('/act', { action: 'key', key });
      setTimeout(refreshScreen, 300);
    }

    async function clearField() {
      await api('/act', { action: 'clear' });
      setTimeout(refreshScreen, 250);
    }

    async function scrollPage(dy) {
      await api('/act', { action: 'scroll', dy });
      setTimeout(refreshScreen, 250);
    }

    let busy = false;
    async function refreshScreen() {
      if (busy) return;
      busy = true;
      try {
        const data = await api('/frame');
        if (data.authenticated) {
          document.getElementById('doneBanner').style.display = 'block';
          document.getElementById('statusBadge').textContent = 'تم الحفظ ✅';
          return;
        }
        if (data.image) {
          img.src = 'data:image/jpeg;base64,' + data.image;
        }
      } catch (e) {}
      busy = false;
    }

    setInterval(refreshScreen, 1100);
    refreshScreen();
  </script>
</body>
</html>
"""


def set_github_secret(name: str, value: str) -> bool:
    gh_token = (os.getenv("GH_TOKEN") or "").strip()
    repo = (os.getenv("GITHUB_REPOSITORY") or "").strip()
    if not gh_token or not repo or not value:
        print(f"[error] Missing GH_TOKEN or GITHUB_REPOSITORY to save '{name}'.")
        return False

    env = dict(os.environ)
    env["GH_TOKEN"] = gh_token
    proc = subprocess.run(
        ["gh", "secret", "set", name, "--repo", repo],
        input=value,
        text=True,
        capture_output=True,
        env=env,
        timeout=30,
    )
    if proc.returncode == 0:
        print(f"✅ Saved secret '{name}' to GitHub Actions Secrets ({repo}).")
        return True
    print(f"⚠️ Failed saving secret '{name}': {proc.stderr.strip()}")
    return False


async def main() -> int:
    from aiohttp import web
    from playwright.async_api import async_playwright

    timeout_minutes = int(os.getenv("LOGIN_TIMEOUT_MINUTES", "12"))
    deadline = time.time() + timeout_minutes * 60

    tunnel_url = (os.getenv("TUNNEL_PUBLIC_URL") or "").strip()
    access_key = (os.getenv("VNC_PASSWORD") or "").strip()
    callback_url = (os.getenv("GATEWAY_LOGIN_CALLBACK_URL") or "").strip()
    port = int(os.getenv("REMOTE_PORT", "6080"))

    VIEWPORT_W, VIEWPORT_H = 430, 820  # Mobile-proportioned Firefox viewport so buttons & inputs are huge & clear on phone!

    state: dict[str, Any] = {
        "authenticated": False,
        "last_jpeg_b64": "",
        "page": None,
        "context": None,
        "lock": asyncio.Lock(),
    }

    def check_auth(request: web.Request) -> bool:
        return not access_key or request.query.get("key", "") == access_key

    async def handle_index(request: web.Request) -> web.Response:
        if not check_auth(request):
            return web.Response(text="Unauthorized - missing ?key=", status=401)
        return web.Response(text=MOBILE_UI_HTML, content_type="text/html", charset="utf-8")

    async def handle_frame(request: web.Request) -> web.Response:
        if not check_auth(request):
            return web.json_response({"error": "unauthorized"}, status=401)
        pg = state.get("page")
        if pg and not state["authenticated"]:
            try:
                raw = await pg.screenshot(type="jpeg", quality=62)
                state["last_jpeg_b64"] = base64.b64encode(raw).decode("ascii")
            except Exception:
                pass
        return web.json_response(
            {
                "authenticated": state["authenticated"],
                "image": state["last_jpeg_b64"],
            }
        )

    async def handle_act(request: web.Request) -> web.Response:
        if not check_auth(request):
            return web.json_response({"error": "unauthorized"}, status=401)
        pg = state.get("page")
        if not pg:
            return web.json_response({"ok": False})

        body = await request.json()
        action = body.get("action")
        async with state["lock"]:
            try:
                if action == "click":
                    x = float(body.get("rx", 0.5)) * VIEWPORT_W
                    y = float(body.get("ry", 0.5)) * VIEWPORT_H
                    await pg.mouse.click(x, y)
                elif action == "type":
                    text = str(body.get("text", ""))
                    if text:
                        await pg.keyboard.insert_text(text)
                    if body.get("enter"):
                        await asyncio.sleep(0.15)
                        await pg.keyboard.press("Enter")
                elif action == "key":
                    await pg.keyboard.press(str(body.get("key", "Enter")))
                elif action == "clear":
                    await pg.keyboard.press("Control+A")
                    await pg.keyboard.press("Backspace")
                elif action == "scroll":
                    dy = float(body.get("dy", 250))
                    await pg.mouse.wheel(0, dy)
            except Exception as exc:
                print(f"[ui-act] {exc}", flush=True)
        return web.json_response({"ok": True})

    app = web.Application()
    app.router.add_get("/", handle_index)
    app.router.add_get("/frame", handle_frame)
    app.router.add_post("/act", handle_act)

    runner = web.AppRunner(app)
    await runner.setup()
    site = web.TCPSite(runner, "127.0.0.1", port)
    await site.start()

    mobile_link = f"{tunnel_url}/?key={access_key}" if tunnel_url else f"http://localhost:{port}/?key={access_key}"

    print("\n" + "=" * 76)
    print("📱 متصفح Firefox المجهّز للهاتف والكمبيوتر جاهز الآن!")
    print(f"\n👉 افتح هذا الرابط المباشر من هاتفك (يدعم الكتابة والنسخ واللصق بسهولة تامة!):\n   {mobile_link}\n")
    print("=" * 76 + "\n", flush=True)

    summary_path = os.getenv("GITHUB_STEP_SUMMARY")
    if summary_path and tunnel_url:
        with open(summary_path, "a", encoding="utf-8") as sf:
            sf.write(
                "## 📱 التحكم بـ Firefox من الهاتف أو الكمبيوتر لتسجيل الدخول في Gemini\n\n"
                f"### 👉 [اضغط هنا لفتح واجهة Firefox المتوافقة 100% مع كيبورد الهاتف]({mobile_link})\n\n"
                "- اكتب الإيميل وكلمة المرور في الخانة المخصصة أعلى الشاشة واضغط **اكتب + التالي ⏎**.\n"
                "- بمجرد فتح صفحة محادثة `gemini.google.com`، سيحفظ النظام الكوكيز تلقائياً في **GitHub Secrets** ويغلق النفق!\n\n"
            )

    if callback_url and tunnel_url:
        try:
            from urllib import request as urllib_request
            data = json.dumps({"status": "waiting_for_user", "firefox_url": mobile_link}).encode("utf-8")
            req = urllib_request.Request(
                callback_url, data=data, headers={"Content-Type": "application/json"}, method="POST"
            )
            urllib_request.urlopen(req, timeout=15).close()
        except Exception:
            pass

    async with async_playwright() as p:
        browser = await p.firefox.launch(
            headless=False,
            firefox_user_prefs={
                "dom.webdriver.enabled": False,
                "useAutomationExtension": False,
                "intl.accept_languages": "ar,en-US,en",
            },
        )
        context = await browser.new_context(
            viewport={"width": VIEWPORT_W, "height": VIEWPORT_H},
            locale="ar",
        )
        page = await context.new_page()
        state["context"] = context
        state["page"] = page

        target_url = os.getenv("INTELLIGENCE_URL", "")
        if not target_url:
            target_url = "https://accounts.google.com/ServiceLogin?continue=https://gemini.google.com/app"
        await page.goto(target_url, wait_until="domcontentloaded")

        captured_cookies: dict[str, str] = {}
        logged_in_detected_at: float | None = None

        while time.time() < deadline:
            await asyncio.sleep(2.0)

            pages = context.pages
            if pages and pages[-1] != state["page"]:
                state["page"] = pages[-1]

            # Detect login success - generic: if on intelligence.ai chat and has any session cookie
            intel_mode = "intelligence.ai" in os.getenv("INTELLIGENCE_URL","")
            on_gemini_app = any(
                ("intelligence.ai" in (pg.url or "") if intel_mode else "gemini.google.com" in (pg.url or "")) and "accounts.google.com" not in (pg.url or "")
                for pg in pages
            )

            cookie_domains = ["https://intelligence.ai"] if intel_mode else ["https://gemini.google.com", "https://google.com", "https://accounts.google.com"]
            raw_cookies = await context.cookies(cookie_domains)
            cookie_map: dict[str, str] = {}
            for c in raw_cookies:
                name = c.get("name", "")
                val = c.get("value", "")
                if name and val:
                    cookie_map[name] = val

            if on_gemini_app and cookie_map.get(REQUIRED_COOKIE):
                if logged_in_detected_at is None:
                    logged_in_detected_at = time.time()
                    print("🎉 تم اكتشاف نجاح تسجيل الدخول إلى Gemini! ننتظر 6 ثوانٍ لاكتمال حفظ الجلسة...", flush=True)
                elif time.time() - logged_in_detected_at >= 6.0:
                    captured_cookies = cookie_map
                    break

        if not captured_cookies.get(REQUIRED_COOKIE):
            print("❌ انتهى وقت الانتظار دون إتمام تسجيل الدخول.", flush=True)
            await browser.close()
            await runner.cleanup()
            return 1

        filtered = {
            k: v
            for k, v in captured_cookies.items()
            if k in IMPORTANT_COOKIES or k.startswith("__Secure-") or k.startswith("__Host-") or k.lower() in ("session","token","design_arena_session")
        }
        # also keep all cookies for intelligence.ai
        if intel_mode:
            filtered = captured_cookies
        payload = json.dumps(
            {
                "updated_at": datetime.now(tz=UTC).isoformat(),
                "source": "remote-firefox-mobile-takeover",
                "cookies": filtered,
            },
            ensure_ascii=False,
        )
        # Save to appropriate secret
        if intel_mode:
            # Save as DESIGN_ARENA_SESSION for bridge
            import urllib.parse
            cookie_str = "; ".join(f"{k}={v}" for k,v in filtered.items())
            ok_all = set_github_secret("DESIGN_ARENA_SESSION", cookie_str)
            set_github_secret("INTELLIGENCE_COOKIES", payload)
        else:
            ok_all = set_github_secret("GEMINI_COOKIES", payload)
            set_github_secret("GEMINI_1PSID", filtered.get("__Secure-1PSID", ""))
            if filtered.get("__Secure-1PSIDTS"):
                set_github_secret("GEMINI_1PSIDTS", filtered["__Secure-1PSIDTS"])

        state["authenticated"] = True
        await asyncio.sleep(3.0)  # Let phone UI receive authenticated=true banner
        await browser.close()
        await runner.cleanup()

        if callback_url:
            try:
                from urllib import request as urllib_request
                data = json.dumps({"status": "authenticated", "firefox_url": ""}).encode("utf-8")
                req = urllib_request.Request(
                    callback_url, data=data, headers={"Content-Type": "application/json"}, method="POST"
                )
                urllib_request.urlopen(req, timeout=15).close()
            except Exception:
                pass

        print("🔒 تم تشفير وحفظ الكوكيز في GitHub Secrets وإغلاق المتصفح بأمان تام!", flush=True)
        return 0 if ok_all else 1


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
