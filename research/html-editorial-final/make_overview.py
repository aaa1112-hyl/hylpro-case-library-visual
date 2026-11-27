#!/usr/bin/env python3
"""Stitch real Chromium screenshots of all 8 cases (cover + key inner chapter) into overview-8cases.png."""
from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

OUT_DIR = Path(__file__).resolve().parent
THUMBS = OUT_DIR / "thumbs"


def load_font(size: int, bold: bool = False):
    p = "C:/Windows/Fonts/msyhbd.ttc" if bold else "C:/Windows/Fonts/msyh.ttc"
    try:
        return ImageFont.truetype(p, size)
    except Exception:
        return ImageFont.load_default()


def main() -> int:
    manifest = json.loads((OUT_DIR / "manifest.json").read_text(encoding="utf-8"))
    cases = manifest["cases"]

    # 8 cases x 2 shots (cover ch1 + key body/table ch2) = 16 tiles in 4x4 grid
    tw, th = 460, 288
    pad, gx, gy = 24, 16, 30
    cols, rows = 4, 4
    top_h = 76
    w = pad * 2 + cols * tw + (cols - 1) * gx
    h = top_h + rows * (th + gy) + pad

    canvas = Image.new("RGB", (w, h), "#F4F6F4")
    draw = ImageDraw.Draw(canvas)
    f_t = load_font(26, True)
    f_c = load_font(14, True)

    draw.rectangle((0, 0, w, 58), fill="#14221B")
    draw.text((pad, 13), "HYL 城乡案例库 · 方案四「沉浸式数字特刊长卷」八案封面与核心正文/表格总览（1440×900 实测）", font=f_t, fill="#FFFFFF")

    tiles = []
    for c in cases:
        tiles.append((f"{c['id']}-ch1.png", f"{c['name']} · 封面开篇（{c['chapter_count']}节）"))
        tiles.append((f"{c['id']}-ch2.png", f"{c['name']} · 正文/表格章节"))

    for idx, (fname, label) in enumerate(tiles):
        r, col = divmod(idx, cols)
        x = pad + col * (tw + gx)
        y = top_h + r * (th + gy)
        with Image.open(THUMBS / fname) as im:
            thumb = im.convert("RGB").resize((tw, th), Image.Resampling.LANCZOS)
        canvas.paste(thumb, (x, y))
        draw.rectangle((x, y, x + tw - 1, y + th - 1), outline="#B9C8BF")
        draw.text((x + 4, y + th + 4), label, font=f_c, fill="#14221B")

    out = OUT_DIR / "overview-8cases.png"
    canvas.save(out, optimize=True)
    print(f"Saved {out} ({w}x{h})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
