import json, base64, html, pathlib, re, runpy
root=pathlib.Path(__file__).resolve().parents[1]
REPORT=runpy.run_path(str(root/'research/report_content.py'))
out=root/'deliverables'
raw=json.loads((root/'research/source-cases.json').read_text(encoding='utf-8'))
drafts=json.loads((root/'research/case-copy-draft.json').read_text(encoding='utf-8'))
byid={c['id']:c for c in raw}
repo='https://github.com/aaa1112-hyl/hylpro-case-library'
dataurl=repo+'/blob/main/library/%E7%BD%91%E7%AB%99/data/cases.json'
prepared_on=max(['2026-10-23', *(c.get('copy_provenance', {}).get('updated', c.get('provenance', {}).get('added', '2026-10-23')) for c in raw)])
def e(s): return html.escape(str(s),quote=True)
def pic(name,alt):
    mime='image/jpeg' if name.endswith('.jpg') else 'image/png'
    b64=base64.b64encode((out/name).read_bytes()).decode()
    return '<img loading="lazy" src="data:'+mime+';base64,'+b64+'" alt="'+e(alt)+'">'
for c in drafts:
    old=byid[c['id']]
    c['name']=old['name']; c['location']=old['location']; c['category']=old['category']
    provenance=old.get('copy_provenance', old.get('provenance', {}))
    from_document=provenance.get('type')=='user-document'
    c['source_file']=provenance['title'] if from_document else dataurl
    if from_document:
        c['source_provenance']=provenance
    c['source_material_updated']=provenance.get('updated', old.get('updated', provenance.get('added', '未注明')))
    c['sources']=old['sources']
    c['gallery_inventory']={'total':len(old['gallery']),'marked_ai':sum(bool(g.get('generated')) for g in old['gallery']), 'hero_label':old.get('heroKind', '图像性质见逐图记录')}
    if c.get('presentation')=='report':
        REPORT['validate_report'](c)
        assert all(1<=n<=len(c['sources']) for n in c.get('source_indices', []))
        c['report_stats']=REPORT['report_stats'](c)
    for i,p in enumerate(c['paragraphs']):
        # The retained four-paragraph analysis has its own headings. The six
        # current feature labels are a separate layer, not paragraph aliases.
        p['tag']=None if i==0 else p['heading']
        p['character_count']=len(p['text'])
        p['han_character_count']=len(re.findall('[\u4e00-\u9fff]',p['text']))
        assert p['text'].strip(),(c['id'],i)
        if c.get('presentation')!='document' and not c.get('profile_edition'):
            assert 100<=p['han_character_count']<=150,(c['id'],i)
            assert p['heading']=='项目概况与背景' if i==0 else bool(p['heading'].strip())
        else:
            assert p['heading'].strip(),(c['id'],i)
        assert all(1<=n<=len(c['sources']) for n in p['source_indices'])
