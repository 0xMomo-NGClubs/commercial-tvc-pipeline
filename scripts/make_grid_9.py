#!/usr/bin/env python3
"""
Gate 3B QA tool (v2):
1. Extract 9 representative frames across all acts (supports 9:16 vertical and 16:9 horizontal),
   overlay platform UI safe-zone guides (yellow) & vertical centerline (cyan) + timestamp badges.
2. Optional --transitions t1,t2,... : also generate a companion transition micro-inspection
   strip (t-0.08s, t, t+0.08s, t+0.20s for each cut) so wipes, elevator swaps, and whip blurs
   are verified frame-by-frame instead of relying solely on static midpoints.

Usage:
  python3 scripts/make_grid_9.py <input.mp4> <output_grid.png> [--timestamps "0.9,2.7,..."] [--transitions "1.8,3.6,10.8,17.0"]
"""
from __future__ import annotations

import argparse
import html
import json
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


def probe_video(video_path: Path) -> tuple[float, int, int]:
    out = subprocess.check_output(
        [
            "ffprobe", "-v", "error",
            "-show_entries", "format=duration:stream=codec_type,width,height",
            "-of", "json", str(video_path),
        ],
        text=True,
    )
    data = json.loads(out)
    dur = float(data["format"]["duration"])
    vs = next((s for s in data["streams"] if s.get("codec_type") == "video"), {})
    return dur, int(vs.get("width", 1080)), int(vs.get("height", 1920))


