"""Audit actual download payloads: complete copy, editable tables, assets, bounds."""
import base64
import hashlib
import json
from pathlib import Path
import re
import zipfile
import runpy
from html.parser import HTMLParser

from pptx import Presentation

ROOT = Path(__file__).resolve().parents[1]


class Page(HTMLParser):
    def __init__(self, content):
        super().__init__()
        self.images, self.texts, self.links = [], [], []
        self.feed(content)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == 'img' and attrs.get('src'):
            self.images.append(attrs['src'])
        if tag == 'a':
            self.links.append(attrs.get('href', ''))

    def handle_data(self, data):
        self.texts.append(data)


def normalize(text):
    return re.sub(r'\s+', '', text)


def required_copy(copy):
    result = copy['tags'] + copy.get('keywords', [])
    result += [value for p in copy.get('paragraphs', []) for value in (p['heading'], p['text'])]
    result += [value for f in copy.get('tag_details', []) for value in (f['label'], f['text'])]
    result += list(copy.get('report_metadata', {}).values())
    for section in copy.get('sections', []):
        result.append(section['heading'])
        for block in section['blocks']:
            result += [cell for row in block['rows'] for cell in row] if block['type'] == 'table' else [block['text']]
    if copy.get('source_note'):
        result.append(copy['source_note'])
    return result


def main():
    copies = {c['id']: c for c in json.loads((ROOT / 'research/case-copy-draft.json').read_text(encoding='utf-8'))}
    cases = {c['id']: c for c in json.loads((ROOT / 'research/source-cases.json').read_text(encoding='utf-8'))}
    selection = json.loads((ROOT / 'research/selected-assets.json').read_text(encoding='utf-8'))['selection']
    manifest = json.loads((ROOT / 'downloads/manifest.json').read_text(encoding='utf-8'))
    compact = manifest.get("html_design", manifest.get("design")) in ("compact-one-page", "research-plate-b")
    compact_cases = {c["id"]: c for c in runpy.run_path(str(ROOT / "research/build_compact_downloads.py"))["content"]()} if compact else {}
    reports = []
    assert {case['id'] for case in manifest['cases']} == set(cases)
    for item in manifest['cases']:
        slug = item['id']
        case, copy = cases[slug], copies[slug]
        for file in item['files'].values():
            content = (ROOT / file['path']).read_bytes()
            assert len(content) == file['size'] < 25 * 1024 * 1024
            assert hashlib.sha256(content).hexdigest() == file['sha256']
        page = Page((ROOT / item['files']['html']['path']).read_text(encoding='utf-8'))
        assert all(url.startswith(('https://', 'http://', '#', 'mailto:')) for url in page.links)
        expected_images = compact_cases[slug]["images"] if compact else [case['gallery'][n - 1] for n in selection[slug]]
        assert len(page.images) == len(expected_images)
        expected_image_bytes = sorted((ROOT / image['asset']).read_bytes() for image in expected_images)
        actual_image_bytes = []
        for src in page.images:
            assert src.startswith('data:image/')
            actual_image_bytes.append(base64.b64decode(src.split(',', 1)[1]))
        assert sorted(actual_image_bytes) == expected_image_bytes
        path = ROOT / item['files']['pptx']['path']
        with zipfile.ZipFile(path) as archive:
            assert archive.testzip() is None
        prs = Presentation(path)
        assert len(prs.slides) == item['slides']
        texts, body_texts, table_cells, notes, pictures = [], [], [], [], 0
        for slide in prs.slides:
            notes.append(slide.notes_slide.notes_text_frame.text)
            for shape in slide.shapes:
                assert shape.left >= 0 and shape.top >= 0
                assert shape.left + shape.width <= prs.slide_width + 10
                assert shape.top + shape.height <= prs.slide_height + 10
                if shape.has_text_frame:
                    texts.append(shape.text_frame.text)
                    if shape.name == 'Case body':
                        body_texts.append(shape.text_frame.text)
                if shape.has_table:
                    for row in shape.table.rows:
                        for cell in row.cells:
                            table_cells.append(cell.text)
                            texts.append(cell.text)
                if shape.shape_type == 13:
                    pictures += 1
        html_text = normalize(''.join(page.texts + page.links))
        ppt_text = normalize(''.join(texts))
        body_text = normalize(''.join(body_texts))
        note_text = normalize(''.join(notes))
        plate = manifest.get('design') == 'research-plate-b'
        required = ([compact_cases[slug]["overview"]] + [v for p in compact_cases[slug]["points"] for v in (p["label"], p["text"])]) if compact else required_copy(copy)
        if plate:
            required += [b['text'] for b in compact_cases[slug]['required_blocks']]
        paragraph_ppt = manifest.get('pptx_design') == 'key-paragraphs'
        for value in required:
            parts = value.splitlines() if value in copy.get('report_metadata', {}).values() else [value]
            assert all(normalize(part) in html_text for part in parts), f'{slug}: missing HTML copy: {value[:50]}'
            if not paragraph_ppt:
                assert all(normalize(part) in ppt_text or normalize(part) in body_text for part in parts), f'{slug}: missing PPT copy: {value[:50]}'
        if paragraph_ppt:
            for block in (b for group in compact_cases[slug]['ppt_pages'] for b in group):
                assert normalize(block['heading']) in ppt_text and normalize(block['text']) in ppt_text, f'{slug}: missing key paragraph: {block["heading"]}'
            assert all(normalize(p['label']) in ppt_text for p in compact_cases[slug]['points'])
        for section in ([] if compact else copy.get('sections', [])):
            for block in section['blocks']:
                if block['type'] == 'table':
                    assert all(normalize(cell) in ppt_text for row in block['rows'] for cell in row), f'{slug}: missing editable table cells'
        for image in expected_images:
            for key in ('kind', 'caption', 'sourceUrl', 'originLabel', 'credit', 'license', 'licenseUrl', 'modification'):
                if image.get(key):
                    assert normalize(image[key]) in html_text, f'{slug}: missing HTML {key}'
                    assert normalize(image[key]) in ppt_text or normalize(image[key]) in body_text or normalize(image[key]) in note_text, f'{slug}: missing PPT {key}'
        assert pictures >= len(expected_images)
        ppt_design = manifest.get('pptx_design', manifest.get('design'))
        uses_native_shapes = ppt_design in ('option-d', 'option-d-deep-cobalt')
        if compact:
            assert 1 <= len(prs.slides) <= 2
            assert len(re.findall(r'class="sheet"', (ROOT / item['files']['html']['path']).read_text(encoding='utf-8'))) == item['chapters']
        else:
            assert len(prs.slides) <= 5 if uses_native_shapes else True
        editable_cells = 0 if compact else sum(len(row) for section in copy.get('sections', []) for block in section['blocks'] if block['type'] == 'table' for row in block['rows'])
        reports.append({'id': slug, 'slides': len(prs.slides), 'embedded_html_images': len(page.images), 'editable_table_cells': editable_cells, 'summary_only': compact and not plate, 'table_representation': 'not applicable' if compact else ('text and shapes' if uses_native_shapes else 'native table'), 'complete_copy_and_credits': True})
    print(json.dumps({'status': 'passed', 'cases': reports}, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
