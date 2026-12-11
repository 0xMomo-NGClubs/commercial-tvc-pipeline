#!/usr/bin/env python3
"""
Brand-neutral, data-driven HyperFrames composition generator for pack_01 (8-Act Fast-Cut).
Reads a project's pure-data `project.json` and emits a deterministic, seek-safe 50fps
`composition/index.html` with zero hardcoded brand assets or legacy template residue.

Key pack_01 v2 mechanics:
- S1 -> S2: 7-frame (0.28s @ 50fps) left-to-right linear wipe reveal
- S2 / S3 / S4 / S5: 6-frame (0.24s) editorial top typography slide-in (no cheap UI pills)
- S6A -> S6B: seamless 50/50 stage (soft gradient feather OR foreground transparent cutout)
              + 5-frame (0.20s) vertical elevator swap
- S7 -> S8: feathered seamless 3-column counter-scroll + 4-frame (0.16s) motion-blur whip pan
- S8: editorial safe-zone Key Visual lockup (never overlaps product cap/logo)

Usage:
  python3 packs/pack_01/render_from_project.py <project.json> <output_index.html>
"""
from __future__ import annotations

import html
import json
import os
import sys
from pathlib import Path


def esc(val: str) -> str:
    return html.escape(str(val or ""), quote=True)


