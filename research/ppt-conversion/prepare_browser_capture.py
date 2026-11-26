"""Prepare self-contained pages for capture through the connected browser.

The browser loads the existing local content and assets through setContent;
no local server or external asset requests are needed. Only preview transport
changes: the 1600x900 slide HTML, CSS and original image bytes are preserved.
"""
import base64
import json
import re
import runpy
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / (sys.argv[1] if len(sys.argv) > 1 else 'research/frontend-v2')
OUT = ROOT / (sys.argv[2] if len(sys.argv) > 2 else 'release/frontend-v2-qa')


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    css = (SOURCE / 'styles.css').read_text(encoding='utf-8')
    capture = (ROOT / 'research/ppt-conversion/capture.js').read_text(encoding='utf-8')
    audit = (ROOT / 'research/ppt-conversion/audit.js').read_text(encoding='utf-8')
    manifest = json.loads((SOURCE / 'manifest.json').read_text(encoding='utf-8'))
    for item in manifest['cases']:
        source = ROOT / item['html_path']
        content = source.read_text(encoding='utf-8')
        content = content.replace('<link rel="stylesheet" href="../styles.css" />', '<style>'+css+'</style>')
        content = content.replace("q.get('capture') === '1'", 'true')
        paths = []

        def embed(match):
            asset = (source.parent / match[1]).resolve()
            assert asset.is_relative_to(ROOT)
            paths.append(asset.as_uri())
            return 'src="data:image/webp;base64,'+base64.b64encode(asset.read_bytes()).decode()+'"'

        content = re.sub(r'src="([^\"]+)"', embed, content)
        script = 'async (page) => {\n'
        script += 'await page.goto("about:blank");\n'
        script += 'await page.setViewportSize({width:1600,height:1000});\n'
        script += 'await page.setContent('+json.dumps(content, ensure_ascii=False)+', {waitUntil:"load"});\n'
        script += 'const capture = ('+capture+');\nconst result = await capture(page);\n'
        script += 'const paths = '+json.dumps(paths)+'; let i=0;\n'
        script += 'for(const p of result.pages) for(const el of p.elements) if(el.kind==="image") el.src=paths[i++];\n'
        script += 'result.geometry = await page.evaluate('+audit+');\n'
        script += 'for(let i=0;i<result.pages.length;i++) await page.locator(".slide").nth(i).screenshot({path:'+json.dumps(str(OUT / (item['id']+'-html-')))+'+(i+1)+".png"});\n'
        script += 'return result;\n}'
        (OUT / (item['id']+'.capture.js')).write_text(script, encoding='utf-8')
    print('Prepared 8 browser capture scripts')


if __name__ == '__main__':
    main()
