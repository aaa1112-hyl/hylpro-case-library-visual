"""One-page case exports from accepted copy and current lesson relationships."""
import base64
import hashlib
import html
import json
import os
import re
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import zipfile

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
e = html.escape


def read(name):
    return json.loads((ROOT / name).read_text(encoding='utf-8'))


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def paragraph_lines(text):
    # Explicit, editable line breaks keep Chinese punctuation with its phrase.
    # The 31-character measure leaves room inside the 692 px / 16 pt column.
    tokens = re.findall(r'[A-Za-z0-9][A-Za-z0-9@._/\-]*|.', text)
    width = lambda value: sum(0.7 if ord(ch) < 128 else 1 for ch in value)
    closing = '，。；：！？、）】》”’%'
    opening = '（【《“‘'
    lines, line = [], []
    for token in tokens:
        if line and width(''.join(line) + token) > 31:
            if token in closing and width(''.join(line) + token) <= 32:
                line.append(token)
                continue
            carry = []
            if token in closing or line[-1] in opening:
                carry.insert(0, line.pop())
            lines.append(line)
            line = carry
        line.append(token)
    if line:
        lines.append(line)
    if len(lines) > 1:
        while width(''.join(lines[-1])) < 6 and len(lines[-2]) > 1:
            lines[-1].insert(0, lines[-2].pop())
        while lines[-1][0] in closing and len(lines[-2]) > 1:
            lines[-1].insert(0, lines[-2].pop())
    return [''.join(line) for line in lines]


def paragraph_height(text):
    return len(paragraph_lines(text)) * 29 + 4


def ppt_pages(copy):
    if copy.get('sections'):
        # Keep the supplied HTCE report's central spatial and operating paragraphs.
        references = [(0, 0), (3, 0), (4, 1), (5, 4), (5, 6)]
        blocks = [dict(heading=copy['sections'][s]['heading'], text=copy['sections'][s]['blocks'][b]['text']) for s, b in references]
        blocks[3]['heading'] = '共享研发设施'
    else:
        blocks = []
        for paragraph in copy['paragraphs']:
            if not any(paragraph['text'] in b['text'] for b in blocks):
                blocks.append(dict(paragraph))
    for block in blocks:
        block['display_text'] = '\n'.join(paragraph_lines(block['text']))
        block['height'] = paragraph_height(block['text'])
    def height(group):
        return sum(32 + paragraph_height(b['text']) for b in group) + 18 * (len(group) - 1)
    if height(blocks) <= 480:
        return [blocks]
    split = min(range(1, len(blocks)), key=lambda n: max(height(blocks[:n]), height(blocks[n:])))
    pages = [blocks[:split], blocks[split:]]
    assert max(map(height, pages)) <= 480, 'Key paragraphs need a different layout'
    return pages


def content():
    copies = {c['id']: c for c in read('research/case-copy-draft.json')}
    points = read('research/lesson-points.json')
    records = read('research/lesson-sources.json')['records']
    selected = read('research/selected-assets.json')['selection']
    result = []
    for source in read('research/source-cases.json'):
        slug = source['id']
        summary = copies[slug]['download_summary']
        lessons, evidence = [], []
        for point in points:
            for example in point['examples']:
                if example['project'] == slug:
                    lessons.append({'label': point['short'], 'text': example['heading']})
                    record = records[example['record']]
                    evidence.append(record['attribution'] + '\n' + record['body'][example['paragraph']])
        assert 1 <= len(lessons) <= 4, slug
        assert set(summary['image_numbers']) <= set(selected[slug]), slug
        images = [source['gallery'][i - 1] for i in summary['image_numbers']]
        refs = list(source['sources'])
        refs.extend(ref for detail in copies[slug].get('tag_details', []) for ref in detail['source_refs'])
        refs = list({json.dumps(ref, ensure_ascii=False, sort_keys=True): ref for ref in refs}.values())
        result.append(dict(id=slug, name=source['name'], location=source['location'], category=source['category'],
                           overview=summary['overview'], points=lessons, images=images,
                           sources=refs, evidence=evidence, ppt_pages=ppt_pages(copies[slug])))
    return result


def credit(image):
    return '\n'.join(str(image[key]) for key in ('caption', 'kind', 'originLabel', 'sourceUrl', 'credit',
                    'license', 'licenseUrl', 'modification', 'ai_label') if image.get(key))


def render_html(case):
    figures = []
    for image in case['images']:
        path = ROOT / image['asset']
        mime = 'image/jpeg' if path.suffix.lower() in ('.jpg', '.jpeg') else 'image/' + path.suffix[1:]
        uri = f'data:{mime};base64,' + base64.b64encode(path.read_bytes()).decode('ascii')
        figures.append(f'<figure><img src="{uri}" alt="{e(image["caption"])}"><figcaption>{e(image["caption"])}<br>{e(image["kind"])}</figcaption></figure>')
    lessons = ''.join(f'<section class="point"><h2>{e(p["label"])}</h2><p>{e(p["text"])}</p></section>' for p in case['points'])
    references = ''.join('<p>' + e(s['title']) + (' <a href="' + e(s['url'], quote=True) + '">查看来源</a>' if s.get('url') else '') + '</p>' for s in case['sources'])
    credits = ''.join('<h3>' + e(im['caption']) + '</h3><p>' + e(credit(im)).replace('\n', '<br>') + '</p>' for im in case['images'])
    css = (ROOT / 'research/templates/compact-download.css').read_text(encoding='utf-8')
    return f'''<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(case['name'])}｜案例摘要</title><style>{css}</style></head>
<body><main class="sheet"><header><p class="location">{e(case['location'])}　{e(case['category'])}</p><h1>{e(case['name'])}</h1></header>
<div class="content"><div class="prose"><p class="overview">{e(case['overview'])}</p><div class="points">{lessons}</div></div><div class="figures">{''.join(figures)}</div></div>
<footer>城市设计小组案例库　案例摘要　图片性质与许可见来源说明</footer></main>
<details class="credits"><summary>来源与图片许可</summary><div>{references}{credits}</div></details></body></html>'''