payload={'title':'城乡案例库 · 第二种表达','prepared_on':prepared_on,'status':'现行案例文案与前期选型参考；实际发布状态见 docs/deployment-status.md','source_repository':repo,'editorial_basis':'原案例沿用既定文字与来源索引；新增案例单列用户文档和公开资料来源。未把旧报道更新为实时现状；借鉴句为基于案例的分析。','cases':drafts}
jsontext=json.dumps(payload,ensure_ascii=False,indent=2)
(root/'research/case-copy-structured.json').write_text(jsontext,encoding='utf-8', newline='\n')
head='''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>城乡案例库｜视觉参考与案例文案</title><style>
:root{--ink:#16251f;--muted:#65746c;--line:#dce3db;--accent:#32634e;--paper:#f5f6f0}*{box-sizing:border-box}html{scroll-behavior:smooth}body{margin:0;background:var(--paper);color:var(--ink);font-family:"Microsoft YaHei","PingFang SC",Arial,sans-serif;line-height:1.8}main{max-width:1120px;padding:55px 42px 90px;margin:auto}header{padding:28px 0 44px}h1{font-size:44px;line-height:1.25;letter-spacing:-1px;margin:14px 0 20px}h2{font-size:27px;line-height:1.4;margin:0 0 18px}h3{font-size:19px;line-height:1.5;margin:0 0 12px}p{margin:0 0 18px}a{color:var(--accent);text-underline-offset:4px}.eyebrow{font-size:12px;letter-spacing:2px;color:var(--accent);font-weight:700}.lead{font-size:21px;max-width:850px}.muted,.caption{color:var(--muted);font-size:13px}.box{background:#fff;padding:28px;border:1px solid var(--line);border-radius:14px;margin:24px 0}.note{border-left:4px solid #8f9b56;background:#edf0e2;padding:18px 22px;font-size:15px}.contents{display:flex;gap:9px;flex-wrap:wrap;margin:20px 0}.contents a,.tag{display:inline-block;text-decoration:none;background:#e8eee6;border:1px solid #d6e0d5;color:#325d48;border-radius:7px;padding:4px 11px;font-size:13px}.tag{margin:0 6px 6px 0}section{scroll-margin-top:24px}.reference{margin:30px 0 46px}.reference img{width:100%;height:auto;display:block;border:1px solid var(--line);border-radius:9px;margin:16px 0 10px}.diagram img{max-width:680px;margin-left:auto;margin-right:auto}.table-wrap{overflow-x:auto}table{width:100%;border-collapse:collapse;background:#fff;font-size:14px}td,th{padding:13px 16px;border-bottom:1px solid var(--line);text-align:left;vertical-align:top}th{background:#e8eee6;white-space:nowrap}td:first-child{font-weight:600}article.case{background:white;border:1px solid var(--line);border-radius:14px;padding:32px;margin:26px 0}article .metadata{display:flex;justify-content:space-between;gap:20px;flex-wrap:wrap;margin-bottom:10px}.copy{max-width:860px}.copy p{font-size:16px;line-height:1.95}.copy h3{margin-top:27px}.num{font-size:13px;color:#6a816c;margin-right:9px}details{border-top:1px solid var(--line);padding-top:12px;margin-top:24px}summary{cursor:pointer;color:var(--accent);font-size:14px}ol{padding-left:25px;font-size:13px;overflow-wrap:anywhere}li{padding:6px 0}.export{display:inline-block;color:white;background:var(--accent);padding:10px 18px;text-decoration:none;border-radius:6px;margin:10px 0}.count{font-size:12px;font-weight:400;color:var(--muted);margin-left:10px}.refgrid{display:grid;grid-template-columns:1fr 1fr;gap:20px}.refgrid img{width:100%}.footer{padding-top:28px;font-size:12px;color:var(--muted)}@media(max-width:650px){main{padding:25px 18px 50px}h1{font-size:32px}.lead{font-size:18px}.box,article.case{padding:22px}h2{font-size:23px}.refgrid{grid-template-columns:1fr}td,th{padding:10px}.count{display:block;margin-left:0}}@media print{body{background:white}main{padding:0;max-width:none}.contents,.export{display:none}article.case{break-before:page;border:0;padding:0}h2,h3{break-after:avoid}.reference{break-inside:avoid}details{display:block}a{color:inherit}}
</style></head><body><main>'''
parts=[head,'''<header><div class="eyebrow">CASE LIBRARY / VISUAL RESEARCH &amp; COPY</div><h1>城乡案例库<br>第二种表达</h1><p class="lead">九宫格入口，完整矩形图阵，以及一眼能找到借鉴点的项目文字。</p><p class="muted">__PREPARED_ON__ · 前端选型参考 + 现行案例文字 · __CASE_COUNT__个项目 / __TAG_COUNT__个特色标签 / __PARAGRAPH_COUNT__段正文</p></header><div class="note"><strong>推荐组合：</strong>入口参考 Hugo Gallery 的图片卡片与分类结构；项目页参考 nanogallery2 Mosaic 的紧密拼图视觉；实现图阵优先采用 egjs-grid 的 FrameGrid 固定格框，明确指定左上主图。没有找到无需调整就同时满足全部要求的完整模板。</div><nav class="contents"><a href="#references">现成方案与截图</a><a href="#rules">新库表达规则</a><a href="#copy">案例文案与标签</a><a href="#assets">现有图片盘点</a></nav>''']
parts.append('''<section id="references" class="box"><h2>现成方案与截图</h2><p>下列图片均从相应 GitHub 仓库取得。网页浏览器访问连续超时，本轮未完成现场页面截取；照片界面为作者提供的预览截图，色块图为官方布局示意。它们用于比较现成方案，并非新案例库的设计成品。</p><div class="table-wrap"><table><thead><tr><th>候选</th><th>可直接借用</th><th>仍需调整</th><th>判断</th></tr></thead><tbody><tr><td>Hugo Gallery</td><td>图片+相册名、分类入口、相册详情、图片放大</td><td>入口固定三列；把标签放到每张项目卡片；替换默认齐行图库</td><td>最贴近入口结构</td></tr><tr><td>nanogallery2</td><td>Mosaic拼图、标签筛选、图库与灯箱</td><td>指定左上唯一主图；增加项目文章层；按图片数量配置版式</td><td>最贴近图阵视觉，代码为GPLv3</td></tr><tr><td>egjs-grid / FrameGrid</td><td>通过二维格框确定图片位置、面积与顺序</td><td>另做项目卡片、标签、图注与正文；适配不同数量图片</td><td>推荐用于图阵排布，MIT</td></tr><tr><td>Airspace Hugo</td><td>三列项目列表、分类筛选、独立项目页</td><td>原有信息在悬停层；需改为常显名称与标签，并替换图库</td><td>可用的完整站点备选，MIT</td></tr><tr><td>MosaicFolio</td><td>大小卡片、标签、开发时可视化编辑、静态导出</td><td>默认偏个人介绍；项目图库与文章需明显改造</td><td>仅作为卡片维护方式参考，MIT</td></tr></tbody></table></div>''')
refs=[
('01 · Hugo Gallery：入口结构','hugo-gallery-preview.jpg','https://github.com/nicokaiser/hugo-theme-gallery','https://nicokaiser.github.io/hugo-theme-gallery/','官方相册入口截图。已有三列图片卡片、相册名与分类入口；新库可把相册替换为项目，在项目名下面常显特色标签。分类按钮与卡片标签需要分别处理，不能把顶部分类误当成现成的卡片标签功能。'),
('02 · nanogallery2：完整矩形图阵','ngy2_mosaic2.jpg','https://github.com/nanostudio-org/nanogallery2','https://nanogallery2.nanostudio.org/demonstration.html','官方Mosaic截图。大小矩形与方形紧密拼接，四边形成完整外框。这是本轮最接近项目图库要求的现成视觉；需进一步把左上主图放大并设为明确焦点。该组件是图库而非完整案例库，正文与项目导航仍需增加。'),
('03 · nanogallery2：标签筛选','ngy2_tags.jpg','https://github.com/nanostudio-org/nanogallery2','https://nanogallery2.nanostudio.org/documentation.html','官方标签筛选截图。可借鉴筛选交互，图中每项仍是单张照片；用于本项目时，入口筛选对象应改为整个案例，项目名称与标签保持可见。'),
('04 · egjs-grid：固定格框','framegrid-official.png','https://github.com/naver/egjs-grid','https://naver.github.io/egjs-grid/storybook/?path=/story/examples-framegrid--frame-grid-template','官方色块布局示意，不是照片页面截图。源码允许用二维数组指定每一块的形状及顺序，因此可以把最大格放在左上，并让其他格填满固定矩形。当前官方示意的大块位于右上，不能直接照搬，需要配置新格框。'),
('05 · Airspace Hugo：完整模板备选','airspace-preview.png','https://github.com/themefisher/airspace-hugo','https://demo.gethugothemes.com/airspace','仓库提供的首页截图，不是项目列表截图。已另行读取其项目列表模板，确认有三列布局、分类筛选与项目页链接；名称及说明默认位于悬停层，需要调整为常显。代码许可为MIT，演示图片不随代码许可自动获得使用权。'),
('06 · MosaicFolio：卡片维护方式','mosaicfolio-preview.png','https://github.com/Nihdao/MosaicFolio','https://adamalet.fr','官方模板截图。可视化调整卡片内容、顺序和大小，对维护较友好，但默认是个人作品与链接集合，信息结构与项目图库需求仍有距离，因此不作为首选完整框架。')]
for title,name,link,demo,desc in refs:
    parts.append('<div class="reference'+(' diagram' if name=='framegrid-official.png' else '')+'"><h3>'+e(title)+'</h3><p>'+e(desc)+'</p><p class="caption"><a href="'+link+'">GitHub仓库</a> · <a href="'+demo+'">演示 / 文档</a></p>'+pic(name,title)+'</div>')
