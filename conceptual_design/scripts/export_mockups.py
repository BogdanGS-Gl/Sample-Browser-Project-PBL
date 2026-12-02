#!/usr/bin/env python3
"""Export all screens from sample_browser_high_fidelity_mockup_suite4.html to PNG using Playwright Chromium."""

import sys
import pathlib
from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parent.parent
DEFAULT_SUITE = ROOT / "mockups" / "sample_browser_high_fidelity_mockup_suite4.html"
DEFAULT_OUT = ROOT / "report" / "images" / "mockups"


def find_chromium_executable() -> str | None:
    cache_root = pathlib.Path.home() / ".cache" / "ms-playwright"
    patterns = [
        "chromium_headless_shell-*/chrome-headless-shell-linux64/chrome-headless-shell",
        "chromium-*/chrome-linux64/chrome",
    ]
    for pat in patterns:
        matches = sorted(cache_root.glob(pat), reverse=True)
        for m in matches:
            if m.is_file():
                return str(m)
    return None


def main() -> None:
    suite_path = pathlib.Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else DEFAULT_SUITE
    out_dir = pathlib.Path(sys.argv[2]).resolve() if len(sys.argv) > 2 else DEFAULT_OUT
    out_dir.mkdir(parents=True, exist_ok=True)

    with sync_playwright() as p:
        launch_kwargs = {"headless": True}
        exe = find_chromium_executable()
        if exe:
            launch_kwargs["executable_path"] = exe
        browser = p.chromium.launch(**launch_kwargs)
        page = browser.new_page(viewport={"width": 1680, "height": 1050}, device_scale_factor=2)

        errors = []
        page.on("pageerror", lambda err: errors.append(str(err)))
        page.on("console", lambda msg: errors.append(msg.text) if msg.type == "error" else None)

        page.goto(suite_path.as_uri(), wait_until="networkidle", timeout=90000)
        page.evaluate("() => (document.fonts ? document.fonts.ready : Promise.resolve())")
        page.wait_for_timeout(500)

        screens = page.evaluate("() => SCREENS.map(s => ({ id: s.id, filename: s.filename }))")
        page.evaluate("() => { if (!state.screenshotMode) toggleScreenshotMode(); }")

        for s in screens:
            page.evaluate("(id) => goToScreen(id)", s["id"])
            page.evaluate("() => (document.fonts ? document.fonts.ready : Promise.resolve())")
            page.wait_for_timeout(350)
            el = page.query_selector("#capture-stage")
            out_path = out_dir / s["filename"]
            el.screenshot(path=str(out_path))
            print(f"saved {out_path}")

        browser.close()
        if errors:
            print("Browser console/page errors:", errors, file=sys.stderr)


if __name__ == "__main__":
    main()