def archive(path, entries):
    with zipfile.ZipFile(path, 'w', zipfile.ZIP_DEFLATED) as z:
        for name, file in entries:
            info = zipfile.ZipInfo(name, (2026, 12, 4, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(info, file.read_bytes())


def main():
    cases = content()
    # The runtime location follows the Python executable selected for the build.
    runtime = Path(sys.executable).parent.parent
    node = runtime / 'node/bin/node.exe'
    modules = runtime / 'node/node_modules'
    if not node.exists():
        raise RuntimeError('Run the build with the configured bundled Python runtime')
    build_parent = ROOT / 'release/compact-build'
    build_parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=build_parent) as tmp:
        work = Path(tmp)
        prepared = []
        for case in cases:
            item = dict(case)
            item['prepared_images'] = []
            for i, image in enumerate(case['images']):
                path = work / f'{case["id"]}-{i}.png'
                with Image.open(ROOT / image['asset']) as im:
                    im.thumbnail((1800, 1400))
                    im.convert('RGB').save(path, optimize=True)
                item['prepared_images'].append(str(path))
            prepared.append(item)
        (work / 'content.json').write_text(json.dumps(prepared, ensure_ascii=False), encoding='utf-8')
        env = dict(os.environ, RUNTIME_NODE_MODULES=str(modules), RUNTIME_PYTHON=sys.executable)
        subprocess.run([str(node), '--check', str(ROOT / 'research/build_compact_decks.mjs')], check=True, env=env)
        subprocess.run([str(node), str(ROOT / 'research/build_compact_decks.mjs'), str(work)], check=True, env=env)
        manifest = {'version': 5, 'design': 'compact-key-paragraphs', 'html_design': 'compact-one-page',
                    'pptx_design': 'key-paragraphs', 'cases': []}
        for case in cases:
            slug = case['id']
            page = render_html(case)
            for folder in ('downloads', 'deliverables/deep-blue', 'deliverables/html-editorial/cases'):
                target = ROOT / folder
                target.mkdir(parents=True, exist_ok=True)
                (target / f'{slug}.html').write_text(page, encoding='utf-8', newline='\n')
            for folder in ('downloads', 'deliverables/deep-blue'):
                shutil.copyfile(work / 'final' / f'{slug}.pptx', ROOT / folder / f'{slug}.pptx')
            files = {}
            for fmt in ('html', 'pptx'):
                file = ROOT / 'downloads' / f'{slug}.{fmt}'
                files[fmt] = dict(path=file.relative_to(ROOT).as_posix(), size=file.stat().st_size, sha256=digest(file))
            manifest['cases'].append(dict(id=slug, name=case['name'], location=case['location'],
                cover=case['images'][0]['asset'], slides=len(case['ppt_pages']), chapters=1, files=files))
        (ROOT / 'downloads/manifest.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=2)+'\n', encoding='utf-8', newline='\n')
        rows = ''.join(f'<li>{e(c["name"])}　<a href="{c["id"]}.html">HTML</a>　<a href="{c["id"]}.pptx">PPT</a></li>' for c in cases)
        index = '<!doctype html><html lang="zh-CN"><meta charset="utf-8"><title>案例图文下载</title><h1>案例图文下载</h1><p>HTML 为一页摘要；PPT 保留关键原文段落，每案 1–2 页，文字与图片可编辑。</p><ul>' + rows + '</ul></html>'
        combined = ROOT / 'deliverables/deep-blue'
        (combined / 'index.html').write_text(index, encoding='utf-8')
        html_index = index.replace('href="', 'href="cases/')
        html_index = re.sub(r'　<a href="[^"]+\.pptx">PPT</a>', '', html_index)
        html_folder = ROOT / 'deliverables/html-editorial'
        (html_folder / 'index.html').write_text(html_index, encoding='utf-8')
        archive(ROOT / 'deliverables/case-downloads-deep-blue.zip', [('index.html', combined / 'index.html')] +
                [(f'{c["id"]}.{fmt}', combined / f'{c["id"]}.{fmt}') for c in cases for fmt in ('html','pptx')])
        archive(ROOT / 'deliverables/case-downloads-editorial-html.zip', [('index.html', html_folder / 'index.html')] +
                [(f'cases/{c["id"]}.html', html_folder / 'cases' / f'{c["id"]}.html') for c in cases])
        report = {'status': 'packaged', 'design': manifest['design'], 'cases': manifest['cases']}
        (ROOT / 'docs/download-editorial-package-qa.json').write_text(json.dumps(report, ensure_ascii=False, indent=2)+'\n', encoding='utf-8', newline='\n')
    print(f'Built {len(cases)} one-page HTML and key-paragraph PPTX downloads')


if __name__ == '__main__':
    main()
