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
sys.path.insert(0, str(ROOT / 'research'))
from download_plate import enrich, render_html as render_plate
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
                           sources=refs, evidence=evidence, ppt_pages=[]))
        enrich(result[-1], copies[slug], source, records)
    return result


def credit(image):
    return '\n'.join(str(image[key]) for key in ('caption', 'kind', 'originLabel', 'sourceUrl', 'credit',
                    'license', 'licenseUrl', 'modification', 'ai_label') if image.get(key))


def render_html(case):
    return render_plate(case, credit)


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
        manifest = {'version': 6, 'design': 'research-plate-b', 'html_design': 'research-plate-b',
                    'pptx_design': 'research-plate-b', 'cases': []}
        for case in cases:
            slug = case['id']
            page = render_html(case)
            for folder in ('downloads',):
                target = ROOT / folder
                target.mkdir(parents=True, exist_ok=True)
                (target / f'{slug}.html').write_text(page, encoding='utf-8', newline='\n')
            for folder in ('downloads',):
                shutil.copyfile(work / 'final' / f'{slug}.pptx', ROOT / folder / f'{slug}.pptx')
            files = {}
            for fmt in ('html', 'pptx'):
                file = ROOT / 'downloads' / f'{slug}.{fmt}'
                files[fmt] = dict(path=file.relative_to(ROOT).as_posix(), size=file.stat().st_size, sha256=digest(file))
            manifest['cases'].append(dict(id=slug, name=case['name'], location=case['location'],
                cover=case['images'][0]['asset'], slides=len(case['pages']), chapters=len(case['pages']), images=len(case['images']), files=files))
        (ROOT / 'downloads/manifest.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=2)+'\n', encoding='utf-8', newline='\n')
        report = {'status': 'packaged', 'design': manifest['design'], 'cases': [
            {'id': c['id'], 'pages': len(c['pages']), 'images':len(c['images']),
             'body_characters':sum(len(b['text']) for b in c['required_blocks']),
             'block_sources':[b['ref'] for b in c['required_blocks']]} for c in cases]}
        (ROOT / 'docs/download-plate-qa.json').write_text(json.dumps(report, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
        (ROOT / 'release/plate-content.json').write_text(json.dumps(cases, ensure_ascii=False), encoding='utf-8')
    print(f'Built {len(cases)} research-plate HTML and editable PPTX downloads')


if __name__ == '__main__':
    main()
