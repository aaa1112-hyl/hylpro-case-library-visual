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
text = runpy.run_path(str(ROOT / "research/build_downloads.py"))["text"]


def build(case, output):
    draft = case["draft"]
    source = case["src"]
    photos = case["figs_ordered"]
    deck = Presentation()
    deck.slide_width, deck.slide_height = Inches(13.333), Inches(7.5)
    for number, (p, group) in enumerate(zip(draft["paragraphs"], draft["image_groups"]), 1):
        slide = deck.slides.add_slide(deck.slide_layouts[6])
        fill = slide.background.fill
        fill.solid()
        fill.fore_color.rgb = RGBColor.from_string("F5F7FA")
        text(slide, source["name"] + "  /  " + source["location"], .55, .32, 11, .35, 13, "1644C4", True)
        text(slide, f"{number:02d} / 04", 11.7, .32, 1.15, .35, 13, "526071")
        text(slide, p["heading"], .55, .97, 12.2, .8, 31, "111827", True)
        text(slide, p["text"], .55, 2.0, 4.15, 4.49, 17, "243042").name = "Case body"
        text(slide, " · ".join(draft["keywords"]), .55, 6.83, 4.3, .4, 12, "1644C4")
        images = [photos[i - 1] for i in group]
        cols = 1 if len(images) == 1 else (2 if len(images) <= 4 else 3)
        rows = math.ceil(len(images) / cols)
        w, h = 7.95 / cols, 4.95 / rows
        notes = [source["copy_provenance"]["title"], p["text"]]
        for i, image in enumerate(images):
            x, y = 4.88 + (i % cols) * w, 1.90 + (i // cols) * h
            iw, ih = image["size"]
            scale = min((w - .16) / iw, (h - .65) / ih)
            pw, ph = iw * scale, ih * scale
            slide.shapes.add_picture(str(ROOT / image["asset"]),
                Inches(x + (w - pw) / 2), Inches(y + (h - .65 - ph) / 2), Inches(pw), Inches(ph))
            text(slide, image["caption"], x + .06, y + h - .60, w - .12, .59, 11, "4E5D73")
            notes.extend(image[k] for k in ("kind", "caption", "originLabel", "credit", "license", "modification", "ai_label"))
        slide.notes_slide.notes_text_frame.text = "\n".join(notes)
    # Fixed ZIP timestamps keep the download manifest stable on identical rebuilds.
    buffer = BytesIO()
    deck.save(buffer)
    with ZipFile(buffer) as source_zip, ZipFile(output, "w") as target:
        for name in source_zip.namelist():
            info = ZipInfo(name, (2026, 12, 1, 0, 0, 0))
            info.compress_type = ZIP_DEFLATED
            target.writestr(info, source_zip.read(name))
    return len(deck.slides)
