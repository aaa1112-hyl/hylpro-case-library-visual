"""Recolor validated editable PPTX parts in place without reflow or image changes."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import zipfile
from lxml import etree as ET
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'deliverables/ppt-deep-blue'
RENDERS = ROOT / 'release/ppt-deep-blue-qa/powerpoint-final'
NS = {'a': 'http://schemas.openxmlformats.org/drawingml/2006/main',
      'p': 'http://schemas.openxmlformats.org/presentationml/2006/main'}
PALETTE = {
 '17211E':'111827', '24634D':'1644C4', '8AC4AD':'0F35A3',
 'D3E0DB':'243042', '6C7974':'6E7E94', '364F47':'D6DFEE',
 'C3D3CD':'4E5D73', '8EA59D':'6E7E94', '485651':'4E5D73',
 'D4DDD8':'D6DFEE', 'A7BDB5':'4E5D73', '263933':'E8EEF7',
 'F3F1EC':'F5F7FA', '1C2B26':'E8EFFB', 'BDD6CC':'C4D6F6',
 '3B7A63':'1644C4', 'E8F2EE':'EAF1FC',
 # Theme accents for subsequently inserted objects use the same blue family.
 '0E2841':'111827', '156082':'1644C4', 'E97132':'0F35A3',
 '196B24':'82B3FF', '0F9ED5':'4E7BDA', 'A02B93':'6E7E94',
 '4EA72E':'C4D6F6', '467886':'1644C4', '96607D':'0C2A85',
}

def digest(p): return hashlib.sha256(p.read_bytes()).hexdigest()

def bounds(shape):
    x = shape.find('p:spPr/a:xfrm', NS)
    if x is None: return None
    o, e = x.find('a:off', NS), x.find('a:ext', NS)
    return tuple(int(v) for v in (o.get('x'), o.get('y'), e.get('cx'), e.get('cy')))

def transform(data, part):
    root = ET.fromstring(data)
    protected = []
    shapes = root.findall('.//p:spTree/p:sp', NS)
    for shape in shapes:
        fill = shape.find('p:spPr/a:solidFill/a:srgbClr', NS)
        b = bounds(shape)
        if fill is not None and fill.get('val') in ('3B7A63','24634D') and b:
            protected.append(b)
    for shape in shapes:
        b = bounds(shape)
        if not b: continue
        x,y,w,h = b
        fill = shape.find('p:spPr/a:solidFill/a:srgbClr', NS)
        if fill is not None and fill.get('val') == '1C2B26' and x == 0:
            fill.set('val','F5F7FA')
        # White labels remain white only over the saturated blue active/badge fills.
        over_blue = any(bx-10 <= x+w/2 <= bx+bw+10 and by-10 <= y+h/2 <= by+bh+10
                        for bx,by,bw,bh in protected)
        for color in shape.findall('.//p:txBody//a:srgbClr', NS):
            if color.get('val') == 'FFFFFF' and not over_blue:
                color.set('val', '0E2B7A')
    for color in root.findall('.//a:srgbClr', NS):
        if color.get('val') in PALETTE:
            color.set('val', PALETTE[color.get('val')])
    return ET.tostring(root, xml_declaration=True, encoding='UTF-8', standalone=True)

def without_colors(data):
    root = ET.fromstring(data)
    for c in root.findall('.//a:srgbClr', NS): c.set('val','COLOR')
    return ET.tostring(root, method='c14n')

def audit_pair(source, target):
    with zipfile.ZipFile(source) as a, zipfile.ZipFile(target) as b:
        assert a.namelist() == b.namelist()
        assert b.testzip() is None
        changes=0
        for name in a.namelist():
            old,new=a.read(name),b.read(name)
            if old == new: continue
            assert name.startswith('ppt/') and name.endswith('.xml'), name
            assert '/notesSlides/' not in name and '/media/' not in name, name
            assert without_colors(old)==without_colors(new), name
            changes+=1
        return changes

def main():
    args=argparse.ArgumentParser();args.add_argument('--verify-render', action='store_true');args=args.parse_args()
    source_report=json.loads((ROOT/'deliverables/frontend-d/qa-report.json').read_text(encoding='utf-8'))
    OUT.mkdir(parents=True,exist_ok=True)
    report={'status':'color_only_structural_checks_passed','theme':'deep-cobalt',
            'palette':PALETTE,'layout':'Existing editable 16:9 pagination retained; cool white rail and light blue table/callout fills',
            'source_sha256':source_report['source_sha256'],
            'style_source_sha256':{p.relative_to(ROOT).as_posix():digest(p) for p in [Path(__file__).resolve(),ROOT/'research/html-editorial-blue-final/tokens.json']},
            'cases':[]}
    thumbs=[]
    for c in source_report['cases']:
        slug=c['id'];source=ROOT/c['files']['pptx']['path'];target=OUT/f'{slug}.pptx'
        assert digest(source)==c['files']['pptx']['sha256']
        if not args.verify_render:
            with zipfile.ZipFile(source) as a, zipfile.ZipFile(target,'w') as b:
                for info in a.infolist():
                    data=a.read(info.filename)
                    if info.filename.startswith('ppt/') and info.filename.endswith('.xml') and '/notesSlides/' not in info.filename:
                        data=transform(data,info.filename)
                    b.writestr(info,data)
        changes=audit_pair(source,target)
        item={'id':slug,'name':c['name'],'pages':c['pages'],'images':c['images'],
              'editable_text_fragments':c['editable_text_fragments'],'source_pptx_sha256':digest(source),
              'only_color_values_changed':True,'changed_xml_parts':changes,
              'files':{'pptx':{'path':target.relative_to(ROOT).as_posix(),'size':target.stat().st_size,'sha256':digest(target)}}}
        if args.verify_render:
            receipt=json.loads((RENDERS/f'{slug}.json').read_text(encoding='utf-8-sig'))
            baseline=json.loads((ROOT/'release/frontend-d-qa/powerpoint-final'/f'{slug}.json').read_text(encoding='utf-8-sig'))
            assert receipt['sha256']==digest(target) and receipt['pages']==c['pages']
            assert len(receipt['text_bounds'])==len(baseline['text_bounds'])
            deltas=[]
            for old,new in zip(baseline['text_bounds'],receipt['text_bounds']):
                assert (old['page'],old['name'],old['text'])==(new['page'],new['name'],new['text'])
                deltas.extend(abs(old[k]-new[k]) for k in ('x','y','w','h'))
                assert new['x']>=-.5 and new['y']>=-.5 and new['x']+new['w']<=1600.5 and new['y']+new['h']<=900.5
            item['native_render_max_bounds_delta_px']=max(deltas)
            assert max(deltas)<.1, (slug,max(deltas))
            images=sorted((RENDERS/slug).glob('*.PNG'),key=lambda p:int(re.search(r'(\d+)',p.stem)[1]))
            assert len(images)==c['pages']
            for i,p in enumerate(images,1):
                with Image.open(p) as im: thumbs.append((slug,i,im.resize((400,225))))
        report['cases'].append(item)
    if args.verify_render:
        report['status']='color_only_and_native_render_checks_passed'
        canvas=Image.new('RGB',(1600,((len(thumbs)+3)//4)*250),'#F5F7FA')
        draw=ImageDraw.Draw(canvas)
        for n,(slug,page,im) in enumerate(thumbs):
            x=n%4*400;y=n//4*250;canvas.paste(im,(x,y));draw.text((x+8,y+230),f'{slug} / {page}',fill='#0F35A3')
        canvas.save(OUT/'powerpoint-overview.jpg',quality=93)
    (OUT/'qa-report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')
    print(json.dumps({'status':report['status'],'cases':len(report['cases']),'pages':sum(c['pages'] for c in report['cases'])}))

if __name__=='__main__': main()
