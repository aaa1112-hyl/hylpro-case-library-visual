#!/usr/bin/env python3
"""
HYL 城乡案例库 · 方案四「沉浸式数字特刊长卷」八案最终蓝版生成器
路径：research/html-editorial-blue-final/build.py
- 仅使用 Python 3 标准库
- 完整继承 research/html-editorial-final/build.py（提交 17dfdfe）的全八案正文、55 表格单元格、46 选图、逐图 sourceUrl/licenseUrl/作者/许可/AI 标记与去重来源
- 采用用户确认的「冷白炭灰 + 深邃钴蓝」（基于 T2 加深饱和）语义 Token，零绿色残留，封面中性暗幕不染照片
- 输出 8 份自包含单文件 HTML（cases/<id>.html，图片全部 base64 内嵌，双击 file:// 离线即开）、manifest.json 与八案预览/下载入口 index.html
"""
from __future__ import annotations

import base64
import html
import json
import mimetypes
import re
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
RESEARCH_DIR = ROOT / "research"
OUT_DIR = Path(__file__).resolve().parent
CASES_DIR = OUT_DIR / "cases"
TOKENS_PATH = OUT_DIR / "tokens.json"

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

FORBIDDEN_GREEN_PATTERNS = [
    "#1B6B50",
    "#14221B",
    "#0F4C38",
    "#9EDEC3",
    "#E2F4EC",
    "#EDF4F0",
    "#F4F6F4",
    "#D5E0D9",
    "#DCE5DF",
    "#50655B",
    "#C9D7CE",
    "rgba(14, 26, 20",
    "rgba(20, 34, 27",
    "rgba(27, 107, 80",
]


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
                parts[i] = parts[i].replace(ep, f'<strong class="em-hi">{ep}</strong>')
        res = "".join(parts)
    return res


def encode_data_uri(asset_rel: str) -> str:
    path = ROOT / asset_rel
    mime, _ = mimetypes.guess_type(str(path))
    if not mime:
        mime = {
            ".webp": "image/webp",
            ".jpg": "image/jpeg",
            ".jpeg": "image/jpeg",
            ".png": "image/png",
        }.get(path.suffix.lower(), "application/octet-stream")
    return f"data:{mime};base64,{base64.b64encode(path.read_bytes()).decode('ascii')}"


def build_attr_line(fig: dict[str, Any]) -> str:
    parts = [fig.get("kind", "")]
    credit = fig.get("credit", "")
    lic = fig.get("license", "")
    origin = fig.get("originLabel", "")
    if credit and credit != "原文未注明摄影者或制图者":
        parts.append(f"作者：{credit}")
    if lic and not lic.startswith("原文未注明"):
        parts.append(f"许可：{lic}")
    if len(parts) == 1 and origin:
        parts.append(origin)
    parts.append(fig.get("ai_label", "非AI生成"))
    return " · ".join(p for p in parts if p)


def collect_deduped_sources(cb: dict[str, Any]) -> list[Any]:
    sc, dc = cb["src"], cb["draft"]
    sources = list(sc.get("sources", [])) + list(dc.get("source_refs", []))
    sources += [s for detail in dc.get("tag_details", []) for s in detail.get("source_refs", [])]
    return list({json.dumps(s, ensure_ascii=False, sort_keys=True): s for s in sources}.values())


def load_all_cases() -> dict[str, dict[str, Any]]:
    draft_list = json.loads((RESEARCH_DIR / "case-copy-draft.json").read_text(encoding="utf-8"))
    source_list = json.loads((RESEARCH_DIR / "source-cases.json").read_text(encoding="utf-8"))
    selected = json.loads((RESEARCH_DIR / "selected-assets.json").read_text(encoding="utf-8"))
    draft_map = {c["id"]: c for c in draft_list}
    source_map = {c["id"]: c for c in source_list}
    file_meta = {f["asset"]: f for f in selected.get("files", [])}

    bundle: dict[str, dict[str, Any]] = {}
    for cid in CASE_ORDER:
        sc, dc = source_map[cid], draft_map[cid]
        ordered, by_idx = [], {}
        for fig_i in selected["selection"][cid]:
            g = dict(sc["gallery"][fig_i - 1])
            fm = file_meta.get(g["asset"], {})
            g["fig_index"] = fig_i
            g["data_uri"] = encode_data_uri(g["asset"])
            g["generated"] = bool(fm.get("generated", False))
            g["ai_label"] = "AI生成" if g["generated"] else "非AI生成"
            g["is_diagram"] = g.get("kind", "") in DIAGRAM_KINDS
            g["attr_line"] = build_attr_line(g)
            ordered.append(g)
            by_idx[fig_i] = g
        bundle[cid] = {"id": cid, "src": sc, "draft": dc, "figs_ordered": ordered, "figs": by_idx}
    return bundle


def verify_copy_and_sources(cb: dict[str, Any], html_text: str) -> tuple[list[str], dict[str, int]]:
    dc, figs = cb["draft"], cb["figs_ordered"]
    plain = html.unescape(re.sub(r"<[^>]+>", "", html_text))
    missing: list[str] = []
    source_tables = 0
    source_cells = 0

    mode = dc.get("presentation", "standard")
    if mode == "report":
        for sec in dc["sections"]:
            if sec["heading"] not in plain:
                missing.append(f"sec:{sec['heading']}")
            for b in sec["blocks"]:
                if "text" in b and b["text"] not in plain:
                    missing.append(f"blk:{b['text'][:28]}")
                if "rows" in b:
                    source_tables += 1
                    for r in b["rows"]:
                        for cell in r:
                            source_cells += 1
                            if cell not in plain:
                                missing.append(f"cell:{cell[:28]}")
        if dc.get("source_note") and dc["source_note"] not in plain:
            missing.append("source_note")
    else:
        for p in dc.get("paragraphs", []):
            if p["text"] not in plain:
                missing.append(f"para:{p['heading']}")
        if mode != "document":
            for td in dc.get("tag_details", []):
                if td["text"] not in plain:
                    missing.append(f"tag:{td['label']}")

    for f in figs:
        for key in ("sourceUrl", "licenseUrl"):
            val = f.get(key)
            if val and val not in html_text:
                missing.append(f"fig{f['fig_index']}:{key}")

    for s in collect_deduped_sources(cb):
        if isinstance(s, dict):
            u = s.get("url")
            if u and u not in html_text:
                missing.append(f"src_url:{u[:32]}")

    html_table_elements = len(re.findall(r"<table\b", html_text))
    stats = {
        "source_tables_count": source_tables,
        "source_table_cells_count": source_cells,
        "html_table_elements_count": html_table_elements,
    }
    return missing, stats


def verify_no_green_residue(html_text: str) -> list[str]:
    cleaned = re.sub(r'data:image/[^"]+', "", html_text)
    upper = cleaned.upper()
    return [pat for pat in FORBIDDEN_GREEN_PATTERNS if pat.upper() in upper]


