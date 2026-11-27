#!/usr/bin/env python3
"""
Generate visual verification sheets for html-editorial-blue-final:
1. compare/t2-vs-deep-blue.png : Original T2 (#2155CD) vs Deep Cobalt (#1644C4 / #0F35A3) on HTCE tables & Taoxichuan body/callout
2. compare/overview-8cases.png : All 8 cases (Cover + Representative Body/Table/Diagram) at 1440x900
"""
from __future__ import annotations

from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

OUT_DIR = Path(__file__).resolve().parent
THUMBS = OUT_DIR / "thumbs"
COMPARE = OUT_DIR / "compare"
OLD_T2_THUMBS = OUT_DIR.parent / "editorial-color-options-20261127" / "thumbs"

CASES_8 = [
    ("taoxichuan", "01 陶溪川", "工业遗存 · 4 节 · 7 图", "taoxichuan-ch1.png", "taoxichuan-body.png"),
    ("kendall", "02 肯德尔创新区", "创新街区 · 4 节 · 7 图", "kendall-ch1.png", "kendall-body.png"),
    ("htce", "03 埃因霍温高科技园区", "科创园区 · 5 节 · 7 图 · 55 单元格", "htce-ch1.png", "htce-body.png"),
    ("one-north", "04 新加坡纬壹科技城", "综合创新城 · 4 节 · 7 图", "one-north-ch1.png", "one-north-body.png"),
    ("caojing", "05 漕泾数字游民国际村", "乡村游民 · 3 节 · 5 图", "caojing-ch1.png", "caojing-body.png"),
    ("xinfeng", "06 张江新丰村", "林间科创村 · 3 节 · 3 图", "xinfeng-ch1.png", "xinfeng-body.png"),
    ("jianghai", "07 南桥江海村", "农宅盘活 · 3 节 · 3 图", "jianghai-ch1.png", "jianghai-body.png"),
    ("kunshan-chain", "08 昆山之链", "蓝绿链环 · 4 节 · 7 图", "kunshan-chain-ch1.png", "kunshan-chain-body.png"),
]


def load_font(size: int, bold: bool = False):
    p = "C:/Windows/Fonts/msyhbd.ttc" if bold else "C:/Windows/Fonts/msyh.ttc"
    try:
        return ImageFont.truetype(p, size)
    except Exception:
        return ImageFont.load_default()