parts.append('''<p class="muted">选型说明：以上许可按本轮读取的仓库标注记录；未安装依赖、未构建或部署这些模板，也未做移动端实机验收。Hugo Gallery 的 private 参数仅控制列表与订阅显示，不能代替案例库的访问鉴权。</p></section><section id="rules" class="box"><h2>新库的表达规则</h2><p><strong>入口：</strong>桌面端三列，以九个卡位为一组；每张卡片包含图片、项目名和特色标签，补充关键词另行显示。案例卡片按实际收录数量排列，不为填满格位虚构案例。标签直接描述借鉴方法，地点和城市/乡村类型作为辅助信息。</p><p><strong>项目图阵：</strong>主图固定在左上，面积最大；其他图依照内容和长宽比分配矩形、方形，统一间距并填满外框。避免普通瀑布流造成底部参差。照片可以在缩略图中适当裁切；总平面、剖面和文字图纸应完整显示，点击后查看原图。</p><p><strong>图片数量：</strong>先按真实可用图片配置3、5、7、9图等不同格框。图片多时可以设置首组图阵与完整图库入口，具体数量属于下一阶段版式选择。图片少时直接使用较少的图块，不靠复制图片或AI意向图凑满。</p><p><strong>正文：</strong>常规案例保留四段正文与六项特色；三主题定稿直接承接完整正文；长篇报告按原章节保留段落、表格与来源，不压缩成摘要卡。正文只保留理解方法所需的事实和分析；来源放在文末，保留历史时点，避免把宣传热度写成经营成效。</p></section>''')
parts.append('<section id="copy"><h2>案例文案与标签</h2><p class="muted">原有案例保留既定文案，新增案例依据用户文档及所列公开资料整理。段落中的“可借鉴”是案例分析；未重新实地调查。下方可展开每案资料依据，序号对应各案来源列表。</p><div class="table-wrap"><table><thead><tr><th>项目</th><th>特色标签</th></tr></thead><tbody>')
for c in drafts:
    parts.append('<tr><td><a href="#'+c['id']+'">'+e(c['name'])+'</a></td><td>'+' · '.join(map(e,c['tags']))+'</td></tr>')