def main() -> None:
    parser = argparse.ArgumentParser(description="Gate 3B 9-grid + transition micro-inspection QA tool")
    parser.add_argument("input", help="Input rendered MP4")
    parser.add_argument("output", help="Output 9-grid PNG")
    parser.add_argument("--timestamps", default="", help="Comma-separated 9 custom timestamps")
    parser.add_argument("--transitions", default="", help="Comma-separated transition timestamps for micro-strip")
    args = parser.parse_args()

    video_path = Path(args.input).resolve()
    out_path = Path(args.output).resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)

    duration, vw, vh = probe_video(video_path)
    is_vertical = vh >= vw

    if args.timestamps.strip():
        timestamps = [float(x.strip()) for x in args.timestamps.split(",") if x.strip()][:9]
    elif duration >= 21.0:
        timestamps = [0.9, 2.7, 4.5, 6.3, 8.1, 9.9, 11.7, 14.8, 19.5]
    else:
        margin = min(0.4, duration * 0.04)
        timestamps = [margin + i * (duration - 2 * margin) / 8.0 for i in range(9)]

    print("9-grid timestamps:", ", ".join(f"#{i+1}={t:.2f}s" for i, t in enumerate(timestamps)))

    tw, th = (360, 640) if is_vertical else (480, 270)
    # Safe-zone box: vertical (left 8%, top 15%, right 12%, bottom 20%); horizontal (8% margin all around)
    if is_vertical:
        sx, sy, sw, sh = int(tw * 0.08), int(th * 0.15), int(tw * 0.80), int(th * 0.65)
    else:
        sx, sy, sw, sh = int(tw * 0.08), int(th * 0.08), int(tw * 0.84), int(th * 0.84)

    with tempfile.TemporaryDirectory() as tmpdir:
        tmp = Path(tmpdir)
        frame_files = []
        for idx, ts in enumerate(timestamps, start=1):
            f = tmp / f"frame_{idx:02d}.png"
            vf = (
                f"scale={tw}:{th}:force_original_aspect_ratio=decrease,"
                f"pad={tw}:{th}:(ow-iw)/2:(oh-ih)/2:color=black,"
                f"drawbox=x={sx}:y={sy}:w={sw}:h={sh}:color=yellow@0.6:t=2,"
                f"drawbox=x={tw // 2 - 1}:y=0:w=2:h={th}:color=cyan@0.35:t=1,"
                f"drawbox=x=0:y=0:w={tw}:h={th}:color=white@0.25:t=1"
            )
            subprocess.run(
                ["ffmpeg", "-y", "-ss", f"{min(ts, max(0, duration - 0.05)):.3f}", "-i", str(video_path), "-frames:v", "1", "-vf", vf, str(f)],
                check=True,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            frame_files.append(f)

        inputs = []
        for f in frame_files:
            inputs.extend(["-i", str(f)])
        fc = (
            "[0:v][1:v][2:v]hstack=inputs=3[r0];"
            "[3:v][4:v][5:v]hstack=inputs=3[r1];"
            "[6:v][7:v][8:v]hstack=inputs=3[r2];"
            "[r0][r1][r2]vstack=inputs=3[out]"
        )
        subprocess.run(
            ["ffmpeg", "-y", *inputs, "-filter_complex", fc, "-map", "[out]", str(out_path)],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        print(f"OK: 9-grid -> {out_path} ({vw}x{vh}, duration={duration:.2f}s)")

        # Optional transition micro-inspection strip
        if args.transitions.strip():
            tr_times = [float(x.strip()) for x in args.transitions.split(",") if x.strip()]
            tr_out = out_path.with_name(out_path.stem + "_transitions.png")
            offsets = [-0.08, 0.0, 0.08, 0.16, 0.24]
            chrome = find_chrome()
            rows_html = []
            for r_idx, cut_t in enumerate(tr_times):
                row_imgs = []
                for c_idx, dt in enumerate(offsets):
                    t_samp = min(max(0.0, cut_t + dt), max(0.0, duration - 0.04))
                    fp = tmp / f"tr_{r_idx}_{c_idx}.png"
                    subprocess.run(
                        ["ffmpeg", "-y", "-ss", f"{t_samp:.3f}", "-i", str(video_path), "-frames:v", "1", "-vf", "scale=240:-2", str(fp)],
                        check=True,
                        stdout=subprocess.DEVNULL,
                        stderr=subprocess.DEVNULL,
                    )
                    row_imgs.append((t_samp, dt, fp))
                cells = "".join(
                    f'<div class="cell"><img src="{fp.as_uri()}" /><span class="lbl">{t_s:.2f}s ({dt:+.2f}s)</span></div>'
                    for t_s, dt, fp in row_imgs
                )
                rows_html.append(f'<div class="trow"><div class="tname">Cut @ {cut_t:.2f}s</div><div class="tgrid">{cells}</div></div>')

            if chrome:
                page = f"""<!doctype html>
<html><head><meta charset="UTF-8" /><style>
  * {{ box-sizing: border-box; }}
  body {{ margin: 0; padding: 18px; width: 1320px; background: #0f1216; color: #eef3f7; font-family: "PingFang SC", sans-serif; }}
  h1 {{ margin: 0 0 14px; font-size: 18px; }}
  .trow {{ margin-bottom: 16px; }}
  .tname {{ font-size: 14px; font-weight: 700; color: #7ef2cf; margin-bottom: 6px; }}
  .tgrid {{ display: grid; grid-template-columns: repeat(5, 1fr); gap: 8px; }}
  .cell {{ position: relative; background: #000; border: 1px solid #2b323b; border-radius: 6px; overflow: hidden; }}
  .cell img {{ width: 100%; height: auto; display: block; }}
  .lbl {{ position: absolute; top: 6px; left: 6px; padding: 2px 6px; border-radius: 4px; background: rgba(0,0,0,0.78); color: #ffd97d; font-size: 12px; font-weight: 700; }}
</style></head><body>
  <h1>Gate 3B · 关键转场微检条带（{html.escape(video_path.name)}）</h1>
  {"".join(rows_html)}
</body></html>"""
                tr_html = tmp / "tr.html"
                tr_html.write_text(page, encoding="utf-8")
                cell_w = (1320 - 36 - 32) / 5
                cell_h = cell_w * (vh / max(1, vw))
                tr_h = int(70 + len(tr_times) * (cell_h + 44))
                with tempfile.TemporaryDirectory() as prof:
                    subprocess.run(
                        [
                            chrome, "--headless=new", "--disable-gpu", "--no-sandbox",
                            f"--user-data-dir={prof}", f"--window-size=1320,{tr_h}",
                            f"--screenshot={tr_out}", tr_html.as_uri(),
                        ],
                        check=True,
                        stdout=subprocess.DEVNULL,
                        stderr=subprocess.DEVNULL,
                    )
                print(f"OK: transition micro-strip -> {tr_out}")


if __name__ == "__main__":
    main()
