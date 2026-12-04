"""Shared, source-traceable option B layout for offline HTML and editable PPTX."""
import base64
import html
from functools import lru_cache
from pathlib import Path
import re

from PIL import Image, ImageFont

ROOT = Path(__file__).resolve().parents[1]
NAVY = '#0F294D'
BODY = '#1E293B'
SELECT = {
    'caojing': [12,16,21,13,15,17,20],
    'one-north': [27,28,5,2,4,6,3],
    'htce': [1,2,3,7,6,5,4],
    'taoxichuan': [3,2,4,1,7,5,6],
    'kendall': [1,5,30,3,6,4,7],
    'xinfeng': [8,11,13,10,14,12,15],
    'kunshan-chain': [1,5,7,4,3,2,6],
    'jianghai': [1,2,3], 'zhishang':[1,2], 'strijp-t':[1,2],
    'fuxing':[1], 'strijp-s':[1], 'yangming':[1], 'hanggang':[1], 'tuas':[1], 'route128':[1],
}


@lru_cache(maxsize=32)
def font(size, bold=False):
    return ImageFont.truetype('C:/Windows/Fonts/msyhbd.ttc' if bold else 'C:/Windows/Fonts/msyh.ttc', round(size * 3))


def lines(value, width, size=16, bold=False):
    """Measure against the installed Chinese font, with punctuation-safe breaks."""
    f = font(size, bold)
    limit = (width - 4) * 3
    result = []
    for para in str(value).split('\n'):
        line = ''
        for token in re.findall(r'[A-Za-z0-9][A-Za-z0-9@._/\-]*|.', para):
            if line and f.getlength(line + token) > limit:
                if token in '，。；：！？、）】》”’%':
                    tail = re.search(r'[A-Za-z0-9][A-Za-z0-9@._/\-]*$', line)
                    count = len(tail.group()) if tail else 1
                    carry, line = line[-count:], line[:-count]
                elif line[-1] in '（【《“‘':
                    carry, line = line[-1:], line[:-1]
                else:
                    carry = ''
                result.append(line)
                line = carry
            line += token
        result.append(line)
    return result


def text(el, value, x,y,w, size=16, color=BODY, bold=False, role='body', line_height=None):
    ls = lines(value,w,size,bold)
    lh = line_height or size*1.48
    el.append(dict(type='text', text=value, lines=ls, x=x,y=y,w=w,h=len(ls)*lh+3,
                   size=size,color=color,bold=bold,role=role,line_height=lh))
    return len(ls)*lh+3


def rect(el,x,y,w,h,fill='#FFFFFF',border='#CBD5E1'):
    el.append(dict(type='rect',x=x,y=y,w=w,h=h,fill=fill,border=border))


def paragraph(copy, i):
    return dict(copy['paragraphs'][i], ref=f'paragraphs/{i}')


def detail(copy, i):
    p=copy['tag_details'][i]
    return dict(heading=p['label'],text=p['text'],ref=f'tag_details/{i}')


def section(copy,s,b,heading=None):
    return dict(heading=heading or copy['sections'][s]['heading'],text=copy['sections'][s]['blocks'][b]['text'],ref=f'sections/{s}/blocks/{b}')