BASE_SEMANTIC_CSS = r"""
*, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }
html { scroll-behavior: smooth; }
body {
  font-family: 'Microsoft YaHei UI', 'Microsoft YaHei', 'Segoe UI', sans-serif;
  color: var(--fg); background: var(--bg);
  -webkit-font-smoothing: antialiased; text-rendering: optimizeLegibility;
  overflow-x: hidden;
}

.ed-progress {
  position: fixed; top: 0; left: 0; height: 4px; width: 0%;
  background: linear-gradient(90deg, var(--accent) 0%, var(--accent-text) 100%);
  z-index: 650; transition: width 0.1s linear;
}

/* Fluid Typography */
.kicker { font-family: Consolas, 'Segoe UI', monospace; font-size: clamp(11px, 0.9vw, 13px); font-weight: 700; letter-spacing: 0.14em; text-transform: uppercase; color: var(--accent-text); }
.display { font-size: clamp(32px, 4.6vw, 66px); font-weight: 700; line-height: 1.1; letter-spacing: -0.02em; }
.headline { font-size: clamp(22px, 2.6vw, 36px); font-weight: 700; line-height: 1.22; letter-spacing: -0.015em; color: var(--fg); }
.subhead { font-size: clamp(16px, 1.55vw, 22px); line-height: 1.5; }
.body-text { font-size: clamp(15.5px, 1.12vw, 18px); line-height: 1.72; color: var(--fg-body); }
.body-compact { font-size: clamp(14.5px, 1.02vw, 16.5px); line-height: 1.64; color: var(--fg-body); }
.em-hi { color: var(--accent-text); font-weight: 700; }
.chip { display: inline-flex; align-items: center; padding: 4px 12px; border-radius: 999px; font-size: 12.5px; font-weight: 600; color: var(--accent-text); background: var(--chip-bg); border: 1px solid var(--chip-border); }

/* Hero Section — Neutral Dark Scrim (zero photo color tint) */
.ed-hero {
  position: relative; min-height: 92vh; display: flex; align-items: flex-end;
  padding: clamp(36px, 5vw, 72px) clamp(18px, 5vw, 72px) 96px; overflow: hidden;
}
.ed-hero-bg { position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; z-index: 0; }
.ed-hero-scrim { position: absolute; inset: 0; z-index: 1; background: var(--hero-scrim); }
.ed-hero-content { position: relative; z-index: 2; width: 100%; max-width: 1180px; margin: 0 auto; color: #FFFFFF; display: flex; flex-direction: column; gap: 16px; }
.hero-kicker { color: var(--hero-accent); }
.hero-sub { color: var(--hero-sub); font-weight: 600; max-width: 48ch; }
.hero-body { color: var(--hero-body); }
.hero-body .em-hi { color: var(--hero-accent); }
.ed-hero-chip { display: inline-flex; align-items: center; padding: 4px 12px; border-radius: 999px; font-size: 12.5px; font-weight: 600; background: rgba(255,255,255,0.14); color: #FFFFFF; border: 1px solid rgba(255,255,255,0.28); }
.ed-hero-intro { background: var(--hero-intro-bg); border: 1px solid rgba(255,255,255,0.16); backdrop-filter: blur(12px); -webkit-backdrop-filter: blur(12px); border-radius: 16px; padding: 18px 22px; max-width: 940px; }
.ed-hero-facts { display: grid; grid-template-columns: repeat(6, 1fr); gap: 10px; margin-top: 6px; }
.ed-hero-kpis { display: grid; grid-template-columns: repeat(4, 1fr); gap: 12px; margin-top: 6px; }
.ed-hero-fact { background: rgba(255,255,255,0.10); border: 1px solid rgba(255,255,255,0.18); backdrop-filter: blur(10px); border-radius: 12px; padding: 11px 13px; }
.ed-hero-fact .fk { font-size: 11px; color: var(--hero-accent); font-weight: 600; }
.ed-hero-fact .fv { font-size: 14px; color: #FFFFFF; font-weight: 700; margin-top: 3px; line-height: 1.32; }
.ed-hero-fact .fv-kpi { font-size: 15.5px; color: var(--hero-accent); font-weight: 700; line-height: 1.34; }
.ed-hero-credit { font-size: 12px; color: var(--hero-credit); margin-top: 2px; }

/* Chapters */
.ed-chapter { padding: clamp(44px, 6vw, 80px) clamp(18px, 5vw, 64px); }
.ed-chapter.alt { background: var(--surface-alt); border-top: 1px solid var(--hair); border-bottom: 1px solid var(--hair); }
.ed-chapter.last-ch { padding-bottom: 116px; }
.ed-inner { width: 100%; max-width: 1180px; margin: 0 auto; display: flex; flex-direction: column; gap: 26px; }
.ed-ch-head { display: flex; align-items: baseline; justify-content: space-between; border-bottom: 2.5px solid var(--accent); padding-bottom: 12px; flex-wrap: wrap; gap: 10px; }

/* Responsive Grids */
.grid-2 { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 24px; align-items: start; }
.grid-3 { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 18px; align-items: stretch; }
.grid-4 { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 14px; align-items: stretch; }
.grid-asym-img { display: grid; grid-template-columns: 1.15fr 1.15fr 0.85fr; gap: 18px; align-items: start; }
.grid-asym-split { display: grid; grid-template-columns: 1.05fr 0.95fr; gap: 26px; align-items: start; }

/* Cards & Light Architectural Callouts */
.ed-card {
  background: var(--surface); border: 1px solid var(--hair); border-radius: 16px;
  padding: 22px 24px; display: flex; flex-direction: column; gap: 10px;
  box-shadow: var(--card-shadow);
}
.ed-chapter.alt .ed-card { background: var(--bg); box-shadow: none; }
.ed-card-sm { padding: 14px 16px; border-radius: 12px; }
.ed-callout {
  padding: 18px 22px; border-radius: 12px;
  background: var(--callout-bg); color: var(--callout-fg);
  border: 1px solid var(--callout-outline); border-left: 4.5px solid var(--callout-border);
  font-size: clamp(15.5px, 1.15vw, 17.5px); font-weight: 600; line-height: 1.64;
}
.ed-callout .em-hi { color: var(--callout-hi); }
.ed-num-row { display: flex; gap: 12px; align-items: baseline; }

/* Photos & Diagrams */
.ed-figure { display: flex; flex-direction: column; gap: 7px; min-width: 0; }
.photo-box { position: relative; overflow: hidden; border-radius: 16px; background: var(--surface-2); cursor: zoom-in; width: 100%; }
.photo-box img { display: block; width: 100%; height: 100%; object-fit: cover; transition: transform 0.5s cubic-bezier(0.16, 1, 0.3, 1); }
.photo-box:hover img { transform: scale(1.02); }
.photo-box.is-diagram { background: #FFFFFF; border: 1px solid var(--hair); }
.photo-box.is-diagram img { object-fit: contain; padding: 10px; }
.photo-box.is-diagram:hover img { transform: scale(1.01); }
.photo-cap { display: flex; justify-content: space-between; align-items: baseline; gap: 10px; font-size: 12.5px; color: var(--fg-muted); line-height: 1.45; flex-wrap: wrap; }
.photo-cap .cap-kind { color: var(--accent-text); font-weight: 700; white-space: nowrap; }
.photo-attr { font-size: 11.5px; color: var(--fg-faint); line-height: 1.4; }

/* Responsive Data Tables */
.data-table-wrap { width: 100%; max-width: 100%; overflow-x: auto; -webkit-overflow-scrolling: touch; border-radius: 10px; border: 1px solid var(--hair); background: var(--surface); }
.data-table { width: 100%; border-collapse: collapse; font-size: clamp(13px, 0.96vw, 15px); line-height: 1.54; }
.data-table th { text-align: left; font-weight: 700; padding: 10px 13px; background: var(--table-head-bg); color: var(--table-head-fg); border-bottom: 2.5px solid var(--table-head-border); white-space: nowrap; }
.data-table td { padding: 9px 13px; border-bottom: 1px solid var(--hair-2); color: var(--fg-body); vertical-align: top; }
.data-table tr:last-child td { border-bottom: none; }
.data-table td:first-child { font-weight: 700; color: var(--accent-text); white-space: nowrap; }

/* Floating Bottom Pill Dock */
.bolt-dock {
  position: fixed; bottom: 16px; left: 50%; transform: translateX(-50%); z-index: 600;
  display: inline-flex; align-items: center; gap: 4px; padding: 6px 10px; max-width: calc(100vw - 16px);
  border-radius: 999px; background: var(--dock-bg); border: 1px solid var(--dock-border);
  backdrop-filter: blur(18px); -webkit-backdrop-filter: blur(18px);
  box-shadow: var(--dock-shadow); transition: opacity 0.25s ease, transform 0.25s ease;
}
body.ui-hidden .bolt-dock { opacity: 0; pointer-events: none; transform: translateX(-50%) translateY(14px); }
.dock-btn {
  display: inline-flex; align-items: center; justify-content: center; gap: 4px;
  height: 32px; min-width: 32px; padding: 0 10px; border-radius: 999px; border: none;
  background: transparent; color: var(--dock-fg); font-family: inherit; font-size: 12.5px; font-weight: 600; cursor: pointer; white-space: nowrap;
  transition: background 0.15s ease, color 0.15s ease;
}
.dock-btn:hover { background: var(--dock-hover); color: var(--accent-text); }
.dock-btn.active { background: var(--accent); color: var(--accent-ink); }
.dock-btn.active:hover { background: var(--accent-hover); color: var(--accent-ink); }
.dock-sep { width: 1px; height: 16px; background: var(--dock-border); margin: 0 2px; flex: 0 0 1px; }
.dock-counter { font-family: Consolas, 'Segoe UI', monospace; font-size: 12px; font-weight: 700; color: var(--accent-text); padding: 0 6px; white-space: nowrap; }

/* Collapsible Slide-Out Chapter Drawer */
.bolt-rail {
  position: fixed; top: 0; left: 0; bottom: 0; width: min(300px, 86vw); z-index: 700;
  background: var(--drawer-bg); border-right: 1px solid var(--dock-border);
  padding: 20px 16px; display: flex; flex-direction: column; gap: 10px;
  transform: translateX(-100%); transition: transform 0.3s cubic-bezier(0.16, 1, 0.3, 1); overflow-y: auto;
}
.bolt-rail.open { transform: translateX(0); box-shadow: 24px 0 60px rgba(0, 0, 0, 0.18); }
.rail-head { display: flex; align-items: center; justify-content: space-between; padding-bottom: 10px; border-bottom: 2px solid var(--accent); }
.rail-item {
  width: 100%; text-align: left; padding: 11px 12px; border-radius: 12px;
  border: 1px solid var(--hair-2); background: var(--bg); color: var(--fg);
  cursor: pointer; display: flex; gap: 10px; align-items: baseline; font-family: inherit;
  transition: border-color 0.15s ease, background 0.15s ease;
}
.rail-item:hover { border-color: var(--chip-border); background: var(--chip-bg); }
.rail-item.active { border-color: var(--accent); border-left: 4px solid var(--accent); background: var(--chip-bg); color: var(--accent-text); }
.rail-num { font-family: Consolas, 'Segoe UI', monospace; font-size: 12px; font-weight: 700; color: var(--accent-text); }
.rail-title { font-size: 13.5px; font-weight: 600; line-height: 1.35; }

/* Sources Modal & Lightbox */
.bolt-modal {
  position: fixed; inset: 0; z-index: 800; background: var(--modal-backdrop);
  backdrop-filter: blur(12px); display: none; align-items: center; justify-content: center; padding: 18px;
}
.bolt-modal.open { display: flex; }
.bolt-modal-card {
  width: min(860px, 96vw); max-height: 86vh; overflow-y: auto;
  border-radius: 20px; background: var(--surface); border: 1px solid var(--hair);
  padding: 24px 28px; color: var(--fg); display: flex; flex-direction: column; gap: 16px;
}
.src-section h4 { font-size: 15px; font-weight: 700; color: var(--accent-text); margin-bottom: 8px; }
.src-note { font-size: 13.5px; color: var(--fg-muted); margin-bottom: 10px; line-height: 1.55; }
.src-list { padding-left: 20px; display: flex; flex-direction: column; gap: 8px; font-size: 13px; color: var(--fg-body); line-height: 1.55; }
.src-list a { color: var(--accent-text); font-weight: 600; word-break: break-all; }
.src-list a:hover { color: var(--accent-hover); }
.src-sub { color: var(--fg-faint); font-size: 12px; }

.bolt-lightbox {
  position: fixed; inset: 0; z-index: 900; background: var(--lightbox-bg);
  display: none; flex-direction: column; align-items: center; justify-content: center; padding: 20px;
}
.bolt-lightbox.open { display: flex; }
.bolt-lightbox img { max-width: 94vw; max-height: 78vh; border-radius: 10px; background: #FFFFFF; object-fit: contain; }
.lb-meta { margin-top: 12px; text-align: center; color: #F4F4F5; max-width: 820px; }
.lb-cap { font-size: 15px; font-weight: 600; }
.lb-attr { font-size: 12px; color: #B4B8BE; margin-top: 4px; }

@media (max-width: 1024px) {
  .ed-hero-facts { grid-template-columns: repeat(3, 1fr); }
  .ed-hero-kpis, .grid-4 { grid-template-columns: repeat(2, 1fr); }
  .grid-3, .grid-asym-img { grid-template-columns: repeat(2, minmax(0, 1fr)); }
}
@media (max-width: 780px) {
  .grid-2, .grid-3, .grid-asym-img, .grid-asym-split { grid-template-columns: 1fr; }
  .ed-hero-facts { grid-template-columns: repeat(2, 1fr); }
  .ed-hero { min-height: 78vh; }
}
@media (max-width: 540px) {
  .ed-hero-kpis, .grid-4 { grid-template-columns: 1fr; }
  .ed-card { padding: 18px 16px; }
  .bolt-dock { padding: 5px 6px; gap: 2px; }
  .dock-btn { padding: 0 8px; font-size: 11.5px; height: 30px; min-width: 28px; }
  .dock-hide-xs { display: none; }
  .data-table th, .data-table td { padding: 7px 9px; font-size: 12.5px; }
  .data-table td:first-child { white-space: normal; min-width: 72px; }
}
@media (prefers-reduced-motion: reduce) {
  html { scroll-behavior: auto; }
  .photo-box img, .bolt-rail, .bolt-dock { transition: none !important; }
}
"""

