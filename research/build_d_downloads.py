"""Publish the validated option-D files to the site's local download payloads.

Reject stale copy/layout/assets instead of silently rebuilding the old design.
Use the conversion workflow in docs/download-d.md after source changes.
"""
import hashlib
import json
import shutil
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()

def main():
 report=json.loads((ROOT/'deliverables/frontend-d/qa-report.json').read_text(encoding='utf-8'))
 assert report['status']=='structural_and_native_render_checks_passed'
 for rel,sha in report['source_sha256'].items():
  if digest(ROOT/rel)!=sha:raise ValueError(f'方案D源文件已变化，须重新生成、转换和验收：{rel}')
 for case in report['cases']:
  for file in case['files'].values():
   assert digest(ROOT/file['path'])==file['sha256'],file['path']
 sources={c['id']:c for c in json.loads((ROOT/'research/source-cases.json').read_text(encoding='utf-8'))}
 selected=json.loads((ROOT/'research/selected-assets.json').read_text(encoding='utf-8'))['selection']
 output=ROOT/'downloads';output.mkdir(exist_ok=True)
 manifest={'version':2,'design':'option-d','cases':[]}
 for case in report['cases']:
  slug=case['id']; source=sources[slug]; files={}
  for fmt,file in case['files'].items():
   target=output/f'{slug}.{fmt}';shutil.copyfile(ROOT/file['path'],target)
   files[fmt]={'path':target.relative_to(ROOT).as_posix(),'size':target.stat().st_size,'sha256':digest(target)}
  manifest['cases'].append({'id':slug,'name':source['name'],'location':source['location'],'cover':source['gallery'][selected[slug][0]-1]['asset'],'slides':case['pages'],'files':files})
  print(f'Built option D downloads: {slug}, {case["pages"]} slides')
 (output/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')

if __name__=='__main__':main()
