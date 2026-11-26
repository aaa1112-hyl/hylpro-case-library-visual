#!/usr/bin/env python3
"""Stitch all 30 real Chromium-rendered slides across all 8 cases into overview-all-cases.png."""
from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

OUT_DIR = Path(__file__).resolve().parent
THUMBS_DIR = OUT_DIR / "thumbs"


def load_font(size: int, bold: bool = False):
    font_path = "C:/Windows/Fonts/msyhbd.ttc" if bold else "C:/Windows/Fonts/msyh.ttc"
    try:
        return ImageFont.truetype(font_path, size)
    except Exception:
        return ImageFont.load_default()


def main() -> int:
    manifest = json.loads((OUT_DIR / "manifest.json").read_text(encoding="utf-8"))
    items = []
    for c in manifest["cases"]:
        for p in c["pages"]:
            items.append((c["id"], c["name"], p["page"], c["page_count"], p["title"]))

    tw, th = 420, 236
    pad, gap_x, gap_y = 24, 14, 30
    cols = 5
    rows = math.ceil(len(items) / cols)
    top_h = 74
    total_w = pad * 2 + cols * tw + (cols - 1) * gap_x
    total_h = top_h + rows * (th + gap_y) + pad

    canvas = Image.new("RGB", (total_w, total_h), "#F3F1EC")
    draw = ImageDraw.Draw(canvas)
    f_title = load_font(26, bold=True)
    f_cap = load_font(14, bold=True)

    draw.rectangle((0, 0, total_w, 58), fill="#1C2B26")
    draw.text((pad, 14), f"HYL 城乡案例库 · 方案 D 编辑式案例档案 · 八案全 {len(items)} 页真实渲染总览", font=f_title, fill="#FFFFFF")

    for idx, (cid, cname, p, pcount, ptitle) in enumerate(items):
        r, c = divmod(idx, cols)
        x = pad + c * (tw + gap_x)
        y = top_h + r * (th + gap_y)
        img_path = THUMBS_DIR / f"{cid}-p{p}.png"
        with Image.open(img_path) as im:
            thumb = im.convert("RGB").resize((tw, th), Image.Resampling.LANCZOS)
        canvas.paste(thumb, (x, y))
        draw.rectangle((x, y, x + tw - 1, y + th - 1), outline="#B8C2BD")
        draw.text((x + 4, y + th + 4), f"{cname} · P{p:02d}/{pcount:02d} {ptitle[:12]}", font=f_cap, fill="#17211E")

    out_path = OUT_DIR / "overview-all-cases.png"
    canvas.save(out_path, optimize=True)
    print(f"Saved {out_path} ({total_w}x{total_h}, {len(items)} slides)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