def panel(case, page, box, blocks, lesson_indices=(), image=None, heading=None):
    x,y,w,h=box
    el=[]
    rect(el,x,y,w,h)
    tx,ty,tw=x+16,y+14,w-32
    if image is not None:
        # Text gets enough width for full paragraphs; images stay beside the practice.
        tw = round((w-48)*0.58)
    heading=heading or blocks[0]['heading'] if blocks else heading or '核心借鉴点'
    content=[b['text'] for b in blocks]
    lesson_texts=[case['points'][i]['label']+'：'+case['points'][i]['text'] for i in lesson_indices]
    # Keep one chosen size throughout a panel; never crop or ellipsize content.
    for size in (16, 44/3, 14):
        head_h=len(lines(heading,tw,18,True))*25+8
        needed=head_h+sum(len(lines(t,tw,size))*size*1.48+9 for t in content)
        needed+=sum(len(lines(t,tw-16,14))*20+15 for t in lesson_texts)
        if needed<=h-28: break
    else:
        raise ValueError(f'{case["id"]}: panel too dense {heading}: {needed:.0f} > {h-28}')
    ty+=text(el,heading,tx,ty,tw,18,NAVY,True,'heading',25)+5
    for b in blocks:
        ty+=text(el,b['text'],tx,ty,tw,size,role='body')+6
        case['required_blocks'].append(b)
    for value in lesson_texts:
        hh=len(lines(value,tw-16,14))*20+12
        rect(el,tx,ty,tw,hh,'#EDF3FC','#EDF3FC')
        rect(el,tx,ty,3,hh,'#1D4ED8','#1D4ED8')
        text(el,value,tx+9,ty+5,tw-16,14,NAVY,role='lesson',line_height=20)
        ty+=hh+3
    page['panels'].append(dict(kind='text',box=box,elements=el))
    if image is not None:
        figure(case,page,(x+tw+32,y+10,w-tw-42,h-20),image,nested=True)


def figure(case,page,box,index,nested=False):
    x,y,w,h=box
    image=case['images'][index]
    caption=image['kind']+' · '+image['caption']
    cap_h=len(lines(caption,w-12,12))*16+4
    el=[]
    if not nested:rect(el,x,y,w,h)
    iw,ih=w-12,h-cap_h-17
    # Maps, reference photographs and documentary images retain their full extent.
    contain=any(t in image['kind'] for t in ('图','参考','历史','资料')) or any(t in image['caption'] for t in ('图解','示意','分区','导览','合作方'))
    el.append(dict(type='image',index=index,x=x+6,y=y+6,w=iw,h=ih,fit='contain' if contain else 'cover'))
    text(el,caption,x+6,y+h-cap_h-5,iw,12,'#475569',role='caption',line_height=16)
    page['panels'].append(dict(kind='figure',box=box,elements=el))


def new_page(case,n,total,subject):
    el=[]
    rect(el,0,0,1280,76,NAVY,NAVY)
    text(el,case['location']+' · '+('乡村案例' if case['category']=='乡村' else '城市案例 · 产业'),36,11,690,12,'#93C5FD',role='meta',line_height=16)
    title_size=26 if len(case['name'])<24 else 24
    text(el,case['name'],36,33,740,title_size,'#FFFFFF',True,'title',31)
    text(el,f'{n:02d} / {total:02d} · {subject}',820,12,424,14,'#BFDBFE',True,'folio',20)
    text(el,case['overview'],820,35,424,12,'#E2E8F0',role='overview',line_height=17)
    text(el,'城市设计小组案例库',36,695,500,12,'#64748B',role='footer',line_height=16)
    text(el,'文案依据、图片性质与许可见来源说明 / PPT 备注',855,695,390,12,'#64748B',role='footer',line_height=16)
    page=dict(elements=el,panels=[],subject=subject)
    case['pages'].append(page)
    return page


