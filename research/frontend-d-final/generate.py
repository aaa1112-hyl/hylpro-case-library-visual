#!/usr/bin/env python3
"""
HYL 城乡案例库 · 方案 D 编辑式案例档案正式版生成器 (research/frontend-d-final/generate.py)
- 仅使用 Python 3 标准库
- 读取 research/case-copy-draft.json、research/source-cases.json、research/selected-assets.json
- 输出：
  - research/frontend-d-final/pages/<id>.html (全部八案完整分页 HTML，1600×900，原生可编辑 PPT 契约)
  - research/frontend-d-final/manifest.json (八案路径、页数、每页映射与完整来源/图注/许可/AI 元数据)
  - research/frontend-d-final/index.html (八案总览与真实缩略图预览入口)
"""
from __future__ import annotations

import html
import json
import re
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
RESEARCH_DIR = ROOT / "research"
OUT_DIR = Path(__file__).resolve().parent
PAGES_DIR = OUT_DIR / "pages"

CASE_ORDER = [
    "taoxichuan",
    "kendall",
    "htce",
    "one-north",
    "caojing",
    "xinfeng",
    "jianghai",
    "kunshan-chain",
]

DIAGRAM_KINDS = {"研究图解", "规划图", "规划示意图", "规划示意", "导览图"}


def esc(text: str) -> str:
    return html.escape(str(text), quote=True)


def highlight(text: str, emphasis: list[str] | None = None) -> str:
    if not emphasis:
        return esc(text)
    res = esc(text)
    for phrase in sorted(set(emphasis), key=len, reverse=True):
        if not phrase:
            continue
        ep = esc(phrase)
        parts = re.split(r"(<[^>]+>)", res)
        for i in range(0, len(parts), 2):
            if ep in parts[i]:
                parts[i] = parts[i].replace(ep, f'<strong class="d-em">{ep}</strong>')
        res = "".join(parts)
    return res


def load_data() -> tuple[dict[str, Any], dict[str, Any], dict[str, Any]]:
    draft_list = json.loads((RESEARCH_DIR / "case-copy-draft.json").read_text(encoding="utf-8"))
    source_list = json.loads((RESEARCH_DIR / "source-cases.json").read_text(encoding="utf-8"))
    selected = json.loads((RESEARCH_DIR / "selected-assets.json").read_text(encoding="utf-8"))
    return {c["id"]: c for c in draft_list}, {c["id"]: c for c in source_list}, selected


def build_gallery(cid: str, src_case: dict[str, Any], selected: dict[str, Any]) -> tuple[list[dict[str, Any]], dict[int, dict[str, Any]]]:
    file_meta = {f["asset"]: f for f in selected.get("files", [])}
    ordered, by_fig = [], {}
    for fig_i in selected["selection"][cid]:
        g = dict(src_case["gallery"][fig_i - 1])
        fm = file_meta.get(g["asset"], {})
        g["fig_index"] = fig_i
        g["rel_src"] = "../../../" + g["asset"]
        g["generated"] = bool(fm.get("generated", False))
        g["ai_label"] = "AI生成" if g["generated"] else "非AI生成"
        ordered.append(g)
        by_fig[fig_i] = g
    return ordered, by_fig


def shape(cls: str, shape_type: str = "rect", style: str = "") -> str:
    st = f' style="{style}"' if style else ""
    return f'<div class="shape-bg {cls}" data-ppt="shape" data-shape="{shape_type}"{st}></div>'


def rule(cls: str, style: str = "") -> str:
    st = f' style="{style}"' if style else ""
    return f'<div class="{cls}" data-ppt="shape" data-shape="line"{st}></div>'


def attr_string(fig: dict[str, Any]) -> str:
    credit = fig.get("credit", "")
    lic = fig.get("license", "")
    origin = fig.get("originLabel", "")
    parts = []
    if credit and credit != "原文未注明摄影者或制图者":
        parts.append(f"作者：{credit}")
    if lic and not lic.startswith("原文未注明"):
        parts.append(f"许可：{lic}")
    if not parts and origin:
        parts.append(f"来源：{origin}")
    parts.append(fig.get("ai_label", "非AI生成"))
    return " · ".join(parts)


def d_fig(fig: dict[str, Any], w: int, h: int, fit: str | None = None, compact: bool = False) -> str:
    kind = fig.get("kind", "")
    if fit is None:
        fit = "contain" if kind in DIAGRAM_KINDS else "cover"
    img_cls = "fig-img-contain" if fit == "contain" else "fig-img"
    frame = (
        f'<div class="box" style="width:{w}px;height:{h}px;">'
        f'{shape("d-bg-stone") if fit == "contain" else ""}'
        f'<img class="{img_cls}" data-ppt="image" src="{esc(fig["rel_src"])}" alt="{esc(fig.get("caption",""))}" '
        f'data-asset="{esc(fig["asset"])}" data-fig="{fig["fig_index"]}" data-kind="{esc(kind)}" '
        f'data-origin="{esc(fig.get("originLabel",""))}" data-credit="{esc(fig.get("credit",""))}" '
        f'data-license="{esc(fig.get("license",""))}" data-ai="{"true" if fig.get("generated") else "false"}" '
        f'style="width:{w}px;height:{h}px;object-fit:{fit};object-position:center;" />'
        f'</div>'
    )
    cap_fs = "12px" if compact else "13px"
    meta_html = (
        f'<div style="display:flex;flex-direction:column;gap:2px;">'
        f'<div class="fig-row">'
        f'<div class="fig-cap" data-ppt="text" style="font-size:{cap_fs};">{esc(fig.get("caption",""))}</div>'
        f'<div class="fig-kind" data-ppt="text" style="font-size:11px;">[{esc(kind)}]</div>'
        f'</div>'
        f'<div class="fig-cred" data-ppt="text" style="font-size:11px;">{esc(attr_string(fig))}</div>'
        f'</div>'
    )
    return f'<div class="fig" style="width:{w}px;">{frame}{meta_html}</div>'


def d_table(rows: list[list[str]], cols: str, font_size: int = 15, pad: str = "5px 8px", has_header: bool = True) -> str:
    cells = []
    for r_idx, row in enumerate(rows):
        is_head = has_header and r_idx == 0
        for c_idx, val in enumerate(row):
            if is_head:
                bg = shape("d-bg-rail")
                st = f"font-size:{font_size}px;font-weight:700;line-height:1.25;color:#FFFFFF;"
            else:
                bg = shape("d-bg-white-border" if r_idx % 2 == 1 else "d-bg-stone")
                fw = "700" if c_idx == 0 else "400"
                col = "#24634D" if c_idx == 0 else "#17211E"
                st = f"font-size:{font_size}px;font-weight:{fw};line-height:1.28;color:{col};"
            cells.append(
                f'<div class="ppt-cell box" style="padding:{pad};">{bg}'
                f'<div data-ppt="text" style="{st}">{esc(val)}</div>'
                f'</div>'
            )
    return f'<div class="ppt-table" style="grid-template-columns:{cols};">{"".join(cells)}</div>'


def d_sidebar(
    src: dict[str, Any],
    draft: dict[str, Any],
    page_num: int,
    chapters: list[str],
    width: int = 265,
    show_facts: bool = False,
) -> str:
    toc_items = []
    for idx, title in enumerate(chapters, 1):
        active = idx == page_num
        bg_cls = "d-bg-rail-active" if active else "d-bg-rail-card"
        num_col = "#FFFFFF" if active else "#8AC4AD"
        txt_col = "#FFFFFF" if active else "#C3D3CD"
        toc_items.append(
            f'<div class="box" style="padding:8px 10px;display:flex;gap:8px;align-items:baseline;">'
            f'{shape(bg_cls)}'
            f'<div data-ppt="text" style="font-family:var(--font-en);font-size:12px;font-weight:700;color:{num_col};flex:0 0 20px;">0{idx}</div>'
            f'<div data-ppt="text" style="font-size:13px;font-weight:{"700" if active else "400"};color:{txt_col};line-height:1.25;">{esc(title)}</div>'
            f'</div>'
        )
    tags_html = "".join(
        f'<div class="box" style="padding:3px 8px;">{shape("d-bg-rail-card")}'
        f'<div data-ppt="text" style="font-size:12px;color:#D3E0DB;">{esc(t)}</div></div>'
        for t in draft["tags"]
    )
    extra_block = ""
    if show_facts:
        extra_block = (
            '<div style="display:flex;flex-direction:column;gap:5px;">'
            '<div class="d-rail-kicker" data-ppt="text">CASE LEDGER · 档案参数</div>'
            + "".join(
                f'<div style="display:flex;flex-direction:column;gap:1px;">'
                f'<div data-ppt="text" style="font-size:11px;color:#8AC4AD;">{esc(k)}</div>'
                f'<div data-ppt="text" style="font-size:13px;font-weight:700;color:#FFFFFF;line-height:1.22;">{esc(v)}</div>'
                f'</div>'
                for k, v in src["facts"]
            )
            + '</div>'
        )

    return f"""
    <aside class="box" style="width:{width}px;height:900px;padding:24px 20px 18px;display:flex;flex-direction:column;justify-content:space-between;flex:0 0 {width}px;">
      {shape("d-bg-rail")}
      <div style="display:flex;flex-direction:column;gap:13px;">
        <div style="display:flex;flex-direction:column;gap:4px;">
          <div class="d-rail-kicker" data-ppt="text">CASE ARCHIVE · {esc(src["id"].upper())}</div>
          <div class="d-rail-title" data-ppt="text">{esc(src["name"])}</div>
          <div class="d-rail-text" data-ppt="text" style="font-size:12px;color:#A7BDB5;">{esc(src["category"])} / {esc(src["theme"])} · {esc(src["location"])}</div>
        </div>
        {rule("d-rule-rail")}
        <div style="display:flex;flex-direction:column;gap:5px;">
          <div class="d-rail-kicker" data-ppt="text">CONTENTS · 页码目录</div>
          {"".join(toc_items)}
        </div>
        {extra_block}
        {rule("d-rule-rail")}
        <div style="display:flex;flex-direction:column;gap:5px;">
          <div class="d-rail-kicker" data-ppt="text">INDEX TAGS</div>
          <div style="display:flex;flex-wrap:wrap;gap:5px;">{tags_html}</div>
        </div>
      </div>
      <div style="display:flex;flex-direction:column;gap:3px;">
        {rule("d-rule-rail")}
        <div data-ppt="text" style="font-size:11px;color:#8EA59D;padding-top:4px;">HYL 城乡案例库 · 编辑式案例档案</div>
        <div data-ppt="text" style="font-size:11px;color:#8EA59D;">更新 {esc(src.get("updated",""))} · 页 {page_num:02d}/{len(chapters):02d}</div>
      </div>
    </aside>
    """