EDITORIAL_JS = r"""
(function () {
  const sections = Array.from(document.querySelectorAll('.ed-section'));
  const total = sections.length;
  let current = 0;

  const counterEl = document.getElementById('dock-counter');
  const railEl = document.getElementById('bolt-rail');
  const srcModal = document.getElementById('bolt-sources');
  const lb = document.getElementById('bolt-lightbox');
  const lbImg = document.getElementById('lb-img');
  const lbCap = document.getElementById('lb-cap');
  const lbAttr = document.getElementById('lb-attr');
  const railItems = Array.from(document.querySelectorAll('.rail-item'));
  const prog = document.getElementById('ed-progress');

  function syncUI(idx) {
    current = Math.max(0, Math.min(total - 1, idx));
    if (counterEl) counterEl.textContent = (current + 1) + ' / ' + total;
    railItems.forEach((el, i) => el.classList.toggle('active', i === current));
  }
  function goTo(idx, instant) {
    const target = Math.max(0, Math.min(total - 1, idx));
    syncUI(target);
    sections[target].scrollIntoView({ behavior: instant ? 'instant' : 'smooth', block: 'start' });
    try { history.replaceState(null, '', '#' + (target + 1)); } catch (e) {}
  }

  window.__DECK__ = {
    goTo: (n, instant) => goTo(n - 1, Boolean(instant)),
    count: () => total,
    current: () => current + 1,
    openRail: () => railEl && railEl.classList.add('open'),
    openSources: () => srcModal && srcModal.classList.add('open'),
    closeAll: () => { railEl?.classList.remove('open'); srcModal?.classList.remove('open'); lb?.classList.remove('open'); },
  };

  document.getElementById('btn-prev')?.addEventListener('click', () => goTo(current - 1));
  document.getElementById('btn-next')?.addEventListener('click', () => goTo(current + 1));
  document.getElementById('btn-rail')?.addEventListener('click', () => railEl && railEl.classList.toggle('open'));
  document.getElementById('btn-sources')?.addEventListener('click', () => srcModal && srcModal.classList.toggle('open'));
  document.getElementById('btn-top')?.addEventListener('click', () => goTo(0));
  document.querySelectorAll('[data-close]').forEach((b) => {
    b.addEventListener('click', () => document.getElementById(b.getAttribute('data-close'))?.classList.remove('open'));
  });
  railItems.forEach((btn, i) => btn.addEventListener('click', () => { goTo(i); railEl?.classList.remove('open'); }));
  document.querySelectorAll('[data-zoom-img]').forEach((box) => {
    box.addEventListener('click', () => {
      const img = box.querySelector('img');
      if (!img || !lb) return;
      lbImg.src = img.src;
      lbCap.textContent = box.getAttribute('data-caption') || img.alt || '';
      lbAttr.textContent = box.getAttribute('data-attr') || '';
      lb.classList.add('open');
    });
  });
  lb?.addEventListener('click', (e) => { if (e.target === lb) lb.classList.remove('open'); });
  srcModal?.addEventListener('click', (e) => { if (e.target === srcModal) srcModal.classList.remove('open'); });
  document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape') { window.__DECK__.closeAll(); return; }
    if (lb?.classList.contains('open') || srcModal?.classList.contains('open')) return;
    if (e.key === 'ArrowRight' || e.key === 'PageDown') { e.preventDefault(); goTo(current + 1); }
    else if (e.key === 'ArrowLeft' || e.key === 'PageUp') { e.preventDefault(); goTo(current - 1); }
    else if (e.key === 's' || e.key === 'S') railEl?.classList.toggle('open');
    else if (e.key === 'i' || e.key === 'I') srcModal?.classList.toggle('open');
    else if (e.key === 'h' || e.key === 'H') document.body.classList.toggle('ui-hidden');
  });
  window.addEventListener('scroll', () => {
    const max = Math.max(1, document.documentElement.scrollHeight - window.innerHeight);
    if (prog) prog.style.width = Math.min(100, (window.scrollY / max) * 100) + '%';
    let activeIdx = 0;
    sections.forEach((sec, i) => { if (sec.getBoundingClientRect().top <= window.innerHeight * 0.42) activeIdx = i; });
    if (activeIdx !== current) syncUI(activeIdx);
  }, { passive: true });
  const h = parseInt((location.hash || '').replace('#', ''), 10);
  if (h >= 1 && h <= total) goTo(h - 1, true);
  else syncUI(0);
  (async function () {
    try { if (document.fonts && document.fonts.ready) await document.fonts.ready; } catch (e) {}
    const imgs = Array.from(document.querySelectorAll('img')).filter((i) => i.getAttribute('src'));
    await Promise.all(imgs.map((img) => {
      if (img.complete && img.naturalWidth > 0) return img.decode ? img.decode().catch(() => {}) : Promise.resolve();
      return new Promise((r) => { img.addEventListener('load', r, { once: true }); img.addEventListener('error', r, { once: true }); });
    }));
    window.__CASE_READY__ = true;
  })();
})();
"""


