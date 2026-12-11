#!/usr/bin/env python3
"""
Gate 1A QA tool: generate a 6-8 font visual comparison sheet using the project's
actual product title & subtitle across locally installed CJK fonts.
Renders HTML + PNG via headless Chrome (zero external Python dependencies).

Usage:
  python3 scripts/make_font_sheet.py "<主标题>" "<副标或卖点>" <output.png> [--bg "#A8C0BD"] [--ink "#162E2D"]
"""
from __future__ import annotations

import argparse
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

CURATED_FONTS = [
    ("Songti SC", "宋体-简 · 东方杂志典雅衬线（茶饮 / 轻奢 / 高端护肤）", 600),
    ("STSong", "华文宋体 · 极细纤长文艺宋（清冷感 / 喜茶 / 东方美学）", 400),
    ("STFangsong", "华文仿宋 · 清雅瘦高书卷体（人文 / 礼盒 / 节令）", 400),
    ("PingFang SC", "苹方-简 · 现代极简无衬线（护肤 / 消费品 / 科技）", 600),
    ("Hiragino Sans GB", "冬青黑体 · 精致几何日系黑（极简美妆 / 精品咖啡）", 600),
    ("Lantinghei SC", "兰亭黑-简 · 挺拔利落商业黑（3C 数码 / 强识别快消）", 600),
    ("Kaiti SC", "楷体-简 · 温润东方手写风（国风 / 联名 / 茶文化）", 600),
    ("Weibei SC", "魏碑-简 · 力量感国潮标题体（烘焙 / 冲击力大字）", 700),
]


def find_chrome() -> str | None:
    for c in CHROME_CANDIDATES:
        if Path(c).exists():
            return c
        found = shutil.which(c)
        if found:
            return found
    return None


def installed_families() -> set[str]:
    if not shutil.which("fc-list"):
        return set()
    try:
        out = subprocess.check_output(["fc-list", ":lang=zh", "family"], text=True, stderr=subprocess.DEVNULL)
        fams = set()
        for line in out.splitlines():
            for part in line.split(","):
                p = part.strip()
                if p:
                    fams.add(p)
        return fams
    except Exception:
        return set()


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate local CJK font comparison sheet for Gate 1A")
    parser.add_argument("title", help="Actual product headline")
    parser.add_argument("subtitle", help="Subtitle or selling point line")
    parser.add_argument("output", help="Output PNG path")
    parser.add_argument("--bg", default="#F6F3EC", help="Card background hex color")
    parser.add_argument("--ink", default="#1C2224", help="Text hex color")
    args = parser.parse_args()

    out_path = Path(args.output).resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)

    avail = installed_families()
    chosen = [item for item in CURATED_FONTS if (not avail or item[0] in avail)]
    if not chosen:
        chosen = CURATED_FONTS[:6]

    rows_html = []
    for idx, (fam, desc, weight) in enumerate(chosen, start=1):
        rows_html.append(
            f"""
        <div class="row">
          <div class="meta">
            <span class="badge">{idx:02d}</span>
            <span class="fam">{html.escape(fam)}</span>
            <span class="desc">{html.escape(desc)}</span>
          </div>
          <div class="sample" style="font-family: '{html.escape(fam)}', sans-serif; font-weight: {weight};">
            {html.escape(args.title)}
          </div>
          <div class="sub" style="font-family: '{html.escape(fam)}', sans-serif;">
            {html.escape(args.subtitle)}
          </div>
        </div>"""
        )

    height = 240 + len(chosen) * 165
    page_html = f"""<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8" />
<style>
  * {{ box-sizing: border-box; }}
  body {{
    margin: 0; padding: 36px 44px; width: 1280px; background: {html.escape(args.bg)};
    color: {html.escape(args.ink)}; font-family: "PingFang SC", sans-serif;
  }}
  header {{
    display: flex; justify-content: space-between; align-items: baseline;
    border-bottom: 2px solid rgba(0,0,0,0.12); padding-bottom: 14px; margin-bottom: 22px;
  }}
  h1 {{ margin: 0; font-size: 26px; letter-spacing: 0.06em; }}
  .hint {{ font-size: 14px; opacity: 0.68; }}
  .row {{
    padding: 16px 20px; margin-bottom: 14px; border-radius: 12px;
    background: rgba(255,255,255,0.42); border: 1px solid rgba(0,0,0,0.08);
  }}
  .meta {{ display: flex; align-items: center; gap: 10px; margin-bottom: 8px; font-size: 13px; opacity: 0.78; }}
  .badge {{
    display: inline-block; padding: 2px 8px; border-radius: 999px;
    background: {html.escape(args.ink)}; color: {html.escape(args.bg)}; font-weight: 700;
  }}
  .fam {{ font-weight: 700; }}
  .sample {{ font-size: 44px; line-height: 1.22; letter-spacing: 0.08em; }}
  .sub {{ font-size: 20px; line-height: 1.3; letter-spacing: 0.12em; opacity: 0.85; margin-top: 4px; }}
</style>
</head>
<body>
  <header>
    <h1>Gate 1A · 本机字体对比样张卡（一牌一策选字）</h1>
    <span class="hint">背景 {html.escape(args.bg)} · 字色 {html.escape(args.ink)} · 共 {len(chosen)} 款本机可用字体</span>
  </header>
  {"".join(rows_html)}
</body>
</html>"""

    html_out = out_path.with_suffix(".html")
    html_out.write_text(page_html, encoding="utf-8")

    chrome = find_chrome()
    if not chrome:
        print(f"WARN: Chrome not found; wrote HTML specimen only -> {html_out}")
        return

    with tempfile.TemporaryDirectory() as tmp_profile:
        subprocess.run(
            [
                chrome,
                "--headless=new",
                "--disable-gpu",
                "--no-sandbox",
                f"--user-data-dir={tmp_profile}",
                f"--window-size=1280,{height}",
                f"--screenshot={out_path}",
                html_out.as_uri(),
            ],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
    print(f"OK: font specimen sheet ({len(chosen)} fonts) -> {out_path}")


if __name__ == "__main__":
    main()
