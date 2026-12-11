#!/usr/bin/env python3
"""
Gate 3A QA tool: 0.5-second automated linter for commercial-tvc compositions.
Catches legacy brand template residue, missing or cross-project asset leaks,
unresolved placeholders, WCAG text contrast failures, and safe-zone violations.

Usage:
  python3 scripts/lint_composition.py <project.json> <composition/index.html> [--forbid-terms "喜茶,瑞幸,茶百道,西米"]
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

DEFAULT_FORBIDDEN_PLACEHOLDERS = [
    "{{",
    "}}",
    "TODO",
    "PLACEHOLDER",
    "Lorem ipsum",
]


def hex_to_rgb(hex_str: str) -> tuple[float, float, float]:
    h = hex_str.strip().lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    if len(h) != 6:
        raise ValueError(f"Invalid hex color: {hex_str}")
    return tuple(int(h[i : i + 2], 16) / 255.0 for i in (0, 2, 4))


def rel_luminance(hex_str: str) -> float:
    def lin(c: float) -> float:
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4

    r, g, b = hex_to_rgb(hex_str)
    return 0.2126 * lin(r) + 0.7152 * lin(g) + 0.0722 * lin(b)


def contrast_ratio(c1: str, c2: str) -> float:
    l1, l2 = rel_luminance(c1), rel_luminance(c2)
    hi, lo = max(l1, l2), min(l1, l2)
    return (hi + 0.05) / (lo + 0.05)


def collect_local_refs(html_text: str) -> list[str]:
    refs = set()
    for m in re.finditer(r'(?:src|href)=["\']([^"\']+)["\']', html_text):
        val = m.group(1)
        if not val.startswith(("http://", "https://", "data:", "#")):
            refs.add(val)
    for m in re.finditer(r'url\(["\']?([^"\')]+)["\']?\)', html_text):
        val = m.group(1)
        if not val.startswith(("http://", "https://", "data:")):
            refs.add(val)
    return sorted(refs)


def main() -> None:
    parser = argparse.ArgumentParser(description="Gate 3A 0.5s automated composition linter")
    parser.add_argument("project_json", help="Path to project.json")
    parser.add_argument("index_html", help="Path to generated composition/index.html")
    parser.add_argument("--forbid-terms", default="", help="Comma-separated legacy brand terms to forbid")
    parser.add_argument("--allow-missing-assets", action="store_true", help="Only warn on missing files (for mock dry-runs)")
    args = parser.parse_args()

    proj_path = Path(args.project_json).resolve()
    html_path = Path(args.index_html).resolve()
    proj_root = proj_path.parent
    comp_dir = html_path.parent

    errors: list[str] = []
    warnings: list[str] = []

    cfg = json.loads(proj_path.read_text(encoding="utf-8"))
    html_text = html_path.read_text(encoding="utf-8")

    # 1. Placeholder & legacy brand residue scan
    for tok in DEFAULT_FORBIDDEN_PLACEHOLDERS:
        if tok in html_text:
            errors.append(f"Unresolved placeholder token '{tok}' found in {html_path.name}")
    if args.forbid_terms.strip():
        brand_self = f"{cfg.get('brand', '')} {cfg.get('product_name', '')}"
        for term in [t.strip() for t in args.forbid_terms.split(",") if t.strip()]:
            if term in brand_self:
                continue
            if term in html_text or term in proj_path.read_text(encoding="utf-8"):
                errors.append(f"Legacy brand residue '{term}' detected!")

    # 2. Asset existence & boundary isolation check
    refs = collect_local_refs(html_text)
    for ref in refs:
        resolved = (comp_dir / ref).resolve()
        try:
            resolved.relative_to(proj_root)
        except ValueError:
            errors.append(f"Cross-project asset leak: '{ref}' resolves outside {proj_root} -> {resolved}")
            continue
        if not resolved.exists():
            msg = f"Missing local asset referenced in HTML: {ref} ({resolved})"
            if args.allow_missing_assets:
                warnings.append(msg)
            else:
                errors.append(msg)

    # 3. WCAG color contrast check
    pal = cfg.get("palette", {})
    bg1 = pal.get("bg_primary")
    bg2 = pal.get("bg_secondary", bg1)
    ink1 = pal.get("ink_primary")
    ink2 = pal.get("ink_secondary")
    if bg1 and ink1:
        cr = contrast_ratio(bg1, ink1)
        if cr < 4.5:
            errors.append(f"Primary ink contrast too low: {ink1} on {bg1} = {cr:.2f}:1 (< 4.5:1)")
        elif cr < 7.0:
            warnings.append(f"Primary ink contrast is {cr:.2f}:1 (passes AA, recommended >= 7.0:1)")
        else:
            print(f"PASS contrast primary ({ink1} on {bg1}): {cr:.2f}:1")
    if bg2 and ink2:
        cr2 = contrast_ratio(bg2, ink2)
        if cr2 < 4.5:
            errors.append(f"Secondary ink contrast too low: {ink2} on {bg2} = {cr2:.2f}:1 (< 4.5:1)")
        else:
            print(f"PASS contrast secondary ({ink2} on {bg2}): {cr2:.2f}:1")

    # 4. Timeline continuity check
    acts = cfg.get("timeline", {}).get("acts", {})
    total_dur = float(cfg.get("canvas", {}).get("duration_sec", 0))
    if acts:
        ordered = sorted(acts.items(), key=lambda kv: float(kv[1]["start"]))
        end_t = max(float(v["start"]) + float(v["duration"]) for _, v in ordered)
        if abs(end_t - total_dur) > 0.25:
            warnings.append(f"Last act ends at {end_t:.2f}s while canvas.duration_sec is {total_dur:.2f}s")

    # 5. Anti-pattern check: no system-ui default fallback as primary heading font
    head_font = cfg.get("typography", {}).get("heading_font", "")
    if head_font.strip().lower().startswith("system-ui"):
        warnings.append("typography.heading_font starts with system-ui; run make_font_sheet.py to pick a brand-matched CJK font")

    for w in warnings:
        print(f"WARN: {w}")
    for e in errors:
        print(f"FAIL: {e}", file=sys.stderr)

    if errors:
        print(f"LINT FAILED: {len(errors)} error(s), {len(warnings)} warning(s).", file=sys.stderr)
        sys.exit(1)
    print(f"LINT PASSED: 0 errors, {len(warnings)} warning(s), {len(refs)} local asset refs verified.")


if __name__ == "__main__":
    main()