def d_main_header(title: str, page_num: int, total: int) -> str:
    return f"""
    <div style="display:flex;flex-direction:column;gap:8px;margin-bottom:14px;flex:0 0 auto;">
      <div style="display:flex;justify-content:space-between;align-items:baseline;">
        <div class="d-h2" data-ppt="text">{esc(title)}</div>
        <div data-ppt="text" style="font-family:var(--font-en);font-size:14px;font-weight:700;color:#24634D;">DOSSIER PAGE {page_num:02d} / {total:02d}</div>
      </div>
      {rule("d-rule-accent")}
    </div>
    """


def d_main_footer() -> str:
    return f"""
    <div style="display:flex;flex-direction:column;gap:5px;margin-top:auto;padding-top:8px;flex:0 0 auto;">
      {rule("d-rule")}
      <div style="display:flex;justify-content:space-between;font-size:12px;color:#6C7974;">
        <div data-ppt="text">HYL 城乡案例库 · 编辑式案例档案（方案 D 正式版）</div>
        <div data-ppt="text">完整文献来源与图注许可详见附加资料 / PPT 备注</div>
      </div>
    </div>
    """


def d_tag_card(code: str, td: dict[str, Any], bg_cls: str = "d-bg-white-border", body_cls: str = "d-body-22", pad: str = "15px 16px") -> str:
    return (
        f'<div class="box" style="padding:{pad};display:flex;flex-direction:column;gap:7px;">'
        f'{shape(bg_cls)}'
        f'<div style="display:flex;align-items:center;gap:8px;">'
        f'<div class="box" style="padding:2px 7px;">{shape("d-bg-accent")}<div data-ppt="text" style="font-family:var(--font-en);font-size:12px;font-weight:700;color:#FFFFFF;">{esc(code)}</div></div>'
        f'<div style="font-size:21px;font-weight:700;color:#17211E;" data-ppt="text">{esc(td["label"])}</div></div>'
        f'{rule("d-rule")}'
        f'<div class="{body_cls}" data-ppt="text" style="line-height:1.38;">{highlight(td["text"], td.get("emphasis"))}</div>'
        f'</div>'
    )


def d_cover(
    src: dict[str, Any],
    draft: dict[str, Any],
    hero: dict[str, Any],
    chapters: list[str],
    keywords: list[str] | None = None,
) -> tuple[str, dict[str, Any]]:
    p0 = draft["paragraphs"][0]
    p0_emp = (draft.get("paragraph_emphasis") or [[]])[0] if draft.get("paragraph_emphasis") else None
    kw_html = ""
    if keywords:
        kw_html = (
            '<div style="display:flex;align-items:center;gap:8px;">'
            '<div data-ppt="text" style="font-size:13px;font-weight:700;color:#24634D;">关键词</div>'
            + "".join(
                f'<div class="box" style="padding:3px 9px;">{shape("d-bg-accent-soft")}'
                f'<div data-ppt="text" style="font-size:13px;font-weight:700;color:#24634D;">{esc(k)}</div></div>'
                for k in keywords
            ) + '</div>'
        )
    # Slightly reduce hero height when cover has extra keywords or longer p0
    hero_h = 405 if (keywords or len(p0["text"]) > 135) else 420
    slide = f"""
    <section class="slide" data-page="1" data-layout="d-cover">
      {d_sidebar(src, draft, 1, chapters, width=320, show_facts=True)}
      <div style="width:1280px;height:900px;padding:26px 40px 18px;display:flex;flex-direction:column;">
        <div style="display:flex;flex-direction:column;gap:7px;margin-bottom:12px;">
          <div style="display:flex;justify-content:space-between;align-items:baseline;">
            <div data-ppt="text" style="font-family:var(--font-en);font-size:13px;font-weight:700;color:#24634D;letter-spacing:0.1em;">{esc(src["en"])}</div>
            <div data-ppt="text" style="font-family:var(--font-en);font-size:14px;font-weight:700;color:#17211E;">01 / {len(chapters):02d}</div>
          </div>
          {rule("d-rule-accent")}
          <div style="display:flex;align-items:baseline;gap:16px;">
            <div class="d-display" data-ppt="text">{esc(src["name"])}</div>
            <div class="d-sub" data-ppt="text">{esc(src["title"])}</div>
          </div>
          <div style="font-size:21px;color:#485651;line-height:1.35;" data-ppt="text">{esc(src["summary"])}</div>
          {kw_html}
        </div>
        {d_fig(hero, 1200, hero_h, fit="cover")}
        <div class="box" style="margin-top:12px;padding:13px 18px;display:flex;gap:14px;align-items:stretch;">
          {shape("d-bg-stone")}
          <div class="d-vaccent" data-ppt="shape" data-shape="rect"></div>
          <div style="display:flex;flex-direction:column;gap:5px;">
            <div style="font-size:19px;font-weight:700;color:#24634D;" data-ppt="text">01 {esc(p0["heading"])}</div>
            <div class="d-body" data-ppt="text" style="line-height:1.36;">{highlight(p0["text"], p0_emp)}</div>
          </div>
        </div>
        {d_main_footer()}
      </div>
    </section>
    """
    return slide, {"page": 1, "title": chapters[0], "paragraphs": [p0["heading"]], "tag_details": [], "images": [hero["asset"]]}


# ============================================================================
# 1. TAOXICHUAN (4 pages, 7 images — portrait fig-6)
# ============================================================================
def build_taoxichuan(src: dict[str, Any], draft: dict[str, Any], figs: dict[int, dict[str, Any]]):
    chapters = ["案例总览与基本档案", "工业遗产与创作者孵化", "文化叙事与要素档案（上）", "运营安居与要素档案（下）"]
    paras, tds = draft["paragraphs"], draft["tag_details"]
    s1, m1 = d_cover(src, draft, figs[3], chapters)

    s2 = f"""
    <section class="slide" data-page="2" data-layout="d-taoxichuan-p2">
      {d_sidebar(src, draft, 2, chapters, width=265)}
      <div style="width:1335px;height:900px;padding:24px 38px 18px;display:flex;flex-direction:column;">
        {d_main_header(chapters[1], 2, 4)}
        <div style="display:grid;grid-template-columns:835px 404px;gap:20px;flex:1 1 auto;align-items:start;">
          <div style="display:flex;flex-direction:column;gap:14px;">
            <div class="box" style="padding:15px 18px;display:flex;flex-direction:column;gap:6px;">
              {shape("d-bg-stone")}
              <div style="font-size:21px;font-weight:700;color:#24634D;" data-ppt="text">02 {esc(paras[1]["heading"])}</div>
              <div class="d-body" data-ppt="text" style="line-height:1.38;">{esc(paras[1]["text"])}</div>
            </div>
            <div class="box" style="padding:15px 18px;display:flex;flex-direction:column;gap:6px;">
              {shape("d-bg-white-border")}
              <div style="font-size:21px;font-weight:700;color:#24634D;" data-ppt="text">03 {esc(paras[2]["heading"])}</div>
              <div class="d-body" data-ppt="text" style="line-height:1.38;">{esc(paras[2]["text"])}</div>
            </div>
            <div style="display:grid;grid-template-columns:410px 410px;gap:15px;">
              {d_fig(figs[2], 410, 210, fit="cover", compact=True)}
              {d_fig(figs[4], 410, 210, fit="cover", compact=True)}
            </div>
          </div>
          {d_fig(figs[6], 404, 685, fit="cover")}
        </div>
        {d_main_footer()}
      </div>
    </section>
    """

    s3 = f"""
    <section class="slide" data-page="3" data-layout="d-standard-p3">
      {d_sidebar(src, draft, 3, chapters, width=265)}
      <div style="width:1335px;height:900px;padding:24px 38px 18px;display:flex;flex-direction:column;">
        {d_main_header(chapters[2], 3, 4)}
        <div style="display:flex;flex-direction:column;gap:16px;flex:1 1 auto;">
          <div style="display:grid;grid-template-columns:510px 365px 352px;gap:16px;align-items:start;">
            <div class="box" style="padding:16px 18px;display:flex;flex-direction:column;gap:8px;">
              {shape("d-bg-accent-soft")}
              <div style="font-size:21px;font-weight:700;color:#24634D;" data-ppt="text">04 {esc(paras[3]["heading"])}</div>
              <div class="d-body-22" data-ppt="text" style="line-height:1.38;">{esc(paras[3]["text"])}</div>
            </div>
            {d_fig(figs[7], 365, 255, fit="cover", compact=True)}
            {d_fig(figs[1], 352, 255, fit="cover", compact=True)}
          </div>
          <div style="display:grid;grid-template-columns:repeat(3,1fr);gap:16px;flex:1 1 auto;align-items:start;">
            {d_tag_card("T01", tds[0])}
            {d_tag_card("T02", tds[1])}
            {d_tag_card("T03", tds[2])}
          </div>
        </div>
        {d_main_footer()}
      </div>
    </section>
    """

    s4 = f"""
    <section class="slide" data-page="4" data-layout="d-standard-p4">
      {d_sidebar(src, draft, 4, chapters, width=265)}
      <div style="width:1335px;height:900px;padding:24px 38px 18px;display:flex;flex-direction:column;">
        {d_main_header(chapters[3], 4, 4)}
        <div style="display:flex;flex-direction:column;gap:16px;flex:1 1 auto;">
          {d_fig(figs[5], 1259, 345, fit="cover")}
          <div style="display:grid;grid-template-columns:repeat(3,1fr);gap:16px;flex:1 1 auto;align-items:start;">
            {d_tag_card("T04", tds[3], bg_cls="d-bg-stone")}
            {d_tag_card("T05", tds[4], bg_cls="d-bg-stone")}
            {d_tag_card("T06", tds[5], bg_cls="d-bg-stone")}
          </div>
        </div>
        {d_main_footer()}
      </div>
    </section>
    """
    return [s1, s2, s3, s4], [
        m1,
        {"page": 2, "title": chapters[1], "paragraphs": [paras[1]["heading"], paras[2]["heading"]], "tag_details": [], "images": [figs[2]["asset"], figs[4]["asset"], figs[6]["asset"]]},
        {"page": 3, "title": chapters[2], "paragraphs": [paras[3]["heading"]], "tag_details": [tds[0]["label"], tds[1]["label"], tds[2]["label"]], "images": [figs[7]["asset"], figs[1]["asset"]]},
        {"page": 4, "title": chapters[3], "paragraphs": [], "tag_details": [tds[3]["label"], tds[4]["label"], tds[5]["label"]], "images": [figs[5]["asset"]]},
    ]


