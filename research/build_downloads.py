"""Build versioned offline HTML and editable PPTX downloads from accepted copy.

The website only serves static files. python-pptx and Pillow are build-time
dependencies; no API, external CDN, or presentation service is needed at download.
"""
import hashlib
import io
import json
import math
import re
import runpy
import unicodedata
from datetime import datetime
from pathlib import Path
import zipfile

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import MSO_AUTO_SIZE
from pptx.oxml.xmlchemy import OxmlElement
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'downloads'
FONT = 'Microsoft YaHei'
INK, MUTED, ACCENT, PAPER = '172A26', '596C66', '306C5A', 'F7F8F4'


def units(text):
    return sum(1 if unicodedata.east_asian_width(c) in ('W', 'F') else .58 for c in text)


def lines(text, width, size):
    capacity = (width * 72 - 12) / size
    return sum(max(1, math.ceil(units(line) / capacity)) for line in text.split('\n'))


def split_text(text, width, size, max_lines):
    """Split conservatively at sentence boundaries without deleting any text."""
    chunks, current = [], ''
    for part in re.findall(r'.*?[。！？；\n]|.+$', text, re.S):
        if current and lines(current + part, width, size) > max_lines:
            chunks.append(current)
            current = ''
        # A single long sentence must also paginate without shrinking the font.
        for char in part:
            if current and lines(current + char, width, size) > max_lines:
                chunks.append(current)
                current = ''
            current += char
    if current:
        chunks.append(current)
    assert ''.join(chunks) == text
    return chunks


def format_frame(frame, size, color=INK, bold=False):
    frame.word_wrap = True
    frame.auto_size = MSO_AUTO_SIZE.NONE
    for paragraph in frame.paragraphs:
        paragraph.font.name = FONT
        paragraph.font.size = Pt(size)
        paragraph.font.bold = bold
        paragraph.font.color.rgb = RGBColor.from_string(color)
        paragraph.line_spacing = Pt(size * 1.48)
        paragraph.space_after = Pt(6)
        props = paragraph._p.get_or_add_pPr().get_or_add_defRPr()
        for tag in ('a:ea', 'a:cs'):
            element = OxmlElement(tag)
            element.set('typeface', FONT)
            props.append(element)


def text(slide, content, x, y, w, h, size=20, color=INK, bold=False):
    shape = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    frame = shape.text_frame
    frame.margin_left = frame.margin_right = Inches(.02)
    frame.margin_top = frame.margin_bottom = 0
    frame.text = content
    format_frame(frame, size, color, bold)
    return shape


def picture(slide, image, x, y, w, h):
    # Preserve the entire photograph/plan and its aspect ratio. PNG is widely
    # supported by PowerPoint; original WebP assets remain unchanged in the repo.
    with Image.open(ROOT / image['asset']) as original:
        original.thumbnail((2200, 1600))
        buffer = io.BytesIO()
        original.convert('RGB').save(buffer, format='PNG', optimize=True)
        iw, ih = original.size
    scale = min(w / iw, h / ih)
    pw, ph = iw * scale, ih * scale
    buffer.seek(0)
    slide.shapes.add_picture(buffer, Inches(x + (w - pw) / 2), Inches(y + (h - ph) / 2), Inches(pw), Inches(ph))


def image_credit(image):
    fields = [('图像性质', image['kind']), ('图注', image['caption']),
              ('来源', image.get('originLabel', '原资料未注明')),
              ('来源链接', image.get('sourceUrl')), ('作者 / 署名', image.get('credit', '原资料未注明')),
              ('许可', image.get('license', '原资料未注明')), ('许可链接', image.get('licenseUrl')),
              ('处理说明', image.get('modification')),
              ('AI 标记', 'AI 生成' if image.get('generated') else '非 AI 生成（依据既有资料记录）'),
              ('PPT 导出处理', '等比缩至 2200×1600 像素范围内，转为 PNG；完整保留画面，未裁切。')]
    return '\n'.join(f'{key}：{value}' for key, value in fields if value)