parts.append('</tbody></table></div><a class="export" download="case-copy.json" href="data:application/json;charset=utf-8;base64,'+base64.b64encode(jsontext.encode()).decode()+'">下载全部文案与标签 JSON</a>')
for n,c in enumerate(drafts,1):
    keywords='<p class="muted">补充关键词：'+e(' · '.join(c['keywords']))+'</p>' if c.get('keywords') else ''
    parts.append('<article class="case" id="'+c['id']+'"><div class="metadata"><span class="eyebrow">CASE '+str(n).zfill(2)+'</span><span class="muted">'+e(c['location'])+'</span></div><h2>'+e(c['name'])+'</h2><div>'+''.join('<span class="tag">'+e(t)+'</span>' for t in c['tags'])+'</div>'+keywords+'<div class="copy">')
    if c.get('presentation')=='report':
        parts.append('<div class="report-reference">'+REPORT['render_report_html'](c)+'</div>')
    for k,p in enumerate(c['paragraphs'],1):
        parts.append('<h3><span class="num">'+str(k).zfill(2)+'</span>'+e(p['heading'])+'<span class="count">'+str(p['character_count'])+'字符 / '+str(p['han_character_count'])+'汉字</span></h3><p>'+e(p['text'])+'</p>')
    basis=('完整报告：来源'+'、'.join(map(str,c.get('source_indices', [])))) if c.get('presentation')=='report' else '；'.join('第'+str(i+1)+'段：来源'+ '、'.join(map(str,p['source_indices'])) for i,p in enumerate(c['paragraphs']))
    parts.append('</div><details><summary>查看段落依据与资料出处</summary><p class="muted">'+e(basis)+'。借鉴方法为基于上述材料的分析，不表示项目已经执行所有建议。</p><ol>')
    for s in c['sources']:
        label='<a href="'+e(s['url'])+'">'+e(s['title'])+'</a>' if s.get('url') else e(s['title'])
        parts.append('<li>'+label+'<br><span class="muted">'+e(s.get('note',''))+'</span></li>')
    provenance=c.get('source_provenance', {})
    if provenance.get('type')=='user-document':
        source_note='正文材料：用户提供《'+e(provenance['title'])+'》；更新日期：'+e(provenance.get('updated', provenance.get('added', '未注明')))+'。各项事实以所列材料及记载时点为准。'
    else:
        source_note='原库材料：<a href="'+dataurl+'">仓库 cases.json 快照</a>。以上外部来源沿用原库索引，不代表本次逐一重新访问。'
    parts.append('</ol><p class="muted">'+source_note+'</p></details></article>')