def build_t2_vs_blue() -> Path:
    tw, th = 720, 450
    pad, gx, gy = 28, 22, 22
    lw = 230
    top_h = 112
    rows = [
        (
            "HTCE · 密集表格页\n表头底线/表头字/左竖条\n#2155CD → #1644C4",
            OLD_T2_THUMBS / "t2-cool-cobalt-htce-ch2.png",
            THUMBS / "htce-body.png",
        ),
        (
            "陶溪川 · 正文与结论\n章节线/结论框/强调字\n#1C49B5 → #0F35A3",
            OLD_T2_THUMBS / "t2-cool-cobalt-taoxichuan-ch3.png",
            THUMBS / "taoxichuan-body.png",
        ),
    ]
    w = pad * 2 + lw + 2 * tw + gx
    h = top_h + len(rows) * (th + gy) + pad
    canvas = Image.new("RGB", (w, h), "#F5F7FA")
    draw = ImageDraw.Draw(canvas)
    f_t = load_font(26, True)
    f_c = load_font(19, True)
    f_r = load_font(16, True)

    draw.rectangle((0, 0, w, 62), fill="#111827")
    draw.text((pad, 15), "改色核验对照：原 T2 清亮钴蓝（#2155CD） vs 最终加深钴蓝（#1644C4 / #0F35A3）", font=f_t, fill="#FFFFFF")

    cols = [
        ("原 T2 · 清亮钴蓝（#2155CD / #1C49B5）", "#2155CD"),
        ("最终版 · 深邃钴蓝（#1644C4 / #0F35A3）", "#1644C4"),
    ]
    for ci, (cname, col) in enumerate(cols):
        x = pad + lw + ci * (tw + gx)
        draw.rectangle((x, 72, x + tw, 102), fill=col)
        draw.text((x + 16, 76), cname, font=f_c, fill="#FFFFFF")

    for ri, (rlbl, old_p, new_p) in enumerate(rows):
        y = top_h + ri * (th + gy)
        draw.rectangle((pad, y, pad + lw - 14, y + th), fill="#E8EFFB", outline="#C4D6F6")
        draw.multiline_text((pad + 14, y + th // 2 - 36), rlbl, font=f_r, fill="#0E2B7A", spacing=8)
        for ci, p in enumerate((old_p, new_p)):
            x = pad + lw + ci * (tw + gx)
            with Image.open(p) as im:
                thumb = im.convert("RGB").resize((tw, th), Image.Resampling.LANCZOS)
            canvas.paste(thumb, (x, y))
            draw.rectangle((x, y, x + tw - 1, y + th - 1), outline="#B8C8E6")

    out = COMPARE / "t2-vs-deep-blue.png"
    canvas.save(out, optimize=True)
    print(f"Saved {out} ({w}x{h})")
    return out


def build_overview_8cases() -> Path:
    tw, th = 430, 269
    pad, gx, gy = 24, 16, 18
    header_h = 74
    card_top = 42
    # 4 rows x 2 cases per row; each case shows [Cover | Body/Table] side by side
    case_w = tw * 2 + 10
    case_h = card_top + th + 12
    w = pad * 2 + case_w * 2 + gx * 2
    h = header_h + 4 * case_h + 3 * gy + pad * 2

    canvas = Image.new("RGB", (w, h), "#F5F7FA")
    draw = ImageDraw.Draw(canvas)
    f_t = load_font(26, True)
    f_sub = load_font(15, False)
    f_name = load_font(18, True)
    f_meta = load_font(13, False)

    draw.rectangle((0, 0, w, header_h), fill="#111827")
    draw.rectangle((0, header_h - 4, w, header_h), fill="#1644C4")
    draw.text((pad, 14), "HYL 城乡案例库 · 方案四最终蓝版（#1644C4 / #0F35A3）八案真实渲染总览", font=f_t, fill="#FFFFFF")
    draw.text((pad, 46), "每案左为 1440×900 封面（中性暗幕不染照片），右为代表正文/表格/导览图实测截屏 · 全八案 46 图内嵌 · 零绿色残留", font=f_sub, fill="#82B3FF")

    for idx, (cid, cname, cmeta, f_cov, f_body) in enumerate(CASES_8):
        row, col = divmod(idx, 2)
        x0 = pad + col * (case_w + gx * 2)
        y0 = header_h + pad + row * (case_h + gy)
        draw.rectangle((x0, y0, x0 + case_w, y0 + case_h), fill="#FFFFFF", outline="#D6DFEE")
        draw.rectangle((x0, y0, x0 + case_w, y0 + 4), fill="#1644C4")
        draw.text((x0 + 12, y0 + 10), cname, font=f_name, fill="#111827")
        draw.text((x0 + 250, y0 + 14), cmeta, font=f_meta, fill="#0F35A3")

        for ci, fname in enumerate((f_cov, f_body)):
            px = x0 + 4 + ci * (tw + 2)
            py = y0 + card_top
            with Image.open(THUMBS / fname) as im:
                thumb = im.convert("RGB").resize((tw - 4, th), Image.Resampling.LANCZOS)
            canvas.paste(thumb, (px, py))
            draw.rectangle((px, py, px + tw - 5, py + th - 1), outline="#CBD6EA")

    out = COMPARE / "overview-8cases.png"
    canvas.save(out, optimize=True)
    print(f"Saved {out} ({w}x{h})")
    return out


def main() -> int:
    COMPARE.mkdir(parents=True, exist_ok=True)
    build_t2_vs_blue()
    build_overview_8cases()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
