"""Build project pages and the portable Taoxichuan sample.

Native CSS/JS implementation inspired by nanogallery2's rectangular mosaic
and MosaicFolio's portfolio cards; no third-party runtime or copied source.
Only source-cases.json and case-copy-draft.json supply project facts and copy.
"""
import base64
import html
import json
import re
import runpy
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TEMPLATES = ROOT / "research/templates"
SELECTION = json.loads((ROOT / "research/selected-assets.json").read_text(encoding="utf-8"))["selection"]
REPORT = runpy.run_path(str(ROOT / "research/report_content.py"))


def escaped(value):
    return html.escape(str(value), quote=True)


def emphasized(value, phrases=None):
    """Emphasize exact plain-text phrases without permitting authored HTML."""
    value = str(value)
    phrases = phrases or []
    if not isinstance(phrases, list) or any(not isinstance(p, str) or not p or p not in value for p in phrases):
        raise ValueError("Every emphasis phrase must occur verbatim in its text")
    if not phrases:
        return escaped(value)
    pattern = re.compile("|".join(re.escape(p) for p in sorted(set(phrases), key=len, reverse=True)))
    parts, start = [], 0
    for match in pattern.finditer(value):
        parts.extend((escaped(value[start:match.start()]), f'<strong>{escaped(match.group())}</strong>'))
        start = match.end()
    parts.append(escaped(value[start:]))
    return ''.join(parts)


def tag_details(copy):
    """Validate standard features or the three-part user document layout."""
    details = copy.get("tag_details")
    document_mode = copy.get("presentation") == "document"
    count = 3 if document_mode else 6
    if not isinstance(details, list) or len(copy["tags"]) != count or len(details) != count:
        raise ValueError(f"Expected {count} tags and tag details: {copy['id']}")
    if len(set(copy["tags"])) != count or [item["label"] for item in details] != copy["tags"]:
        raise ValueError(f"Tag labels must be distinct and match tag_details order: {copy['id']}")
    if document_mode and [item["text"] for item in details] != [p["text"] for p in copy["paragraphs"][1:]]:
        raise ValueError(f"Document feature text must match the three body paragraphs: {copy['id']}")
    for detail in details:
        if not isinstance(detail.get("text"), str) or not detail["text"].strip():
            raise ValueError(f"Missing tag detail text: {copy['id']}")
        emphasized(detail["text"], detail.get("emphasis"))
        if not detail.get("source_refs"):
            raise ValueError(f"Missing tag source references: {copy['id']}")
        for source in detail["source_refs"]:
            url = source.get("url", "")
            local_document = source.get("type") == "user-document" and not url
            if not source.get("title") or not (local_document or str(url).startswith(("https://", "http://"))):
                raise ValueError(f"Invalid tag source reference: {copy['id']}")
    return details


def link(value, url):
    if not url:
        return escaped(value)
    if not str(url).startswith(("https://", "http://")):
        raise ValueError(f"Unexpected external URL: {url!r}")
    return (f'<a href="{escaped(url)}" target="_blank" '
            f'rel="noopener noreferrer">{escaped(value)}</a>')


def image_details(image):
    """Preserve source fields; an absent licence is not permission to reuse."""
    rows = [
        ("图像性质", escaped(image["kind"])),
        ("来源", link(image.get("originLabel", "原资料未注明"), image.get("sourceUrl"))),
        ("作者 / 署名", escaped(image.get("credit", "原资料未注明"))),
        ("许可", link(image.get("license", "原资料未注明"), image.get("licenseUrl"))),
    ]
    if image.get("modification"):
        rows.append(("处理说明", escaped(image["modification"])))
    if image.get("ai_label"):
        rows.append(("AI 标记", escaped(image["ai_label"])))
    elif image.get("generated"):
        rows.append(("AI 标记", "AI 生成"))
    return '<dl class="image-metadata">' + ''.join(
        f'<div><dt>{label}</dt><dd>{value}</dd></div>' for label, value in rows
    ) + '</dl>'


