"""Package the selected editorial HTML; retain the validated option-D PPTX."""
import hashlib
import html
import json
from pathlib import Path
import re
import runpy
import shutil
import zipfile

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'research/html-editorial-blue-final'
OUT = ROOT / 'deliverables/html-editorial'


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def site_compatible(content):
    """Hoist static style attributes to preserve the site's strict CSP."""
    rules = []
    def hoist(match):
        tag = match[0]
        style = re.search(r'\sstyle="([^"]*)"', tag)
        if not style:
            return tag
        existing = re.search(r'\sid="([^"]*)"', tag)
        ident = existing[1] if existing else f'editorial-layout-{len(rules)}'
        rules.append('#' + ident + '{' + html.unescape(style[1]) + '}')
        tag = tag[:style.start()] + tag[style.end():]
        if not existing:
            tag = tag[:-1] + ' id="' + ident + '">'
        return tag
    content = re.sub(r'<[A-Za-z][^<>]*>', hoist, content)
    content = content.replace('</head>', '<style>' + ''.join(rules) + '</style></head>')
    return '\n'.join(line.rstrip() for line in content.splitlines()) + '\n'


def main():
    ppt_report = json.loads((ROOT / 'deliverables/frontend-d/qa-report.json').read_text(encoding='utf-8'))
    assert ppt_report['status'] == 'structural_and_native_render_checks_passed'
    for rel, expected in ppt_report['source_sha256'].items():
        if digest(ROOT / rel) != expected:
            raise ValueError(f'Existing PPT source changed; revalidate before packaging: {rel}')
    ppts = {c['id']: c for c in ppt_report['cases']}
    builder = runpy.run_path(str(SOURCE / 'build.py'))
    theme = json.loads((SOURCE / 'tokens.json').read_text(encoding='utf-8'))
    cases = builder['load_all_cases']()
    selected = json.loads((ROOT / 'research/selected-assets.json').read_text(encoding='utf-8'))['selection']
    manifest = {'version': 3, 'design': 'opt4-editorial', 'html_design': 'opt4-editorial',
                'pptx_design': 'option-d', 'theme': theme['id'], 'cases': []}
    report = {'status': 'packaged', 'html_design': 'opt4-editorial', 'theme': theme['id'],
              'primary_accent': theme['tokens']['--accent'],
              'pptx_design': 'option-d', 'cases': []}
    prepared = []
    # Validate all inputs before replacing any formal download.
    for slug in builder['CASE_ORDER']:
        case = cases[slug]
        chapters, titles = builder['BUILDERS'][slug](case)
        expected = builder['render_single_html'](theme, case, chapters, titles)
        expected = '\n'.join(line.rstrip() for line in expected.splitlines()) + '\n'
        original = (SOURCE / 'cases' / f'{slug}.html').read_text(encoding='utf-8')
        if '\n'.join(line.rstrip() for line in original.splitlines()) + '\n' != expected:
            raise ValueError(f'Editorial source/candidate out of sync: {slug}')
        missing, _ = builder['verify_copy_and_sources'](case, original)
        assert not missing, (slug, missing)
        assert not builder['verify_no_green_residue'](original), slug
        ppt = ppts[slug]['files']['pptx']
        assert digest(ROOT / ppt['path']) == ppt['sha256'], slug
        prepared.append((slug, case, site_compatible(original), len(chapters), ppt))
    (OUT / 'cases').mkdir(parents=True, exist_ok=True)
    downloads = ROOT / 'downloads'
    downloads.mkdir(exist_ok=True)
    for slug, case, content, chapters, ppt in prepared:
        artifact = OUT / 'cases' / f'{slug}.html'
        artifact.write_text(content, encoding='utf-8', newline='\n')
        target = downloads / artifact.name
        shutil.copyfile(artifact, target)
        ppt_target = downloads / f'{slug}.pptx'
        # Leave existing PPT bytes untouched when already current.
        if not ppt_target.exists() or digest(ppt_target) != ppt['sha256']:
            shutil.copyfile(ROOT / ppt['path'], ppt_target)
        files = {fmt: {'path': path.relative_to(ROOT).as_posix(), 'size': path.stat().st_size,
                       'sha256': digest(path)} for fmt, path in [('html', target), ('pptx', ppt_target)]}
        assert all(f['size'] < 25 * 1024 * 1024 for f in files.values())
        src = case['src']
        manifest['cases'].append({'id': slug, 'name': src['name'], 'location': src['location'],
            'cover': src['gallery'][selected[slug][0]-1]['asset'], 'slides': ppts[slug]['pages'],
            'chapters': chapters, 'files': files})
        report['cases'].append({'id': slug, 'chapters': chapters, 'images': len(case['figs_ordered']),
            'candidate_sha256': digest(SOURCE / 'cases' / f'{slug}.html'),
            'html_sha256': digest(target), 'pptx_unchanged_sha256': digest(ppt_target)})
    (downloads / 'manifest.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
    rows = ''.join(f'<li><a href="cases/{c["id"]}.html">{html.escape(c["name"])}</a><span>{c["chapters"]} 节</span><a href="cases/{c["id"]}.html" download>下载 HTML</a></li>' for c in manifest['cases'])
    index = '<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>城乡案例库 · 数字特刊</title><style>body{max-width:960px;margin:64px auto;padding:0 24px;background:#F5F7FA;color:#111827;font:17px/1.8 Microsoft YaHei,sans-serif}h1{font-size:36px}ul{padding:0}li{display:flex;flex-wrap:wrap;gap:20px;padding:22px 0;border-bottom:1px solid #DCE3EE}li>a:first-child{flex:1;min-width:210px}a{color:#1644C4}span{color:#526071}</style></head><body><p>城市设计小组 · 案例库</p><h1>沉浸式数字特刊</h1><p>八个案例，完整图文与来源。点击案例阅读，或下载单文件离线打开。</p><ul>'+rows+'</ul></body></html>'
    (OUT / 'index.html').write_text(index, encoding='utf-8')
    archive = ROOT / 'deliverables/case-downloads-editorial-html.zip'
    with zipfile.ZipFile(archive, 'w', zipfile.ZIP_DEFLATED) as z:
        for path in [OUT / 'index.html', *sorted((OUT / 'cases').glob('*.html'))]:
            info = zipfile.ZipInfo(path.relative_to(OUT).as_posix(), date_time=(2026, 11, 27, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(info, path.read_bytes())
    report['archive_sha256'] = digest(archive)
    (ROOT / 'docs/download-editorial-package-qa.json').write_text(json.dumps(report, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
    print(f'Packaged {len(prepared)} editorial HTML files; retained validated option-D PPTX.')


if __name__ == '__main__':
    main()