def ed_photo(fig: dict[str, Any], h_css: str = "340px") -> str:
    diag = " is-diagram" if fig["is_diagram"] else ""
    box_style = f"min-height:{h_css};max-height:78vh;" if fig["is_diagram"] else f"height:{h_css};"
    return f"""
    <figure class="ed-figure">
      <div class="photo-box{diag}" style="{box_style}" data-zoom-img data-caption="{esc(fig['caption'])}" data-attr="{esc(fig['attr_line'])}">
        <img src="{fig['data_uri']}" alt="{esc(fig['caption'])}" />
      </div>
      <figcaption class="photo-cap">
        <span>{esc(fig['caption'])}</span>
        <span class="cap-kind">[{esc(fig['kind'])}]</span>
      </figcaption>
      <div class="photo-attr">{esc(fig['attr_line'])}（点击放大）</div>
    </figure>
    """


def ed_table(rows: list[list[str]], has_header: bool = True) -> str:
    head = ""
    body_rows = rows
    if has_header and rows:
        head = "<thead><tr>" + "".join(f"<th>{esc(c)}</th>" for c in rows[0]) + "</tr></thead>"
        body_rows = rows[1:]
    body = "<tbody>" + "".join("<tr>" + "".join(f"<td>{esc(c)}</td>" for c in r) + "</tr>" for r in body_rows) + "</tbody>"
    return f'<div class="data-table-wrap"><table class="data-table">{head}{body}</table></div>'


def ed_hero_standard(cb: dict[str, Any], hero_fig: dict[str, Any], extra_keywords: list[str] | None = None) -> str:
    sc, dc = cb["src"], cb["draft"]
    p0 = dc["paragraphs"][0]
    p0_emp = (dc.get("paragraph_emphasis") or [[]])[0] if dc.get("paragraph_emphasis") else None
    facts = "".join(f'<div class="ed-hero-fact"><div class="fk">{esc(k)}</div><div class="fv">{esc(v)}</div></div>' for k, v in sc["facts"])
    chips = "".join(f'<span class="ed-hero-chip">{esc(t)}</span>' for t in dc["tags"] + (extra_keywords or []))
    return f"""
    <section class="ed-section ed-hero">
      <img class="ed-hero-bg" src="{hero_fig['data_uri']}" alt="{esc(hero_fig['caption'])}" />
      <div class="ed-hero-scrim"></div>
      <div class="ed-hero-content">
        <div class="kicker hero-kicker">DIGITAL EDITORIAL · {esc(sc["en"].upper())} · {esc(sc["location"])}</div>
        <h1 class="display" style="color:#FFFFFF;">{esc(sc["name"])}</h1>
        <p class="subhead hero-sub">{esc(sc["title"])} — {esc(sc["summary"])}</p>
        <div style="display:flex;flex-wrap:wrap;gap:8px;">{chips}</div>
        <div class="ed-hero-intro">
          <div class="kicker hero-kicker" style="margin-bottom:6px;">01 {esc(p0["heading"])}</div>
          <p class="body-text hero-body">{highlight(p0["text"], p0_emp)}</p>
        </div>
        <div class="ed-hero-facts">{facts}</div>
        <div class="ed-hero-credit">主图：{esc(hero_fig["caption"])} · {esc(hero_fig["attr_line"])}</div>
      </div>
    </section>
    """


def ed_tag_cards(tds: list[dict[str, Any]], start_idx: int = 1) -> str:
    return "".join(
        f'<div class="ed-card"><span class="kicker">FEATURE {start_idx + i:02d}</span>'
        f'<h3 style="font-size:19px;">{esc(td["label"])}</h3>'
        f'<p class="body-compact">{highlight(td["text"], td.get("emphasis"))}</p></div>'
        for i, td in enumerate(tds)
    )


def render_sources_html(cb: dict[str, Any]) -> str:
    dc, figs = cb["draft"], cb["figs_ordered"]
    sources = collect_deduped_sources(cb)
    src_lis = []
    for i, s in enumerate(sources, 1):
        if isinstance(s, dict):
            title = s.get("title") or s.get("label") or str(s)
            meta = " · ".join(x for x in [s.get("publisher") or s.get("org") or "", s.get("date") or ""] if x)
            url = s.get("url") or ""
            link = f' <a href="{esc(url)}" target="_blank" rel="noopener">{esc(url)}</a>' if url else ""
            note = f"<br/>{esc(s['note'])}" if s.get("note") else ""
            src_lis.append(f"<li><strong>[{i}] {esc(title)}</strong>{f'（{esc(meta)}）' if meta else ''}{link}{note}</li>")
        else:
            src_lis.append(f"<li>[{i}] {esc(str(s))}</li>")
    img_lis = []
    for f in figs:
        fields = [
            ("来源", "originLabel"),
            ("来源链接", "sourceUrl"),
            ("作者", "credit"),
            ("许可", "license"),
            ("许可链接", "licenseUrl"),
            ("处理说明", "modification"),
        ]
        details = []
        for label, key in fields:
            if not f.get(key):
                continue
            value = esc(f[key])
            if key in ("sourceUrl", "licenseUrl"):
                value = f'<a href="{value}" target="_blank" rel="noopener">{value}</a>'
            details.append(f"{label}：{value}")
        details.append("AI 标记：" + esc(f.get("ai_label", "非AI生成")))
        img_lis.append(
            f"<li><strong>图 {f['fig_index']}</strong> [{esc(f.get('kind', ''))}] {esc(f.get('caption', ''))}"
            f"<br/><span class='src-sub'>{'<br/>'.join(details)}</span></li>"
        )
    note = f'<p class="src-note">{esc(dc["source_note"])}</p>' if dc.get("source_note") else ""
    return f"""
      <div class="src-section"><h4>文献与资料来源（{len(src_lis)} 项）</h4>{note}<ol class="src-list">{"".join(src_lis)}</ol></div>
      <div class="src-section"><h4>图像性质、作者、许可与 AI 标记（{len(img_lis)} 张）</h4><ul class="src-list">{"".join(img_lis)}</ul></div>
    """


# ============================================================================
# 8 BESPOKE CASE BUILDERS (Option 4 Digital Editorial Feature)
# ============================================================================

def build_taoxichuan(cb: dict[str, Any]):
    dc, figs = cb["draft"], cb["figs"]
    paras, tds = dc["paragraphs"], dc["tag_details"]
    c1 = ed_hero_standard(cb, figs[3])
    c2 = f"""
    <section class="ed-section ed-chapter alt">
      <div class="ed-inner">
        <div class="ed-ch-head"><h2 class="headline">02—03 工业遗产再用与创作者孵化</h2><span class="kicker">CHAPTER 02 · SPACE &amp; INCUBATION</span></div>
        <div class="grid-2">
          <div class="ed-card"><span class="kicker">02</span><h3 style="font-size:21px;">{esc(paras[1]["heading"])}</h3><p class="body-text">{esc(paras[1]["text"])}</p></div>
          <div class="ed-card"><span class="kicker">03</span><h3 style="font-size:21px;">{esc(paras[2]["heading"])}</h3><p class="body-text">{esc(paras[2]["text"])}</p></div>
        </div>
        <div class="grid-asym-img">
          {ed_photo(figs[2], "320px")}
          {ed_photo(figs[4], "320px")}
          {ed_photo(figs[6], "320px")}
        </div>
      </div>
    </section>
    """
    c3 = f"""
    <section class="ed-section ed-chapter">
      <div class="ed-inner">
        <div class="ed-ch-head"><h2 class="headline">04 公共文化叙事与历史档案对照</h2><span class="kicker">CHAPTER 03 · MEMORY &amp; ARCHIVE</span></div>
        <div class="ed-callout">{esc(paras[3]["heading"])}：{esc(paras[3]["text"])}</div>
        <div class="grid-2">{ed_photo(figs[7], "340px")}{ed_photo(figs[1], "340px")}</div>
        <div class="grid-3">{ed_tag_cards(tds[:3], 1)}</div>
      </div>
    </section>
    """
    c4 = f"""
    <section class="ed-section ed-chapter alt last-ch">
      <div class="ed-inner">
        <div class="ed-ch-head"><h2 class="headline">夜间活力、创业服务与新旧步行串联</h2><span class="kicker">CHAPTER 04 · OPERATIONS &amp; LIVING</span></div>
        {ed_photo(figs[5], "420px")}
        <div class="grid-3">{ed_tag_cards(tds[3:], 4)}</div>
      </div>
    </section>
    """
    return [c1, c2, c3, c4], ["导言：陶溪川项目概况与档案", "工业遗产再用与创作者孵化", "公共文化叙事与历史对照", "创业服务、青年安居与步行网络"]