def enrich(case,copy,source,records):
    slug=case['id']
    case['image_numbers']=SELECT[slug]
    case['images']=[source['gallery'][i-1] for i in SELECT[slug]]
    case['pages']=[]
    case['required_blocks']=[]
    p=lambda i:paragraph(copy,i)
    t=lambda i:detail(copy,i)
    if slug in ('caojing','one-north','htce','taoxichuan','kendall','xinfeng','kunshan-chain'):
        if slug=='caojing':
            groups=[[p(0),p(1)],[t(1)],[t(4),t(5)],[p(2)],[p(3),t(2)]]
            lesson_groups=[[1],[0],[],[2],[3]]
        elif slug=='htce':
            groups=[[section(copy,0,0),section(copy,1,0)], [section(copy,3,0)], [section(copy,2,1)],
                    [section(copy,5,4,'共享研发设施'),section(copy,5,6)], [section(copy,4,1),section(copy,6,0),section(copy,7,2)]]
            lesson_groups=[[],[0],[],[],[]]
        elif slug=='xinfeng':
            groups=[[p(0)],[p(1)],[dict(heading='土地与建筑利用路径',text=records['word-xinfeng']['body'][5],ref='lesson-sources/word-xinfeng/5')],[p(2)],[p(3)]]
            lesson_groups=[[1],[0],[],[3],[2]]
        else:
            extra={'one-north':2,'taoxichuan':2,'kendall':3,'kunshan-chain':5}[slug]
            groups=[[p(0)],[p(1)],[t(extra)],[p(2)],[p(3)]]
            lesson_groups=[[0],[],[],list(range(1,len(case['points']))),[]]
            if slug=='kunshan-chain': lesson_groups=[[0],[1],[2],[3],[]]
            if slug=='kendall': groups[4].append(t(1))
            if slug=='one-north':
                groups[4].append(t(4))
                lesson_groups=[[0,1],[],[],[],[]]
        first=new_page(case,1,2,'项目背景与空间组织')
        panel(case,first,(36,90,530,286),groups[0],lesson_groups[0])
        figure(case,first,(580,90,664,286),0)
        panel(case,first,(36,390,597,290),groups[1],lesson_groups[1],image=1)
        panel(case,first,(647,390,597,290),groups[2],lesson_groups[2],image=2)
        second=new_page(case,2,2,'空间利用与实施做法')
        figure(case,second,(36,90,414,350),3)
        figure(case,second,(36,452,414,228),4)
        panel(case,second,(464,90,780,289),groups[3],lesson_groups[3],image=5)
        panel(case,second,(464,391,780,289),groups[4],lesson_groups[4],image=6)
    else:
        page=new_page(case,1,1,'空间做法与核心借鉴')
        count=len(case['images'])
        step=(590-(count-1)*12)/count if count>1 else 340
        for i in range(count):figure(case,page,(36,90+i*(step+12),510,step),i)
        # Deduplicate paragraphs already wholly contained in the overview paragraph.
        blocks=[]
        for i in range(len(copy['paragraphs'])):
            b=p(i)
            if not any(b['text'] in prev['text'] for prev in blocks):blocks.append(b)
        if count==1:
            source_id={'fuxing':'map0','yangming':'map6','hanggang':'map6','tuas':'map8','route128':'map10','strijp-s':'map11'}[slug]
            rec=records[source_id]
            extra=rec['body'][1]
            # Remove exact sentences already present, retaining supplied wording.
            sentences=re.findall(r'[^。]+。?',extra)
            extra=''.join(v for v in sentences if not any(v in b['text'] for b in blocks))
            if slug!='strijp-s':
                blocks.append(dict(heading='材料中的实施要点',text=extra,ref=f'lesson-sources/{source_id}/1'))
            clue=rec['body'][-1].split('。')[0]+'。'
            source_block=dict(heading='借鉴点与空间线索',text=clue,ref=f'lesson-sources/{source_id}/{len(rec["body"])-1}')
            panel(case,page,(36,442,510,238),[source_block],range(len(case['points'])))
            case['evidence'].append(rec['attribution']+'\n'+extra+'\n'+clue)
        x,y,w=560,90,684
        el=[];rect(el,x,y,w,590)
        tw=w-32
        lesson_values=[q['label']+'：'+q['text'] for q in case['points']] if count>1 else []
        lesson_h=sum(len(lines(v,tw-18,14))*20+10 for v in lesson_values)+16 if lesson_values else 0
        for size in ((18,16,44/3,14) if count==1 else (16,44/3,14)):
            body_h=sum(len(lines(b['heading'],tw,16,True))*22+len(lines(b['text'],tw,size))*size*1.48+15 for b in blocks)
            if body_h+lesson_h<=562:break
        else:raise ValueError(f'{slug}: single-page capacity exceeded {body_h+lesson_h}')
        cy=y+14
        for i,b in enumerate(blocks):
            cy+=text(el,f'{i+1:02d}  '+b['heading'],x+16,cy,tw,16,NAVY,True,'heading',22)+3
            cy+=text(el,b['text'],x+16,cy,tw,size,role='body')+6
            case['required_blocks'].append(b)
        ly=max(cy+2,680-lesson_h-10)
        if lesson_values:rect(el,x+12,ly,w-24,lesson_h,'#E8EFFA','#BDD0EC')
        cy=ly+8
        for value in lesson_values:
            cy+=text(el,value,x+22,cy,w-44,14,NAVY,role='lesson',line_height=20)+7
        page['panels'].append(dict(kind='text',box=(x,y,w,590),elements=el))
    case['ppt_pages']=[[b for b in case['required_blocks']]]*len(case['pages'])
    # Layout/model assertions apply equally to both exporters.
    for page in case['pages']:
        els=page['elements']+[e for p in page['panels'] for e in p['elements']]
        for obj in els:
            assert obj['x']>=0 and obj['y']>=0 and obj['x']+obj['w']<=1280.1 and obj['y']+obj['h']<=720.1,(slug,obj)
    used=[el['index'] for pg in case['pages'] for pn in pg['panels'] for el in pn['elements'] if el['type']=='image']
    assert sorted(used)==list(range(len(case['images']))),(slug,used)
    return case


