"""Verify final editable D decks, native renders, and produce offline deliverables."""
import base64
import hashlib
import html
import io
import json
import mimetypes
import re
import runpy
import zipfile
from pathlib import Path
from PIL import Image, ImageDraw
from pptx import Presentation

ROOT=Path(__file__).resolve().parents[2]
SOURCE=ROOT/'research/frontend-d-final'
QA=ROOT/'release/frontend-d-qa'
OUT=ROOT/'deliverables/frontend-d'
PX=7620

def norm(v): return re.sub(r'\s+','',v)
def digest(p): return hashlib.sha256(p.read_bytes()).hexdigest()

def main():
 manifest=json.loads((SOURCE/'manifest.json').read_text(encoding='utf-8'))
 copies={c['id']:c for c in json.loads((ROOT/'research/case-copy-draft.json').read_text(encoding='utf-8'))}
 required=runpy.run_path(str(ROOT/'research/check_downloads.py'))['required_copy']
 report={'version':'option-d','status':'structural_and_native_render_checks_passed','cases':[],
  'rendering':'Microsoft PowerPoint 16.0; 30 slides exported; text bounds checked against captured HTML',
  'table_representation':'Editable cell text and native shapes; not PowerPoint table objects',
  'publication':'Local download artifacts; website deployment tracked separately'}
 source_paths={ROOT/'research/case-copy-draft.json',ROOT/'research/source-cases.json',ROOT/'research/selected-assets.json',SOURCE/'styles.css',SOURCE/'generate.py',SOURCE/'manifest.json',ROOT/'research/ppt-conversion/capture.js',ROOT/'research/ppt-conversion/build_artifact.mjs'}
 native_thumbs=[]
 for item in manifest['cases']:
  slug=item['id'];cap=json.loads((QA/f'{slug}.capture.json').read_text(encoding='utf-8'))
  assert not cap['errors'] and not cap['geometry']['issues'],slug
  receipt=json.loads((QA/f'{slug}.validation.json').read_text(encoding='utf-8'))
  ppt_path=OUT/f'{slug}.pptx'
  assert digest(ppt_path)==receipt['finalSha256']
  native=json.loads((QA/'powerpoint-final'/f'{slug}.json').read_text(encoding='utf-8-sig'))
  assert native['sha256']==digest(ppt_path)
  prs=Presentation(ppt_path)
  assert len(prs.slides)==item['page_count']==native['pages']<=5
  assert (prs.slide_width,prs.slide_height)==(1600*PX,900*PX)
  texts=[];pictures=0;fragments=0;max_delta={k:0 for k in ('x','y','w','h')};native_outside=[]
  for source_page,slide in zip(cap['pages'],prs.slides):
   elements=sorted(source_page['elements'],key=lambda e:(e['zIndex'],e['index']))
   expected=[(f'HTML element {e["index"]} line {i}',f) for e in elements if e['kind']=='text' for i,f in enumerate(e['fragments'])]
   actual={s.name:s for s in slide.shapes if s.has_text_frame and ' line ' in s.name}
   assert len(expected)==len(actual)
   native_bounds={b['name']:b for b in native['text_bounds'] if b['page']==source_page['page']}
   for name,f in expected:
    s=actual[name];assert s.text==f['text'],(slug,name,'text')
    font=s.text_frame.paragraphs[0].runs[0].font
    assert font.name==f['font'].split(',')[0].strip(' "\'')
    assert abs(font.size.pt-f['fontSize']*.6)<.011
    assert bool(font.bold)==(f['weight']>=600)
    assert abs(s.left/PX-f['x'])<.01 and abs(s.top/PX-f['y'])<.01
    texts.append(s.text);fragments+=1
    b=native_bounds[name]
    assert norm(b['text'])==norm(f['text'])
    for k in max_delta:max_delta[k]=max(max_delta[k],abs(b[k]-f[k]))
    if b['x']<-.5 or b['y']<-.5 or b['x']+b['w']>1600.5 or b['y']+b['h']>900.5:native_outside.append(name)
   ims=[e for e in elements if e['kind']=='image']; shapes=[s for s in slide.shapes if s.shape_type==13]
   assert len(ims)==len(shapes)
   for e,s in zip(ims,shapes):
    asset=next(im for im in cap['metadata']['images'] if e['src'].endswith(im['asset']))
    p=ROOT/asset['asset'];source_paths.add(p)
    with Image.open(p) as a,Image.open(io.BytesIO(s.image.blob)) as b: assert a.convert('RGBA').tobytes()==b.convert('RGBA').tobytes(),(slug,'image pixels')
   pictures+=len(shapes)
   notes=slide.notes_slide.notes_text_frame.text
   assert norm(json.dumps(cap['metadata'],ensure_ascii=False,indent=2)) in norm(notes),(slug,'notes')
  assert not native_outside,(slug,native_outside)
  visible=norm(''.join(texts));canonical=copies[slug]
  for value in required(canonical):
   parts=value.splitlines() if value in canonical.get('report_metadata',{}).values() else [value]
   assert all(norm(v) in visible for v in parts),(slug,'missing copy',value[:50])
  assert pictures==len(cap['metadata']['images'])
  source=ROOT/item['html_path'];source_paths.add(source)
  content=source.read_text(encoding='utf-8').replace('<link rel="stylesheet" href="../styles.css" />','<style>'+(SOURCE/'styles.css').read_text(encoding='utf-8')+'</style>')
  def embed(m):
   p=(source.parent/m[1]).resolve();assert p.is_relative_to(ROOT)
   mime={'.webp':'image/webp','.png':'image/png','.jpg':'image/jpeg','.jpeg':'image/jpeg'}.get(p.suffix.lower())
   assert mime, f'Unsupported image format: {p}'
   return 'src="data:'+mime+';base64,'+base64.b64encode(p.read_bytes()).decode()+'"'
  content=re.sub(r'src="([^\"]+)"',embed,content)
  content=content.replace('href="../index.html"','href="https://visual-library.hylpro.com/"')
  content=re.sub(r'href="([a-z0-9-]+)\.html"',r'href="https://visual-library.hylpro.com/cases/\1.html"',content)
  # Preserve the strict site CSP by hoisting fixed inline declarations into
  # embedded CSS. ID specificity retains their original layout precedence.
  inline_rules=[]
  def hoist(m):
   tag=m[0];match=re.search(r'\sstyle="([^"]*)"',tag)
   if not match:return tag
   existing=re.search(r'\sid="([^"]*)"',tag)
   ident=existing[1] if existing else f'export-layout-{len(inline_rules)}'
   inline_rules.append('#'+ident+'{'+html.unescape(match[1])+'}')
   tag=tag[:match.start()]+tag[match.end():]
   if not existing:tag=tag[:-1]+' id="'+ident+'">'
   return tag
  content=re.sub(r'<[A-Za-z][^<>]*>',hoist,content)
  content=content.replace('</head>','<style>'+''.join(inline_rules)+'</style></head>')
  appendix='<details class="source-appendix"><summary>来源、图片许可与 AI 标记</summary><pre>'+html.escape(json.dumps(cap['metadata'],ensure_ascii=False,indent=2))+'</pre></details>'
  appendix+='<style>.source-appendix{margin:24px;padding:24px;background:white;color:#17211e}.source-appendix pre{white-space:pre-wrap;overflow-wrap:anywhere}.capture-mode .source-appendix{display:none}@media print{.source-appendix{display:none}}</style>'
  content=content.replace('</body>',appendix+'</body>')
  (OUT/f'{slug}.html').write_text(content,encoding='utf-8')
  files={fmt:{'path':f'deliverables/frontend-d/{slug}.{fmt}','size':(OUT/f'{slug}.{fmt}').stat().st_size,'sha256':digest(OUT/f'{slug}.{fmt}')} for fmt in ('html','pptx')}
  assert all(f['size']<25*1024*1024 for f in files.values())
  report['cases'].append({'id':slug,'name':item['name'],'pages':item['page_count'],'images':pictures,'editable_text_fragments':fragments,'complete_copy':True,'original_pixels':True,'source_notes':True,'native_text_outside_slide':0,'native_max_delta_px':{k:round(v,3) for k,v in max_delta.items()},'files':files})
  render_files=sorted((QA/'powerpoint-final'/slug).glob('*.PNG'),key=lambda p:int(re.search(r'(\d+)',p.stem)[1]))
  assert len(render_files)==item['page_count']
  for n,p in enumerate(render_files,1):
   with Image.open(p) as im:native_thumbs.append((slug,n,im.resize((400,225))))
 report['source_sha256']={p.relative_to(ROOT).as_posix():digest(p) for p in sorted(source_paths)}
 sheet=Image.new('RGB',(1600,((len(native_thumbs)+3)//4)*250),'#e7ece9')
 for i,(slug,n,im) in enumerate(native_thumbs):
  x=i%4*400;y=i//4*250;sheet.paste(im,(x,y));ImageDraw.Draw(sheet).text((x+8,y+230),f'{slug} / {n}',fill='black')
 sheet.save(OUT/'powerpoint-overview.jpg',quality=93)
 (OUT/'qa-report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 (ROOT/'docs/download-d-conversion-qa.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 rows=''.join(f'<tr><td>{c["name"]}</td><td>{c["pages"]} 页</td><td><a href="{c["id"]}.html">离线 HTML</a></td><td><a href="{c["id"]}.pptx" download>可编辑 PPT</a></td></tr>' for c in report['cases'])
 (OUT/'index.html').write_text('<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>案例库 · 方案 D 下载</title><style>body{font:17px Microsoft YaHei,sans-serif;max-width:1000px;margin:45px auto;padding:20px;background:#f4f6f4;color:#1c2b26}table{width:100%;border-collapse:collapse}td,th{padding:15px;border-bottom:1px solid #c7d5ce;text-align:left}a{color:#24634d}img{width:100%}</style><h1>案例库 · 方案 D</h1><p>八案共 30 页。HTML 可离线打开，PPT 中的文字、表格单元格文字与图片均可独立编辑。</p><table><thead><tr><th>案例</th><th>篇幅</th><th>阅读</th><th>下载</th></tr></thead><tbody>'+rows+'</tbody></table><h2>PowerPoint 实际渲染总览</h2><a href="powerpoint-overview.jpg"><img src="powerpoint-overview.jpg" alt="全部30页"></a></html>',encoding='utf-8')
 with zipfile.ZipFile(ROOT/'deliverables/case-downloads-D.zip','w',zipfile.ZIP_DEFLATED) as z:
  for p in sorted(OUT.iterdir()):
   if p.is_file() and p.suffix in ('.html','.pptx','.jpg'):z.write(p,p.name)
 print(json.dumps({'cases':len(report['cases']),'pages':sum(c['pages'] for c in report['cases']),'text_fragments':sum(c['editable_text_fragments'] for c in report['cases']),'images':sum(c['images'] for c in report['cases']),'max_native_delta':{k:max(c['native_max_delta_px'][k] for c in report['cases']) for k in ('x','y','w','h')}},ensure_ascii=False))

if __name__=='__main__':main()