def project_page(case, copy, position, cases, embedded=False):
    case_id = case["id"]
    report_mode = copy.get("presentation") == "report"
    if report_mode:
        REPORT["validate_report"](copy)
    elif len(copy["paragraphs"]) != 4:
        raise ValueError(f"Expected four accepted paragraphs: {case_id}")
    details = [] if report_mode else tag_details(copy)
    document_mode = copy.get("presentation") == "document"
    keywords = copy.get("keywords", [])
    if not isinstance(keywords, list) or any(not isinstance(word, str) or not word.strip() for word in keywords) or len(set(keywords)) != len(keywords):
        raise ValueError(f"Keywords must be distinct non-empty text: {case_id}")
    keyword_chips = ('<div class="project-keywords" aria-label="补充关键词"><span class="keywords-label">补充关键词</span>' + ''.join(
        f'<span class="keyword-chip">{escaped(word)}</span>' for word in keywords
    ) + '</div>') if keywords else ''
    paragraph_emphasis = copy.get("paragraph_emphasis", [[], [], [], []])
    if not report_mode and (not isinstance(paragraph_emphasis, list) or len(paragraph_emphasis) != 4):
        raise ValueError(f"Expected four paragraph emphasis lists: {case_id}")
    images = [case["gallery"][number - 1] for number in SELECTION[case_id]]
    if any(image.get("generated") or "AI" in image.get("kind", "") for image in images):
        raise ValueError(f"AI image included in photograph selection: {case_id}")
    tiles, image_sources = [], []
    for index, image in enumerate(images):
        asset = ROOT / image["asset"]
        if not asset.is_file():
            raise FileNotFoundError(asset)
        src = "../" + image["asset"]
        if embedded:
            src = "data:image/webp;base64," + base64.b64encode(asset.read_bytes()).decode("ascii")
        nature = image["kind"]
        is_drawing = any(word in nature for word in ("图解", "规划", "导览", "图纸"))
        detail = image_details(image)
        caption = escaped(image["caption"])
        loading = 'fetchpriority="high"' if index == 0 else 'loading="lazy"'
        tiles.append(f'''<button type="button" class="photo photo-{index + 1}{' is-drawing' if is_drawing else ''}"
  data-index="{index}" data-nature="{escaped(nature)}" data-source-number="{SELECTION[case_id][index]}"
  aria-label="放大图片 {index + 1}：{caption}">
  <img src="{src}" alt="{caption}" width="{image['size'][0]}" height="{image['size'][1]}" {loading} decoding="async">
  <span class="photo-shade" aria-hidden="true"></span>
  <span class="photo-label"><span class="photo-number">{index + 1:02d}</span><span class="photo-nature">{escaped(nature)}</span></span>
  <span class="photo-expand" aria-hidden="true">↗</span>
  <template class="photo-credit">{detail}</template>
</button>''')
        image_sources.append(f'<li id="image-source-{index + 1}"><p class="source-caption"><span>{index + 1:02d}</span>{caption}</p>{detail}</li>')
    tags = ''.join(
        f'<a class="tag tone-{i % 6 + 1 if report_mode else i + 1}" href="#{"section-" + copy["tag_targets"][i] if report_mode else "feature-" + str(i + 1)}">{escaped(tag)}<span aria-hidden="true">↗</span></a>'
        for i, tag in enumerate(copy["tags"])
    )
    features = ''.join(
        f'''<article class="feature tone-{i + 1}" id="feature-{i + 1}" tabindex="-1">
  <h3>{escaped(detail['label'])}</h3>
  <p class="feature-text{' case-paragraph' if document_mode else ''}">{emphasized(detail['text'], detail.get('emphasis'))}</p>
</article>'''
        for i, detail in enumerate(details)
    ) if details else ''.join(
        f'''<article class="feature" id="feature-{i + 1}" tabindex="-1">
  <span class="feature-number">{i + 1:02d}</span>
  <h3>{escaped(paragraph['heading'])}</h3>
  <p class="case-paragraph">{escaped(paragraph['text'])}</p>
</article>'''
        for i, paragraph in enumerate(copy["paragraphs"][1:])
    )
    analysis = ('<details class="analysis-panel"><summary>深入阅读</summary><div class="analysis-content">' + ''.join(
        f'<section class="analysis-section"><h3>{escaped(paragraph["heading"])}</h3>'
        f'<p class="case-paragraph">{emphasized(paragraph["text"], paragraph_emphasis[i + 1])}</p></section>'
        for i, paragraph in enumerate(copy["paragraphs"][1:])
    ) + '</div></details>') if details and not document_mode else ''
    tag_sources = ('<h2>特色资料</h2><div class="tag-source-groups">' + ''.join(
        f'<section class="tag-source-group"><h3>{escaped(detail["label"])}</h3><ul class="source-list">' + ''.join(
            '<li>' + link(source["title"], source.get("url"))
            + (f'<span class="source-publisher">{escaped(source["publisher"])}</span>' if source.get("publisher") else '') + '</li>'
            for source in detail["source_refs"]
        ) + '</ul></section>'
        for detail in details
    ) + '</div>') if details else ''
    if report_mode:
        features = REPORT["render_report_html"](copy)
        tag_sources = REPORT["render_report_sources"](copy)
    overview_block = '' if report_mode else (
        '<div class="overview"><h2 id="notes-title">' + escaped(copy["paragraphs"][0]["heading"])
        + '</h2><p class="case-paragraph">' + emphasized(copy["paragraphs"][0]["text"], paragraph_emphasis[0]) + '</p></div>'
    )
    facts = ''.join(f'<div><dt>{escaped(k)}</dt><dd>{escaped(v)}</dd></div>' for k, v in case["facts"])
    sources = ''.join(
        '<li>' + link(source["title"], source.get("url"))
        + (f'<p>{escaped(source["note"])}</p>' if source.get("note") else '') + '</li>'
        for source in case["sources"]
    )
    previous, following = cases[(position - 1) % len(cases)], cases[(position + 1) % len(cases)]
    case_prefix = "../cases/" if embedded else ""
    related = []
    if not embedded:
        names = {entry["id"]: entry["name"] for entry in cases}
        for point in json.loads((ROOT / "research/lesson-points.json").read_text(encoding="utf-8")):
            members = [ex["project"] for ex in point["examples"]]
            if case_id in members:
                peers = [f'<a href="{escaped(slug)}.html">{escaped(names[slug])}</a>' for slug in members if slug != case_id]
                related.append(f'<p><strong>{escaped(point["short"])}</strong>　' + ' · '.join(peers) + '</p>')
    values = {
        "CSS": (TEMPLATES / "project.css").read_text(encoding="utf-8") + ('\n' + (TEMPLATES / "report.css").read_text(encoding="utf-8") if report_mode else ''),
        "JS": (TEMPLATES / "project.js").read_text(encoding="utf-8"),
        "NAME": escaped(case["name"]), "ENGLISH": escaped(case["en"]),
        "LOCATION": escaped(case["location"]), "THEME": escaped(case["theme"]),
        "CASE_ID": escaped(case_id), "CASE_NUMBER": f"{position + 1:02d}",
        "CASE_TOTAL": f"{len(cases):02d}", "IMAGE_COUNT": str(len(images)),
        "IMAGE_COUNT_PADDED": f"{len(images):02d}", "TAGS": tags,
        "TILES": '\n'.join(tiles), "OVERVIEW_BLOCK": overview_block, "FEATURES": features,
        "ANALYSIS": analysis, "TAG_SOURCES": tag_sources, "KEYWORDS": keyword_chips,
        "FEATURE_TITLE": "" if report_mode else "<h2>借鉴点</h2>",
        "FEATURE_LAYOUT": " report-sections" if report_mode else (" features-document" if document_mode else ""),
        "IMAGE_NOTE": ("图片来源见逐图说明，原文未标注 AI 生成。" if any(g.get("ai_label") for g in images) else "本页未使用 AI 生成图像，图像性质以逐图标注为准。"),
        "LESSON_LINK": ('<section class="related-lessons"><h2>相同借鉴点的其他案例</h2>' + "".join(related) + "</section>") if related else "",
        "FACTS": facts, "IMAGE_SOURCES": '\n'.join(image_sources), "SOURCES": sources,
        "PREVIOUS_URL": case_prefix + previous["id"] + ".html", "PREVIOUS_NAME": escaped(previous["name"]),
        "NEXT_URL": case_prefix + following["id"] + ".html", "NEXT_NAME": escaped(following["name"]),
    }
    template = (TEMPLATES / "project.html").read_text(encoding="utf-8")
    values.update({f'DOWNLOAD_{key}': '' for key in ('BUTTON', 'DIALOG', 'CSS', 'JS')})
    if not embedded:
        values.update(runpy.run_path(str(ROOT / 'research/download_ui.py'))['download_ui']('../', case_id))
    result = re.sub(r"\{\{([A-Z_]+)\}\}", lambda match: values[match[1]], template)
    if re.search(r"\{\{[A-Z_]+\}\}", result):
        raise ValueError("Unfilled project template token")
    return re.sub(r"(?m)^[ \t]+$", "", result)