def build_kendall(cb: dict[str, Any]):
    dc, figs = cb["draft"], cb["figs"]
    paras, tds = dc["paragraphs"], dc["tag_details"]
    c1 = ed_hero_standard(cb, figs[1])
    c2 = f"""
    <section class="ed-section ed-chapter alt">
      <div class="ed-inner">
        <div class="ed-ch-head"><h2 class="headline">02—03 公共空间成网与创业服务嵌入</h2><span class="kicker">CHAPTER 02 · OPEN SPACE &amp; INNOVATION HUB</span></div>
        {ed_photo(figs[4], "300px")}
        <div class="grid-2">
          <div class="ed-card"><span class="kicker">02</span><h3 style="font-size:21px;">{esc(paras[1]["heading"])}</h3><p class="body-text">{esc(paras[1]["text"])}</p></div>
          <div class="ed-card"><span class="kicker">03</span><h3 style="font-size:21px;">{esc(paras[2]["heading"])}</h3><p class="body-text">{esc(paras[2]["text"])}</p></div>
        </div>
        <div class="grid-2">{ed_photo(figs[2], "300px")}{ed_photo(figs[3], "300px")}</div>
      </div>
    </section>
    """
    c3 = f"""
    <section class="ed-section ed-chapter">
      <div class="ed-inner">
        <div class="ed-ch-head"><h2 class="headline">04 多方协同规划与空间研究图解</h2><span class="kicker">CHAPTER 03 · PLANNING &amp; EVIDENCE</span></div>
        <div class="ed-callout">{esc(paras[3]["heading"])}：{esc(paras[3]["text"])}</div>
        <div class="grid-2">{ed_photo(figs[7], "330px")}{ed_photo(figs[5], "330px")}</div>
        <div class="grid-3">{ed_tag_cards(tds[:3], 1)}</div>
      </div>
    </section>
    """
    c4 = f"""
    <section class="ed-section ed-chapter alt last-ch">
      <div class="ed-inner">
        <div class="ed-ch-head"><h2 class="headline">历史演进、主街重构与社区愿景入规</h2><span class="kicker">CHAPTER 04 · PUBLIC SCIENCE &amp; MAIN STREET</span></div>
        {ed_photo(figs[6], "400px")}
        <div class="grid-3">{ed_tag_cards(tds[3:], 4)}</div>
      </div>
    </section>
    """
    return [c1, c2, c3, c4], ["导言：肯德尔创新区概况与档案", "公共空间网络与创业服务嵌入", "多方协同规划与研究图解", "公共科学界面、主街与社区愿景"]


def build_htce(cb: dict[str, Any]):
    sc, dc, figs = cb["src"], cb["draft"], cb["figs"]
    secs = {s["id"]: s for s in dc["sections"]}
    meta = dc["report_metadata"]
    s_ov, s_dev = secs["overview"]["blocks"], secs["development"]["blocks"]
    s_des, s_lay = secs["design"]["blocks"], secs["layout"]["blocks"]
    s_os, s_op = secs["open-space"]["blocks"], secs["operations"]["blocks"]
    s_eco, s_les = secs["ecosystem"]["blocks"], secs["lessons"]["blocks"]

    kpis = "".join(f'<div class="ed-hero-fact"><div class="fv-kpi">{esc(c)}</div></div>' for c in s_ov[1]["rows"][0])
    chips = "".join(f'<span class="ed-hero-chip">{esc(t)}</span>' for t in dc["tags"])

    c1 = f"""
    <section class="ed-section ed-hero">
      <img class="ed-hero-bg" src="{figs[1]['data_uri']}" alt="{esc(figs[1]['caption'])}" />
      <div class="ed-hero-scrim"></div>
      <div class="ed-hero-content">
        <div class="kicker hero-kicker">{esc(meta["location_scale"])} · 数据截至{esc(meta["data_as_of"].strip())}</div>
        <h1 class="display" style="color:#FFFFFF;">{esc(sc["name"])}</h1>
        <p class="subhead hero-sub">{esc(meta["subtitle"].replace(chr(10), " · "))}</p>
        <div style="display:flex;flex-wrap:wrap;gap:7px;">{chips}</div>
        <div class="ed-hero-kpis">{kpis}</div>
        <div class="ed-hero-credit">主图：{esc(figs[1]["caption"])} · {esc(figs[1]["attr_line"])}</div>
      </div>
    </section>
    """
    c2 = f"""
    <section class="ed-section ed-chapter alt">
      <div class="ed-inner">
        <div class="ed-ch-head"><h2 class="headline">01 {esc(secs["overview"]["heading"])} &amp; 02 {esc(secs["development"]["heading"])}</h2><span class="kicker">OVERVIEW &amp; TIMELINE</span></div>
        <div class="grid-2">
          <div style="display:flex;flex-direction:column;gap:16px;">
            <p class="body-text">{esc(s_ov[0]["text"])}</p>
            {ed_table(s_ov[2]["rows"], True)}
            <div class="ed-callout">{esc(s_ov[3]["text"])}</div>
          </div>
          <div style="display:flex;flex-direction:column;gap:16px;">
            <p class="body-text">{esc(s_dev[0]["text"])}</p>
            {ed_table(s_dev[1]["rows"], True)}
          </div>
        </div>
      </div>
    </section>
    """
    c3 = f"""
    <section class="ed-section ed-chapter">
      <div class="ed-inner">
        <div class="ed-ch-head"><h2 class="headline">03 {esc(secs["design"]["heading"])} &amp; 04 {esc(secs["layout"]["heading"])}</h2><span class="kicker">DESIGN &amp; THE STRIP</span></div>
        <div class="grid-2">{ed_photo(figs[2], "310px")}{ed_photo(figs[3], "310px")}</div>
        <div class="grid-2">
          <div style="display:flex;flex-direction:column;gap:14px;">
            <p class="body-text">{esc(s_des[0]["text"])}</p>
            <p class="body-text">{esc(s_des[1]["text"])}</p>
            <div class="kicker">{esc(s_des[2]["text"])}</div>
            <div class="grid-2" style="gap:10px;">
              {"".join(f'<div class="ed-card ed-card-sm"><p class="body-compact">{esc(b["text"])}</p></div>' for b in s_des[3:9])}
            </div>
            <div class="ed-callout">{esc(s_des[9]["text"])}</div>
          </div>
          <div style="display:flex;flex-direction:column;gap:16px;">
            <p class="body-text">{esc(s_lay[0]["text"])}</p>
            {ed_table(s_lay[1]["rows"], True)}
          </div>
        </div>
      </div>
    </section>
    """
    c4 = f"""
    <section class="ed-section ed-chapter alt">
      <div class="ed-inner">
        <div class="ed-ch-head"><h2 class="headline">05 {esc(secs["open-space"]["heading"])} &amp; 06 {esc(secs["operations"]["heading"])}</h2><span class="kicker">OPEN SPACE &amp; OPERATIONS</span></div>
        {ed_photo(figs[4], "360px")}
        <div class="grid-2">
          <div style="display:flex;flex-direction:column;gap:12px;">
            <p class="body-text">{esc(s_os[0]["text"])}</p>
            {"".join(f'<div class="ed-card ed-card-sm"><p class="body-compact">{esc(b["text"])}</p></div>' for b in s_os[1:5])}
            <div class="ed-callout">{esc(s_os[5]["text"])}</div>
          </div>
          <div style="display:flex;flex-direction:column;gap:12px;">
            <p class="body-text">{esc(s_op[0]["text"])}</p>
            <div class="kicker">{esc(s_op[1]["text"])}</div>
            <div class="grid-2" style="gap:10px;">
              {"".join(f'<div class="ed-card ed-card-sm"><p class="body-compact">{esc(b["text"])}</p></div>' for b in s_op[2:6])}
            </div>
            <p class="body-text">{esc(s_op[6]["text"])}</p>
            <div class="ed-callout">{esc(s_op[7]["text"])}</div>
          </div>
        </div>
      </div>
    </section>
    """
    c5 = f"""
    <section class="ed-section ed-chapter last-ch">
      <div class="ed-inner">
        <div class="ed-ch-head"><h2 class="headline">07 {esc(secs["ecosystem"]["heading"])} &amp; 08 {esc(secs["lessons"]["heading"])}</h2><span class="kicker">ECOSYSTEM &amp; TAKEAWAYS</span></div>
        <div class="grid-2">{ed_photo(figs[5], "310px")}{ed_photo(figs[7], "310px")}</div>
        <div class="grid-2">
          <div style="display:flex;flex-direction:column;gap:14px;">
            <p class="body-text">{esc(s_eco[0]["text"])}</p>
            {ed_table(s_eco[1]["rows"], True)}
            <div class="kicker">{esc(s_eco[2]["text"])}</div>
            {"".join(f'<div class="ed-card ed-card-sm"><p class="body-compact">{esc(b["text"])}</p></div>' for b in s_eco[3:7])}
            <div class="ed-callout">{esc(s_eco[7]["text"])}</div>
          </div>
          <div style="display:flex;flex-direction:column;gap:14px;">
            <p class="body-text">{esc(s_les[0]["text"])}</p>
            {"".join(f'<div class="ed-card ed-card-sm"><div class="ed-num-row"><span class="kicker">0{i}</span><p class="body-compact">{esc(b["text"])}</p></div></div>' for i, b in enumerate(s_les[1:6], 1))}
            <div class="ed-callout">{esc(s_les[6]["text"])}</div>
            {ed_photo(figs[6], "280px")}
            <p style="font-size:12.5px;color:var(--fg-faint);line-height:1.55;">{esc(dc.get("source_note", ""))}</p>
          </div>
        </div>
      </div>
    </section>
    """
    return [c1, c2, c3, c4, c5], ["导言：欧洲最智慧的一平方公里", "01 项目概览与 02 开发历程", "03 设计理念与 04 功能布局", "05 开放空间与 06 运营模式", "07 产业生态与 08 借鉴启示"]


