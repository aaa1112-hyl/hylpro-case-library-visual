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


def document_figure(image):
    data = base64.b64encode((ROOT / image["asset"]).read_bytes()).decode("ascii")
    caption = escape(image["caption"])
    credit = " · ".join(image[k] for k in ("kind", "source", "node", "credit", "license", "ai_label", "processing"))
    return (f'<figure class="document-figure"><img loading="lazy" src="data:image/webp;base64,{data}" alt="{caption}">'
            f'<figcaption>{caption}</figcaption><details class="credits"><summary>图片来源与许可</summary>'
            f'{escape(credit)}</details></figure>')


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
    sources = read("lesson-sources.json")
    projects, records = sources["projects"], sources["records"]
    illustrations = {key: document_figure(image) for key, image in sources["figures"].items()}
    profiles = {p["id"]: p for p in read("source-cases.json")}
    sections, archives, point_nav, case_nav = [], [], [], []
    crosslinks = {slug: [] for slug in projects}
    for point in points:
        ident = "point-" + point["id"]
        point_nav.append(link("#" + ident, point["short"]))
        examples = []
        for ex in point["examples"]:
            slug, ref = ex["project"], ex["record"]
            assert ref in projects[slug]["records"], (slug, ref)
            record = records[ref]
            paragraph = record["body"][ex["paragraph"]]
            photos = record.get("figures", [])
            preview = illustrations[photos[0]] if photos else ""
            examples.append(
                '<article class="example"><h3>' + escape(projects[slug]["name"]) + '</h3>'
                '<h4>' + escape(ex["heading"]) + '</h4><blockquote>' + escape(paragraph) +
                '</blockquote><p class="byline">' + escape(record["attribution"]) + '</p>' + preview +
                link("#case-" + slug, "查看项目文案与相关借鉴点 →") + '</article>')
            crosslinks[slug].append(link("#" + ident, point["short"]))
        photo = ""
        if point["photo"]:
            slug, number = point["photo"]
            photo = figure(profiles[slug], number)
        sections.append(f'<section class="panel" id="{ident}" tabindex="-1"><div class="lead">'
                        f'<div><p class="section-type">案例借鉴 · {len(examples)} 个项目</p>'
                        f'<h2>{escape(point["title"])}</h2><p class="method">{escape(point["method"])}</p></div>{photo}</div>'
                        '<div class="examples">' + "".join(examples) + '</div><aside><h3>用于项目策划</h3><p>' +
                        escape(point["application"]) + '</p></aside></section>')
    for slug, project in projects.items():
        assert crosslinks[slug], slug
        name = project["name"]
        case_nav.append(link("#case-" + slug, name))
        readings = []
        for key in project["records"]:
            rec = records[key]
            refs = [link(url, label) for label, url in rec["links"]]
            if rec.get("image"):
                label, url = rec["image"]
                refs.append(link(url, "HTML 原稿所附图片链接 · " + label))
            extras = ""
            if rec.get("focus"):
                extras = '<p class="focus">' + escape(rec["focus"]) + '</p><p class="byline">关键词：' + escape("、".join(rec["keywords"])) + '</p>'
            photos = "".join(illustrations[fid] for fid in rec.get("figures", []))
            if rec.get("image_note"):
                photos += '<p class="byline">' + escape(rec["image_note"]) + " " + link("#case-one-north", "查看对应图解") + '</p>'
            readings.append('<article class="reading"><p class="byline">' + escape(rec["attribution"]) +
                            '</p><h3>' + escape(rec["title"]) + '</h3>' + extras + photos +
                            "".join('<p>' + escape(s) + '</p>' for s in rec["body"]) +
                            '<div class="refs">' + "".join(refs) + '</div></article>')
        if slug == "fuxing":
            policies = "".join('<h4>' + escape(p["title"]) + '</h4><blockquote>' + escape(p["text"]) +
                               '</blockquote>' + link(p["url"], p["label"]) for p in sources["policy_extracts"])
            readings.append('<details class="reading"><summary>Word 所附政策摘录与出处</summary>' + policies + '</details>')
        profile = link("cases/" + slug + ".html", "打开项目图集和原有详页 →") if project.get("profile") else ""
        archives.append(f'<section id="case-{slug}" class="panel archive" tabindex="-1"><p class="section-type">项目文案</p>'
                        f'<h2>{escape(name)}</h2><nav class="tags" aria-label="本案借鉴点">' +
                        "".join(crosslinks[slug]) + '</nav>' + profile + "".join(readings) + '</section>')
    template = (RESEARCH / "templates/lessons.html").read_text(encoding="utf-8")
    values = dict(POINT_NAV="".join(point_nav), CASE_NAV="".join(case_nav), PANELS="".join(sections+archives),
                  POINT_COUNT=str(len(points)), CASE_COUNT=str(len(projects)), FIRST="point-" + points[0]["id"])
    values["TOP_LINKS"] = ('<div><a href="index.html">案例库首页</a>'
                           '<a download="小案例库-案例借鉴.html" href="downloads/lessons.html">下载本稿</a></div>')
    page = re.sub(r"{{([A-Z_]+)}}", lambda match: values[match[1]], template)
    (ROOT / "lessons.html").write_text(page, encoding="utf-8", newline="\n")
    offline = page.replace(values["TOP_LINKS"], "")
    for slug, project in projects.items():
        if project.get("profile"):
            offline = offline.replace(link("cases/" + slug + ".html", "打开项目图集和原有详页 →"), "")
    (ROOT / "downloads").mkdir(exist_ok=True)
    (ROOT / "downloads/lessons.html").write_text(offline, encoding="utf-8", newline="\n")
    print(f'Built {len(points)} lessons, {len(projects)} projects and {len(records)} source texts.')


if __name__ == "__main__":
    main()