# ============================================================================
# 2. KENDALL (4 pages, 7 images — panoramic fig-4 + diagrams fig-2/3/5 contain)
# ============================================================================
def build_kendall(src: dict[str, Any], draft: dict[str, Any], figs: dict[int, dict[str, Any]]):
    chapters = ["案例总览与基本档案", "开放空间网络与创业嵌入", "协同规划与要素档案（上）", "科学界面、主街与愿景（下）"]
    paras, tds = draft["paragraphs"], draft["tag_details"]
    s1, m1 = d_cover(src, draft, figs[1], chapters)

    # Page 2: Ultra-wide panoramic streetlife fig-4 across top + left 2 analytical blocks + right 2 uncropped diagrams
    s2 = f"""
    <section class="slide" data-page="2" data-layout="d-kendall-panoramic">
      {d_sidebar(src, draft, 2, chapters, width=265)}
      <div style="width:1335px;height:900px;padding:24px 38px 18px;display:flex;flex-direction:column;">
        {d_main_header(chapters[1], 2, 4)}
        <div style="display:flex;flex-direction:column;gap:14px;flex:1 1 auto;">
          {d_fig(figs[4], 1259, 185, fit="cover", compact=True)}
          <div style="display:grid;grid-template-columns:765px 474px;gap:20px;flex:1 1 auto;align-items:start;">
            <div style="display:flex;flex-direction:column;gap:14px;">
              <div class="box" style="padding:15px 18px;display:flex;flex-direction:column;gap:6px;">
                {shape("d-bg-stone")}
                <div style="font-size:21px;font-weight:700;color:#24634D;" data-ppt="text">02 {esc(paras[1]["heading"])}</div>
                <div class="d-body" data-ppt="text" style="line-height:1.38;">{esc(paras[1]["text"])}</div>
              </div>
              <div class="box" style="padding:15px 18px;display:flex;flex-direction:column;gap:6px;">
                {shape("d-bg-white-border")}
                <div style="font-size:21px;font-weight:700;color:#24634D;" data-ppt="text">03 {esc(paras[2]["heading"])}</div>
                <div class="d-body" data-ppt="text" style="line-height:1.38;">{esc(paras[2]["text"])}</div>
              </div>
            </div>
            <div style="display:flex;flex-direction:column;gap:12px;">
              {d_fig(figs[2], 474, 185, fit="contain", compact=True)}
              {d_fig(figs[3], 474, 215, fit="contain", compact=True)}
            </div>
          </div>
        </div>
        {d_main_footer()}
      </div>
    </section>
    """

    s3 = f"""
    <section class="slide" data-page="3" data-layout="d-standard-p3">
      {d_sidebar(src, draft, 3, chapters, width=265)}
      <div style="width:1335px;height:900px;padding:24px 38px 18px;display:flex;flex-direction:column;">
        {d_main_header(chapters[2], 3, 4)}
        <div style="display:flex;flex-direction:column;gap:16px;flex:1 1 auto;">
          <div style="display:grid;grid-template-columns:510px 365px 352px;gap:16px;align-items:start;">
            <div class="box" style="padding:16px 18px;display:flex;flex-direction:column;gap:8px;">
              {shape("d-bg-accent-soft")}
              <div style="font-size:21px;font-weight:700;color:#24634D;" data-ppt="text">04 {esc(paras[3]["heading"])}</div>
              <div class="d-body-22" data-ppt="text" style="line-height:1.38;">{esc(paras[3]["text"])}</div>
            </div>
            {d_fig(figs[7], 365, 255, fit="cover", compact=True)}
            {d_fig(figs[5], 352, 255, fit="contain", compact=True)}
          </div>
          <div style="display:grid;grid-template-columns:repeat(3,1fr);gap:16px;flex:1 1 auto;align-items:start;">
            {d_tag_card("T01", tds[0])}
            {d_tag_card("T02", tds[1])}
            {d_tag_card("T03", tds[2])}
          </div>
        </div>
        {d_main_footer()}
      </div>
    </section>
    """

    s4 = f"""
    <section class="slide" data-page="4" data-layout="d-standard-p4">
      {d_sidebar(src, draft, 4, chapters, width=265)}
      <div style="width:1335px;height:900px;padding:24px 38px 18px;display:flex;flex-direction:column;">
        {d_main_header(chapters[3], 4, 4)}
        <div style="display:flex;flex-direction:column;gap:16px;flex:1 1 auto;">
          {d_fig(figs[6], 1259, 345, fit="cover")}
          <div style="display:grid;grid-template-columns:repeat(3,1fr);gap:16px;flex:1 1 auto;align-items:start;">
            {d_tag_card("T04", tds[3], bg_cls="d-bg-stone")}
            {d_tag_card("T05", tds[4], bg_cls="d-bg-stone")}
            {d_tag_card("T06", tds[5], bg_cls="d-bg-stone")}
          </div>
        </div>
        {d_main_footer()}
      </div>
    </section>
    """
    return [s1, s2, s3, s4], [
        m1,
        {"page": 2, "title": chapters[1], "paragraphs": [paras[1]["heading"], paras[2]["heading"]], "tag_details": [], "images": [figs[4]["asset"], figs[2]["asset"], figs[3]["asset"]]},
        {"page": 3, "title": chapters[2], "paragraphs": [paras[3]["heading"]], "tag_details": [tds[0]["label"], tds[1]["label"], tds[2]["label"]], "images": [figs[7]["asset"], figs[5]["asset"]]},
        {"page": 4, "title": chapters[3], "paragraphs": [], "tag_details": [tds[3]["label"], tds[4]["label"], tds[5]["label"]], "images": [figs[6]["asset"]]},
    ]