def build_one_north(cb: dict[str, Any]):
    dc, figs = cb["draft"], cb["figs"]
    paras, tds = dc["paragraphs"], dc["tag_details"]
    c1 = ed_hero_standard(cb, figs[3])
    c2 = f"""
    <section class="ed-section ed-chapter alt">
      <div class="ed-inner">
        <div class="ed-ch-head"><h2 class="headline">02—03 专业组团协同与长期分期开发</h2><span class="kicker">CHAPTER 02 · MASTERPLAN &amp; PHASING</span></div>
        <div class="grid-2">
          <div class="ed-card"><span class="kicker">02</span><h3 style="font-size:21px;">{esc(paras[1]["heading"])}</h3><p class="body-text">{esc(paras[1]["text"])}</p></div>
          <div class="ed-card"><span class="kicker">03</span><h3 style="font-size:21px;">{esc(paras[2]["heading"])}</h3><p class="body-text">{esc(paras[2]["text"])}</p></div>
        </div>
        <div class="grid-3">
          {ed_photo(figs[1], "270px")}
          {ed_photo(figs[2], "270px")}
          {ed_photo(figs[4], "270px")}
        </div>
      </div>
    </section>
    """
    c3 = f"""
    <section class="ed-section ed-chapter">
      <div class="ed-inner">
        <div class="ed-ch-head"><h2 class="headline">04 多尺度生活配套与组团机制</h2><span class="kicker">CHAPTER 03 · LIVING &amp; CLUSTERS</span></div>
        <div class="ed-callout">{esc(paras[3]["heading"])}：{esc(paras[3]["text"])}</div>
        <div class="grid-2">{ed_photo(figs[5], "330px")}{ed_photo(figs[7], "330px")}</div>
        <div class="grid-3">{ed_tag_cards(tds[:3], 1)}</div>
      </div>
    </section>
    """
    c4 = f"""
    <section class="ed-section ed-chapter alt last-ch">
      <div class="ed-inner">
        <div class="ed-ch-head"><h2 class="headline">历史住区延续、绿廊串联与轨交综合体</h2><span class="kicker">CHAPTER 04 · WESSEX, PARK &amp; TOD</span></div>
        {ed_photo(figs[6], "400px")}
        <div class="grid-3">{ed_tag_cards(tds[3:], 4)}</div>
      </div>
    </section>
    """
    return [c1, c2, c3, c4], ["导言：新加坡纬壹科技城概况", "专业组团协同与长期分期规划", "多尺度生活配套与早期档案", "历史住区、公园网络与轨交上盖"]


def build_caojing(cb: dict[str, Any]):
    dc, figs = cb["draft"], cb["figs"]
    paras = dc["paragraphs"]
    emps = dc.get("paragraph_emphasis", [[], [], [], []])
    c1 = ed_hero_standard(cb, figs[1], extra_keywords=dc.get("keywords"))
    c2 = f"""
    <section class="ed-section ed-chapter alt">
      <div class="ed-inner">
        <div class="ed-ch-head"><h2 class="headline">02 {esc(paras[1]["heading"])} &amp; 03 {esc(paras[2]["heading"])}</h2><span class="kicker">CHAPTER 02 · SPACE &amp; OPC POLICY</span></div>
        <div class="grid-2">
          <div class="ed-card"><span class="kicker">02</span><h3 style="font-size:21px;">{esc(paras[1]["heading"])}</h3><p class="body-text">{highlight(paras[1]["text"], emps[1])}</p></div>
          <div class="ed-card"><span class="kicker">03</span><h3 style="font-size:21px;">{esc(paras[2]["heading"])}</h3><p class="body-text">{highlight(paras[2]["text"], emps[2])}</p></div>
        </div>
        <div class="grid-asym-img">
          {ed_photo(figs[3], "320px")}
          {ed_photo(figs[5], "320px")}
          {ed_photo(figs[4], "320px")}
        </div>
      </div>
    </section>
    """
    c3 = f"""
    <section class="ed-section ed-chapter last-ch">
      <div class="ed-inner">
        <div class="ed-ch-head"><h2 class="headline">04 {esc(paras[3]["heading"])}与片区导览全图</h2><span class="kicker">CHAPTER 03 · CO-PROSPERITY &amp; MAP</span></div>
        <div class="ed-callout">{highlight(paras[3]["text"], emps[3])}</div>
        <div class="grid-4">
          <div class="ed-card ed-card-sm"><span class="kicker">水域与生态</span><strong style="font-size:21px;">近 40% · 4A 景区</strong></div>
          <div class="ed-card ed-card-sm"><span class="kicker">OPC 创业聚合</span><strong style="font-size:21px;">近 30 家 / 400+ 人</strong></div>
          <div class="ed-card ed-card-sm"><span class="kicker">年接待游客</span><strong style="font-size:21px;">突破 60 万人次</strong></div>
          <div class="ed-card ed-card-sm"><span class="kicker">村集体年收入</span><strong style="font-size:21px;color:var(--accent-text);">超 450 万元</strong></div>
        </div>
        {ed_photo(figs[2], "540px")}
      </div>
    </section>
    """
    return [c1, c2, c3], ["导言：漕泾数字游民国际村", "公园里工作生活 · OPC 数字创业", "青银共融与水库村导览全图"]


def build_xinfeng(cb: dict[str, Any]):
    dc, figs = cb["draft"], cb["figs"]
    paras, tds = dc["paragraphs"], dc["tag_details"]
    c1 = ed_hero_standard(cb, figs[3])
    c2 = f"""
    <section class="ed-section ed-chapter alt">
      <div class="ed-inner">
        <div class="ed-ch-head"><h2 class="headline">02—04 林间模块办公、分布网络与科创连接</h2><span class="kicker">CHAPTER 02 · FOREST WORKSPACE SYSTEM</span></div>
        <div class="grid-asym-split">
          <div style="display:flex;flex-direction:column;gap:16px;">
            <div class="ed-card"><span class="kicker">02</span><h3 style="font-size:21px;">{esc(paras[1]["heading"])}</h3><p class="body-text">{esc(paras[1]["text"])}</p></div>
            <div class="ed-card"><span class="kicker">03</span><h3 style="font-size:21px;">{esc(paras[2]["heading"])}</h3><p class="body-text">{esc(paras[2]["text"])}</p></div>
            <div class="ed-card"><span class="kicker">04</span><h3 style="font-size:21px;">{esc(paras[3]["heading"])}</h3><p class="body-text">{esc(paras[3]["text"])}</p></div>
          </div>
          <div style="display:flex;flex-direction:column;gap:18px;">
            {ed_photo(figs[2], "420px")}
            <div class="ed-callout">模力森林承接林下独立办公，科创小院承载共享会议路演，青创之家盘活闲置农宅安居，构成村内步行可达的工作日闭环。</div>
          </div>
        </div>
      </div>
    </section>
    """
    c3 = f"""
    <section class="ed-section ed-chapter last-ch">
      <div class="ed-inner">
        <div class="ed-ch-head"><h2 class="headline">社区启幕实景与六项空间运营特征</h2><span class="kicker">CHAPTER 03 · SIX CORE MECHANISMS</span></div>
        {ed_photo(figs[1], "380px")}
        <div class="grid-3">{ed_tag_cards(tds, 1)}</div>
      </div>
    </section>
    """
    return [c1, c2, c3], ["导言：张江新丰村概况与档案", "林间模块办公与科创网络", "社区启幕实景与六项特征"]


def build_jianghai(cb: dict[str, Any]):
    dc, figs = cb["draft"], cb["figs"]
    paras, tds = dc["paragraphs"], dc["tag_details"]
    c1 = ed_hero_standard(cb, figs[1])
    c2 = f"""
    <section class="ed-section ed-chapter alt">
      <div class="ed-inner">
        <div class="ed-ch-head"><h2 class="headline">02—04 农宅统筹盘活、场景选址与技术反哺</h2><span class="kicker">CHAPTER 02 · SCENARIO-DRIVEN REUSE</span></div>
        {ed_photo(figs[2], "380px")}
        <div class="grid-3">
          <div class="ed-card"><span class="kicker">02</span><h3 style="font-size:21px;">{esc(paras[1]["heading"])}</h3><p class="body-compact">{esc(paras[1]["text"])}</p></div>
          <div class="ed-card"><span class="kicker">03</span><h3 style="font-size:21px;">{esc(paras[2]["heading"])}</h3><p class="body-compact">{esc(paras[2]["text"])}</p></div>
          <div class="ed-card"><span class="kicker">04</span><h3 style="font-size:21px;">{esc(paras[3]["heading"])}</h3><p class="body-compact">{esc(paras[3]["text"])}</p></div>
        </div>
      </div>
    </section>
    """
    c3 = f"""
    <section class="ed-section ed-chapter last-ch">
      <div class="ed-inner">
        <div class="ed-ch-head"><h2 class="headline">现代农宅办公全景与六项机制拆解</h2><span class="kicker">CHAPTER 03 · SIX RURAL MECHANISMS</span></div>
        {ed_photo(figs[3], "360px")}
        <div class="grid-3">{ed_tag_cards(tds, 1)}</div>
      </div>
    </section>
    """
    return [c1, c2, c3], ["导言：南桥江海村概况与档案", "农宅盘活、场景选址与治理", "现代办公全景与六项机制"]


