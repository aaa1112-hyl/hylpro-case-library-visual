"""Build the self-contained small-library reading edition from points and case sources."""
import base64
import html
import json
import re
from io import BytesIO
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
RESEARCH = ROOT / "research"
escape = html.escape


def read(name):
    return json.loads((RESEARCH / name).read_text(encoding="utf-8"))


def link(url, label):
    return f'<a href="{escape(url, quote=True)}">{escape(label)}</a>'


def figure(case, number):
    img = case["gallery"][number - 1]
    with Image.open(ROOT / img["asset"]) as original:
        preview = original.convert("RGB")
        preview.thumbnail((900, 580))
        buffer = BytesIO()
        preview.save(buffer, "JPEG", quality=82)
    data = base64.b64encode(buffer.getvalue()).decode("ascii")
    credit = " · ".join(img[k] for k in ("kind", "originLabel", "credit", "license", "ai_label") if img.get(k))
    urls = " ".join(link(img[k], label) for k, label in (("sourceUrl", "图片出处"), ("licenseUrl", "许可说明")) if img.get(k))
    return (f'<figure><img src="data:image/jpeg;base64,{data}" alt="{escape(img["caption"])}">'
            f'<figcaption>{escape(case["name"])} · {escape(img["caption"])}</figcaption>'
            f'<details class="credits"><summary>图片来源与许可</summary>{escape(credit)} · 等比缩小预览 {urls}</details></figure>')


def main():
    points = read("lesson-points.json")
    profiles = {p["id"]: p for p in read("source-cases.json")}
    drafts = {p["id"]: p for p in read("case-copy-draft.json")}
    selected = read("selected-assets.json")["selection"]
    projects = profiles
    sections, archives, point_nav, case_nav = [], [], [], []
    crosslinks = {slug: [] for slug in projects}
    previous_group = None
    for point in points:
        group = point["category"] + (" · " + point["module"] if point["module"] else "")
        if group != previous_group:
            point_nav.append("<h3>" + escape(group) + "</h3>")
            previous_group = group
        ident = "point-" + point["id"]
        point_nav.append(link("#" + ident, point["short"]))
        examples = []
        for example in point["examples"]:
            slug = example["project"]
            examples.append('<article class="example"><h3>' + link("#case-" + slug, projects[slug]["name"]) +
                            '</h3><p>' + escape(example["heading"]) + '</p></article>')
            crosslinks[slug].append(link("#" + ident, point["short"]))
        sections.append(f'<section class="panel" id="{ident}" tabindex="-1"><h2>{escape(point["title"])}</h2>'
                        f'<p class="method">{escape(point["method"])}</p><div class="examples">' +
                        "".join(examples) + '</div></section>')
    for slug, project in projects.items():
        name, draft = project["name"], drafts[slug]
        case_nav.append(link("#case-" + slug, name))
        intro = draft["paragraphs"][0]["text"] if draft["paragraphs"] else project["theme"]
        readings = "".join('<article class="reading"><h3>' + escape(d["label"]) + '</h3><p>' +
                           escape(d["text"]) + '</p></article>' for d in draft.get("tag_details", []))
        profile = link("cases/" + slug + ".html", "打开完整案例与图集 →")
        archives.append(f'<section id="case-{slug}" class="panel archive" tabindex="-1"><h2>{escape(name)}</h2>'
                        + profile + '<p>' + escape(intro) + '</p>' + figure(project, selected[slug][0])
                        + '<nav class="tags" aria-label="本案借鉴点">' + "".join(crosslinks[slug]) +
                        '</nav>' + readings + '</section>')
    template = (RESEARCH / "templates/lessons.html").read_text(encoding="utf-8")
    values = dict(POINT_NAV="".join(point_nav), CASE_NAV="".join(case_nav), PANELS="".join(sections+archives),
                  POINT_COUNT=str(len(points)), CASE_COUNT=str(len(projects)), FIRST="point-" + points[0]["id"])
    values["TOP_LINKS"] = ('<div><a href="index.html">案例库首页</a>'
                           '<a download="小案例库-案例借鉴.html" href="downloads/lessons.html">下载本稿</a></div>')
    page = re.sub(r"{{([A-Z_]+)}}", lambda match: values[match[1]], template)
    (ROOT / "lessons.html").write_text(page, encoding="utf-8", newline="\n")
    offline = page.replace(values["TOP_LINKS"], "")
    for slug, project in projects.items():
        offline = offline.replace(link("cases/" + slug + ".html", "打开完整案例与图集 →"), "")
    (ROOT / "downloads").mkdir(exist_ok=True)
    (ROOT / "downloads/lessons.html").write_text(offline, encoding="utf-8", newline="\n")
    print(f'Built {len(points)} lessons, {len(projects)} projects.')


if __name__ == "__main__":
    main()