def render_html(case,credit):
    esc=html.escape
    css=(ROOT/'research/templates/compact-download.css').read_text(encoding='utf-8')
    rules=[];seq=0
    def elements(items,origin=(0,0)):
        nonlocal seq
        out=[]
        for obj in items:
            seq+=1;cl=f'e{seq}'
            x,y=obj['x']-origin[0],obj['y']-origin[1]
            rule=f'.{cl}{{left:{x:.3f}px;top:{y:.3f}px;width:{obj["w"]:.3f}px;height:{obj["h"]:.3f}px;'
            if obj['type']=='rect':
                rules.append(rule+f'background:{obj["fill"]};border:1px solid {obj["border"]};}}')
                out.append(f'<div class="shape {cl}" aria-hidden="true"></div>')
            elif obj['type']=='image':
                im=case['images'][obj['index']];path=ROOT/im['asset']
                mime='image/jpeg' if path.suffix.lower() in ('.jpg','.jpeg') else 'image/'+path.suffix[1:]
                uri=f'data:{mime};base64,'+base64.b64encode(path.read_bytes()).decode('ascii')
                rules.append(rule+f'object-fit:{obj["fit"]};}}')
                out.append(f'<img class="visual {cl}" src="{uri}" alt="{esc(im["caption"])}">')
            else:
                role=obj['role'];tag='h1' if role=='title' else 'h2' if role=='heading' else 'p'
                rules.append(rule+f'font-size:{obj["size"]:.4f}px;line-height:{obj["line_height"]:.4f}px;color:{obj["color"]};font-weight:{700 if obj["bold"] else 400};}}')
                value='<br>'.join(esc(s) for s in obj['lines'])
                out.append(f'<{tag} class="text {role} {cl}">{value}</{tag}>')
        return ''.join(out)
    pages=[]
    for pg in case['pages']:
        inner=elements(pg['elements'])
        for p in pg['panels']:
            seq+=1;cl=f'p{seq}';x,y,w,h=p['box']
            rules.append(f'.{cl}{{left:{x:.3f}px;top:{y:.3f}px;width:{w:.3f}px;height:{h:.3f}px;}}')
            inner+=f'<section class="panel group-{p["kind"]} {cl}">'+elements(p['elements'],(x,y))+'</section>'
        pages.append('<article class="sheet">'+inner+'</article>')
    refs=''.join('<p>'+esc(s['title'])+(' <a href="'+esc(s['url'],quote=True)+'">查看来源</a>' if s.get('url') else '')+'</p>' for s in case['sources'])
    refs+=''.join('<h3>'+esc(im['caption'])+'</h3><p>'+esc(credit(im)).replace('\n','<br>')+'</p>' for im in case['images'])
    refs+='<h3>文案依据</h3>'+''.join('<p>'+esc(s).replace('\n','<br>')+'</p>' for s in dict.fromkeys(case['evidence']))
    return '<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>'+esc(case['name'])+'｜研究图版</title><style>'+css+'\n'+''.join(rules)+'</style></head><body><main>'+''.join(pages)+'</main><details class="credits"><summary>来源、图片性质与许可</summary>'+refs+'</details></body></html>'