# ============================================================================
# 3. HTCE (5 pages, 7 images — 8 sections, 39 blocks, 5 tables / 55 cells)
# ============================================================================
def build_htce(src: dict[str, Any], draft: dict[str, Any], figs: dict[int, dict[str, Any]]):
    chapters = ["01 概览与 02 历程", "03 理念与 04 布局", "05 空间与 06 运营", "07 产业生态集群", "08 借鉴启示总结"]
    secs = {s["id"]: s for s in draft["sections"]}
    meta = draft["report_metadata"]
    s_ov, s_dev = secs["overview"]["blocks"], secs["development"]["blocks"]
    s_des, s_lay = secs["design"]["blocks"], secs["layout"]["blocks"]
    s_os, s_op = secs["open-space"]["blocks"], secs["operations"]["blocks"]
    s_eco, s_les = secs["ecosystem"]["blocks"], secs["lessons"]["blocks"]

    sub_line = meta["subtitle"].replace("\n", " · ")
    kpi_html = "".join(
        f'<div class="box" style="padding:7px 9px;">{shape("d-bg-rail")}'
        f'<div data-ppt="text" style="font-size:15px;font-weight:700;color:#FFFFFF;line-height:1.24;">{esc(c)}</div></div>'
        for c in s_ov[1]["rows"][0]
    )

    s1 = f"""
    <section class="slide" data-page="1" data-layout="d-htce-p1">
      {d_sidebar(src, draft, 1, chapters, width=250)}
      <div style="width:1350px;height:900px;padding:20px 34px 16px;display:flex;flex-direction:column;gap:9px;">
        <div style="display:grid;grid-template-columns:870px 394px;gap:18px;align-items:start;">
          <div style="display:flex;flex-direction:column;gap:6px;">
            <div style="display:flex;align-items:baseline;gap:12px;">
              <div class="d-display" data-ppt="text" style="font-size:32px;">{esc(src["name"])}</div>
              <div class="d-sub" data-ppt="text" style="font-size:17px;">{esc(sub_line)}</div>
            </div>
            <div style="font-size:13px;color:#485651;" data-ppt="text">{esc(meta["location_scale"])} · 数据截至{esc(meta["data_as_of"].strip())}</div>
            <div style="display:grid;grid-template-columns:repeat(4,1fr);gap:8px;margin-top:2px;">{kpi_html}</div>
          </div>
          {d_fig(figs[1], 394, 150, fit="cover", compact=True)}
        </div>
        {rule("d-rule-accent")}
        <div style="display:grid;grid-template-columns:640px 624px;gap:18px;flex:1 1 auto;align-items:start;">
          <div style="display:flex;flex-direction:column;gap:7px;">
            <div style="font-size:19px;font-weight:700;color:#24634D;" data-ppt="text">01 {esc(secs["overview"]["heading"])}</div>
            <div class="d-body-22" data-ppt="text" style="line-height:1.28;">{esc(s_ov[0]["text"])}</div>
            {d_table(s_ov[2]["rows"], "68px 1fr", font_size=15, pad="4px 7px")}
            <div class="box" style="padding:7px 11px;display:flex;gap:8px;">{shape("d-bg-accent-soft")}<div class="d-vaccent" data-ppt="shape" data-shape="rect"></div><div class="d-body-22" data-ppt="text" style="line-height:1.26;">{esc(s_ov[3]["text"])}</div></div>
          </div>
          <div style="display:flex;flex-direction:column;gap:7px;">
            <div style="font-size:19px;font-weight:700;color:#24634D;" data-ppt="text">02 {esc(secs["development"]["heading"])}</div>
            <div class="d-body-22" data-ppt="text" style="line-height:1.28;">{esc(s_dev[0]["text"])}</div>
            {d_table(s_dev[1]["rows"], "112px 1fr", font_size=15, pad="5px 8px")}
          </div>
        </div>
        {d_main_footer()}
      </div>
    </section>
    """

    enc_cards = "".join(
        f'<div class="box" style="padding:7px 10px;">{shape("d-bg-stone")}'
        f'<div class="d-body-22" data-ppt="text" style="line-height:1.26;">{esc(b["text"])}</div></div>'
        for b in s_des[3:9]
    )
    s2 = f"""
    <section class="slide" data-page="2" data-layout="d-htce-p2">
      {d_sidebar(src, draft, 2, chapters, width=250)}
      <div style="width:1350px;height:900px;padding:20px 34px 16px;display:flex;flex-direction:column;">
        {d_main_header(chapters[1], 2, 5)}
        <div style="display:grid;grid-template-columns:680px 584px;gap:18px;flex:1 1 auto;align-items:start;">
          <div style="display:flex;flex-direction:column;gap:7px;">
            <div style="font-size:20px;font-weight:700;color:#24634D;" data-ppt="text">03 {esc(secs["design"]["heading"])}</div>
            <div class="d-body-22" data-ppt="text" style="line-height:1.28;">{esc(s_des[0]["text"])}</div>
            <div class="d-body-22" data-ppt="text" style="line-height:1.28;">{esc(s_des[1]["text"])}</div>
            <div style="font-size:16px;font-weight:700;color:#24634D;" data-ppt="text">{esc(s_des[2]["text"])}</div>
            <div style="display:grid;grid-template-columns:1fr 1fr;gap:7px;">{enc_cards}</div>
            <div class="box" style="padding:8px 12px;">{shape("d-bg-rail")}<div class="d-quote" data-ppt="text" style="font-size:18px;">{esc(s_des[9]["text"])}</div></div>
          </div>
          <div style="display:flex;flex-direction:column;gap:9px;">
            <div style="display:grid;grid-template-columns:286px 286px;gap:12px;">
              {d_fig(figs[2], 286, 175, fit="cover", compact=True)}
              {d_fig(figs[3], 286, 175, fit="cover", compact=True)}
            </div>
            <div style="font-size:20px;font-weight:700;color:#24634D;" data-ppt="text">04 {esc(secs["layout"]["heading"])}</div>
            <div class="d-body-22" data-ppt="text" style="line-height:1.28;">{esc(s_lay[0]["text"])}</div>
            {d_table(s_lay[1]["rows"], "125px 245px 1fr", font_size=14, pad="5px 7px")}
          </div>
        </div>
        {d_main_footer()}
      </div>
    </section>
    """

    os_cards = "".join(
        f'<div class="box" style="padding:7px 11px;display:flex;gap:8px;">{shape("d-bg-stone")}<div class="d-vaccent" data-ppt="shape" data-shape="rect"></div>'
        f'<div class="d-body-22" data-ppt="text" style="line-height:1.26;">{esc(b["text"])}</div></div>'
        for b in s_os[1:5]
    )
    op_cards = "".join(
        f'<div class="box" style="padding:8px 11px;">{shape("d-bg-white-border")}'
        f'<div class="d-body-22" data-ppt="text" style="line-height:1.28;">{esc(b["text"])}</div></div>'
        for b in s_op[2:6]
    )
    s3 = f"""
    <section class="slide" data-page="3" data-layout="d-htce-p3">
      {d_sidebar(src, draft, 3, chapters, width=250)}
      <div style="width:1350px;height:900px;padding:20px 34px 16px;display:flex;flex-direction:column;">
        {d_main_header(chapters[2], 3, 5)}
        <div style="display:grid;grid-template-columns:620px 644px;gap:18px;flex:1 1 auto;align-items:start;">
          <div style="display:flex;flex-direction:column;gap:7px;">
            {d_fig(figs[4], 620, 175, fit="cover", compact=True)}
            <div style="font-size:20px;font-weight:700;color:#24634D;" data-ppt="text">05 {esc(secs["open-space"]["heading"])}</div>
            <div class="d-body-22" data-ppt="text" style="line-height:1.26;">{esc(s_os[0]["text"])}</div>
            <div style="display:flex;flex-direction:column;gap:5px;">{os_cards}</div>
            <div class="box" style="padding:8px 12px;">{shape("d-bg-rail")}<div class="d-quote" data-ppt="text" style="font-size:18px;">{esc(s_os[5]["text"])}</div></div>
          </div>
          <div style="display:flex;flex-direction:column;gap:8px;">
            <div style="font-size:20px;font-weight:700;color:#24634D;" data-ppt="text">06 {esc(secs["operations"]["heading"])}</div>
            <div class="d-body-22" data-ppt="text" style="line-height:1.28;">{esc(s_op[0]["text"])}</div>
            <div style="font-size:16px;font-weight:700;color:#24634D;" data-ppt="text">{esc(s_op[1]["text"])}</div>
            <div style="display:grid;grid-template-columns:1fr 1fr;gap:8px;">{op_cards}</div>
            <div class="box" style="padding:10px 12px;">{shape("d-bg-accent-soft")}<div class="d-body-22" data-ppt="text" style="line-height:1.28;">{esc(s_op[6]["text"])}</div></div>
            <div class="box" style="padding:10px 12px;">{shape("d-bg-rail")}<div class="d-quote" data-ppt="text" style="font-size:18px;">{esc(s_op[7]["text"])}</div></div>
          </div>
        </div>
        {d_main_footer()}
      </div>
    </section>
    """

    actors = "".join(
        f'<div class="box" style="padding:8px 11px;display:flex;gap:8px;">{shape("d-bg-stone")}<div class="d-vaccent" data-ppt="shape" data-shape="rect"></div>'
        f'<div class="d-body-22" data-ppt="text" style="line-height:1.26;">{esc(b["text"])}</div></div>'
        for b in s_eco[3:7]
    )
    s4 = f"""
    <section class="slide" data-page="4" data-layout="d-htce-p4">
      {d_sidebar(src, draft, 4, chapters, width=250)}
      <div style="width:1350px;height:900px;padding:20px 34px 16px;display:flex;flex-direction:column;">
        {d_main_header(chapters[3], 4, 5)}
        <div style="display:grid;grid-template-columns:646px 618px;gap:18px;flex:1 1 auto;align-items:start;">
          <div style="display:flex;flex-direction:column;gap:9px;">
            <div style="font-size:21px;font-weight:700;color:#24634D;" data-ppt="text">07 {esc(secs["ecosystem"]["heading"])}</div>
            <div class="d-body-22" data-ppt="text">{esc(s_eco[0]["text"])}</div>
            {d_table(s_eco[1]["rows"], "185px 1fr", font_size=15, pad="6px 8px")}
            {d_fig(figs[5], 646, 275, fit="cover", compact=True)}
          </div>
          <div style="display:flex;flex-direction:column;gap:8px;">
            {d_fig(figs[7], 618, 240, fit="cover", compact=True)}
            <div style="font-size:16px;font-weight:700;color:#24634D;" data-ppt="text">{esc(s_eco[2]["text"])}</div>
            <div style="display:flex;flex-direction:column;gap:6px;">{actors}</div>
            <div class="box" style="padding:10px 12px;">{shape("d-bg-rail")}<div class="d-quote" data-ppt="text" style="font-size:18px;">{esc(s_eco[7]["text"])}</div></div>
          </div>
        </div>
        {d_main_footer()}
      </div>
    </section>
    """

    les_cards = "".join(
        f'<div class="box" style="padding:8px 12px;display:flex;gap:10px;align-items:flex-start;">{shape("d-bg-stone")}'
        f'<div class="box" style="padding:2px 7px;flex:0 0 auto;">{shape("d-bg-accent")}<div data-ppt="text" style="font-family:var(--font-en);font-size:12px;font-weight:700;color:#FFFFFF;">0{i}</div></div>'
        f'<div class="d-body-22" data-ppt="text" style="line-height:1.28;">{esc(b["text"])}</div></div>'
        for i, b in enumerate(s_les[1:6], 1)
    )
    s5 = f"""
    <section class="slide" data-page="5" data-layout="d-htce-p5">
      {d_sidebar(src, draft, 5, chapters, width=250)}
      <div style="width:1350px;height:900px;padding:20px 34px 16px;display:flex;flex-direction:column;">
        {d_main_header(chapters[4], 5, 5)}
        <div style="display:grid;grid-template-columns:760px 504px;gap:18px;flex:1 1 auto;align-items:start;">
          <div style="display:flex;flex-direction:column;gap:8px;">
            <div style="font-size:21px;font-weight:700;color:#24634D;" data-ppt="text">08 {esc(secs["lessons"]["heading"])}</div>
            <div class="d-body-22" data-ppt="text">{esc(s_les[0]["text"])}</div>
            <div style="display:flex;flex-direction:column;gap:7px;">{les_cards}</div>
            <div class="box" style="padding:11px 14px;">{shape("d-bg-rail")}<div class="d-quote" data-ppt="text" style="font-size:19px;">{esc(s_les[6]["text"])}</div></div>
          </div>
          <div style="display:flex;flex-direction:column;gap:12px;">
            {d_fig(figs[6], 504, 460, fit="cover")}
            <div class="box" style="padding:12px 14px;">{shape("d-bg-accent-soft")}<div data-ppt="text" style="font-size:13px;line-height:1.4;color:#24634D;">{esc(draft.get("source_note", ""))}</div></div>
          </div>
        </div>
        {d_main_footer()}
      </div>
    </section>
    """
    return [s1, s2, s3, s4, s5], [
        {"page": 1, "title": chapters[0], "sections": ["overview", "development"], "images": [figs[1]["asset"]]},
        {"page": 2, "title": chapters[1], "sections": ["design", "layout"], "images": [figs[2]["asset"], figs[3]["asset"]]},
        {"page": 3, "title": chapters[2], "sections": ["open-space", "operations"], "images": [figs[4]["asset"]]},
        {"page": 4, "title": chapters[3], "sections": ["ecosystem"], "images": [figs[5]["asset"], figs[7]["asset"]]},
        {"page": 5, "title": chapters[4], "sections": ["lessons"], "images": [figs[6]["asset"]]},
    ]


