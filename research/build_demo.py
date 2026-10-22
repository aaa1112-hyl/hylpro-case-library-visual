"""Build seven project pages and the portable Taoxichuan sample.

Native CSS/JS implementation inspired by nanogallery2's rectangular mosaic
and MosaicFolio's portfolio cards; no third-party runtime or copied source.
Only source-cases.json and case-copy-draft.json supply project facts and copy.
"""
import base64
import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TEMPLATES = ROOT / "research/templates"
SELECTION = {
    "taoxichuan": [3, 4, 2, 6, 5, 7, 1],
    "kendall": [1, 4, 7, 2, 3, 5, 6],
    "htce": [1, 2, 3, 4, 5, 6, 7],
    "one-north": [3, 4, 5, 7, 1, 2, 6],
    "caojing": [1, 3, 4, 5, 2],
    "xinfeng": [3, 2, 1],
    "jianghai": [1, 2, 3],
}


def escaped(value):
    return html.escape(str(value), quote=True)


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
    if image.get("generated"):
        rows.append(("AI 标记", "AI 生成"))
    return '<dl class="image-metadata">' + ''.join(
        f'<div><dt>{label}</dt><dd>{value}</dd></div>' for label, value in rows
    ) + '</dl>'


def project_page(case, copy, position, cases, embedded=False):
    case_id = case["id"]
    if len(copy["paragraphs"]) != 4 or len(copy["tags"]) != 3:
        raise ValueError(f"Expected four paragraphs and three tags: {case_id}")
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
        f'<a class="tag" href="#feature-{i + 1}">{escaped(tag)}<span aria-hidden="true">↗</span></a>'
        for i, tag in enumerate(copy["tags"])
    )
    features = ''.join(
        f'''<article class="feature" id="feature-{i + 1}" tabindex="-1">
  <span class="feature-number">{i + 1:02d}</span>
  <h3>{escaped(paragraph['heading'])}</h3>
  <p class="case-paragraph">{escaped(paragraph['text'])}</p>
</article>'''
        for i, paragraph in enumerate(copy["paragraphs"][1:])
    )
    facts = ''.join(f'<div><dt>{escaped(k)}</dt><dd>{escaped(v)}</dd></div>' for k, v in case["facts"])
    sources = ''.join(
        '<li>' + link(source["title"], source.get("url"))
        + (f'<p>{escaped(source["note"])}</p>' if source.get("note") else '') + '</li>'
        for source in case["sources"]
    )
    previous, following = cases[(position - 1) % len(cases)], cases[(position + 1) % len(cases)]
    case_prefix = "../cases/" if embedded else ""
    values = {
        "CSS": (TEMPLATES / "project.css").read_text(encoding="utf-8"),
        "JS": (TEMPLATES / "project.js").read_text(encoding="utf-8"),
        "NAME": escaped(case["name"]), "ENGLISH": escaped(case["en"]),
        "LOCATION": escaped(case["location"]), "THEME": escaped(case["theme"]),
        "CASE_ID": escaped(case_id), "CASE_NUMBER": f"{position + 1:02d}",
        "CASE_TOTAL": f"{len(cases):02d}", "IMAGE_COUNT": str(len(images)),
        "IMAGE_COUNT_PADDED": f"{len(images):02d}", "TAGS": tags,
        "TILES": '\n'.join(tiles), "OVERVIEW_HEADING": escaped(copy["paragraphs"][0]["heading"]),
        "OVERVIEW": escaped(copy["paragraphs"][0]["text"]), "FEATURES": features,
        "FACTS": facts, "IMAGE_SOURCES": '\n'.join(image_sources), "SOURCES": sources,
        "PREVIOUS_URL": case_prefix + previous["id"] + ".html", "PREVIOUS_NAME": escaped(previous["name"]),
        "NEXT_URL": case_prefix + following["id"] + ".html", "NEXT_NAME": escaped(following["name"]),
    }
    template = (TEMPLATES / "project.html").read_text(encoding="utf-8")
    result = re.sub(r"\{\{([A-Z_]+)\}\}", lambda match: values[match[1]], template)
    if re.search(r"\{\{[A-Z_]+\}\}", result):
        raise ValueError("Unfilled project template token")
    return result


def main():
    cases = json.loads((ROOT / "research/source-cases.json").read_text(encoding="utf-8"))
    copies = {item["id"]: item for item in json.loads((ROOT / "research/case-copy-draft.json").read_text(encoding="utf-8"))}
    if set(SELECTION) != {case["id"] for case in cases}:
        raise ValueError("Case selection does not match source cases")
    destination = ROOT / "cases"
    destination.mkdir(exist_ok=True)
    for position, case in enumerate(cases):
        output = destination / f"{case['id']}.html"
        output.write_text(project_page(case, copies[case["id"]], position, cases), encoding="utf-8")
        print(f"Created cases/{output.name}")
    sample = ROOT / "deliverables/taoxichuan-case-demo.html"
    sample.parent.mkdir(exist_ok=True)
    case = next(case for case in cases if case["id"] == "taoxichuan")
    sample.write_text(project_page(case, copies[case["id"]], cases.index(case), cases, embedded=True), encoding="utf-8")
    print("Created deliverables/taoxichuan-case-demo.html (embedded images, CSS and JS)")


if __name__ == "__main__":
    main()
