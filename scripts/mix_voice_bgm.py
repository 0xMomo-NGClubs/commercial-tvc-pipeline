#!/usr/bin/env python3
"""
Dual-track commercial audio mixer for Seed Audio 1.5 (Voiceover + Gentle BGM):
1. detect : Inspect silence gaps inside a multi-line dry voiceover WAV so you can
            read exact sentence boundaries without guessing.
2. mix    : Slice dry voiceover lines onto exact scene timestamps, polish vocals,
            sidechain-duck the gentle BGM underneath speech, normalize final stereo
            master to -14 LUFS / -1.0 dBTP, and mux losslessly (-c:v copy) onto an
            already-rendered MP4 (takes ~2-3 seconds, zero video re-render).
            Also supports BGM-only replacement when --vo is omitted.

Usage:
  python3 scripts/mix_voice_bgm.py detect <vo_raw.wav>
  python3 scripts/mix_voice_bgm.py mix <input_video.mp4> <bgm.wav> <output_video.mp4> [--vo <vo_raw.wav> --cues <cues.json>] [--bgm-vol 0.46] [--lufs -14.0]
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import tempfile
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
    i_m = re.findall(r"I:\s*(-?\d+(?:\.\d+)?)\s*LUFS", proc.stderr)
    tp_m = re.findall(r"Peak:\s*(-?\d+(?:\.\d+)?)\s*dBFS", proc.stderr)
    return {
        "integrated_lufs": float(i_m[-1]) if i_m else None,
        "true_peak_dbfs": float(tp_m[-1]) if tp_m else None,
    }


def cmd_detect(args: argparse.Namespace) -> None:
    vo = Path(args.vo).resolve()
    dur = probe_duration(vo)
    proc = subprocess.run(
        ["ffmpeg", "-i", str(vo), "-af", f"silencedetect=noise={args.noise_db}dB:d={args.min_gap}", "-f", "null", "-"],
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    starts = [float(x) for x in re.findall(r"silence_start:\s*([0-9.]+)", proc.stderr)]
    ends = [float(x) for x in re.findall(r"silence_end:\s*([0-9.]+)", proc.stderr)]
    print(f"Voiceover duration: {dur:.3f}s")
    seg_start = 0.0
    segs = []
    for idx, s_start in enumerate(starts):
        if s_start - seg_start > 0.15:
            segs.append((seg_start, s_start))
        if idx < len(ends):
            seg_start = ends[idx]
        else:
            seg_start = dur
    if dur - seg_start > 0.15:
        segs.append((seg_start, dur))
    for i, (a, b) in enumerate(segs, start=1):
        print(f"  Segment #{i:02d}: {a:.2f}s -> {b:.2f}s (dur={b - a:.2f}s)")


def cmd_mix(args: argparse.Namespace) -> None:
    vid_in = Path(args.input_video).resolve()
    bgm_in = Path(args.bgm).resolve()
    vid_out = Path(args.output_video).resolve()
    vid_out.parent.mkdir(parents=True, exist_ok=True)

    vid_dur = probe_duration(vid_in)
    fade_out_start = max(0.2, vid_dur - 1.7)

    with tempfile.TemporaryDirectory() as tmpdir:
        tmp = Path(tmpdir)
        master_wav = tmp / "master.wav"

        if args.vo:
            vo_in = Path(args.vo).resolve()
            if args.cues:
                cues = json.loads(Path(args.cues).resolve().read_text(encoding="utf-8"))
            else:
                vo_dur = probe_duration(vo_in)
                cues = [{"src_start": 0.0, "src_end": vo_dur, "place_sec": 0.4, "tempo": 1.0}]

            vo_parts = []
            labels = []
            for idx, cue in enumerate(cues, start=1):
                s0 = float(cue["src_start"])
                s1 = float(cue["src_end"])
                place_ms = int(round(float(cue["place_sec"]) * 1000))
                tempo = float(cue.get("tempo", 1.0))
                seg_dur = (s1 - s0) / max(0.5, tempo)
                fo_st = max(0.05, seg_dur - 0.08)
                tempo_f = f",atempo={tempo:.3f}" if abs(tempo - 1.0) > 0.005 else ""
                lbl = f"l{idx}"
                vo_parts.append(
                    f"[0:a]atrim=start={s0:.3f}:end={s1:.3f},asetpts=PTS-STARTPTS{tempo_f},"
                    f"afade=t=in:d=0.02,afade=t=out:st={fo_st:.3f}:d=0.07,"
                    f"adelay={place_ms}|{place_ms}[{lbl}]"
                )
                labels.append(f"[{lbl}]")

            vo_wav = tmp / "vo_timeline.wav"
            fc_vo = (
                ";".join(vo_parts)
                + f";anullsrc=r=48000:cl=stereo:d={vid_dur:.3f}[base];"
                + "[base]"
                + "".join(labels)
                + f"amix=inputs={len(labels) + 1}:duration=first:normalize=0,"
                + "highpass=f=85,equalizer=f=3200:width_type=q:width=1.2:g=1.5,"
                + "acompressor=threshold=-18dB:ratio=2.5:attack=10:release=120:makeup=2,"
                + f"volume={args.vo_vol:.2f}[vo_out]"
            )
            subprocess.run(
                ["ffmpeg", "-y", "-i", str(vo_in), "-filter_complex", fc_vo, "-map", "[vo_out]", "-ar", "48000", "-ac", "2", str(vo_wav)],
                check=True,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )

            fc_mix = (
                f"[0:a]atrim=0:{vid_dur:.3f},asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo,"
                f"afade=t=in:st=0:d=0.45,afade=t=out:st={fade_out_start:.3f}:d=1.70,volume={args.bgm_vol:.2f}[bgm_prep];"
                f"[1:a]asplit=2[vo_mix][vo_sc];"
                f"[bgm_prep][vo_sc]sidechaincompress=threshold=0.015:ratio=4.5:attack=40:release=450:makeup=1[bgm_duck];"
                f"[vo_mix][bgm_duck]amix=inputs=2:duration=first:normalize=0,"
                f"loudnorm=I={args.lufs:.1f}:TP={args.tp:.1f}:LRA=7[master]"
            )
            subprocess.run(
                ["ffmpeg", "-y", "-i", str(bgm_in), "-i", str(vo_wav), "-filter_complex", fc_mix, "-map", "[master]", "-ar", "48000", "-ac", "2", str(master_wav)],
                check=True,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
        else:
            fc_bgm = (
                f"[0:a]atrim=0:{vid_dur:.3f},asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo,"
                f"afade=t=in:st=0:d=0.45,afade=t=out:st={fade_out_start:.3f}:d=1.70,"
                f"loudnorm=I={args.lufs:.1f}:TP={args.tp:.1f}:LRA=7[master]"
            )
            subprocess.run(
                ["ffmpeg", "-y", "-i", str(bgm_in), "-filter_complex", fc_bgm, "-map", "[master]", "-ar", "48000", "-ac", "2", str(master_wav)],
                check=True,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )

        subprocess.run(
            [
                "ffmpeg", "-y", "-i", str(vid_in), "-i", str(master_wav),
                "-map", "0:v:0", "-map", "1:a:0",
                "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
                "-movflags", "+faststart", str(vid_out),
            ],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )

    loud = measure_loudness(vid_out)
    print(f"OK: mixed master -> {vid_out} (dur={vid_dur:.2f}s, loudness={loud})")


def main() -> None:
    parser = argparse.ArgumentParser(description="Seed Audio 1.5 dual-track VO + gentle BGM sidechain mixer")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p1 = sub.add_parser("detect", help="Detect sentence boundaries in a multi-line dry voiceover WAV")
    p1.add_argument("vo")
    p1.add_argument("--noise-db", type=float, default=-35.0)
    p1.add_argument("--min-gap", type=float, default=0.45)

    p2 = sub.add_parser("mix", help="Sidechain-duck mix VO + BGM, normalize to -14 LUFS, and mux onto MP4")
    p2.add_argument("input_video")
    p2.add_argument("bgm")
    p2.add_argument("output_video")
    p2.add_argument("--vo", default=None, help="Optional dry voiceover WAV")
    p2.add_argument("--cues", default=None, help="Optional JSON cue map for placing sliced VO lines")
    p2.add_argument("--vo-vol", type=float, default=1.15)
    p2.add_argument("--bgm-vol", type=float, default=0.46)
    p2.add_argument("--lufs", type=float, default=-14.0)
    p2.add_argument("--tp", type=float, default=-1.0)

    args = parser.parse_args()
    if args.cmd == "detect":
        cmd_detect(args)
    else:
        cmd_mix(args)


if __name__ == "__main__":
    main()