# ============================================================================
# 4. ONE-NORTH (4 pages, 7 images — masterplan fig-1/fig-2 uncropped contain)
# ============================================================================
def build_one_north(src: dict[str, Any], draft: dict[str, Any], figs: dict[int, dict[str, Any]]):
    chapters = ["案例总览与基本档案", "专业组团与分期开发", "生活配套与要素档案（上）", "历史住区、绿廊与轨交（下）"]
    paras, tds = draft["paragraphs"], draft["tag_details"]
    s1, m1 = d_cover(src, draft, figs[3], chapters)

    s2 = f"""
    <section class="slide" data-page="2" data-layout="d-triptych-masterplan">
      {d_sidebar(src, draft, 2, chapters, width=265)}
      <div style="width:1335px;height:900px;padding:24px 38px 18px;display:flex;flex-direction:column;">
        {d_main_header(chapters[1], 2, 4)}
        <div style="display:flex;flex-direction:column;gap:16px;flex:1 1 auto;">
          <div style="display:grid;grid-template-columns:1fr 1fr;gap:18px;">
            <div class="box" style="padding:16px 18px;display:flex;flex-direction:column;gap:7px;">
              {shape("d-bg-stone")}
              <div style="font-size:21px;font-weight:700;color:#24634D;" data-ppt="text">02 {esc(paras[1]["heading"])}</div>
              <div class="d-body" data-ppt="text" style="line-height:1.38;">{esc(paras[1]["text"])}</div>
            </div>
            <div class="box" style="padding:16px 18px;display:flex;flex-direction:column;gap:7px;">
              {shape("d-bg-white-border")}
              <div style="font-size:21px;font-weight:700;color:#24634D;" data-ppt="text">03 {esc(paras[2]["heading"])}</div>
              <div class="d-body" data-ppt="text" style="line-height:1.38;">{esc(paras[2]["text"])}</div>
            </div>
          </div>
          <div style="display:grid;grid-template-columns:409px 409px 409px;gap:16px;align-items:start;">
            {d_fig(figs[1], 409, 255, fit="contain", compact=True)}
            {d_fig(figs[2], 409, 255, fit="contain", compact=True)}
            {d_fig(figs[4], 409, 255, fit="cover", compact=True)}
          </div>
        </div>
        {d_main_footer()}
      </div>
    </section>
    """

    s3 = f"""
    <section class="slide" data-page="3" data-layout="d-standard-p3">
      {d_sidebar(src, draft, 3, chapters, width=265)}
      <div style="width:1335px;height:900px;padding:24px 38px 18px;display:flex;flex-direction:column;">
        {d_main_header(chapters[2], 3, 4)}
        <div style="display:flex;flex-direction:column;gap:16px;flex:1 1 auto;">
          <div style="display:grid;grid-template-columns:510px 365px 352px;gap:16px;align-items:start;">
            <div class="box" style="padding:16px 18px;display:flex;flex-direction:column;gap:8px;">
              {shape("d-bg-accent-soft")}
              <div style="font-size:21px;font-weight:700;color:#24634D;" data-ppt="text">04 {esc(paras[3]["heading"])}</div>
              <div class="d-body-22" data-ppt="text" style="line-height:1.38;">{esc(paras[3]["text"])}</div>
            </div>
            {d_fig(figs[5], 365, 255, fit="cover", compact=True)}
            {d_fig(figs[7], 352, 255, fit="cover", compact=True)}
          </div>
          <div style="display:grid;grid-template-columns:repeat(3,1fr);gap:16px;flex:1 1 auto;align-items:start;">
            {d_tag_card("T01", tds[0])}
            {d_tag_card("T02", tds[1])}
            {d_tag_card("T03", tds[2])}
          </div>
        </div>
        {d_main_footer()}
      </div>
    </section>
    """

    s4 = f"""
    <section class="slide" data-page="4" data-layout="d-standard-p4">
      {d_sidebar(src, draft, 4, chapters, width=265)}
      <div style="width:1335px;height:900px;padding:24px 38px 18px;display:flex;flex-direction:column;">
        {d_main_header(chapters[3], 4, 4)}
        <div style="display:flex;flex-direction:column;gap:16px;flex:1 1 auto;">
          {d_fig(figs[6], 1259, 345, fit="cover")}
          <div style="display:grid;grid-template-columns:repeat(3,1fr);gap:16px;flex:1 1 auto;align-items:start;">
            {d_tag_card("T04", tds[3], bg_cls="d-bg-stone")}
            {d_tag_card("T05", tds[4], bg_cls="d-bg-stone")}
            {d_tag_card("T06", tds[5], bg_cls="d-bg-stone")}
          </div>
        </div>
        {d_main_footer()}
      </div>
    </section>
    """
    return [s1, s2, s3, s4], [
        m1,
        {"page": 2, "title": chapters[1], "paragraphs": [paras[1]["heading"], paras[2]["heading"]], "tag_details": [], "images": [figs[1]["asset"], figs[2]["asset"], figs[4]["asset"]]},
        {"page": 3, "title": chapters[2], "paragraphs": [paras[3]["heading"]], "tag_details": [tds[0]["label"], tds[1]["label"], tds[2]["label"]], "images": [figs[5]["asset"], figs[7]["asset"]]},
        {"page": 4, "title": chapters[3], "paragraphs": [], "tag_details": [tds[3]["label"], tds[4]["label"], tds[5]["label"]], "images": [figs[6]["asset"]]},
    ]


# ============================================================================
# 5. CAOJING (3 pages, 5 images — document mode, deduplicated)
# ============================================================================
def build_caojing(src: dict[str, Any], draft: dict[str, Any], figs: dict[int, dict[str, Any]]):
    chapters = ["项目档案与概况", "公园里工作生活 · OPC", "青银共融与导览图"]
    paras = draft["paragraphs"]
    emps = draft.get("paragraph_emphasis", [[], [], [], []])
    s1, m1 = d_cover(src, draft, figs[1], chapters, keywords=draft.get("keywords"))

    s2 = f"""
    <section class="slide" data-page="2" data-layout="d-caojing-p2">
      {d_sidebar(src, draft, 2, chapters, width=265)}
      <div style="width:1335px;height:900px;padding:24px 36px 18px;display:flex;flex-direction:column;">
        {d_main_header(chapters[1], 2, 3)}
        <div style="display:grid;grid-template-columns:890px 353px;gap:20px;flex:1 1 auto;align-items:start;">
          <div style="display:flex;flex-direction:column;gap:12px;">
            <div style="display:grid;grid-template-columns:1fr 1fr;gap:14px;">
              <div class="box" style="padding:12px 14px;display:flex;flex-direction:column;gap:6px;">
                {shape("d-bg-stone")}
                <div style="font-size:20px;font-weight:700;color:#24634D;" data-ppt="text">02 {esc(paras[1]["heading"])}</div>
                <div class="d-body-22" data-ppt="text" style="line-height:1.3;">{highlight(paras[1]["text"], emps[1])}</div>
              </div>
              <div class="box" style="padding:12px 14px;display:flex;flex-direction:column;gap:6px;">
                {shape("d-bg-white-border")}
                <div style="font-size:20px;font-weight:700;color:#24634D;" data-ppt="text">03 {esc(paras[2]["heading"])}</div>
                <div class="d-body-22" data-ppt="text" style="line-height:1.3;">{highlight(paras[2]["text"], emps[2])}</div>
              </div>
            </div>
            <div style="display:grid;grid-template-columns:438px 438px;gap:14px;">
              {d_fig(figs[3], 438, 195, fit="cover", compact=True)}
              {d_fig(figs[5], 438, 195, fit="cover", compact=True)}
            </div>
          </div>
          {d_fig(figs[4], 353, 665, fit="cover")}
        </div>
        {d_main_footer()}
      </div>
    </section>
    """

    s3 = f"""
    <section class="slide" data-page="3" data-layout="d-caojing-p3">
      {d_sidebar(src, draft, 3, chapters, width=265)}
      <div style="width:1335px;height:900px;padding:24px 36px 18px;display:flex;flex-direction:column;">
        {d_main_header(chapters[2], 3, 3)}
        <div style="display:grid;grid-template-columns:510px 733px;gap:20px;flex:1 1 auto;align-items:start;">
          <div style="display:flex;flex-direction:column;justify-content:space-between;height:735px;">
            <div class="box" style="padding:16px 18px;display:flex;flex-direction:column;gap:8px;">
              {shape("d-bg-stone")}
              <div style="font-size:21px;font-weight:700;color:#24634D;" data-ppt="text">04 {esc(paras[3]["heading"])}</div>
              {rule("d-rule")}
              <div class="d-body" data-ppt="text" style="line-height:1.42;">{highlight(paras[3]["text"], emps[3])}</div>
            </div>
            <div class="box" style="padding:14px 16px;display:flex;flex-direction:column;gap:8px;">
              {shape("d-bg-rail")}
              <div class="d-rail-kicker" data-ppt="text">ARCHIVE METRICS · 水库村实绩</div>
              <div style="display:grid;grid-template-columns:1fr 1fr;gap:8px;">
                <div class="box" style="padding:8px 10px;">{shape("d-bg-rail-card")}<div data-ppt="text" style="font-size:11px;color:#8AC4AD;">水域与生态</div><div data-ppt="text" style="font-size:17px;font-weight:700;color:#FFFFFF;">近40% · 4A景区</div></div>
                <div class="box" style="padding:8px 10px;">{shape("d-bg-rail-card")}<div data-ppt="text" style="font-size:11px;color:#8AC4AD;">OPC 创业聚合</div><div data-ppt="text" style="font-size:17px;font-weight:700;color:#FFFFFF;">近30家 / 400+人</div></div>
                <div class="box" style="padding:8px 10px;">{shape("d-bg-rail-card")}<div data-ppt="text" style="font-size:11px;color:#8AC4AD;">年接待游客</div><div data-ppt="text" style="font-size:17px;font-weight:700;color:#FFFFFF;">突破 60 万人次</div></div>
                <div class="box" style="padding:8px 10px;">{shape("d-bg-rail-active")}<div data-ppt="text" style="font-size:11px;color:#E8F2EE;">村集体年收入</div><div data-ppt="text" style="font-size:17px;font-weight:700;color:#FFFFFF;">超 450 万元</div></div>
              </div>
            </div>
          </div>
          {d_fig(figs[2], 733, 675, fit="contain")}
        </div>
        {d_main_footer()}
      </div>
    </section>
    """
    return [s1, s2, s3], [
        m1,
        {"page": 2, "title": chapters[1], "paragraphs": [paras[1]["heading"], paras[2]["heading"]], "tag_details": [], "images": [figs[3]["asset"], figs[5]["asset"], figs[4]["asset"]]},
        {"page": 3, "title": chapters[2], "paragraphs": [paras[3]["heading"]], "tag_details": [], "images": [figs[2]["asset"]]},
    ]


