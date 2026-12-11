#!/usr/bin/env python3
"""
Pre-shoot BGM & mastering audio tool:
1. preview   : Cut a 20s preview clip (default from 10s or start) + measure loudness
               and emit a beat-locked 8-act timeline JSON for a given BPM.
2. normalize : Normalize a final rendered MP4 (or audio track) to -14 LUFS / -1.0 dBTP
               so phone speakers sound punchy without clipping.

Usage:
  python3 scripts/analyze_bgm.py preview <bgm_file> <preview_out.wav> --bpm 126 [--start 0] [--timeline-out timeline.json]
  python3 scripts/analyze_bgm.py normalize <input.mp4> <output.mp4> [--lufs -14] [--tp -1.0]
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path


def probe_duration(path: Path) -> float:
    out = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "json", str(path)],
        text=True,
    )
    return float(json.loads(out)["format"]["duration"])


def measure_loudness(path: Path) -> dict:
    proc = subprocess.run(
        ["ffmpeg", "-i", str(path), "-af", "ebur128=peak=true", "-f", "null", "-"],
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    stderr = proc.stderr
    i_match = re.findall(r"I:\s*(-?\d+(?:\.\d+)?)\s*LUFS", stderr)
    tp_match = re.findall(r"Peak:\s*(-?\d+(?:\.\d+)?)\s*dBFS", stderr)
    return {
        "integrated_lufs": float(i_match[-1]) if i_match else None,
        "true_peak_dbfs": float(tp_match[-1]) if tp_match else None,
    }


def build_beat_timeline(bpm: float) -> dict:
    """Compute beat-aligned 8-act timeline (~22s) locked to 4-beat musical bars."""
    beat = 60.0 / bpm
    bar = beat * 4.0  # 1 bar = 4 beats (~1.905s at 126 BPM)
    # 1 bar each for S1-S6B (7 bars), 2 bars for S7, ~2.5 bars for S8 => ~11.5 bars (~21.9s @ 126 BPM)
    spec = [
        ("s1", bar),
        ("s2", bar),
        ("s3", bar),
        ("s4", bar),
        ("s5", bar),
        ("s6a", bar),
        ("s6b", bar),
        ("s7", bar * 2.25),
        ("s8", bar * 2.5),
    ]
    acts = {}
    cursor = 0.0
    for key, dur in spec:
        # Snap to 20ms (50fps frame grid)
        dur_snapped = round(dur * 50) / 50.0
        acts[key] = {"start": round(cursor, 3), "duration": round(dur_snapped, 3)}
        cursor += dur_snapped
    return {
        "bpm": bpm,
        "beat_sec": round(beat, 4),
        "bar_sec": round(bar, 4),
        "total_duration_sec": round(cursor, 3),
        "acts": acts,
    }


def cmd_preview(args: argparse.Namespace) -> None:
    bgm = Path(args.input).resolve()
    out = Path(args.output).resolve()
    out.parent.mkdir(parents=True, exist_ok=True)
    dur = probe_duration(bgm)
    start = min(max(0.0, args.start), max(0.0, dur - 5.0))
    clip_len = min(20.0, dur - start)

    subprocess.run(
        [
            "ffmpeg", "-y", "-ss", f"{start:.3f}", "-i", str(bgm),
            "-t", f"{clip_len:.3f}",
            "-af", "afade=t=in:st=0:d=0.4,afade=t=out:st=" + f"{max(0.1, clip_len - 0.8):.2f}:d=0.8",
            "-ar", "48000", "-ac", "2", str(out),
        ],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    loud = measure_loudness(bgm)
    tl = build_beat_timeline(args.bpm)
    print(f"OK: 20s preview -> {out} (source_dur={dur:.2f}s, loudness={loud})")
    print(f"Suggested beat-locked timeline @ {args.bpm} BPM (total={tl['total_duration_sec']}s):")
    for k, v in tl["acts"].items():
        print(f"  {k:4s}: {v['start']:6.2f}s -> {v['start'] + v['duration']:6.2f}s ({v['duration']:.2f}s)")
    if args.timeline_out:
        tl_path = Path(args.timeline_out).resolve()
        tl_path.parent.mkdir(parents=True, exist_ok=True)
        tl_path.write_text(json.dumps(tl, indent=2, ensure_ascii=False), encoding="utf-8")
        print(f"OK: beat timeline JSON -> {tl_path}")


def cmd_normalize(args: argparse.Namespace) -> None:
    inp = Path(args.input).resolve()
    out = Path(args.output).resolve()
    out.parent.mkdir(parents=True, exist_ok=True)
    before = measure_loudness(inp)
    subprocess.run(
        [
            "ffmpeg", "-y", "-i", str(inp),
            "-c:v", "copy",
            "-af", f"loudnorm=I={args.lufs}:TP={args.tp}:LRA=7",
            "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
            "-movflags", "+faststart",
            str(out),
        ],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    after = measure_loudness(out)
    print(f"OK: normalized -> {out}")
    print(f"  Before: {before}")
    print(f"  After : {after}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Pre-shoot BGM beat planner & final -14 LUFS master tool")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p1 = sub.add_parser("preview", help="Extract 20s preview & beat-locked timeline JSON")
    p1.add_argument("input")
    p1.add_argument("output")
    p1.add_argument("--bpm", type=float, default=126.0)
    p1.add_argument("--start", type=float, default=0.0)
    p1.add_argument("--timeline-out", default=None)

    p2 = sub.add_parser("normalize", help="Normalize final MP4 audio to -14 LUFS / -1.0 dBTP")
    p2.add_argument("input")
    p2.add_argument("output")
    p2.add_argument("--lufs", type=float, default=-14.0)
    p2.add_argument("--tp", type=float, default=-1.0)

    args = parser.parse_args()
    if args.cmd == "preview":
        cmd_preview(args)
    elif args.cmd == "normalize":
        cmd_normalize(args)


if __name__ == "__main__":
    main()