def build_kunshan_chain(cb: dict[str, Any]):
    dc, figs = cb["draft"], cb["figs"]
    paras = dc["paragraphs"]
    emps = dc.get("paragraph_emphasis", [[], [], [], []])
    tds = dc["tag_details"]
    c1 = ed_hero_standard(cb, figs[1])
    c2 = f"""
    <section class="ed-section ed-chapter alt">
      <div class="ed-inner">
        <div class="ed-ch-head"><h2 class="headline">02—03 蓝绿空间串联与闲置节点再用</h2><span class="kicker">CHAPTER 02 · CORRIDOR &amp; NODE REUSE</span></div>
        <div class="grid-2">
          <div class="ed-card"><span class="kicker">02</span><h3 style="font-size:21px;">{esc(paras[1]["heading"])}</h3><p class="body-text">{highlight(paras[1]["text"], emps[1])}</p></div>
          <div class="ed-card"><span class="kicker">03</span><h3 style="font-size:21px;">{esc(paras[2]["heading"])}</h3><p class="body-text">{highlight(paras[2]["text"], emps[2])}</p></div>
        </div>
        <div class="grid-3">
          {ed_photo(figs[4], "280px")}
          {ed_photo(figs[2], "280px")}
          {ed_photo(figs[3], "280px")}
        </div>
      </div>
    </section>
    """
    c3 = f"""
    <section class="ed-section ed-chapter">
      <div class="ed-inner">
        <div class="ed-ch-head"><h2 class="headline">04 建设运营协同与规划原则（上）</h2><span class="kicker">CHAPTER 03 · OPERATIONS &amp; PRINCIPLES</span></div>
        <div class="ed-callout">{esc(paras[3]["heading"])}：{highlight(paras[3]["text"], emps[3])}</div>
        <div class="grid-2">{ed_photo(figs[5], "320px")}{ed_photo(figs[6], "320px")}</div>
        <div class="grid-3">{ed_tag_cards(tds[:3], 1)}</div>
      </div>
    </section>
    """
    c4 = f"""
    <section class="ed-section ed-chapter alt last-ch">
      <div class="ed-inner">
        <div class="ed-ch-head"><h2 class="headline">沿湖慢行步道、驻村设计与驿站网络（下）</h2><span class="kicker">CHAPTER 04 · STATIONS &amp; VILLAGE DESIGN</span></div>
        {ed_photo(figs[7], "400px")}
        <div class="grid-3">{ed_tag_cards(tds[3:], 4)}</div>
      </div>
    </section>
    """
    return [c1, c2, c3, c4], ["导言：昆山之链概况与档案", "蓝绿空间串联与闲置节点再用", "建设运营协同与规划原则", "沿湖步道、驻村设计与驿站网络"]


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


def build_root_vars(tokens: dict[str, str]) -> str:
    lines = [f"  {k}: {v};" for k, v in tokens.items()]
    return ":root {\n" + "\n".join(lines) + "\n}\n"


def render_single_html(tokens_cfg: dict[str, Any], cb: dict[str, Any], chapters_html: list[str], ch_titles: list[str]) -> str:
    sc = cb["src"]
    css = build_root_vars(tokens_cfg["tokens"]) + BASE_SEMANTIC_CSS
    rail_items = "".join(
        f'<button class="rail-item" type="button"><span class="rail-num">{i:02d}</span><span class="rail-title">{esc(t)}</span></button>'
        for i, t in enumerate(ch_titles, 1)
    )
    src_body = render_sources_html(cb)
    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{esc(sc["name"])} · HYL 城乡案例库数字特刊</title>
  <style>{css}</style>
</head>
<body>
  <div class="ed-progress" id="ed-progress"></div>
  <main>
    {"".join(chapters_html)}
  </main>

  <nav class="bolt-dock" aria-label="章节导航">
    <button class="dock-btn" id="btn-rail" type="button" title="章节目录 (S)">☰ <span class="dock-hide-xs">目录</span></button>
    <span class="dock-sep"></span>
    <button class="dock-btn" id="btn-prev" type="button" title="上一章 (←)">←</button>
    <span class="dock-counter" id="dock-counter">1 / {len(chapters_html)}</span>
    <button class="dock-btn" id="btn-next" type="button" title="下一章 (→)">→</button>
    <span class="dock-sep"></span>
    <button class="dock-btn" id="btn-sources" type="button" title="文献来源与图注许可 (I)">来源<span class="dock-hide-xs">与许可</span></button>
    <button class="dock-btn dock-hide-xs" id="btn-top" type="button" title="回到顶部">↑</button>
  </nav>

  <aside class="bolt-rail" id="bolt-rail" aria-label="章节目录">
    <div class="rail-head">
      <div>
        <div class="kicker">DIGITAL EDITORIAL</div>
        <strong style="font-size:16px;">{esc(sc["name"])}</strong>
      </div>
      <button class="dock-btn" type="button" data-close="bolt-rail">✕</button>
    </div>
    {rail_items}
    <div style="margin-top:auto;padding-top:12px;border-top:1px solid var(--hair);font-size:12px;color:var(--fg-faint);line-height:1.5;">
      快捷键：←/→ 切换章节 · S 目录 · I 来源与许可 · H 隐藏底栏 · 点击任意图片放大
    </div>
  </aside>

  <div class="bolt-modal" id="bolt-sources">
    <div class="bolt-modal-card">
      <div style="display:flex;justify-content:space-between;align-items:center;border-bottom:2px solid var(--accent);padding-bottom:12px;gap:12px;">
        <div>
          <div class="kicker">SOURCES &amp; ATTRIBUTION</div>
          <h3 style="font-size:20px;margin-top:4px;">{esc(sc["name"])} · 完整来源、许可与图像性质</h3>
        </div>
        <button class="dock-btn active" type="button" data-close="bolt-sources">关闭 ✕</button>
      </div>
      {src_body}
    </div>
  </div>

  <div class="bolt-lightbox" id="bolt-lightbox">
    <img id="lb-img" alt="" />
    <div class="lb-meta">
      <div class="lb-cap" id="lb-cap"></div>
      <div class="lb-attr" id="lb-attr"></div>
    </div>
  </div>

  <script>{EDITORIAL_JS}</script>