# ============================================================================
# 6. XINFENG (3 pages, 3 images)
# ============================================================================
def build_xinfeng(src: dict[str, Any], draft: dict[str, Any], figs: dict[int, dict[str, Any]]):
    chapters = ["项目档案与概况", "林间办公与科创连接", "六项空间与运营要素"]
    paras, tds = draft["paragraphs"], draft["tag_details"]
    s1, m1 = d_cover(src, draft, figs[3], chapters)

    s2 = f"""
    <section class="slide" data-page="2" data-layout="d-xinfeng-p2">
      {d_sidebar(src, draft, 2, chapters, width=265)}
      <div style="width:1335px;height:900px;padding:24px 36px 18px;display:flex;flex-direction:column;">
        {d_main_header(chapters[1], 2, 3)}
        <div style="display:grid;grid-template-columns:700px 543px;gap:20px;flex:1 1 auto;align-items:start;">
          <div style="display:flex;flex-direction:column;gap:10px;">
            <div class="box" style="padding:13px 16px;display:flex;flex-direction:column;gap:5px;">
              {shape("d-bg-stone")}
              <div style="font-size:20px;font-weight:700;color:#24634D;" data-ppt="text">02 {esc(paras[1]["heading"])}</div>
              <div class="d-body-22" data-ppt="text" style="line-height:1.34;">{esc(paras[1]["text"])}</div>
            </div>
            <div class="box" style="padding:13px 16px;display:flex;flex-direction:column;gap:5px;">
              {shape("d-bg-white-border")}
              <div style="font-size:20px;font-weight:700;color:#24634D;" data-ppt="text">03 {esc(paras[2]["heading"])}</div>
              <div class="d-body-22" data-ppt="text" style="line-height:1.34;">{esc(paras[2]["text"])}</div>
            </div>
            <div class="box" style="padding:13px 16px;display:flex;flex-direction:column;gap:5px;">
              {shape("d-bg-stone")}
              <div style="font-size:20px;font-weight:700;color:#24634D;" data-ppt="text">04 {esc(paras[3]["heading"])}</div>
              <div class="d-body-22" data-ppt="text" style="line-height:1.34;">{esc(paras[3]["text"])}</div>
            </div>
          </div>
          <div style="display:flex;flex-direction:column;gap:14px;">
            {d_fig(figs[2], 543, 470, fit="cover")}
            <div class="box" style="padding:16px 18px;display:flex;flex-direction:column;gap:6px;">
              {shape("d-bg-rail")}
              <div class="d-rail-kicker" data-ppt="text">SPATIAL CARRIERS · 三类核心载体</div>
              <div style="font-size:20px;line-height:1.4;color:#FFFFFF;" data-ppt="text">模力森林承接林下独立办公，科创小院承载会议路演，青创之家盘活闲置农宅安居，构成村内步行可达的工作日网络。</div>
            </div>
          </div>
        </div>
        {d_main_footer()}
      </div>
    </section>
    """

    s3 = f"""
    <section class="slide" data-page="3" data-layout="d-xinfeng-p3">
      {d_sidebar(src, draft, 3, chapters, width=265)}
      <div style="width:1335px;height:900px;padding:22px 36px 16px;display:flex;flex-direction:column;">
        {d_main_header(chapters[2], 3, 3)}
        <div style="display:flex;flex-direction:column;gap:12px;flex:1 1 auto;">
          <div style="display:grid;grid-template-columns:435px 400px 400px;gap:14px;align-items:start;">
            {d_fig(figs[1], 435, 220, fit="cover", compact=True)}
            {d_tag_card("T01", tds[0], bg_cls="d-bg-stone", body_cls="d-body-22", pad="12px 14px")}
            {d_tag_card("T02", tds[1], bg_cls="d-bg-stone", body_cls="d-body-22", pad="12px 14px")}
          </div>
          <div style="display:grid;grid-template-columns:repeat(4,1fr);gap:12px;flex:1 1 auto;align-items:start;">
            {d_tag_card("T03", tds[2], bg_cls="d-bg-white-border", body_cls="d-body-22", pad="11px 12px")}
            {d_tag_card("T04", tds[3], bg_cls="d-bg-white-border", body_cls="d-body-22", pad="11px 12px")}
            {d_tag_card("T05", tds[4], bg_cls="d-bg-white-border", body_cls="d-body-22", pad="11px 12px")}
            {d_tag_card("T06", tds[5], bg_cls="d-bg-white-border", body_cls="d-body-22", pad="11px 12px")}
          </div>
        </div>
        {d_main_footer()}
      </div>
    </section>
    """
    return [s1, s2, s3], [
        m1,
        {"page": 2, "title": chapters[1], "paragraphs": [paras[1]["heading"], paras[2]["heading"], paras[3]["heading"]], "tag_details": [], "images": [figs[2]["asset"]]},
        {"page": 3, "title": chapters[2], "paragraphs": [], "tag_details": [t["label"] for t in tds], "images": [figs[1]["asset"]]},
    ]


# ============================================================================
# 7. JIANGHAI (3 pages, 3 images — panoramic fig-2 & fig-3 r=2.26)
# ============================================================================
def build_jianghai(src: dict[str, Any], draft: dict[str, Any], figs: dict[int, dict[str, Any]]):
    chapters = ["项目档案与概况", "农宅盘活、选址与治理", "六项机制与场景要素"]
    paras, tds = draft["paragraphs"], draft["tag_details"]
    s1, m1 = d_cover(src, draft, figs[1], chapters)

    s2 = f"""
    <section class="slide" data-page="2" data-layout="d-jianghai-p2">
      {d_sidebar(src, draft, 2, chapters, width=265)}
      <div style="width:1335px;height:900px;padding:24px 38px 18px;display:flex;flex-direction:column;">
        {d_main_header(chapters[1], 2, 3)}
        <div style="display:flex;flex-direction:column;gap:16px;flex:1 1 auto;">
          {d_fig(figs[2], 1259, 275, fit="cover", compact=True)}
          <div style="display:grid;grid-template-columns:repeat(3,1fr);gap:16px;flex:1 1 auto;align-items:start;">
            <div class="box" style="padding:15px 16px;display:flex;flex-direction:column;gap:7px;">
              {shape("d-bg-stone")}
              <div style="font-size:21px;font-weight:700;color:#24634D;" data-ppt="text">02 {esc(paras[1]["heading"])}</div>
              {rule("d-rule")}
              <div class="d-body-22" data-ppt="text" style="line-height:1.38;">{esc(paras[1]["text"])}</div>
            </div>
            <div class="box" style="padding:15px 16px;display:flex;flex-direction:column;gap:7px;">
              {shape("d-bg-white-border")}
              <div style="font-size:21px;font-weight:700;color:#24634D;" data-ppt="text">03 {esc(paras[2]["heading"])}</div>
              {rule("d-rule")}
              <div class="d-body-22" data-ppt="text" style="line-height:1.38;">{esc(paras[2]["text"])}</div>
            </div>
            <div class="box" style="padding:15px 16px;display:flex;flex-direction:column;gap:7px;">
              {shape("d-bg-stone")}
              <div style="font-size:21px;font-weight:700;color:#24634D;" data-ppt="text">04 {esc(paras[3]["heading"])}</div>
              {rule("d-rule")}
              <div class="d-body-22" data-ppt="text" style="line-height:1.38;">{esc(paras[3]["text"])}</div>
            </div>
          </div>
        </div>
        {d_main_footer()}
      </div>
    </section>
    """

    s3 = f"""
    <section class="slide" data-page="3" data-layout="d-jianghai-p3">
      {d_sidebar(src, draft, 3, chapters, width=265)}
      <div style="width:1335px;height:900px;padding:22px 38px 16px;display:flex;flex-direction:column;">
        {d_main_header(chapters[2], 3, 3)}
        <div style="display:flex;flex-direction:column;gap:12px;flex:1 1 auto;">
          {d_fig(figs[3], 1259, 195, fit="cover", compact=True)}
          <div style="display:grid;grid-template-columns:repeat(3,1fr);gap:11px;flex:1 1 auto;align-items:start;">
            {d_tag_card("T01", tds[0], bg_cls="d-bg-stone", body_cls="d-body-22", pad="10px 12px")}
            {d_tag_card("T02", tds[1], bg_cls="d-bg-stone", body_cls="d-body-22", pad="10px 12px")}
            {d_tag_card("T03", tds[2], bg_cls="d-bg-stone", body_cls="d-body-22", pad="10px 12px")}
            {d_tag_card("T04", tds[3], bg_cls="d-bg-white-border", body_cls="d-body-22", pad="10px 12px")}
            {d_tag_card("T05", tds[4], bg_cls="d-bg-white-border", body_cls="d-body-22", pad="10px 12px")}
            {d_tag_card("T06", tds[5], bg_cls="d-bg-white-border", body_cls="d-body-22", pad="10px 12px")}
          </div>
        </div>
        {d_main_footer()}
      </div>
    </section>
    """
    return [s1, s2, s3], [
        m1,
        {"page": 2, "title": chapters[1], "paragraphs": [paras[1]["heading"], paras[2]["heading"], paras[3]["heading"]], "tag_details": [], "images": [figs[2]["asset"]]},
        {"page": 3, "title": chapters[2], "paragraphs": [], "tag_details": [t["label"] for t in tds], "images": [figs[3]["asset"]]},
    ]


