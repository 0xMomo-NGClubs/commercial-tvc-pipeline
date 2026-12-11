#!/usr/bin/env python3
"""
Gate 1B QA tool: lay transparent cutout PNGs onto deep dark matte backdrops
(#141619 deep charcoal + #5C1118 deep crimson) to inspect white halo edges,
punched-through white caps/foam, and logo integrity BEFORE spending video credits.

Usage:
  python3 scripts/check_cutout_dark.py <output.png> <cutout1.png> [cutout2.png ...]
"""
from __future__ import annotations

import html
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

CHROME_CANDIDATES = [
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
    "google-chrome",
    "chromium",
]


def find_chrome() -> str | None:
    for c in CHROME_CANDIDATES:
        if Path(c).exists():
            return c
        found = shutil.which(c)
        if found:
            return found
    return None


def main() -> None:
    if len(sys.argv) < 3:
        print("Usage: python3 scripts/check_cutout_dark.py <output.png> <cutout1.png> [cutout2.png ...]", file=sys.stderr)
        sys.exit(1)

    out_path = Path(sys.argv[1]).resolve()
    images = [Path(p).resolve() for p in sys.argv[2:]]
    for img in images:
        if not img.exists():
            print(f"ERROR: image not found: {img}", file=sys.stderr)
            sys.exit(1)

    out_path.parent.mkdir(parents=True, exist_ok=True)

    def make_strip(bg_hex: str, label: str) -> str:
        cards = []
        for img in images:
            cards.append(
                f"""
            <div class="card">
              <div class="stage" style="background:{bg_hex};">
                <img src="{img.as_uri()}" alt="{html.escape(img.name)}" />
              </div>
              <div class="cap">{html.escape(img.name)}</div>
            </div>"""
            )
        return f"""
        <section>
          <h2>{html.escape(label)} ({bg_hex})</h2>
          <div class="grid">{"".join(cards)}</div>
        </section>"""

    cols = min(len(images), 5)
    page_html = f"""<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8" />
<style>
  * {{ box-sizing: border-box; }}
  body {{
    margin: 0; padding: 32px; width: 1440px; background: #0D0F12; color: #F0F3F5;
    font-family: "PingFang SC", sans-serif;
  }}
  h1 {{ margin: 0 0 8px; font-size: 24px; }}
  .rule {{ margin: 0 0 24px; font-size: 14px; color: #9BA6AE; }}
  section {{ margin-bottom: 28px; }}
  h2 {{ margin: 0 0 12px; font-size: 16px; color: #D4DCE2; }}
  .grid {{ display: grid; grid-template-columns: repeat({cols}, 1fr); gap: 16px; }}
  .card {{ background: #181C21; border-radius: 10px; overflow: hidden; border: 1px solid #2A3038; }}
  .stage {{
    height: 360px; display: flex; align-items: center; justify-content: center; padding: 16px;
  }}
  .stage img {{ max-width: 100%; max-height: 100%; object-fit: contain; display: block; }}
  .cap {{ padding: 8px 12px; font-size: 13px; text-align: center; color: #CBD4DB; }}
</style>
</head>
<body>
  <h1>Gate 1B · 深暗底抠图白边与防抠穿验收图</h1>
  <p class="rule">重点核查 3 项：① 边缘零白边/灰锯齿；② 白色盖子/泡沫/高光区域未被误抠穿；③ 包装 Logo 与文字清晰真实。</p>
  {make_strip("#141619", "深炭黑哑光底")}
  {make_strip("#5C1118", "深酒红反差底")}
</body>
</html>"""

    html_out = out_path.with_suffix(".html")
    html_out.write_text(page_html, encoding="utf-8")

    chrome = find_chrome()
    if not chrome:
        print(f"WARN: Chrome not found; wrote HTML check page only -> {html_out}")
        return

    rows = (len(images) + cols - 1) // cols
    height = 240 + rows * 2 * 430
    with tempfile.TemporaryDirectory() as tmp_profile:
        subprocess.run(
            [
                chrome,
                "--headless=new",
                "--disable-gpu",
                "--no-sandbox",
                f"--user-data-dir={tmp_profile}",
                f"--window-size=1440,{height}",
                f"--screenshot={out_path}",
                html_out.as_uri(),
            ],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
    print(f"OK: dark-backdrop cutout check ({len(images)} images) -> {out_path}")


if __name__ == "__main__":
    main()