</body>
</html>
"""


def render_index(tokens_cfg: dict[str, Any], cases_meta: list[dict[str, Any]]) -> str:
    total_ch = sum(c["chapter_count"] for c in cases_meta)
    total_img = sum(c["image_count"] for c in cases_meta)
    swatches_html = "".join(
        f'<span class="swatch-pill"><i style="background:{s};"></i>{s}</span>'
        for s in tokens_cfg["swatches"]
    )
    cards = []
    for c in cases_meta:
        cards.append(
            f'<article class="c-card">'
            f'<div class="c-top"><span>{esc(c["en"])}</span><strong>{c["chapter_count"]} 节 · {c["image_count"]} 图 · {c["file_size_kb"]} KB</strong></div>'
            f'<h2 class="c-name">{esc(c["name"])}</h2>'
            f'<div class="c-meta">{esc(c["category"])} / {esc(c["theme"])} · {esc(c["location"])}</div>'
            f'<a class="c-thumb" href="cases/{c["id"]}.html" target="_blank"><img src="thumbs/{c["id"]}-ch1.png" alt="{esc(c["name"])} 封面" loading="lazy" /></a>'
            f'<div class="c-actions">'
            f'<a class="btn-main" href="cases/{c["id"]}.html" target="_blank">在线阅读 ↗</a>'
            f'<a class="btn-dl" href="cases/{c["id"]}.html" download="{c["id"]}.html">下载单文件 HTML</a>'
            f'</div>'
            f'</article>'
        )

    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>HYL 城乡案例库 · 方案四「深邃钴蓝」八案最终下载版</title>
  <style>
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    body {{ font-family: 'Microsoft YaHei UI', 'Microsoft YaHei', sans-serif; background: #F5F7FA; color: #111827; line-height: 1.55; }}
    .hero {{ background: #111827; color: #FFFFFF; padding: 34px 44px 30px; border-bottom: 4px solid #1644C4; }}
    .hero-k {{ font-family: Consolas, monospace; font-size: 12px; letter-spacing: 0.14em; color: #82B3FF; font-weight: 700; }}
    .hero h1 {{ font-size: clamp(24px, 3vw, 36px); margin: 8px 0 10px; }}
    .hero p {{ font-size: 15px; color: #DCE5F2; max-width: 1120px; }}
    .swatches {{ display: flex; flex-wrap: wrap; gap: 8px; margin-top: 14px; }}
    .swatch-pill {{ display: inline-flex; align-items: center; gap: 6px; padding: 4px 10px; border-radius: 999px; background: rgba(255,255,255,0.10); border: 1px solid rgba(255,255,255,0.20); font-family: Consolas, monospace; font-size: 12px; color: #F1F5FA; }}
    .swatch-pill i {{ width: 12px; height: 12px; border-radius: 50%; border: 1px solid rgba(255,255,255,0.35); display: inline-block; }}
    .wrap {{ max-width: 1520px; margin: 0 auto; padding: 28px 32px 60px; display: flex; flex-direction: column; gap: 28px; }}
    .grid-4 {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 18px; }}
    @media (max-width: 1200px) {{ .grid-4 {{ grid-template-columns: repeat(2, 1fr); }} }}
    @media (max-width: 640px) {{ .grid-4 {{ grid-template-columns: 1fr; }} }}
    .c-card {{ background: #FFFFFF; border: 1px solid #D6DFEE; border-top: 4px solid #1644C4; border-radius: 14px; padding: 18px; display: flex; flex-direction: column; gap: 8px; box-shadow: 0 10px 28px -22px rgba(17,24,39,0.16); }}
    .c-top {{ display: flex; justify-content: space-between; font-family: Consolas, monospace; font-size: 11px; color: #0F35A3; font-weight: 700; gap: 8px; }}
    .c-name {{ font-size: 20px; }}
    .c-meta {{ font-size: 13px; color: #4E5D73; }}
    .c-thumb {{ display: block; border-radius: 10px; overflow: hidden; border: 1px solid #D6DFEE; background: #111827; }}
    .c-thumb img {{ width: 100%; height: auto; display: block; aspect-ratio: 16 / 10; object-fit: cover; }}
    .c-actions {{ display: flex; gap: 8px; margin-top: auto; padding-top: 6px; }}
    .btn-main {{ flex: 1; text-align: center; text-decoration: none; background: #1644C4; color: #FFFFFF; font-size: 13px; font-weight: 700; padding: 8px 10px; border-radius: 8px; }}
    .btn-main:hover {{ background: #0C2A85; }}
    .btn-dl {{ text-decoration: none; background: #EAF1FC; color: #0F35A3; border: 1px solid #ADC6FA; font-size: 12.5px; font-weight: 700; padding: 8px 10px; border-radius: 8px; white-space: nowrap; }}
    .btn-dl:hover {{ background: #0F35A3; color: #FFFFFF; border-color: #0F35A3; }}
    .ov-box {{ background: #FFFFFF; border: 1px solid #D6DFEE; border-radius: 14px; padding: 20px 22px; }}
    .ov-box img {{ width: 100%; height: auto; display: block; margin-top: 12px; border-radius: 10px; border: 1px solid #D6DFEE; }}
  </style>
</head>
<body>
  <header class="hero">
    <div class="hero-k">HYL CASE LIBRARY · OPTION 4 FINAL · COOL SLATE &amp; DEEP COBALT</div>
    <h1>方案四 · 沉浸式数字特刊长卷（深邃钴蓝 · 八案最终下载版）</h1>
    <p>共 8 个案例 · {total_ch} 个视觉章节 · {total_img} 张内嵌高清选图。基于确认的 T2 冷白炭灰 + 钴蓝方向，将主强调色加深饱和至 <code>#1644C4</code>、重点文字/活动态加深至 <code>#0F35A3</code>，完整保留原文、55 表格单元格、46 原图与逐图署名许可。每案均为<strong>自包含单文件 HTML</strong>，双击 <code>file://</code> 离线即开。</p>
    <div class="swatches">{swatches_html}</div>
  </header>
  <main class="wrap">
    <section class="grid-4">{"".join(cards)}</section>
    <section class="ov-box">
      <div style="display:flex;justify-content:space-between;align-items:baseline;flex-wrap:wrap;gap:8px;">
        <h2 style="font-size:19px;">原 T2（#2155CD）vs 加深钴蓝（#1644C4 / #0F35A3）改色对照证据</h2>
        <span style="font-size:13px;color:#4E5D73;">同一代表表格页（HTCE）与正文结论页（陶溪川）1440×900 真实渲染对照</span>
      </div>
      <img src="compare/t2-vs-deep-blue.png" alt="原T2与加深钴蓝对照图" />
    </section>
    <section class="ov-box">
      <div style="display:flex;justify-content:space-between;align-items:baseline;flex-wrap:wrap;gap:8px;">
        <h2 style="font-size:19px;">八案最终版真实渲染总览（compare/overview-8cases.png）</h2>
        <span style="font-size:13px;color:#4E5D73;">包含八案封面 + 代表正文/图表/导览图 1440×900 实测截屏</span>
      </div>
      <img src="compare/overview-8cases.png" alt="八案最终版真实渲染总览" />
    </section>
  </main>
</body>
</html>
"""


def main() -> int:
    CASES_DIR.mkdir(parents=True, exist_ok=True)
    tokens_cfg = json.loads(TOKENS_PATH.read_text(encoding="utf-8"))
    bundle = load_all_cases()

    manifest: dict[str, Any] = {
        "version": tokens_cfg["version"],
        "theme_id": tokens_cfg["id"],
        "theme_name": tokens_cfg["name"],
        "primary_accent": tokens_cfg["tokens"]["--accent"],
        "accent_text": tokens_cfg["tokens"]["--accent-text"],
        "cases": [],
    }
    all_ok = True

    for cid in CASE_ORDER:
        cb = bundle[cid]
        sc, dc = cb["src"], cb["draft"]
        chapters_html, ch_titles = BUILDERS[cid](cb)
        html_text = render_single_html(tokens_cfg, cb, chapters_html, ch_titles)
        html_text = '\n'.join(line.rstrip() for line in html_text.splitlines()) + '\n'
        missing, tstats = verify_copy_and_sources(cb, html_text)
        green_hits = verify_no_green_residue(html_text)
        if missing or green_hits:
            all_ok = False
        out_path = CASES_DIR / f"{cid}.html"
        out_path.write_text(html_text, encoding="utf-8")
        size_kb = round(out_path.stat().st_size / 1024)
        sources_count = len(collect_deduped_sources(cb))
        manifest["cases"].append(
            {
                "id": cid,
                "name": sc["name"],
                "en": sc["en"],
                "category": sc["category"],
                "theme": sc["theme"],
                "location": sc["location"],
                "file": f"cases/{cid}.html",
                "file_size_kb": size_kb,
                "chapter_count": len(chapters_html),
                "chapters": ch_titles,
                "image_count": len(cb["figs_ordered"]),
                "deduped_sources_count": sources_count,
                "source_tables_count": tstats["source_tables_count"],
                "source_table_cells_count": tstats["source_table_cells_count"],
                "html_table_elements_count": tstats["html_table_elements_count"],
                "missing_copy_or_sources": missing,
                "green_residue_hits": green_hits,
            }
        )
        status = "OK" if (not missing and not green_hits) else f"ERR(missing={len(missing)},green={len(green_hits)})"
        print(
            f"[blue-final] {cid:14s} | {len(chapters_html)} ch | {len(cb['figs_ordered'])} img | "
            f"src_tbl={tstats['source_tables_count']}({tstats['source_table_cells_count']} cells) html_tbl={tstats['html_table_elements_count']} | "
            f"{size_kb:4d} KB | {status}"
        )

    manifest["totals"] = {
        "cases_count": len(manifest["cases"]),
        "total_chapters": sum(c["chapter_count"] for c in manifest["cases"]),
        "total_images": sum(c["image_count"] for c in manifest["cases"]),
        "total_source_tables": sum(c["source_tables_count"] for c in manifest["cases"]),
        "total_source_table_cells": sum(c["source_table_cells_count"] for c in manifest["cases"]),
        "total_html_table_elements": sum(c["html_table_elements_count"] for c in manifest["cases"]),
        "total_green_residue_hits": sum(len(c["green_residue_hits"]) for c in manifest["cases"]),
    }

    (OUT_DIR / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    (OUT_DIR / "index.html").write_text(render_index(tokens_cfg, manifest["cases"]), encoding="utf-8")
    print(f"Summary: {manifest['totals']}")
    print("ALL VERBATIM COPY, SOURCES & ZERO-GREEN CHECKS PASSED" if all_ok else "CHECK FAILED")
    return 0 if all_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
