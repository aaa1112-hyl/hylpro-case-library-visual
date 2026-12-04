"""Build four editable deep-blue slides from the four village case topics."""
from io import BytesIO
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo
import math
import runpy

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.util import Inches

ROOT = Path(__file__).resolve().parents[1]
helpers = runpy.run_path(str(ROOT / "research/build_downloads.py"))
text, picture, lines = (helpers[key] for key in ("text", "picture", "lines"))


def fitted(slide, content, x, y, width, height, size, color="243042", bold=False):
    while size > 10 and lines(content, width, size) * size * 1.48 + 6 > height * 72:
        size -= 1
    return text(slide, content, x, y, width, height, size, color, bold)


def build(case, output):
    draft, source, photos = case["draft"], case["src"], case["figs_ordered"]
    deck = Presentation()
    deck.slide_width, deck.slide_height = Inches(13.333), Inches(7.5)
    deck.core_properties.title = source["name"]
    compact = len(photos) <= 2
    separate_features = draft.get("presentation") != "document"
    total = (2 if compact else 4) + int(separate_features)

    def page(heading):
        slide = deck.slides.add_slide(deck.slide_layouts[6])
        fill = slide.background.fill
        fill.solid()
        fill.fore_color.rgb = RGBColor.from_string("F5F7FA")
        text(slide, source["name"] + "  /  " + source["location"], .55, .25, 10.9, .55, 14, "1644C4", True)
        text(slide, f"{len(deck.slides):02d} / {total:02d}", 11.6, .25, 1.15, .4, 13, "526071")
        fitted(slide, heading, .55, .97, 12.2, .9, 30, "111827", True)
        fitted(slide, " · ".join(draft["keywords"]), .55, 6.93, 12.2, .36, 12, "1644C4")
        slide.notes_slide.notes_text_frame.text = source.get("copy_provenance", {}).get("title", source["name"])
        return slide

    def cards(heading, items):
        slide = page(heading)
        height = 4.85 if len(items) <= 3 else 2.4
        for i, (label, body) in enumerate(items):
            x, y = .55 + (i % 3) * 4.14, 1.96 + (i // 3) * 2.45
            fitted(slide, label, x, y, 3.88, .60, 17, "1644C4", True)
            fitted(slide, body, x, y + .63, 3.84, height - .66, 16).name = "Case body"

    for n, (p, group) in enumerate(zip(draft["paragraphs"], draft["image_groups"])):
        if compact and n:
            break
        slide = page(p["heading"])
        images = photos if compact else [photos[i - 1] for i in group]
        fitted(slide, p["text"], .55, 1.96, 4.12 if images else 11.9, 4.83, 18).name = "Case body"
        cols = 1 if len(images) == 1 else (2 if len(images) <= 4 else 3)
        w, h = 7.9 / cols, 4.86 / max(1, math.ceil(len(images) / cols))
        for i, image in enumerate(images):
            x, y = 4.87 + (i % cols) * w, 1.93 + (i // cols) * h
            picture(slide, image, x + .05, y, w - .12, h - .58)
            fitted(slide, image["caption"], x + .06, y + h - .53, w - .12, .52, 11, "4E5D73")
            note = slide.notes_slide.notes_text_frame
            note.text += "\n" + "\n".join(str(image[k]) for k in ("kind", "caption", "originLabel", "sourceUrl", "credit", "license", "licenseUrl", "modification", "ai_label") if image.get(k))
    if compact:
        cards("借鉴点", [(p["heading"], p["text"]) for p in draft["paragraphs"][1:]])
    if separate_features:
        cards("借鉴点", [(d["label"], d["text"]) for d in draft["tag_details"]])
    # Fixed ZIP timestamps keep the download manifest stable on identical rebuilds.
    buffer = BytesIO()
    deck.save(buffer)
    with ZipFile(buffer) as source_zip, ZipFile(output, "w") as target:
        for name in source_zip.namelist():
            info = ZipInfo(name, (2026, 12, 1, 0, 0, 0))
            info.compress_type = ZIP_DEFLATED
            target.writestr(info, source_zip.read(name))
    return len(deck.slides)