# ============================================================================
# 8. KUNSHAN-CHAIN (4 pages, 7 images — schematic fig-4 contain)
# ============================================================================
def build_kunshan_chain(src: dict[str, Any], draft: dict[str, Any], figs: dict[int, dict[str, Any]]):
    chapters = ["案例总览与基本档案", "蓝绿串联与闲置再用", "建运协同与要素档案（上）", "节点活化、驻村与驿站（下）"]
    paras = draft["paragraphs"]
    emps = draft.get("paragraph_emphasis", [[], [], [], []])
    tds = draft["tag_details"]
    s1, m1 = d_cover(src, draft, figs[1], chapters)

    s2 = f"""
    <section class="slide" data-page="2" data-layout="d-triptych-masterplan">
      {d_sidebar(src, draft, 2, chapters, width=265)}
      <div style="width:1335px;height:900px;padding:24px 38px 18px;display:flex;flex-direction:column;">
        {d_main_header(chapters[1], 2, 4)}
        <div style="display:flex;flex-direction:column;gap:16px;flex:1 1 auto;">
          <div style="display:grid;grid-template-columns:1fr 1fr;gap:18px;">
            <div class="box" style="padding:16px 18px;display:flex;flex-direction:column;gap:7px;">
              {shape("d-bg-stone")}
              <div style="font-size:21px;font-weight:700;color:#24634D;" data-ppt="text">02 {esc(paras[1]["heading"])}</div>
              <div class="d-body" data-ppt="text" style="line-height:1.38;">{highlight(paras[1]["text"], emps[1])}</div>
            </div>
            <div class="box" style="padding:16px 18px;display:flex;flex-direction:column;gap:7px;">
              {shape("d-bg-white-border")}
              <div style="font-size:21px;font-weight:700;color:#24634D;" data-ppt="text">03 {esc(paras[2]["heading"])}</div>
              <div class="d-body" data-ppt="text" style="line-height:1.38;">{highlight(paras[2]["text"], emps[2])}</div>
            </div>
          </div>
          <div style="display:grid;grid-template-columns:409px 409px 409px;gap:16px;align-items:start;">
            {d_fig(figs[4], 409, 255, fit="contain", compact=True)}
            {d_fig(figs[2], 409, 255, fit="cover", compact=True)}
            {d_fig(figs[3], 409, 255, fit="cover", compact=True)}
          </div>
        </div>
        {d_main_footer()}
      </div>
    </section>
    """

    s3 = f"""
    <section class="slide" data-page="3" data-layout="d-standard-p3">
      {d_sidebar(src, draft, 3, chapters, width=265)}
      <div style="width:1335px;height:900px;padding:24px 38px 18px;display:flex;flex-direction:column;">
        {d_main_header(chapters[2], 3, 4)}
        <div style="display:flex;flex-direction:column;gap:16px;flex:1 1 auto;">
          <div style="display:grid;grid-template-columns:510px 365px 352px;gap:16px;align-items:start;">
            <div class="box" style="padding:16px 18px;display:flex;flex-direction:column;gap:8px;">
              {shape("d-bg-accent-soft")}
              <div style="font-size:21px;font-weight:700;color:#24634D;" data-ppt="text">04 {esc(paras[3]["heading"])}</div>
              <div class="d-body-22" data-ppt="text" style="line-height:1.38;">{highlight(paras[3]["text"], emps[3])}</div>
            </div>
            {d_fig(figs[5], 365, 255, fit="cover", compact=True)}
            {d_fig(figs[6], 352, 255, fit="cover", compact=True)}
          </div>
          <div style="display:grid;grid-template-columns:repeat(3,1fr);gap:16px;flex:1 1 auto;align-items:start;">
            {d_tag_card("T01", tds[0])}
            {d_tag_card("T02", tds[1])}
            {d_tag_card("T03", tds[2])}
          </div>
        </div>
        {d_main_footer()}
      </div>
    </section>
    """

    s4 = f"""
    <section class="slide" data-page="4" data-layout="d-standard-p4">
      {d_sidebar(src, draft, 4, chapters, width=265)}
      <div style="width:1335px;height:900px;padding:24px 38px 18px;display:flex;flex-direction:column;">
        {d_main_header(chapters[3], 4, 4)}
        <div style="display:flex;flex-direction:column;gap:16px;flex:1 1 auto;">
          {d_fig(figs[7], 1259, 345, fit="cover")}
          <div style="display:grid;grid-template-columns:repeat(3,1fr);gap:16px;flex:1 1 auto;align-items:start;">
            {d_tag_card("T04", tds[3], bg_cls="d-bg-stone")}
            {d_tag_card("T05", tds[4], bg_cls="d-bg-stone")}
            {d_tag_card("T06", tds[5], bg_cls="d-bg-stone")}
          </div>
        </div>
        {d_main_footer()}
      </div>
    </section>
    """
    return [s1, s2, s3, s4], [
        m1,
        {"page": 2, "title": chapters[1], "paragraphs": [paras[1]["heading"], paras[2]["heading"]], "tag_details": [], "images": [figs[4]["asset"], figs[2]["asset"], figs[3]["asset"]]},
        {"page": 3, "title": chapters[2], "paragraphs": [paras[3]["heading"]], "tag_details": [tds[0]["label"], tds[1]["label"], tds[2]["label"]], "images": [figs[5]["asset"], figs[6]["asset"]]},
        {"page": 4, "title": chapters[3], "paragraphs": [], "tag_details": [tds[3]["label"], tds[4]["label"], tds[5]["label"]], "images": [figs[7]["asset"]]},
    ]


BUILDERS = {
    "taoxichuan": build_taoxichuan,
    "kendall": build_kendall,
    "htce": build_htce,
    "one-north": build_one_north,
    "caojing": build_caojing,
    "xinfeng": build_xinfeng,
    "jianghai": build_jianghai,
    "kunshan-chain": build_kunshan_chain,
}


def verify_copy(draft_case: dict[str, Any], html_text: str) -> list[str]:
    plain = html.unescape(re.sub(r"<[^>]+>", "", html_text))
    missing = []
    mode = draft_case.get("presentation", "standard")
    if mode == "report":
        for sec in draft_case["sections"]:
            if sec["heading"] not in plain:
                missing.append(f"section:{sec['heading']}")
            for b in sec["blocks"]:
                if "text" in b and b["text"] not in plain:
                    missing.append(f"block:{b['text'][:30]}")
                if "rows" in b:
                    for r in b["rows"]:
                        for cell in r:
                            if cell not in plain:
                                missing.append(f"cell:{cell[:30]}")
        if draft_case.get("source_note") and draft_case["source_note"] not in plain:
            missing.append("source_note")
    else:
        for p in draft_case.get("paragraphs", []):
            if p["text"] not in plain:
                missing.append(f"para:{p['heading']}")
        if mode != "document":
            for td in draft_case.get("tag_details", []):
                if td["text"] not in plain:
                    missing.append(f"tag:{td['label']}")
    return missing


def wrap_case_html(
    cid: str,
    src_case: dict[str, Any],
    draft_case: dict[str, Any],
    ordered_figs: list[dict[str, Any]],
    slides: list[str],
    pmaps: list[dict[str, Any]],
    all_names: dict[str, str],
) -> tuple[str, dict[str, Any]]:
    nav_links = "".join(
        f'<a href="{other}.html" class="{"active" if other == cid else ""}">{esc(all_names[other])}</a>'
        for other in CASE_ORDER
    )
    meta_payload = {
        "design": "option-d-final",
        "id": cid,
        "name": src_case["name"],
        "en": src_case["en"],
        "presentation": draft_case.get("presentation", "standard"),
        "category": src_case["category"],
        "location": src_case["location"],
        "theme": src_case["theme"],
        "updated": src_case.get("updated", ""),
        "page_count": len(slides),
        "pages": pmaps,
        "sources": src_case.get("sources", []),
        "tag_source_refs": [
            {"label": td.get("label"), "source_refs": td.get("source_refs", [])}
            for td in draft_case.get("tag_details", [])
        ],
        "report_source_refs": draft_case.get("source_refs", []),
        "source_note": draft_case.get("source_note", ""),
        "images": [
            {
                "fig_index": f["fig_index"],
                "asset": f["asset"],
                "kind": f.get("kind", ""),
                "caption": f.get("caption", ""),
                "originLabel": f.get("originLabel", ""),
                "credit": f.get("credit", ""),
                "license": f.get("license", ""),
                "licenseUrl": f.get("licenseUrl", ""),
                "sourceUrl": f.get("sourceUrl", ""),
                "modification": f.get("modification", ""),
                "generated": f.get("generated", False),
                "size": f.get("size", []),
            }
            for f in ordered_figs
        ],
    }

    frames = "".join(f'<div class="slide-frame">{s}</div>' for s in slides)
    doc = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{esc(src_case["name"])} · 编辑式案例档案（{len(slides)}页）</title>
  <script>
    (function () {{
      var q = new URLSearchParams(window.location.search);
      if (q.get('capture') === '1') {{
        document.documentElement.classList.add('capture-mode');
      }}
    }})();
  </script>
  <link rel="stylesheet" href="../styles.css" />
</head>
<body>
  <header class="preview-toolbar">
    <div class="tb-left">
      <a href="../index.html">← 八案档案总览</a>
      <span class="tb-badge">方案 D · 编辑式案例档案</span>
      <span class="tb-title">{esc(src_case["name"])} · 共 {len(slides)} 页</span>
    </div>
    <nav class="tb-right">
      {nav_links}
    </nav>
  </header>

  <main class="deck-stage">
    {frames}
  </main>

  <script type="application/json" id="case-metadata">
{json.dumps(meta_payload, ensure_ascii=False, indent=2)}
  </script>

  <script>
    (function () {{
      var isCapture = document.documentElement.classList.contains('capture-mode');
      function fitPreview() {{
        if (isCapture) return;
        var vw = Math.max(320, window.innerWidth - 48);
        var scale = Math.min(1, vw / 1600);
        document.querySelectorAll('.slide-frame').forEach(function (frame) {{
          if (scale < 1) {{
            frame.style.transform = 'scale(' + scale + ')';
            frame.style.transformOrigin = 'top center';
            frame.style.marginBottom = Math.round((scale - 1) * 900) + 'px';
          }} else {{
            frame.style.transform = '';
            frame.style.marginBottom = '';
          }}
        }});
      }}
      if (!isCapture) {{
        window.addEventListener('resize', fitPreview);
        fitPreview();
      }}
      async function waitReady() {{
        try {{
          if (document.fonts && document.fonts.ready) await document.fonts.ready;
        }} catch (e) {{}}
        var imgs = Array.prototype.slice.call(document.querySelectorAll('img'));
        await Promise.all(imgs.map(function (img) {{
          if (img.complete && img.naturalWidth > 0) {{
            return img.decode ? img.decode().catch(function () {{}}) : Promise.resolve();
          }}
          return new Promise(function (resolve) {{
            img.addEventListener('load', function () {{
              if (img.decode) img.decode().catch(function () {{}}).finally(resolve);
              else resolve();
            }}, {{ once: true }});
            img.addEventListener('error', resolve, {{ once: true }});
          }});
        }}));
        window.__CASE_READY__ = true;
      }}
      waitReady();
    }})();
  </script>