def main():
    cases = json.loads((ROOT / "research/source-cases.json").read_text(encoding="utf-8"))
    copies = {item["id"]: item for item in json.loads((ROOT / "research/case-copy-draft.json").read_text(encoding="utf-8"))}
    if set(SELECTION) != {case["id"] for case in cases}:
        raise ValueError("Case selection does not match source cases")
    for case in cases:
        chosen = SELECTION[case["id"]]
        if len(chosen) not in {1, 2, 3, 5, 7, 8, 9, 10} or len(set(chosen)) != len(chosen):
            raise ValueError(f"Expected 1, 2, 3, 5, 7, 8, 9 or 10 distinct selected images: {case['id']}")
        if any(not isinstance(n, int) or not 1 <= n <= len(case["gallery"]) for n in chosen):
            raise ValueError(f"Selected image index is outside gallery: {case['id']}")
    destination = ROOT / "cases"
    destination.mkdir(exist_ok=True)
    for position, case in enumerate(cases):
        output = destination / f"{case['id']}.html"
        output.write_text(project_page(case, copies[case["id"]], position, cases), encoding="utf-8", newline="\n")
        print(f"Created cases/{output.name}")
    sample = ROOT / "deliverables/taoxichuan-case-demo.html"
    sample.parent.mkdir(exist_ok=True)
    case = next(case for case in cases if case["id"] == "taoxichuan")
    sample.write_text(project_page(case, copies[case["id"]], cases.index(case), cases, embedded=True), encoding="utf-8", newline="\n")
    print("Created deliverables/taoxichuan-case-demo.html (embedded images, CSS and JS)")


if __name__ == "__main__":
    main()
