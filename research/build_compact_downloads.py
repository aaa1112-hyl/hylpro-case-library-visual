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
                           sources=refs, evidence=evidence))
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
        manifest = {'version': 4, 'design': 'compact-one-page', 'html_design': 'compact-one-page',
                    'pptx_design': 'compact-one-page', 'cases': []}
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
                cover=case['images'][0]['asset'], slides=1, chapters=1, files=files))
        (ROOT / 'downloads/manifest.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=2)+'\n', encoding='utf-8', newline='\n')
        rows = ''.join(f'<li>{e(c["name"])}　<a href="{c["id"]}.html">HTML</a>　<a href="{c["id"]}.pptx">PPT</a></li>' for c in cases)
        index = '<!doctype html><html lang="zh-CN"><meta charset="utf-8"><title>案例摘要下载</title><h1>案例摘要下载</h1><p>每案一页，图文与借鉴点对应。</p><ul>' + rows + '</ul></html>'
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
        report = {'status': 'packaged', 'design': 'compact-one-page', 'cases': manifest['cases']}
        (ROOT / 'docs/download-editorial-package-qa.json').write_text(json.dumps(report, ensure_ascii=False, indent=2)+'\n', encoding='utf-8', newline='\n')
    print(f'Built {len(cases)} one-page HTML and editable PPTX downloads')


if __name__ == '__main__':
    main()
