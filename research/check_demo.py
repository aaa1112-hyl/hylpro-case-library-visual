import base64
import io
import json
from pathlib import Path
from PIL import Image
from bs4 import BeautifulSoup

p=Path('deliverables/taoxichuan-case-demo.html')
s=BeautifulSoup(p.read_text(encoding='utf-8'),'html.parser')
imgs=s.select('.photo img')
paragraphs=s.select('.case-paragraph')
original=next(c for c in json.load(open('research/case-copy-draft.json',encoding='utf-8')) if c['id']=='taoxichuan')
selection=json.load(open('research/selected-assets.json',encoding='utf-8'))['selection']['taoxichuan']
assert len(imgs)==len(selection)
assert [x.get_text() for x in paragraphs]==[x['text'] for x in original['paragraphs']]
for x in imgs:
    Image.open(io.BytesIO(base64.b64decode(x['src'].split(',',1)[1]))).verify()
assert not s.select('script[src],link[rel=stylesheet]')
assert all(s.find(id=x['href'][1:]) for x in s.find_all('a',href=True) if x['href'].startswith('#'))
assert '{{' not in p.read_text(encoding='utf-8')
print(f'PASS: {len(imgs)} embedded valid photos; all {len(original["paragraphs"])} accepted paragraphs exact; all anchors valid; no external scripts/styles')
Path('research/demo-script-check.js').write_text(s.script.string,encoding='utf-8')
