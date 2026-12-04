"""Keep accepted copy and selected image credits synchronized with site sources."""
import json
import runpy
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPORT = runpy.run_path(str(ROOT / 'research/report_content.py'))
cases = json.loads((ROOT / 'research/source-cases.json').read_text(encoding='utf-8'))
drafts = {c['id']: c for c in json.loads((ROOT / 'research/case-copy-draft.json').read_text(encoding='utf-8'))}
selection = json.loads((ROOT / 'research/selected-assets.json').read_text(encoding='utf-8'))['selection']
image_count = sum(len(chosen) for chosen in selection.values())
original_image_count = sum(len(selection[c['id']]) for c in cases if c.get('provenance', {}).get('type') != 'user-document')
document_cases = [c for c in cases if c.get('provenance', {}).get('type') == 'user-document']
lines = [f'# {len(cases)} 个项目的文字与标签', '', '常规案例保留四段正文、六项特色及深入阅读；三主题定稿按原文显示核心特色；完整报告按章节保留全部段落与表格。补充关键词单独列示。各案注明原库资料或用户文档来源，项目事实与借鉴分析应分别理解。', '']
credits = ['# 素材来源与许可', '', f'当前共使用 {image_count} 张资料图像。原案例库的 {original_image_count} 张选图保留原文件，SHA256 与原库 V3 一致；新增图片按各案来源记录单独追溯。文件摘要见 `research/selected-assets.json`，第三方图片不适用统一开源许可。', '']
for case in document_cases:
    provenance = case['provenance']
    credits += [f'{case["name"]}：{len(selection[case["id"]])} 张图片来自用户提供的《{provenance["title"]}》，以逐图来源、许可与处理说明为准。', '']
credits += ['当前选图不含 AI 意向图；原始资料快照中已有的 AI 标记仍保留，未被改写。照片在图阵中按版面裁切，图纸完整显示；点击图片均可查看完整画面。来源、作者和许可同时保留于各项目页。', '']
for case in cases:
    copy = drafts[case['id']]
    provenance = case.get('copy_provenance', case.get('provenance', {}))
    from_document = provenance.get('type') == 'user-document'
    image_from_document = case.get('provenance', {}).get('type') == 'user-document'
    document_mode = copy.get('presentation') == 'document'
    report_mode = copy.get('presentation') == 'report'
    source_label = '资料来源' if from_document else '原库来源'
    lines += ['## ' + case['name'], '', '**标签：** ' + ' · '.join(copy['tags']), '']
    if copy.get('keywords'):
        lines += ['**补充关键词：** ' + ' · '.join(copy['keywords']), '']
    if from_document:
        lines += ['正文材料：用户提供《' + provenance['title'] + '》；更新日期：' + provenance.get('updated', provenance.get('added', '未注明')) + '。', '']
    if report_mode:
        lines += REPORT['render_report_markdown'](copy)
    if document_mode:
        p = copy['paragraphs'][0]
        lines += ['### ' + p['heading'], '', p['text'], '', '段落依据：' + source_label + ' ' + '、'.join(map(str,p['source_indices'])) + '。', '']
    for tag_index, tag in enumerate(copy.get('tag_details', [])):
        lines += ['### ' + tag['label'], '', tag['text'], '']
        if document_mode:
            p = copy['paragraphs'][tag_index + 1]
            lines += ['段落依据：' + source_label + ' ' + '、'.join(map(str,p['source_indices'])) + '。', '']
        if tag.get('emphasis'):
            lines += ['关键词：' + '、'.join(tag['emphasis']), '']
        for source in tag['source_refs']:
            publisher = f'（{source["publisher"]}）' if source.get('publisher') else ''
            label = f'[{source["title"]}]({source["url"]})' if source.get('url') else source['title']
            lines.append(f'- {label}{publisher}')
        lines.append('')
    if not document_mode and not report_mode:
        lines += ['### 已采用正文', '']
        for p in copy['paragraphs']:
            lines += ['### ' + p['heading'], '', p['text'], '', '段落依据：' + source_label + ' ' + '、'.join(map(str,p['source_indices'])) + '。', '']
    lines += ['### ' + ('资料出处' if from_document else '原库资料出处'), '']
    for i,s in enumerate(case['sources'], 1):
        label = f'[{s["title"]}]({s["url"]})' if s.get('url') else s['title']
        detail = '；'.join(str(s[k]) for k in ('date','note') if s.get(k))
        lines.append(f'{i}. {label}' + (' — ' + detail if detail else ''))
    if from_document:
        lines += ['', '本案依据新增用户文档及所列公开来源整理；各项事实以具体材料和记载时点为准。', '']
    else:
        lines += ['', '以上外部来源沿用原库索引，不表示本次逐一重新核验。', '']
    credits += ['## ' + case['name'], '']
    for n in selection[case['id']]:
        g = case['gallery'][n-1]
        credits += ['### ' + g['asset'], '', '- 图像性质：' + g['kind'], '- 说明：' + g['caption']]
        for key,label in [('originLabel','来源标记'),('credit','作者'),('license','许可'),('licenseUrl','许可地址'),('sourceUrl','来源地址'),('modification','处理说明' if image_from_document else '原库转换说明')]:
            if g.get(key): credits.append(f'- {label}：{g[key]}')
        if not g.get('license'): credits.append('- 许可：原资料未注明，保留原使用边界。')
        credits.append('')
credits += ['## 设计参考', '', '官方预览图沿用初始选型资料，仅用于设计参考，不作为案例照片。新增公开源码取样、固定 commit、SHA256 和上游许可证见 [设计参考取样](design-reference-extraction.md)。', '']
points = json.loads((ROOT / 'research/lesson-points.json').read_text(encoding='utf-8'))
catalogue = json.loads((ROOT / 'research/lesson-sources.json').read_text(encoding='utf-8'))
credits += ['## 小案例库产业专题 · Word 新增配图', '']
for image in catalogue['figures'].values():
    credits += ['### ' + image['caption'], '', f"- 来源：{image['source']}，{image['node']}（{image['member']}）",
                f"- {image['kind']} · {image['credit']} · {image['license']} · {image['ai_label']}",
                f"- {image['processing']}。[查看配图](../{image['asset']})", '']
lines += ['## 小案例库 · 按借鉴点对照', '', '[阅读完整图文与项目原文](../lessons.html)', '']
for point in points:
    lines += ['### ' + point['title'], '', point['method'], '']
    for example in point['examples']:
        project = catalogue['projects'][example['project']]
        record = catalogue['records'][example['record']]
        lines += [f"**{project['name']}**　{example['heading']}", '',
                  '> ' + record['body'][example['paragraph']], '', record['attribution'], '']
    lines += ['用于项目策划　' + point['application'], '']
(ROOT / 'docs/project-copy.md').write_text('\n'.join(lines), encoding='utf-8', newline='\n')
(ROOT / 'docs/asset-credits.md').write_text('\n'.join(credits), encoding='utf-8', newline='\n')
print(f'Synchronized {len(cases)} cases and {image_count} image credits')