class Deck:
    def __init__(self, case):
        self.case = case
        self.prs = Presentation()
        self.prs.slide_width, self.prs.slide_height = Inches(13.333333), Inches(7.5)
        self.prs.core_properties.title = case['name']
        self.prs.core_properties.author = '城市设计小组'
        self.prs.core_properties.created = self.prs.core_properties.modified = datetime(2026, 1, 1)

    def slide(self, heading):
        slide = self.prs.slides.add_slide(self.prs.slide_layouts[6])
        slide.background.fill.solid()
        slide.background.fill.fore_color.rgb = RGBColor.from_string(PAPER)
        text(slide, heading, .65, .42, 12, .8, 27, INK, True)
        text(slide, f"{self.case['name']}   /   {len(self.prs.slides):02d}", .65, 7.08, 12, .25, 9, MUTED)
        return slide

    def prose(self, heading, paragraphs, image=None, size=20):
        width = 6.05 if image else 12
        max_lines = math.floor(5.05 * 72 / (size * 1.48)) - 1
        pages, current, used = [], [], 0
        for paragraph in paragraphs:
            for chunk in split_text(paragraph, width, size, max_lines):
                cost = lines(chunk, width, size) + .65
                if current and used + cost > max_lines + .65:
                    pages.append(current); current, used = [], 0
                current.append(chunk); used += cost
        if current:
            pages.append(current)
        for index, parts in enumerate(pages):
            slide = self.slide(heading + (f'（续 {index}）' if index else ''))
            text(slide, '\n'.join(part.replace('\n', '\v') for part in parts), .65, 1.55, width, 5.18, size).name = 'Case body'
            if image:
                picture(slide, image, 7.1, 1.55, 5.58, 4.35)
                text(slide, image['kind'] + ' · ' + image['caption'], 7.1, 6.03, 5.58, .68, 11, MUTED)
                slide.notes_slide.notes_text_frame.text = image_credit(image)

    def table(self, heading, rows, header):
        cols = len(rows[0])
        widths = [2.35, 9.65] if cols == 2 else [12 / cols] * cols
        size = 16
        row_heights = [max(.55, max(lines(value, widths[j] - .2, size) for j, value in enumerate(row)) * size * 1.48 / 72 + .2) for row in rows]
        start = 1 if header else 0
        pages, current, used = [], ([0] if header else []), (row_heights[0] if header else 0)
        for index in range(start, len(rows)):
            height = row_heights[index]
            if height > 5.25 - (row_heights[0] if header else 0):
                raise ValueError(f'Table row requires a new layout: {self.case["id"]}: {heading}')
            if current and used + height > 5.25:
                pages.append(current); current = [0] if header else []; used = row_heights[0] if header else 0
            current.append(index); used += height
        if current:
            pages.append(current)
        for page, indices in enumerate(pages):
            slide = self.slide(heading + (f'（表续 {page}）' if page else ''))
            table = slide.shapes.add_table(len(indices), cols, Inches(.65), Inches(1.5), Inches(12), Inches(sum(row_heights[i] for i in indices))).table
            table.first_row = header
            for j, width in enumerate(widths):
                table.columns[j].width = Inches(width)
            for i, source_index in enumerate(indices):
                table.rows[i].height = Inches(row_heights[source_index])
                for j, value in enumerate(rows[source_index]):
                    cell = table.cell(i, j)
                    cell.text = value
                    cell.margin_left = cell.margin_right = Inches(.1)
                    cell.margin_top = cell.margin_bottom = Inches(.06)
                    is_header = header and source_index == 0
                    cell.fill.solid()
                    cell.fill.fore_color.rgb = RGBColor.from_string(ACCENT if is_header else ('E6EDE7' if i % 2 == 0 else 'FFFFFF'))
                    format_frame(cell.text_frame, size, 'FFFFFF' if is_header else INK, is_header)

    def save(self, path):
        self.prs.save(path)
        # Stabilize ZIP timestamps for reproducible builds and download hashes.
        with zipfile.ZipFile(path) as archive:
            entries = [(item.filename, archive.read(item)) for item in archive.infolist()]
        with zipfile.ZipFile(path, 'w', zipfile.ZIP_DEFLATED, compresslevel=6) as archive:
            for name, data in entries:
                info = zipfile.ZipInfo(name, date_time=(2026, 1, 1, 0, 0, 0))
                info.compress_type = zipfile.ZIP_DEFLATED
                archive.writestr(info, data)
        return len(self.prs.slides)


