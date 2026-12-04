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
cards = []
for i, case in enumerate(cases):
    slug = case['id']
    photo = case['gallery'][selection[slug][0] - 1]
    tags = copy[slug]['tags']
    report_mode = copy[slug].get('presentation') == 'report'
    keywords = copy[slug].get('keywords', [])
    keyword_chips = ('<div class="card-keywords" aria-label="补充关键词">' + ''.join(f'<span>{e(word)}</span>' for word in keywords) + '</div>') if keywords else ''
    topics = [p for p in points if any(ex['project'] == slug for ex in p['examples'])]
    topic_ids = ' '.join(p['id'] for p in topics)
    search = ' '.join([case['name'], case['en'], case['location'], case['category'], *tags, *keywords, *(p["short"] for p in topics)])
    cards.append(f'''<article class="case-card" data-points="{e(topic_ids)}" data-category="{e(case['category'])}" data-search="{e(search)}">
      <a class="case-link" href="cases/{slug}.html" aria-label="查看{e(case['name'])}项目">
        <div class="cover"><img src="{e(photo['asset'])}" alt="{e(photo['caption'])}" width="{photo['size'][0]}" height="{photo['size'][1]}" loading="{'eager' if i < 3 else 'lazy'}" decoding="async"><span class="category">{e(case['category'])}</span><span class="open-arrow" aria-hidden="true">↗</span></div>
        <div class="card-copy"><div class="card-location">{e(case['location'])}</div><h2>{e(case['name'])}</h2><div class="card-tags">{''.join(f'<span class="tone-{j % 6 + 1 if report_mode else j + 1}">{e(t)}</span>' for j, t in enumerate(tags))}</div>{keyword_chips}</div>
      </a>
    </article>''')
template = (ROOT / 'research/templates/home.html').read_text(encoding='utf-8')
values = {
    'CSS': (ROOT / 'research/templates/home.css').read_text(encoding='utf-8'),
    'JS': (ROOT / 'research/templates/home.js').read_text(encoding='utf-8'),
    'LESSON_LINKS': ''.join(f'<button type="button" data-point="{e(p["id"])}" aria-pressed="false">{e(p["short"])}</button>' for p in points),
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