parts.append('</section><section id="assets" class="box"><h2>现有图片盘点与主图问题</h2><p>原库七案的旧封面均标注为“概念示意，非项目原始效果图”。新库左上主图需要从真实项目照片或原始效果图中重新挑选，不能把概念封面改名后沿用为真实项目图。以下统计为当前图库条目数，不包含独立封面。</p><div class="table-wrap"><table><thead><tr><th>项目</th><th>图库条目</th><th>标为AI意向</th><th>其余资料图</th></tr></thead><tbody>')
for c in drafts:
    g=c['gallery_inventory']; parts.append('<tr><td>'+e(c['name'])+'</td><td>'+str(g['total'])+'</td><td>'+str(g['marked_ai'])+'</td><td>'+str(g['total']-g['marked_ai'])+'</td></tr>')
parts.append('''</tbody></table></div><p class="muted">“其余资料图”包括实景、历史照片或图纸，并不等于全部适合作封面。新丰村、江海村各只有三张非AI图库资料，需要逐图检视再决定图阵，不预设一定能选出合适的标志性效果图。图片来源、作者、许可及AI标记随素材保留。</p></section><p class="footer">本轮交付：参考方案、官方截图与布局示意、现行案例标签和正文、可下载的结构化内容。独立私有仓库与图阵站已建立；本页保留前期选型记录，现行内容以项目页面及 docs/project-copy.md 为准。</p></main></body></html>''')
target=out/'case-library-reference-and-copy-20261022.html'
paragraph_count=sum(REPORT['report_stats'](c)['paragraphs'] if c.get('presentation')=='report' else len(c['paragraphs']) for c in drafts)
document=''.join(parts).replace('__PREPARED_ON__', prepared_on).replace('__CASE_COUNT__', str(len(drafts))).replace('__TAG_COUNT__', str(sum(len(c['tags']) for c in drafts))).replace('__PARAGRAPH_COUNT__', str(paragraph_count))
if any(c.get('presentation')=='report' for c in drafts):
    document=document.replace('</style>', '.report-reference .report-section{padding:26px 0;border-top:1px solid #dce3db}.report-reference .report-heading>span{color:#65746c;font-size:12px}.report-reference .report-meta,.report-reference .report-paragraph,.report-reference .report-source-note{white-space:pre-line}.report-reference .report-table-wrap{overflow-x:auto}.report-reference .report-table-wrap table{min-width:440px}.report-reference .report-table-wrap td,.report-reference .report-table-wrap th{white-space:pre-line}.report-reference .report-subheading{font-size:17px;margin:22px 0 10px}.report-reference .report-document-sources{border-top:1px solid #dce3db;padding-top:20px}</style>',1)
document= document.replace('本轮交付：参考方案、官方截图与布局示意、现行案例标签和正文', '资料内容：前期参考方案、官方截图与布局示意、现行案例标签和正文')
target.write_text(document,encoding='utf-8', newline='\n')
print(json.dumps({'file':str(target),'bytes':target.stat().st_size,'cases':len(drafts),'paragraphs':paragraph_count,'reports':{c['id']:REPORT['report_stats'](c) for c in drafts if c.get('presentation')=='report'},'character_range':[min(p['character_count'] for c in drafts for p in c['paragraphs']),max(p['character_count'] for c in drafts for p in c['paragraphs'])],'han_range':[min(p['han_character_count'] for c in drafts for p in c['paragraphs']),max(p['han_character_count'] for c in drafts for p in c['paragraphs'])]},ensure_ascii=False))