def build_deck(case, copy, images, path):
    deck = Deck(case)
    slide = deck.slide('城市设计小组案例库')
    text(slide, case['name'], .65, 2.0, 5.65, 1.7, 32, INK, True)
    text(slide, case['en'], .65, 3.9, 5.65, .8, 16, MUTED)
    text(slide, case['location'], .65, 5.0, 5.65, .6, 18, ACCENT)
    text(slide, ' / '.join(copy['tags'] + copy.get('keywords', [])), .65, 5.75, 5.65, 1, 12, MUTED)
    picture(slide, images[0], 6.65, 1.55, 6.03, 4.7)
    text(slide, images[0]['kind'], 6.65, 6.4, 6.03, .3, 11, MUTED)
    slide.notes_slide.notes_text_frame.text = image_credit(images[0])
    deck.table('项目资料', [list(row) for row in case['facts']], False)
    used_images = 1
    if copy.get('presentation') == 'report':
        metadata = list(copy.get('report_metadata', {}).values())
        if metadata:
            deck.prose('案例分析', metadata)
        for section in copy['sections']:
            pending, heading = [], section['heading']
            for block in section['blocks']:
                if block['type'] == 'paragraph':
                    pending.append(block['text'])
                else:
                    if pending:
                        deck.prose(heading, pending); pending = []
                    if block['type'] == 'subheading':
                        heading = section['heading'] + ' / ' + block['text']
                    else:
                        deck.table(heading, block['rows'], block['header'])
            if pending:
                deck.prose(heading, pending)
        deck.prose('原文资料说明', [copy['source_note']], size=17)
    else:
        for index, paragraph in enumerate(copy['paragraphs']):
            image = images[used_images] if used_images < len(images) else None
            deck.prose(paragraph['heading'], [paragraph['text']], image, size=19)
            if image:
                used_images += 1
        if copy.get('presentation') != 'document':
            for offset in range(0, len(copy['tag_details']), 2):
                slide = deck.slide('项目特色')
                for column, feature in enumerate(copy['tag_details'][offset:offset + 2]):
                    x = .65 + column * 6.25
                    text(slide, feature['label'], x, 1.6, 5.65, .9, 23, ACCENT, True)
                    text(slide, feature['text'], x, 2.8, 5.65, 3.95, 18)
    for index, image in enumerate(images[used_images:], used_images + 1):
        slide = deck.slide(f'项目图集 {index:02d} / {len(images):02d}')
        picture(slide, image, .65, 1.4, 8.4, 5.25)
        text(slide, image['kind'], 9.5, 1.55, 3.15, .7, 17, ACCENT, True)
        text(slide, image['caption'], 9.5, 2.45, 3.15, 2.2, 16)
        text(slide, '来源：' + image.get('originLabel', '原资料未注明') + '\n署名：' + image.get('credit', '原资料未注明') + '\n许可：' + image.get('license', '原资料未注明'), 9.5, 5.0, 3.15, 1.7, 11, MUTED)
        slide.notes_slide.notes_text_frame.text = image_credit(image)
    sources = list(case['sources']) + list(copy.get('source_refs', []))
    sources += [ref for feature in copy.get('tag_details', []) for ref in feature.get('source_refs', [])]
    seen, source_texts = set(), []
    for source in sources:
        content = '\n'.join(str(source[k]) for k in ('title', 'publisher', 'url', 'note') if source.get(k))
        if content not in seen:
            seen.add(content); source_texts.append(content)
    deck.prose('案例资料与正文来源', source_texts, size=13)
    deck.prose('逐图来源与许可', [f'图 {index:02d}\n' + image_credit(image) for index, image in enumerate(images, 1)], size=13)
    return deck.save(path)


def main():
    # The selected design is now option D. Its validated files and source hashes
    # are maintained by the browser-to-editable-PPT conversion workflow.
    runpy.run_path(str(ROOT / 'research/build_d_downloads.py'), run_name='__main__')
    return

def build_legacy_downloads():
    OUT.mkdir(exist_ok=True)
    cases = json.loads((ROOT / 'research/source-cases.json').read_text(encoding='utf-8'))
    copies = {item['id']: item for item in json.loads((ROOT / 'research/case-copy-draft.json').read_text(encoding='utf-8'))}
    builder = runpy.run_path(str(ROOT / 'research/build_demo.py'))
    manifest = {'version': 1, 'cases': []}
    for position, case in enumerate(cases):
        slug = case['id']
        images = [case['gallery'][n - 1] for n in builder['SELECTION'][slug]]
        # Download files deliberately omit the online download UI and use only
        # embedded assets. Cross-case navigation points back to the online site.
        page = builder['project_page'](case, copies[slug], position, cases, embedded=True)
        page = re.sub(r'href="\.\./([^"#]+)"', r'href="https://visual-library.hylpro.com/\1"', page)
        page = page.replace('<details ', '<details open ')
        page = page.replace('</style>', '\n@media print{.reference{display:block!important}.source-panel,.source-content,.source-caption,.image-metadata dd,.facts dd{color:#222}.analysis-content{display:block}.analysis-section{break-inside:avoid}}\n</style>')
        html_path, ppt_path = OUT / f'{slug}.html', OUT / f'{slug}.pptx'
        html_path.write_text(page, encoding='utf-8', newline='\n')
        count = build_deck(case, copies[slug], images, ppt_path)
        files = {}
        for fmt, path in [('html', html_path), ('pptx', ppt_path)]:
            data = path.read_bytes()
            if len(data) > 25 * 1024 * 1024:
                raise ValueError(f'Download exceeds hosting limit: {path.name}')
            files[fmt] = {'path': path.relative_to(ROOT).as_posix(), 'size': len(data), 'sha256': hashlib.sha256(data).hexdigest()}
        manifest['cases'].append({'id': slug, 'name': case['name'], 'location': case['location'], 'cover': images[0]['asset'], 'slides': count, 'files': files})
        print(f'Built downloads: {slug}, {count} slides')
    (OUT / 'manifest.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


if __name__ == '__main__':
    main()
