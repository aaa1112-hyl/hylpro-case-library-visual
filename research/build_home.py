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
def point_buttons(category):
    return ''.join(f'<button type="button" class="tree-leaf" data-point="{e(p["id"])}" data-category="{category}" aria-pressed="false"><span class="leaf-title">{e(p["short"])}</span><span class="leaf-count">{len(p["examples"])}</span></button>' for p in points if p['category'] == category)


point_map = {p['id']: {**{k: p.get(k, '') for k in ('id', 'title', 'short', 'category', 'module', 'method')},
    'count': len(p['examples'])} for p in points}


cards = []
for i, case in enumerate(cases):
    slug = case['id']
    photo = case['gallery'][selection[slug][0] - 1]
    tags = copy[slug]['tags']
    keywords = copy[slug].get('keywords', [])
    topics = [p for p in points if any(ex['project'] == slug for ex in p['examples'])]
    topic_ids = ' '.join(p['id'] for p in topics)
    practices = {p['id']: next(ex['heading'] for ex in p['examples'] if ex['project'] == slug) for p in topics}
    search = ' '.join([case['name'], case['en'], case['location'], case['category'], *tags, *keywords, *(p["short"] for p in topics), *practices.values()])
    cards.append(f'''<article class="case-card" data-id="{e(slug)}" data-points="{e(topic_ids)}" data-practices="{e(json.dumps(practices, ensure_ascii=False))}" data-category="{e(case['category'])}" data-search="{e(search)}">
      <a class="case-link" href="cases/{slug}.html" aria-label="查看{e(case['name'])}项目">
        <div class="cover"><img src="{e(photo['asset'])}" alt="{e(photo['caption'])}" width="{photo['size'][0]}" height="{photo['size'][1]}" loading="{'eager' if i < 3 else 'lazy'}" decoding="async"><span class="category">{e(case['category'])}</span><span class="open-arrow" aria-hidden="true">↗</span></div>
        <div class="card-copy"><div class="card-location">{e(case['location'])}</div><h2>{e(case['name'])}</h2><p class="card-practice" hidden></p></div>
      </a>
    </article>''')
template = (ROOT / 'research/templates/home.html').read_text(encoding='utf-8')
values = {
    'CSS': (ROOT / 'research/templates/home.css').read_text(encoding='utf-8'),
    'JS': (ROOT / 'research/templates/home.js').read_text(encoding='utf-8'),
    'POINTS_JSON': json.dumps(point_map, ensure_ascii=False).replace('</', '<\\/'),
    'CITY_POINTS': point_buttons('城市'), 'RURAL_POINTS': point_buttons('乡村'),
    'CITY_POINT_COUNT': str(sum(p['category'] == '城市' for p in points)),
    'RURAL_POINT_COUNT': str(sum(p['category'] == '乡村' for p in points)),
    'CARDS': '\n'.join(cards), 'COUNT': str(len(cases)),
    'PHOTO_COUNT': str(sum(len(n) for n in selection.values())),
    'CITY_COUNT': str(sum(c['category'] == '城市' for c in cases)),
    'RURAL_COUNT': str(sum(c['category'] == '乡村' for c in cases)),
}
for key, value in values.items():
    template = template.replace('{{' + key + '}}', value)
for key, value in runpy.run_path(str(ROOT / 'research/download_ui.py'))['download_ui']().items():
    template = template.replace('{{' + key + '}}', value)
assert '{{' not in template, 'Unresolved homepage template variable'
(ROOT / 'index.html').write_text(template, encoding='utf-8', newline='\n')
print(f'Built sidebar entrance: {len(cases)} cases and {len(points)} reference points')