def render_html(cfg: dict) -> str:
    canvas = cfg["canvas"]
    w = int(canvas.get("width", 1080))
    h = int(canvas.get("height", 1920))
    dur = float(canvas.get("duration_sec", 22.0))
    sz = canvas.get("safe_zone", {})
    top_safe = int(round(h * float(sz.get("top_pct", 15)) / 100.0))
    bottom_safe = int(round(h * float(sz.get("bottom_pct", 20)) / 100.0))
    left_safe = int(round(w * float(sz.get("left_pct", 8)) / 100.0))
    right_safe = int(round(w * float(sz.get("right_pct", 12)) / 100.0))

    pal = cfg["palette"]
    bg1 = pal["bg_primary"]
    bg2 = pal["bg_secondary"]
    ink1 = pal["ink_primary"]
    ink2 = pal["ink_secondary"]
    ink_dark_bg = pal.get("ink_on_dark", "#F7FAF9")
    accent = pal["accent"]
    flash_tint = pal.get("flash_tint", bg1)

    typo = cfg["typography"]
    head_font = typo["heading_font"]
    sub_font = typo["sub_font"]

    acts = cfg["timeline"]["acts"]
    sc = cfg["scenes"]
    audio = cfg["audio"]

    # Helper to extract act timing cleanly
    def act_t(key: str) -> tuple[float, float]:
        a = acts[key]
        return float(a["start"]), float(a["duration"])

    s1_s, s1_d = act_t("s1")
    s2_s, s2_d = act_t("s2")
    s3_s, s3_d = act_t("s3")
    s4_s, s4_d = act_t("s4")
    s5_s, s5_d = act_t("s5")
    s6a_s, s6a_d = act_t("s6a")
    s6b_s, s6b_d = act_t("s6b")
    s7_s, s7_d = act_t("s7")
    s8_s, s8_d = act_t("s8")

    # Dynamic video text blocks (optional per scene)
    def editorial_top_block(block_id: str, data: dict, on_dark: bool = False) -> str:
        eyebrow = (data.get("eyebrow") or "").strip()
        title = (data.get("title") or "").strip()
        subtitle = (data.get("subtitle") or "").strip()
        if not (eyebrow or title or subtitle):
            return ""
        tone_cls = "editorial-on-dark" if on_dark else "editorial-on-light"
        custom_top = data.get("copy_top_px")
        style_attr = f' style="top:{int(custom_top)}px;"' if custom_top is not None else ""
        return f"""
        <div id="{block_id}" class="editorial-top {tone_cls}"{style_attr}>
          {f'<p class="ed-eyebrow">{esc(eyebrow)}</p>' if eyebrow else ''}
          {f'<h2 class="ed-title">{esc(title)}</h2>' if title else ''}
          {f'<p class="ed-sub">{esc(subtitle)}</p>' if subtitle else ''}
        </div>"""

    # S6 stage mode: layered transparent cutout foreground OR soft-feathered full frame
    s6a = sc["s6a"]
    s6b = sc["s6b"]
    s6_split_pct = float(sc.get("s6_split_pct", 44))
    s6_split_px = int(round(h * s6_split_pct / 100.0))
    s6_base_offset = int(sc.get("s6_base_offset_px", 220))
    s6_has_fg = bool(s6a.get("foreground_cutout") and s6b.get("foreground_cutout"))

    def s6_panel_markup(slot: str, data: dict, start_t: float, dur_t: float, base_track: int, vid_track: int) -> str:
        fg_tag = ""
        if s6_has_fg and data.get("foreground_cutout"):
            fg_tag = f'<img id="{slot}-fg" class="s6-fg-cutout" src="{esc(data["foreground_cutout"])}" alt="{esc(data.get("label", slot))}" />'
        label = (data.get("label") or "").strip()
        label_en = (data.get("label_en") or "").strip()
        badge_markup = ""
        if label or label_en:
            badge_markup = f"""
        <div id="{slot}-tag" class="s6-side-tag">
          {f'<span class="s6-tag-en">{esc(label_en)}</span>' if label_en else ''}
          {f'<span class="s6-tag-zh">{esc(label)}</span>' if label else ''}
        </div>"""
        vol = float(data.get("video_volume", 1.0))
        audio_attrs = f'data-has-audio="true" data-volume="{vol:.2f}"' if vol > 0 else "muted"
        sfx_tag = ""
        if data.get("sfx_fallback"):
            sfx_tag = f"""
      <audio id="{slot}-sfx" src="{esc(data["sfx_fallback"])}" data-start="{start_t:.3f}" data-duration="{dur_t:.3f}" data-track-index="5" data-volume="0.95"></audio>"""
        return f"""
      <!-- {slot.upper()} ({start_t:.2f}s - {start_t + dur_t:.2f}s) -->
      <section id="{slot}-stage" class="clip s6-stage" data-start="{start_t:.3f}" data-duration="{dur_t:.3f}" data-track-index="{base_track}" data-track-kind="graphics">
        <div id="{slot}-base-wrap" class="s6-base-wrap">
          <img class="s6-base-img" src="{esc(data["base_still"])}" alt="{esc(data.get("label", slot))}" />
        </div>
        <div class="s6-feather-mask"></div>
        {fg_tag}
        {badge_markup}
      </section>
      <video
        id="{slot}-video"
        class="clip s6-upper-video"
        src="{esc(data["upper_video"])}"
        playsinline
        {audio_attrs}
        data-start="{start_t:.3f}"
        data-duration="{dur_t:.3f}"
        data-track-index="{vid_track}"
      ></video>{sfx_tag}"""

    def dyn_video_markup(slot: str, data: dict, start_t: float, dur_t: float) -> str:
        vol = float(data.get("video_volume", 1.0))
        audio_attrs = f'data-has-audio="true" data-volume="{vol:.2f}"' if vol > 0 else "muted"
        offset_y = int(data.get("video_offset_y_px", 0))
        vid_style = (
            f' style="top:{offset_y}px;height:{h - offset_y}px;object-position:center top;'
            f'-webkit-mask-image:linear-gradient(to bottom, transparent 0%, #000 32px, #000 100%);'
            f'mask-image:linear-gradient(to bottom, transparent 0%, #000 32px, #000 100%);"'
            if offset_y > 0
            else ""
        )
        overlay = editorial_top_block(f"{slot}-copy", data, on_dark=bool(data.get("text_on_dark", False)))
        overlay_section = ""
        if overlay:
            overlay_section = f"""
      <section id="{slot}-overlay" class="clip overlay-pass" data-start="{start_t:.3f}" data-duration="{dur_t:.3f}" data-track-index="3" data-track-kind="graphics">
        {overlay}
      </section>"""
        sfx_tag = ""
        if data.get("sfx_fallback"):
            sfx_tag = f"""
      <audio id="{slot}-sfx" src="{esc(data["sfx_fallback"])}" data-start="{start_t:.3f}" data-duration="{dur_t:.3f}" data-track-index="5" data-volume="0.95"></audio>"""
        return f"""
      <!-- {slot.upper()} ({start_t:.2f}s - {start_t + dur_t:.2f}s) -->
      <video
        id="{slot}-video"
        class="clip full-video"
        src="{esc(data["video"])}"{vid_style}
        playsinline
        {audio_attrs}
        data-start="{start_t:.3f}"
        data-duration="{dur_t:.3f}"
        data-track-index="1"
      ></video>{overlay_section}{sfx_tag}"""

    s1 = sc["s1"]
    s2 = sc["s2"]
    s3 = sc["s3"]
    s4 = sc["s4"]
    s5 = sc["s5"]
    s7 = sc["s7"]
    s8 = sc["s8"]

    # Composition variables exposed for HyperFrames Studio live tweaking
    comp_vars = json.dumps(
        [
            {"id": "headline", "type": "string", "label": "S8 主标题", "default": s8.get("headline", "")},
            {"id": "subhead", "type": "string", "label": "S8 英文副标", "default": s8.get("subhead", "")},
            {"id": "tagline", "type": "string", "label": "S8 底部卖点", "default": s8.get("tagline", "")},
            {"id": "bgPrimary", "type": "color", "label": "主背景色", "default": bg1},
            {"id": "inkPrimary", "type": "color", "label": "主标题色", "default": ink1},
        ],
        ensure_ascii=False,
    )

    s7_col_w = w // 3
    s7_whip_start = max(s7_s + 0.5, s7_s + s7_d - 0.56)
    s7_whip_dur = (s7_s + s7_d) - s7_whip_start
    s8_footer_bottom = int(s8.get("footer_bottom_px", bottom_safe - 96))
    s8_header_top = int(s8.get("header_top_px", top_safe - 36))
    s8_img_offset = int(s8.get("image_offset_y_px", 48))
    s2_overlay = editorial_top_block("s2-copy", s2, on_dark=bool(s2.get("text_on_dark", False)))

    # Conditional animations for dynamic overlays
    dyn_anim_lines = []
    for slot, start_t, data in [("s2", s2_s, s2), ("s3", s3_s, s3), ("s4", s4_s, s4), ("s5", s5_s, s5)]:
        if (data.get("eyebrow") or data.get("title") or data.get("subtitle")):
            # 6-frame crisp editorial slide-in (0.24s @ 50fps)
            dyn_anim_lines.append(
                f'      tl.fromTo("#{slot}-copy", {{ y: 26, opacity: 0, clipPath: "inset(0 0 100% 0)" }}, '
                f'{{ y: 0, opacity: 1, clipPath: "inset(0 0 0% 0)", duration: 0.24, ease: "power3.out" }}, {start_t + 0.08:.3f});'
            )

    elevator_target = "#s6b-fg" if s6_has_fg else "#s6b-base-wrap"
    elevator_out_target = "#s6a-fg" if s6_has_fg else "#s6a-base-wrap"
    s6_elevator_lines = f"""
      // S6A -> S6B: 5-frame vertical elevator swap (0.20s @ 50fps)
      tl.fromTo("{elevator_out_target}", {{ y: 0 }}, {{ y: 42, opacity: 0.85, duration: 0.14, ease: "power2.in" }}, {s6a_s + s6a_d - 0.14:.3f});
      tl.fromTo("{elevator_target}", {{ y: 96, opacity: 0.2 }}, {{ y: 0, opacity: 1, duration: 0.20, ease: "back.out(1.4)" }}, {s6b_s:.3f});
      if (document.querySelector("#s6a-tag")) {{
        tl.fromTo("#s6a-tag", {{ x: 24, opacity: 0 }}, {{ x: 0, opacity: 1, duration: 0.22, ease: "power3.out" }}, {s6a_s + 0.06:.3f});
      }}
      if (document.querySelector("#s6b-tag")) {{
        tl.fromTo("#s6b-tag", {{ x: 24, opacity: 0 }}, {{ x: 0, opacity: 1, duration: 0.22, ease: "power3.out" }}, {s6b_s + 0.06:.3f});
      }}"""

    # Build accurate macOS/system @font-face declarations using PostScript local() names
    # so headless Chrome renders authentic CJK serif/sans faces AND passes HyperFrames lint.
    local_font_rules = {
        "Songti SC": [
            "      @font-face { font-family: 'Songti SC'; font-weight: 400; src: local('STSongti-SC-Regular'), local('Songti SC Regular'); }",
            "      @font-face { font-family: 'Songti SC'; font-weight: 600 800; src: local('STSongti-SC-Bold'), local('Songti SC Bold'); }",
        ],
        "STSong": [
            "      @font-face { font-family: 'STSong'; font-weight: 400 800; src: local('STSong'); }",
        ],
        "PingFang SC": [
            "      @font-face { font-family: 'PingFang SC'; font-weight: 400 500; src: local('PingFangSC-Regular'), local('PingFangSC-Medium'); }",
            "      @font-face { font-family: 'PingFang SC'; font-weight: 600 800; src: local('PingFangSC-Semibold'), local('PingFangSC-Medium'); }",
        ],
        "Hiragino Sans GB": [
            "      @font-face { font-family: 'Hiragino Sans GB'; font-weight: 400 500; src: local('HiraginoSansGB-W3'), local('Hiragino Sans GB W3'); }",
            "      @font-face { font-family: 'Hiragino Sans GB'; font-weight: 600 800; src: local('HiraginoSansGB-W6'), local('Hiragino Sans GB W6'); }",
        ],
        "Lantinghei SC": [
            "      @font-face { font-family: 'Lantinghei SC'; font-weight: 400 800; src: local('FZLTXHK--GBK1-0'), local('Lantinghei SC Demibold'); }",
        ],
    }
    generic_fonts = {"serif", "sans-serif", "monospace", "system-ui", "cursive", "fantasy"}
    declared_fams: list[str] = []
    for font_stack in (head_font, sub_font):
        for part in font_stack.split(","):
            fam = part.strip().strip("'\"")
            if fam and fam.lower() not in generic_fonts and fam not in declared_fams:
                declared_fams.append(fam)
    ff_lines: list[str] = []
    for fam in declared_fams:
        if fam in local_font_rules:
            ff_lines.extend(local_font_rules[fam])
        else:
            ff_lines.append(f"      @font-face {{ font-family: '{fam}'; src: local('{fam}'); }}")
    font_face_css = "\n".join(ff_lines)
    comp_vars_attr = comp_vars.replace("'", "&#39;")

    return f"""<!doctype html>
<html
  lang="zh-CN"
  data-composition-variables='{comp_vars_attr}'
>
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width={w}, height={h}" />
    <title>{esc(cfg["brand"])} · {esc(cfg["product_name"])} ({esc(cfg.get("pack_id", "pack_01"))})</title>
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js"></script>
    <style>
{font_face_css}
      * {{ box-sizing: border-box; }}
      html, body {{
        margin: 0; padding: 0; width: 100%; height: 100%;
        background: var(--bgPrimary, {bg1});
        font-family: {head_font};
        -webkit-font-smoothing: antialiased;
      }}
      #root {{
        position: relative; width: 100%; height: 100%; overflow: hidden;
        background: var(--bgPrimary, {bg1});
      }}
      .clip {{ position: absolute; inset: 0; overflow: hidden; }}
      .overlay-pass {{ pointer-events: none; z-index: 20; }}
      .full-img, .full-video {{
        position: absolute; inset: 0; width: 100%; height: 100%;
        object-fit: cover; display: block;
      }}

      /* S1 subtle light reveal */
      #s1-flash {{
        position: absolute; inset: 0; background: {flash_tint}; pointer-events: none;
      }}

      /* Editorial top typography (S2-S5, safe-zone aware, no cheap pill chrome) */
      .editorial-top {{
        position: absolute;
        top: {top_safe + 12}px;
        left: {left_safe}px;
        right: {right_safe}px;
        display: flex; flex-direction: column; align-items: flex-start; gap: 8px;
        pointer-events: none;
      }}
      .editorial-on-light {{ color: var(--inkPrimary, {ink1}); }}
      .editorial-on-dark {{
        color: {ink_dark_bg};
        text-shadow: 0 4px 20px rgba(0, 0, 0, 0.42);
      }}
      .ed-eyebrow {{
        margin: 0; font-family: {sub_font}; font-size: 20px; font-weight: 600;
        letter-spacing: 0.24em; text-transform: uppercase; opacity: 0.84;
      }}
      .ed-title {{
        margin: 0; font-family: {head_font}; font-size: 52px; font-weight: 700;
        letter-spacing: 0.06em; line-height: 1.15;
      }}
      .ed-sub {{
        margin: 0; font-family: {sub_font}; font-size: 24px; font-weight: 500;
        letter-spacing: 0.08em; opacity: 0.9;
      }}

      /* S6A / S6B seamless 50/50 layered stage (NO harsh white divider line) */
      .s6-stage {{ background: {bg1}; }}
      .s6-base-wrap {{ position: absolute; inset: 0; z-index: 2; }}
      .s6-base-img {{
        position: absolute; left: 0; top: {s6_base_offset}px;
        width: {w}px; height: {h}px; object-fit: cover; display: block;
      }}
      .s6-upper-video {{
        position: absolute; left: 0; top: 0;
        width: {w}px; height: {s6_split_px + 64}px;
        object-fit: cover; object-position: center 25%;
        display: block; z-index: 8;
        -webkit-mask-image: linear-gradient(to bottom, #000 0%, #000 78%, transparent 100%);
        mask-image: linear-gradient(to bottom, #000 0%, #000 78%, transparent 100%);
      }}
      .s6-feather-mask {{
        position: absolute; left: 0; top: {max(0, s6_split_px - 90)}px;
        width: {w}px; height: 180px; z-index: 10; pointer-events: none;
        background: linear-gradient(180deg, transparent 0%, {bg1}55 48%, transparent 100%);
      }}
      .s6-fg-cutout {{
        position: absolute; left: 50%; bottom: {int(h * 0.14)}px;
        transform: translateX(-50%); max-height: {int(h * 0.62)}px; width: auto;
        z-index: 15; filter: drop-shadow(0 28px 36px rgba(0, 0, 0, 0.16));
      }}
      .s6-side-tag {{
        position: absolute; top: {s6_split_px + 34}px; right: {right_safe}px;
        z-index: 22; display: flex; flex-direction: column; align-items: flex-end; gap: 6px;
        padding-right: 14px; border-right: 3px solid {accent};
      }}
      .s6-tag-en {{
        font-family: {sub_font}; font-size: 16px; font-weight: 600;
        letter-spacing: 0.2em; text-transform: uppercase; color: {ink2};
      }}
      .s6-tag-zh {{
        font-family: {head_font}; font-size: 32px; font-weight: 700;
        letter-spacing: 0.12em; color: var(--inkPrimary, {ink1});
      }}

      /* S7 feathered 3-column counter-scroll + vertical motion-blur whip */
      #s7-grid {{
        position: absolute; inset: 0; display: flex; flex-direction: row;
        background: {bg1};
      }}
      .s7-col {{
        position: relative; width: {s7_col_w}px; height: {h}px; overflow: hidden;
        border-right: 1px solid rgba(255, 255, 255, 0.22);
      }}
      .s7-col:last-child {{ border-right: none; }}
      .s7-track {{
        position: absolute; top: 0; left: 0; width: {s7_col_w}px; height: {h * 3}px;
        display: flex; flex-direction: column;
      }}
      .s7-tile {{
        position: relative; width: {s7_col_w}px; height: {h}px; flex: 0 0 {h}px;
        background-size: {w}px {h}px; background-repeat: no-repeat;
        -webkit-mask-image: linear-gradient(to bottom, transparent 0%, #000 5%, #000 95%, transparent 100%);
        mask-image: linear-gradient(to bottom, transparent 0%, #000 5%, #000 95%, transparent 100%);
      }}
      .s7-l {{ background-image: url("{esc(s7["left_still"])}"); background-position: 92% 0; }}
      .s7-c {{ background-image: url("{esc(s7["center_still"])}"); background-position: 50% 0; }}
      .s7-r {{ background-image: url("{esc(s7["right_still"])}"); background-position: 8% 0; }}
      #s7-whip-flash {{
        position: absolute; inset: 0; background: {flash_tint};
        opacity: 0; pointer-events: none; z-index: 25;
      }}

      /* S8 Editorial Key Visual (safe-zone verified, never overlaps product cap) */
      #s8-scene {{ background: linear-gradient(180deg, {bg1} 0%, {bg2} 100%); }}
      #s8-kv-wrap {{ position: absolute; inset: 0; }}
      #s8-kv-img {{
        position: absolute; left: 0; top: {s8_img_offset}px;
        width: {w}px; height: {h}px; object-fit: cover; display: block;
      }}
      #s8-header {{
        position: absolute; top: {s8_header_top}px; left: {left_safe}px; right: {right_safe}px;
        display: flex; flex-direction: column; align-items: center; text-align: center; gap: 12px;
      }}
      #s8-title {{
        margin: 0; font-family: {head_font}; color: var(--inkPrimary, {ink1});
        font-size: 64px; font-weight: 700; letter-spacing: 0.1em; line-height: 1.15;
      }}
      #s8-sub {{
        margin: 0; font-family: {sub_font}; color: {ink2};
        font-size: 22px; font-weight: 600; letter-spacing: 0.24em; text-transform: uppercase;
      }}
      #s8-footer {{
        position: absolute; bottom: {s8_footer_bottom}px; left: {left_safe}px; right: {right_safe}px;
        display: flex; flex-direction: column; align-items: center; gap: 10px;
      }}
      #s8-rule {{ width: 72px; height: 2px; background: {accent}; opacity: 0.9; }}
      #s8-tagline {{
        margin: 0; font-family: {sub_font}; color: var(--inkPrimary, {ink1});
        font-size: 24px; font-weight: 600; letter-spacing: 0.14em; text-align: center;
      }}
    </style>
  </head>
  <body>
    <div
      id="root"
      data-composition-id="{esc(cfg["project_id"])}"
      data-start="0"
      data-width="{w}"
      data-height="{h}"
      data-duration="{dur:.3f}"
    >
      <!-- S1 ({s1_s:.2f}s - {s1_s + s1_d:.2f}s): Hook, ZERO text -->
      <section id="s1-scene" class="clip" data-start="{s1_s:.3f}" data-duration="{s1_d:.3f}" data-track-index="0" data-track-kind="graphics">
        <div id="s1-motion" class="clip">
          <img class="full-img" src="{esc(s1["still"])}" alt="S1 Hook" />
        </div>
        <div id="s1-flash"></div>
      </section>

      <!-- S2 ({s2_s:.2f}s - {s2_s + s2_d:.2f}s): Break-frame reveal with 7-frame linear wipe -->
      <section id="s2-scene" class="clip" data-start="{s2_s:.3f}" data-duration="{s2_d:.3f}" data-track-index="0" data-track-kind="graphics">
        <div id="s2-wipe" class="clip">
          <div id="s2-motion" class="clip">
            <img class="full-img" src="{esc(s2["still"])}" alt="S2 Break Frame" />
          </div>
          {s2_overlay}
        </div>
      </section>

      {dyn_video_markup("s3", s3, s3_s, s3_d)}
      {dyn_video_markup("s4", s4, s4_s, s4_d)}
      {dyn_video_markup("s5", s5, s5_s, s5_d)}

      {s6_panel_markup("s6a", s6a, s6a_s, s6a_d, 0, 2)}
      {s6_panel_markup("s6b", s6b, s6b_s, s6b_d, 3, 2)}

      <!-- S7 ({s7_s:.2f}s - {s7_s + s7_d:.2f}s): Feathered 3-column counter-scroll + 4-frame whip blur -->
      <section id="s7-scene" class="clip" data-start="{s7_s:.3f}" data-duration="{s7_d:.3f}" data-track-index="0" data-track-kind="graphics">
        <div id="s7-grid">
          <div class="s7-col"><div id="s7-track-l" class="s7-track"><div class="s7-tile s7-l"></div><div class="s7-tile s7-l"></div><div class="s7-tile s7-l"></div></div></div>
          <div class="s7-col"><div id="s7-track-c" class="s7-track"><div class="s7-tile s7-c"></div><div class="s7-tile s7-c"></div><div class="s7-tile s7-c"></div></div></div>
          <div class="s7-col"><div id="s7-track-r" class="s7-track"><div class="s7-tile s7-r"></div><div class="s7-tile s7-r"></div><div class="s7-tile s7-r"></div></div></div>
        </div>
        <div id="s7-whip-flash"></div>
      </section>

      <!-- S8 ({s8_s:.2f}s - {s8_s + s8_d:.2f}s): Editorial Key Visual lockup -->
      <section id="s8-scene" class="clip" data-start="{s8_s:.3f}" data-duration="{s8_d:.3f}" data-track-index="3" data-track-kind="graphics">
        <div id="s8-kv-wrap">
          <img id="s8-kv-img" src="{esc(s8["still"])}" alt="S8 Key Visual" />
        </div>
        <header id="s8-header">
          <h1 id="s8-title" data-var-text="headline">{esc(s8.get("headline", ""))}</h1>
          <p id="s8-sub" data-var-text="subhead">{esc(s8.get("subhead", ""))}</p>
        </header>
        {f'''<footer id="s8-footer">
          <div id="s8-rule"></div>
          <p id="s8-tagline" data-var-text="tagline">{esc(s8.get("tagline", ""))}</p>
        </footer>''' if (s8.get("tagline") or "").strip() else ''}
      </section>

      <!-- Beat-locked BGM -->
      <audio
        id="bgm"
        src="{esc(audio["bgm_src"])}"
        data-start="0"
        data-duration="{dur:.3f}"
        data-track-index="4"
        data-volume="{float(audio.get("bgm_volume", 0.62)):.2f}"
      ></audio>
    </div>

    <script>
      const tl = gsap.timeline({{ paused: true }});

      // S1: bright reveal + weightless floating push
      tl.fromTo("#s1-flash", {{ opacity: 0.85 }}, {{ opacity: 0, duration: 0.24, ease: "power2.out" }}, {s1_s:.3f});
      tl.fromTo("#s1-motion", {{ scale: 1.0, y: 14 }}, {{ scale: 1.07, y: -14, duration: {s1_d:.3f}, ease: "sine.inOut" }}, {s1_s:.3f});

      // S1 -> S2: 7-frame (0.28s) linear wipe reveal + settle
      tl.fromTo("#s2-wipe", {{ clipPath: "inset(0 100% 0 0)" }}, {{ clipPath: "inset(0 0% 0 0)", duration: 0.28, ease: "power2.out" }}, {s2_s:.3f});
      tl.fromTo("#s2-motion", {{ scale: 1.12 }}, {{ scale: 1.03, duration: 0.42, ease: "power3.out" }}, {s2_s:.3f});
      tl.to("#s2-motion", {{ scale: 1.06, duration: {max(0.2, s2_d - 0.42):.3f}, ease: "none" }}, {s2_s + 0.42:.3f});

      // S2-S5: 6-frame editorial typography slides
{chr(10).join(dyn_anim_lines)}

{s6_elevator_lines}

      // S7: 3-column counter-scroll + 4-frame motion-blur whip into S8
      tl.fromTo("#s7-track-l", {{ y: {-h * 2} }}, {{ y: {-h}, duration: {max(0.5, s7_whip_start - s7_s):.3f}, ease: "none" }}, {s7_s:.3f});
      tl.to("#s7-track-l", {{ y: -120, duration: {s7_whip_dur:.3f}, ease: "power4.in" }}, {s7_whip_start:.3f});

      tl.fromTo("#s7-track-c", {{ y: 0 }}, {{ y: {-h}, duration: {max(0.5, s7_whip_start - s7_s):.3f}, ease: "none" }}, {s7_s:.3f});
      tl.to("#s7-track-c", {{ y: {-h * 2 + 120}, duration: {s7_whip_dur:.3f}, ease: "power4.in" }}, {s7_whip_start:.3f});

      tl.fromTo("#s7-track-r", {{ y: {-h * 2} }}, {{ y: {-h}, duration: {max(0.5, s7_whip_start - s7_s):.3f}, ease: "none" }}, {s7_s:.3f});
      tl.to("#s7-track-r", {{ y: -120, duration: {s7_whip_dur:.3f}, ease: "power4.in" }}, {s7_whip_start:.3f});

      tl.fromTo("#s7-grid", {{ filter: "blur(0px)" }}, {{ filter: "blur(16px)", duration: 0.16, ease: "power3.in" }}, {s7_s + s7_d - 0.16:.3f});
      tl.fromTo("#s7-whip-flash", {{ opacity: 0 }}, {{ opacity: 0.78, duration: 0.14, ease: "power2.in" }}, {s7_s + s7_d - 0.14:.3f});

      // S8: decisive KV settle + editorial staggered lockup
      tl.fromTo("#s8-kv-wrap", {{ scale: 1.07 }}, {{ scale: 1.0, duration: 0.52, ease: "power3.out" }}, {s8_s:.3f});
      tl.to("#s8-kv-wrap", {{ scale: 1.02, duration: {max(0.5, s8_d - 0.52):.3f}, ease: "none" }}, {s8_s + 0.52:.3f});
      tl.fromTo("#s8-title", {{ y: 24, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.36, ease: "power3.out" }}, {s8_s + 0.14:.3f});
      tl.fromTo("#s8-sub", {{ y: 16, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.32, ease: "power3.out" }}, {s8_s + 0.28:.3f});
      if (document.querySelector("#s8-footer")) {{
        tl.fromTo("#s8-footer", {{ y: 18, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.34, ease: "power3.out" }}, {s8_s + 0.40:.3f});
      }}

      window.__timelines = window.__timelines || {{}};
      window.__timelines["{esc(cfg["project_id"])}"] = tl;
    </script>
  </body>
</html>
"""


