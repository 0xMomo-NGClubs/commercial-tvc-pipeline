#!/usr/bin/env python3
"""
Gate 2 QA tool (v2):
1. probe : Inspect video stream & audio purity (mean/max dB, silence check),
           and render a 12-frame timestamped contact sheet (6x2 grid) to spot
           late-frame defects and rescue clips via exact window truncation.
2. trim  : Trim clip to exact frame window, enforce Rec.709 color tagging,
           optional gentle sharpening for 720p sources, clean noise floor or mute
           polluted native audio (--mute-audio).

Usage:
  python3 scripts/trim_and_probe.py probe <input.mp4> <strip_12.png> [--frames 12]
  python3 scripts/trim_and_probe.py trim  <input.mp4> <output.mp4> <start_sec> <duration_sec> [--width 1080 --height 1920 --fps 50 --sharpen --mute-audio]
"""
from __future__ import annotations

import argparse
import html
import json
import re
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


def probe_audio_stats(video_path: Path) -> dict:
    proc = subprocess.run(
        ["ffmpeg", "-i", str(video_path), "-af", "volumedetect", "-f", "null", "-"],
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    stderr = proc.stderr
    mean_m = re.search(r"mean_volume:\s*(-?\d+(?:\.\d+)?)\s*dB", stderr)
    max_m = re.search(r"max_volume:\s*(-?\d+(?:\.\d+)?)\s*dB", stderr)
    mean_db = float(mean_m.group(1)) if mean_m else None
    max_db = float(max_m.group(1)) if max_m else None
    status = "ok"
    if mean_db is None:
        status = "no_audio_stream (use sfx_fallback)"
    elif mean_db < -50.0:
        status = "near_silent (use sfx_fallback)"
    return {"mean_volume_db": mean_db, "max_volume_db": max_db, "audio_check": status}


def cmd_probe(args: argparse.Namespace) -> None:
    video_path = Path(args.input).resolve()
    strip_out = Path(args.output).resolve()
    strip_out.parent.mkdir(parents=True, exist_ok=True)
    n_frames = max(4, int(args.frames))

    raw = subprocess.check_output(
        [
            "ffprobe", "-v", "error",
            "-show_entries", "format=duration:stream=codec_type,width,height,r_frame_rate,codec_name",
            "-of", "json", str(video_path),
        ],
        text=True,
    )
    info = json.loads(raw)
    duration = float(info["format"]["duration"])
    audio_stats = probe_audio_stats(video_path)
    summary = {"file": str(video_path), "duration_sec": round(duration, 3), "streams": info["streams"], "audio": audio_stats}
    print(json.dumps(summary, indent=2, ensure_ascii=False))

    margin = min(0.05, duration * 0.02)
    timestamps = [margin + i * (duration - 2 * margin) / (n_frames - 1) for i in range(n_frames)]
    print("Contact-sheet timestamps:", ", ".join(f"#{i+1}={t:.2f}s" for i, t in enumerate(timestamps)))

    with tempfile.TemporaryDirectory() as tmpdir:
        tmp = Path(tmpdir)
        frames: list[tuple[float, Path]] = []
        for idx, ts in enumerate(timestamps, start=1):
            f = tmp / f"f_{idx:02d}.png"
            subprocess.run(
                [
                    "ffmpeg", "-y", "-ss", f"{ts:.3f}", "-i", str(video_path),
                    "-frames:v", "1", "-vf", "scale=320:-2", str(f),
                ],
                check=True,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            frames.append((ts, f))

        chrome = find_chrome()
        if chrome:
            cols = 6 if n_frames >= 12 else min(n_frames, 4)
            rows = (n_frames + cols - 1) // cols
            tiles = []
            for idx, (ts, fp) in enumerate(frames, start=1):
                tiles.append(
                    f"""
                <div class="tile">
                  <img src="{fp.as_uri()}" />
                  <span class="ts">#{idx:02d} · {ts:.2f}s</span>
                </div>"""
                )
            page = f"""<!doctype html>
<html><head><meta charset="UTF-8" /><style>
  * {{ box-sizing: border-box; }}
  body {{ margin: 0; padding: 16px; width: 1680px; background: #101317; color: #eef3f7; font-family: "PingFang SC", sans-serif; }}
  .hdr {{ display: flex; justify-content: space-between; margin-bottom: 12px; font-size: 14px; color: #b9c5cf; }}
  .grid {{ display: grid; grid-template-columns: repeat({cols}, 1fr); gap: 8px; }}
  .tile {{ position: relative; background: #000; border: 1px solid #2b323b; border-radius: 6px; overflow: hidden; }}
  .tile img {{ width: 100%; height: auto; display: block; }}
  .ts {{
    position: absolute; top: 6px; left: 6px; padding: 3px 8px; border-radius: 4px;
    background: rgba(0,0,0,0.78); color: #7ef2cf; font-size: 13px; font-weight: 700;
  }}
</style></head><body>
  <div class="hdr">
    <span>Gate 2 · {n_frames} 帧抽检截窗图 · {html.escape(video_path.name)} (时长 {duration:.2f}s)</span>
    <span>音轨均值: {audio_stats['mean_volume_db']} dB · 状态: {html.escape(audio_stats['audio_check'])}</span>
  </div>
  <div class="grid">{"".join(tiles)}</div>
</body></html>"""
            html_file = tmp / "sheet.html"
            html_file.write_text(page, encoding="utf-8")
            # Estimate tile height from aspect ratio
            v_stream = next((s for s in info["streams"] if s.get("codec_type") == "video"), {})
            vw = int(v_stream.get("width", 1080))
            vh = int(v_stream.get("height", 1920))
            tile_w = (1680 - 32 - (cols - 1) * 8) / cols
            tile_h = tile_w * (vh / max(1, vw))
            shot_h = int(74 + rows * (tile_h + 10))
            with tempfile.TemporaryDirectory() as prof:
                subprocess.run(
                    [
                        chrome, "--headless=new", "--disable-gpu", "--no-sandbox",
                        f"--user-data-dir={prof}", f"--window-size=1680,{shot_h}",
                        f"--screenshot={strip_out}", html_file.as_uri(),
                    ],
                    check=True,
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                )
        else:
            # Pure ffmpeg fallback (2 rows x 6 cols for 12 frames)
            inputs = []
            for _, fp in frames:
                inputs.extend(["-i", str(fp)])
            if n_frames == 12:
                fc = (
                    "[0:v][1:v][2:v][3:v][4:v][5:v]hstack=inputs=6[r0];"
                    "[6:v][7:v][8:v][9:v][10:v][11:v]hstack=inputs=6[r1];"
                    "[r0][r1]vstack=inputs=2[out]"
                )
            else:
                fc = "".join(f"[{i}:v]" for i in range(n_frames)) + f"hstack=inputs={n_frames}[out]"
            subprocess.run(
                ["ffmpeg", "-y", *inputs, "-filter_complex", fc, "-map", "[out]", str(strip_out)],
                check=True,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )

    print(f"OK: {n_frames}-frame contact sheet -> {strip_out}")


def cmd_trim(args: argparse.Namespace) -> None:
    video_path = Path(args.input).resolve()
    out_path = Path(args.output).resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)

    vf_parts = [
        f"scale={args.width}:{args.height}:force_original_aspect_ratio=increase",
        f"crop={args.width}:{args.height}",
        f"fps={args.fps}",
    ]
    if args.sharpen:
        vf_parts.append("unsharp=5:5:0.45:5:5:0.0")
    vf = ",".join(vf_parts)

    cmd = [
        "ffmpeg", "-y",
        "-ss", f"{args.start:.3f}",
        "-i", str(video_path),
        "-t", f"{args.duration:.3f}",
        "-vf", vf,
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "16", "-preset", "medium",
        "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
    ]
    if args.mute_audio:
        cmd.append("-an")
    else:
        cmd.extend(["-af", "highpass=f=70,afftdn=nf=-25", "-c:a", "aac", "-b:a", "192k", "-ar", "48000"])
    cmd.append(str(out_path))

    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    print(f"OK: trimmed clip -> {out_path} ({args.start}s+{args.duration}s, {args.width}x{args.height}@{args.fps}fps, Rec.709)")


def main() -> None:
    parser = argparse.ArgumentParser(description="Gate 2 12-frame probe & Rec.709 trim tool")
    sub = parser.add_subparsers(dest="mode", required=True)

    p_probe = sub.add_parser("probe", help="Probe clip & render 12-frame timestamped contact sheet")
    p_probe.add_argument("input")
    p_probe.add_argument("output")
    p_probe.add_argument("--frames", type=int, default=12)

    p_trim = sub.add_parser("trim", help="Trim clip to exact golden window")
    p_trim.add_argument("input")
    p_trim.add_argument("output")
    p_trim.add_argument("start", type=float)
    p_trim.add_argument("duration", type=float)
    p_trim.add_argument("--width", type=int, default=1080)
    p_trim.add_argument("--height", type=int, default=1920)
    p_trim.add_argument("--fps", type=int, default=50)
    p_trim.add_argument("--sharpen", action="store_true", help="Mild unsharp for 720p video sources")
    p_trim.add_argument("--mute-audio", action="store_true", help="Strip polluted native audio for SFX fallback")

    args = parser.parse_args()
    if args.mode == "probe":
        cmd_probe(args)
    else:
        cmd_trim(args)


if __name__ == "__main__":
    main()
