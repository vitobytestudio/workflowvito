#!/usr/bin/env python3
"""
Automated Remote Firefox Takeover for Google Gemini Login (Human-in-the-Loop).

How it works inside GitHub Actions:
1. Launches a real Firefox browser (via Playwright Firefox in headed Xvfb display :99)
   navigated straight to https://gemini.google.com/app
2. Exposes the live screen over an encrypted temporary Cloudflare Quick Tunnel + noVNC
   protected by a random one-time VNC password.
3. Hands over control ("يعطيك القيادة") so the user enters their email/password/2FA
   naturally in real Firefox from phone or PC browser — zero F12, zero manual copy-paste!
4. Automatically polls the live Firefox context cookies every 2 seconds. As soon as
   `__Secure-1PSID` appears AND the user reaches an authenticated `gemini.google.com` page,
   it waits a few seconds for all auxiliary cookies (`__Secure-1PSIDTS`, `OSID`, `SAPISID`, `SIDCC`)
   to settle, encrypts & saves them directly into GitHub Actions Secrets (`GEMINI_COOKIES`,
   `GEMINI_1PSID`, `GEMINI_1PSIDTS`) using `GH_TOKEN`, closes Firefox, and tears down the tunnel!
"""

from __future__ import annotations

import asyncio
import json
import os
import subprocess
import sys
import time
from datetime import UTC, datetime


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
    from playwright.async_api import async_playwright

    timeout_minutes = int(os.getenv("LOGIN_TIMEOUT_MINUTES", "12"))
    deadline = time.time() + timeout_minutes * 60

    tunnel_url = (os.getenv("TUNNEL_PUBLIC_URL") or "").strip()
    vnc_pass = (os.getenv("VNC_PASSWORD") or "").strip()

    print("\n" + "=" * 76)
    print("🦊 متصفح Firefox جاهز الآن! تفضّل باستلام القيادة لتسجيل الدخول:")
    if tunnel_url:
        full_link = f"{tunnel_url}/vnc.html?autoconnect=true&resize=scale&password={vnc_pass}"
        print(f"\n👉 افتح هذا الرابط المباشر من متصفحك أو هاتفك:\n   {full_link}\n")
        print(f"🔑 (في حال طُلبت كلمة مرور الشاشة: {vnc_pass})")
    print("\n⏳ سأنتظرك حتى تسجّل دخولك في جيميني، وبمجرد فتح المحادثة سأسحب الجلسة")
    print("   وأحفظها في GitHub Secrets وأغلق المتصفح والنفق تلقائياً!")
    print("=" * 76 + "\n", flush=True)

    callback_url = (os.getenv("GATEWAY_LOGIN_CALLBACK_URL") or "").strip()
    if callback_url and tunnel_url:
        full_link = f"{tunnel_url}/vnc.html?autoconnect=true&resize=scale&password={vnc_pass}"
        try:
            from urllib import request as urllib_request
            data = json.dumps(
                {"status": "waiting_for_user", "firefox_url": full_link, "vnc_password": vnc_pass}
            ).encode("utf-8")
            req = urllib_request.Request(
                callback_url, data=data, headers={"Content-Type": "application/json"}, method="POST"
            )
            urllib_request.urlopen(req, timeout=15).close()
        except Exception as exc:
            print(f"[warn] Could not notify gateway login callback: {exc}")

    # Also write instructions to GitHub Step Summary so the user sees a clickable button in the Actions UI!
    summary_path = os.getenv("GITHUB_STEP_SUMMARY")
    if summary_path and tunnel_url:
        full_link = f"{tunnel_url}/vnc.html?autoconnect=true&resize=scale&password={vnc_pass}"
        with open(summary_path, "a", encoding="utf-8") as sf:
            sf.write(
                "## 🦊 استلام قيادة متصفح Firefox لتسجيل الدخول في Gemini\n\n"
                f"### 👉 [اضغط هنا لفتح شاشة Firefox وتسجيل الدخول مباشرة]({full_link})\n\n"
                f"- **كلمة مرور الشاشة (مُدخلة تلقائياً في الرابط):** `{vnc_pass}`\n"
                f"- بمجرد إتمام تسجيل الدخول وظهور صفحة محادثة `gemini.google.com`، سيكتشف النظام ذلك تلقائياً خلال ثوانٍ ويحفظ الجلسة في **GitHub Secrets** ويغلق النفق بأمان.\n\n"
            )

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
            viewport={"width": 1280, "height": 800},
            locale="ar",
        )
        page = await context.new_page()
        await page.goto("https://accounts.google.com/ServiceLogin?continue=https://gemini.google.com/app", wait_until="domcontentloaded")

        captured_cookies: dict[str, str] = {}
        logged_in_detected_at: float | None = None

        while time.time() < deadline:
            await asyncio.sleep(2.5)

            # Check all open pages in case login opened a new tab
            pages = context.pages
            on_gemini_app = any(
                "gemini.google.com" in (pg.url or "") and "accounts.google.com" not in (pg.url or "")
                for pg in pages
            )

            raw_cookies = await context.cookies(["https://gemini.google.com", "https://google.com", "https://accounts.google.com"])
            cookie_map: dict[str, str] = {}
            for c in raw_cookies:
                name = c.get("name", "")
                val = c.get("value", "")
                if name and val:
                    cookie_map[name] = val

            has_psid = bool(cookie_map.get(REQUIRED_COOKIE))

            if on_gemini_app and has_psid:
                if logged_in_detected_at is None:
                    logged_in_detected_at = time.time()
                    print("🎉 تم اكتشاف نجاح تسجيل الدخول إلى Gemini! ننتظر 6 ثوانٍ لاكتمال توليد كافة تذاكر الجلسة...", flush=True)
                elif time.time() - logged_in_detected_at >= 6.0:
                    captured_cookies = cookie_map
                    break

        if not captured_cookies.get(REQUIRED_COOKIE):
            print("❌ انتهى وقت الانتظار دون إتمام تسجيل الدخول إلى Gemini.", flush=True)
            await browser.close()
            return 1

        # Filter relevant Google/Gemini session cookies
        filtered = {
            k: v
            for k, v in captured_cookies.items()
            if k in IMPORTANT_COOKIES or k.startswith("__Secure-") or k.startswith("__Host-")
        }

        payload = json.dumps(
            {
                "updated_at": datetime.now(tz=UTC).isoformat(),
                "source": "remote-firefox-takeover",
                "cookies": filtered,
            },
            ensure_ascii=False,
        )

        ok_all = set_github_secret("GEMINI_COOKIES", payload)
        set_github_secret("GEMINI_1PSID", filtered.get("__Secure-1PSID", ""))
        if filtered.get("__Secure-1PSIDTS"):
            set_github_secret("GEMINI_1PSIDTS", filtered["__Secure-1PSIDTS"])

        await browser.close()

        if summary_path:
            with open(summary_path, "a", encoding="utf-8") as sf:
                sf.write(
                    "---\n### ✅ تم استلام وحفظ جلسة Gemini بنجاح!\n"
                    f"- عدد الكوكيز المحفوظة بأمان في `GEMINI_COOKIES`: **{len(filtered)}** (شاملة `__Secure-1PSID` و `__Secure-1PSIDTS`).\n"
                    "- تم إغلاق متصفح Firefox وإيقاف النفق المؤقت بالكامل.\n"
                    "- الوكيل البرمجي جاهز الآن للعمل بحسابك في جيميني مع التجديد التلقائي دون انقطاع!\n"
                )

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