def main() -> None:
    if len(sys.argv) != 3:
        print("Usage: python3 packs/pack_01/render_from_project.py <project.json> <output_index.html>", file=sys.stderr)
        sys.exit(1)
    proj_path = Path(sys.argv[1]).resolve()
    out_path = Path(sys.argv[2]).resolve()
    cfg = json.loads(proj_path.read_text(encoding="utf-8"))
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(render_html(cfg), encoding="utf-8")

    # Ensure relative assets symlink beside index.html when project assets/ exists
    assets_src = proj_path.parent / "assets"
    assets_link = out_path.parent / "assets"
    if assets_src.is_dir() and not assets_link.exists() and not assets_link.is_symlink():
        rel_target = os.path.relpath(assets_src, out_path.parent)
        try:
            assets_link.symlink_to(rel_target, target_is_directory=True)
            print(f"OK: linked assets -> {rel_target}")
        except OSError as exc:
            print(
                f"WARN: could not create symlink {assets_link} -> {rel_target} ({exc}); "
                f"please copy or link {assets_src} to {assets_link}",
                file=sys.stderr,
            )

    print(f"OK: generated data-driven composition -> {out_path} (project={cfg['project_id']}, pack={cfg.get('pack_id', 'pack_01')})")


if __name__ == "__main__":
    main()