</body>
</html>
"""
    return doc, meta_payload


def render_index(cases_meta: list[dict[str, Any]]) -> str:
    cases_json = json.dumps(cases_meta, ensure_ascii=False)
    total_pages = sum(c["page_count"] for c in cases_meta)
    total_imgs = sum(len(c["images"]) for c in cases_meta)
    cards = []
    for c in cases_meta:
        cards.append(
            f'<div class="case-card">'
            f'<div class="cc-top"><span>{esc(c["en"])}</span><strong>{c["page_count"]} 页 · {len(c["images"])} 图</strong></div>'
            f'<div class="cc-name">{esc(c["name"])}</div>'
            f'<div class="cc-meta">{esc(c["category"])} / {esc(c["theme"])} · {esc(c["location"])}</div>'
            f'<a class="cc-thumb" href="pages/{c["id"]}.html"><img src="thumbs/{c["id"]}-p1.png" alt="{esc(c["name"])} 封面" loading="lazy" /></a>'
            f'<div class="cc-actions">'
            f'<a class="btn-primary" href="pages/{c["id"]}.html">打开完整档案 HTML ↗</a>'
            f'<button class="btn-ghost" onclick="focusCase(\'{c["id"]}\')">展开全页</button>'
            f'</div>'
            f'</div>'
        )

    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>HYL 城乡案例库 · 方案 D 编辑式案例档案（八案正式版）</title>
  <style>
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    body {{ font-family: 'Microsoft YaHei', Arial, sans-serif; background: #F3F1EC; color: #17211E; line-height: 1.5; }}
    .hero {{ background: #1C2B26; color: #FFFFFF; padding: 30px 44px; border-bottom: 4px solid #3B7A63; }}
    .hero-kicker {{ font-family: Arial, sans-serif; font-size: 12px; font-weight: 700; letter-spacing: 0.14em; color: #8AC4AD; }}
    .hero h1 {{ font-size: 32px; margin: 6px 0 8px; }}
    .hero p {{ font-size: 15px; color: #D3E0DB; max-width: 1120px; }}
    .wrap {{ max-width: 1560px; margin: 0 auto; padding: 26px 36px 56px; }}
    .grid-4 {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 18px; margin-bottom: 30px; }}
    @media (max-width: 1200px) {{ .grid-4 {{ grid-template-columns: repeat(2, 1fr); }} }}
    .case-card {{ background: #FFFFFF; border: 1px solid #D4DDD8; border-top: 4px solid #24634D; padding: 16px; display: flex; flex-direction: column; gap: 8px; }}
    .cc-top {{ display: flex; justify-content: space-between; font-size: 11px; color: #24634D; font-family: Arial, sans-serif; font-weight: 700; }}
    .cc-name {{ font-size: 20px; font-weight: 700; }}
    .cc-meta {{ font-size: 13px; color: #485651; }}
    .cc-thumb {{ display: block; border: 1px solid #D4DDD8; background: #1C2B26; }}
    .cc-thumb img {{ width: 100%; height: auto; display: block; aspect-ratio: 16 / 9; object-fit: contain; }}
    .cc-actions {{ display: flex; gap: 8px; margin-top: auto; padding-top: 4px; }}
    .btn-primary {{ flex: 1; text-align: center; text-decoration: none; background: #24634D; color: #FFFFFF; font-size: 13px; font-weight: 700; padding: 7px 10px; }}
    .btn-ghost {{ font-family: inherit; background: #F3F1EC; color: #17211E; border: 1px solid #C5D0CB; font-size: 13px; font-weight: 700; padding: 7px 10px; cursor: pointer; }}
    .section-bar {{ display: flex; justify-content: space-between; align-items: baseline; border-bottom: 2px solid #1C2B26; padding-bottom: 6px; margin: 22px 0 14px; }}
    .section-bar h2 {{ font-size: 20px; }}
    .pages-grid {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 14px; margin-bottom: 24px; }}
    @media (max-width: 1100px) {{ .pages-grid {{ grid-template-columns: repeat(2, 1fr); }} }}
    .p-card {{ background: #FFFFFF; border: 1px solid #D4DDD8; }}
    .p-card img {{ width: 100%; height: auto; display: block; cursor: pointer; }}
    .p-cap {{ padding: 7px 10px; font-size: 12px; color: #485651; background: #FAF9F6; border-top: 1px solid #E4EAE7; }}
    .overview-box {{ background: #FFFFFF; border: 1px solid #D4DDD8; padding: 16px; }}
    .overview-box img {{ width: 100%; height: auto; display: block; cursor: pointer; margin-top: 10px; border: 1px solid #D4DDD8; }}
    .lightbox {{ position: fixed; inset: 0; background: rgba(16, 22, 20, 0.92); z-index: 9999; display: none; flex-direction: column; align-items: center; justify-content: center; padding: 24px; }}
    .lightbox.open {{ display: flex; }}
    .lightbox img {{ max-width: 96vw; max-height: 85vh; border: 2px solid #FFFFFF; background: #FFFFFF; }}
    .lightbox-bar {{ color: #FFFFFF; margin-top: 12px; display: flex; gap: 16px; align-items: center; font-size: 14px; }}
    .lightbox-bar button {{ background: #FFFFFF; color: #1C2B26; border: none; padding: 6px 14px; font-weight: 700; cursor: pointer; }}
  </style>
</head>
<body>
  <header class="hero">
    <div class="hero-kicker">HYL CASE LIBRARY · OPTION D FINAL · EDITORIAL CASE DOSSIER</div>
    <h1>方案 D · 编辑式案例档案（八案完整正式版）</h1>
    <p>共 8 个案例 · {total_pages} 页 · {total_imgs} 张选图 · 固定 1600×900 横版 · 左侧常驻深墨绿目录边栏 + 右侧纯白研究画布 · 全面符合原生可编辑 PPT 转换契约（<code>data-ppt</code> / <code>?capture=1</code> / <code>window.__CASE_READY__</code>）。</p>
  </header>

  <main class="wrap">
    <section class="grid-4">{"".join(cards)}</section>
    <div id="expanded-root"></div>
    <section class="overview-box">
      <div style="display:flex;justify-content:space-between;align-items:baseline;">
        <h2 style="font-size:19px;">八案全 30 页真实渲染总览图（overview-all-cases.png）</h2>
        <span style="font-size:13px;color:#485651;">点击放大查看全部 30 页</span>
      </div>
      <img src="overview-all-cases.png" alt="八案全 30 页总览图" onclick="openLb('overview-all-cases.png', '八案全 30 页真实渲染总览图')" />
    </section>
  </main>

  <div class="lightbox" id="lightbox">
    <img id="lb-img" alt="" />
    <div class="lightbox-bar">
      <span id="lb-cap"></span>
      <button id="lb-close">关闭 (ESC)</button>
    </div>
  </div>

  <script>
    const CASES = {cases_json};
    const expRoot = document.getElementById('expanded-root');
    const lb = document.getElementById('lightbox');
    const lbImg = document.getElementById('lb-img');
    const lbCap = document.getElementById('lb-cap');
    function openLb(src, cap) {{ lbImg.src = src; lbCap.textContent = cap; lb.classList.add('open'); }}
    document.getElementById('lb-close').onclick = () => lb.classList.remove('open');
    lb.onclick = (e) => {{ if (e.target === lb) lb.classList.remove('open'); }};
    document.addEventListener('keydown', (e) => {{ if (e.key === 'Escape') lb.classList.remove('open'); }});

    function focusCase(cid) {{
      const c = CASES.find(x => x.id === cid);
      if (!c) return;
      expRoot.innerHTML = `
        <div class="section-bar">
          <h2>${{c.name}}（${{c.page_count}} 页全览）</h2>
          <a href="pages/${{c.id}}.html" style="font-size:14px;color:#24634D;font-weight:700;text-decoration:none;">打开可交互 HTML ↗</a>
        </div>
        <div class="pages-grid">
          ${{c.pages.map(p => `
            <div class="p-card">
              <img src="thumbs/${{c.id}}-p${{p.page}}.png" alt="${{c.name}} P${{p.page}}" onclick="openLb('thumbs/${{c.id}}-p${{p.page}}.png', '${{c.name}} · 第 0${{p.page}} 页：${{p.title}}')" />
              <div class="p-cap">P0${{p.page}} · ${{p.title}}</div>
            </div>
          `).join('')}}
        </div>
      `;
      expRoot.scrollIntoView({{ behavior: 'smooth', block: 'start' }});
    }}
  </script>
</body>
</html>
"""


def main() -> int:
    draft, source, selected = load_data()
    all_names = {cid: source[cid]["name"] for cid in CASE_ORDER}
    PAGES_DIR.mkdir(parents=True, exist_ok=True)

    manifest_cases = []
    errors = []
    for cid in CASE_ORDER:
        src_case = source[cid]
        draft_case = draft[cid]
        ordered_figs, by_fig = build_gallery(cid, src_case, selected)
        slides, pmaps = BUILDERS[cid](src_case, draft_case, by_fig)
        if not (3 <= len(slides) <= 5):
            errors.append(f"{cid}: page count {len(slides)} out of 3-5")
        doc, meta_payload = wrap_case_html(cid, src_case, draft_case, ordered_figs, slides, pmaps, all_names)
        missing = verify_copy(draft_case, doc)
        if missing:
            errors.append(f"{cid}: missing copy -> {missing}")
        out_path = PAGES_DIR / f"{cid}.html"
        out_path.write_text(doc, encoding="utf-8")
        meta_payload["html_path"] = f"research/frontend-d-final/pages/{cid}.html"
        manifest_cases.append(meta_payload)
        print(f"Generated {out_path.relative_to(ROOT)} ({len(slides)} pages, {len(ordered_figs)} images)")

    manifest = {
        "version": "frontend-d-final",
        "selected_option": "option-d",
        "design_name": "方案 D · 编辑式案例档案",
        "slide_size": {"width": 1600, "height": 900, "aspect": "16:9"},
        "capture_query": "?capture=1",
        "ready_flag": "window.__CASE_READY__",
        "contract": {
            "text_selector": "[data-ppt='text']",
            "image_selector": "[data-ppt='image']",
            "shape_selector": "[data-ppt='shape']",
            "fonts": ["Microsoft YaHei", "Arial"],
        },
        "cases": manifest_cases,
    }
    (OUT_DIR / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    (OUT_DIR / "index.html").write_text(render_index(manifest_cases), encoding="utf-8")
    print("Generated manifest.json and index.html")

    if errors:
        print("ERRORS:")
        for e in errors:
            print(" -", e)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
