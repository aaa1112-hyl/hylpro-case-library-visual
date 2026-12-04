"""Build the local, dependency-free case-library entrance from accepted content."""
import html
import json
import runpy
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
e = html.escape
cases = json.loads((ROOT / 'research/source-cases.json').read_text(encoding='utf-8'))
copy = {c['id']: c for c in json.loads((ROOT / 'research/case-copy-draft.json').read_text(encoding='utf-8'))}
selection = json.loads((ROOT / 'research/selected-assets.json').read_text(encoding='utf-8'))['selection']
points = json.loads((ROOT / 'research/lesson-points.json').read_text(encoding='utf-8'))
def lesson_groups():
    groups = []
    for category, title in [('城市', '城市案例 · 产业'), ('乡村', '乡村案例')]:
        buttons = []
        for point in points:
            if point['category'] != category:
                continue
            examples = [dict(name=next(c['name'] for c in cases if c['id'] == ex['project']), project=ex['project'], heading=ex['heading']) for ex in point['examples']]
            buttons.append(f'<button type="button" data-point="{e(point["id"])}" data-category="{category}" data-title="{e(point["title"])}" data-method="{e(point["method"])}" data-examples="{e(json.dumps(examples, ensure_ascii=False))}" aria-pressed="false">{e(point["short"])}</button>')
        groups.append(f'<section class="lesson-group" data-topic-category="{category}"><h2>{title}</h2><nav aria-label="{title}借鉴点">' + ''.join(buttons) + '</nav></section>')
    return ''.join(groups)


cards = []
for i, case in enumerate(cases):
    slug = case['id']
    photo = case['gallery'][selection[slug][0] - 1]
    tags = copy[slug]['tags']
    keywords = copy[slug].get('keywords', [])
    topics = [p for p in points if any(ex['project'] == slug for ex in p['examples'])]
    topic_ids = ' '.join(p['id'] for p in topics)
    search = ' '.join([case['name'], case['en'], case['location'], case['category'], *tags, *keywords, *(p["short"] for p in topics)])
    cards.append(f'''<article class="case-card" data-points="{e(topic_ids)}" data-category="{e(case['category'])}" data-search="{e(search)}">
      <a class="case-link" href="cases/{slug}.html" aria-label="查看{e(case['name'])}项目">
        <div class="cover"><img src="{e(photo['asset'])}" alt="{e(photo['caption'])}" width="{photo['size'][0]}" height="{photo['size'][1]}" loading="{'eager' if i < 3 else 'lazy'}" decoding="async"><span class="category">{e(case['category'])}</span><span class="open-arrow" aria-hidden="true">↗</span></div>
        <div class="card-copy"><div class="card-location">{e(case['location'])}</div><h2>{e(case['name'])}</h2></div>
      </a>
    </article>''')
template = (ROOT / 'research/templates/home.html').read_text(encoding='utf-8')
values = {
    'CSS': (ROOT / 'research/templates/home.css').read_text(encoding='utf-8'),
    'JS': (ROOT / 'research/templates/home.js').read_text(encoding='utf-8'),
    'LESSON_LINKS': lesson_groups(),
    'CARDS': '\n'.join(cards), 'COUNT': str(len(cases)),
    'PHOTO_COUNT': str(sum(len(n) for n in selection.values())),
    'CITY_COUNT': str(sum(c['category'] == '城市' for c in cases)),
    'RURAL_COUNT': str(sum(c['category'] == '乡村' for c in cases)),
}
for key, value in values.items():
    template = template.replace('{{' + key + '}}', value)
for key, value in runpy.run_path(str(ROOT / 'research/download_ui.py'))['download_ui']().items():
    template = template.replace('{{' + key + '}}', value)
(ROOT / 'index.html').write_text(template, encoding='utf-8', newline='\n')
print(f'Built entrance: {len(cases)} cases, gallery and mosaic views')
