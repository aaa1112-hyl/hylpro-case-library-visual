"""Keep accepted copy and selected image credits synchronized with site sources."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
cases = json.loads((ROOT / 'research/source-cases.json').read_text(encoding='utf-8'))
drafts = {c['id']: c for c in json.loads((ROOT / 'research/case-copy-draft.json').read_text(encoding='utf-8'))}
selection = json.loads((ROOT / 'research/selected-assets.json').read_text(encoding='utf-8'))['selection']
lines = ['# 七个项目的文字与标签', '', '每个项目保留四段已采用正文。六个特色标签及说明依据项目公开资料整理，分别呈现不同维度；原有后三段保留为深入阅读。资料中的项目事实与借鉴分析应分别理解。', '']
credits = ['# 素材来源与许可', '', '本轮使用原案例库中 39 张实景、历史记录和资料图纸。素材均为原文件复制，SHA256 与原库 V3 一致，见 `research/selected-assets.json`。第三方图片不适用统一开源许可。', '', '本轮选图不含 AI 意向图；原始资料快照中已有的 AI 标记仍保留，未被改写。照片在图阵中按版面裁切，图纸完整显示；点击图片均可查看完整画面。来源、作者和许可同时保留于各项目页。', '']
for case in cases:
    copy = drafts[case['id']]
    lines += ['## ' + case['name'], '', '**标签：** ' + ' · '.join(copy['tags']), '']
    for tag in copy.get('tag_details', []):
        lines += ['### ' + tag['label'], '', tag['text'], '']
        if tag.get('emphasis'):
            lines += ['关键词：' + '、'.join(tag['emphasis']), '']
        for source in tag['source_refs']:
            publisher = f'（{source["publisher"]}）' if source.get('publisher') else ''
            lines.append(f'- [{source["title"]}]({source["url"]}){publisher}')
        lines.append('')
    lines += ['### 已采用正文', '']
    for p in copy['paragraphs']:
        lines += ['### ' + p['heading'], '', p['text'], '', '段落依据：原库来源 ' + '、'.join(map(str,p['source_indices'])) + '。', '']
    lines += ['### 原库资料出处', '']
    for i,s in enumerate(case['sources'], 1):
        label = f'[{s["title"]}]({s["url"]})' if s.get('url') else s['title']
        detail = '；'.join(str(s[k]) for k in ('date','note') if s.get(k))
        lines.append(f'{i}. {label}' + (' — ' + detail if detail else ''))
    lines += ['', '以上外部来源沿用原库索引，不表示本次逐一重新核验。', '']
    credits += ['## ' + case['name'], '']
    for n in selection[case['id']]:
        g = case['gallery'][n-1]
        credits += ['### ' + g['asset'], '', '- 图像性质：' + g['kind'], '- 说明：' + g['caption']]
        for key,label in [('originLabel','来源标记'),('credit','作者'),('license','许可'),('licenseUrl','许可地址'),('sourceUrl','来源地址'),('modification','原库转换说明')]:
            if g.get(key): credits.append(f'- {label}：{g[key]}')
        if not g.get('license'): credits.append('- 许可：原资料未注明，保留原使用边界。')
        credits.append('')
credits += ['## 设计参考', '', '官方预览图沿用初始选型资料，仅用于设计参考，不作为案例照片。新增公开源码取样、固定 commit、SHA256 和上游许可证见 [设计参考取样](design-reference-extraction.md)。', '']
(ROOT / 'docs/project-copy.md').write_text('\n'.join(lines), encoding='utf-8', newline='\n')
(ROOT / 'docs/asset-credits.md').write_text('\n'.join(credits), encoding='utf-8', newline='\n')
print('Synchronized accepted copy and 39 image credits')
