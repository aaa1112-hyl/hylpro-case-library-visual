"""Shared download picker; all resources stay inside the protected static site."""
import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def download_ui(prefix='', selected=''):
    manifest = json.loads((ROOT / 'downloads/manifest.json').read_text(encoding='utf-8'))
    e = html.escape
    rows = []
    for case in manifest['cases']:
        attrs = ' '.join(f'data-{fmt}-{key}="{e(str(file[key]))}"'
                         for fmt, file in case['files'].items() for key in ('path', 'size', 'sha256'))
        rows.append(f'''<label class="download-case"><input type="checkbox" name="download-case" value="{e(case['id'])}" data-name="{e(case['name'])}" {attrs}{' checked' if selected == case['id'] else ''}>
<img src="{prefix}{e(case['cover'])}" alt="" width="80" height="56" loading="lazy"><span><strong>{e(case['name'])}</strong><small>{e(case['location'])} · PPT {case['slides']} 页</small></span></label>''')
    markup = f'''<dialog id="download-dialog" aria-labelledby="download-title" data-prefix="{prefix}">
<div class="download-heading"><div><h2 id="download-title">下载案例</h2><p>选择案例和格式，带走已排版的图文资料。</p></div><button type="button" id="download-close" aria-label="关闭下载窗口">×</button></div>
<div class="download-selection"><span id="download-count" aria-live="polite"></span><div><button type="button" id="download-all">全选</button><button type="button" id="download-clear">清空</button></div></div>
<fieldset class="download-cases"><legend class="download-sr">选择案例</legend>{''.join(rows)}</fieldset>
<fieldset class="download-formats"><legend>下载格式</legend><label><input type="checkbox" name="download-format" value="html" checked><span><strong>HTML 网页</strong><small>一页摘要，图片内嵌</small></span></label><label><input type="checkbox" name="download-format" value="pptx" checked><span><strong>PPT 演示文稿</strong><small>16:9，文字与图片可编辑</small></span></label></fieldset>
<p class="download-note">每案一页，包含项目概况、核心借鉴点和代表图片，统一采用深蓝配色。HTML 可离线阅读，来源与图片许可见来源说明；PPT 对应信息保留在备注中。多个文件将打包为 ZIP。</p>
<div class="download-bottom"><p id="download-status" role="status" aria-live="polite"></p><button type="button" id="download-start" disabled>下载所选案例</button></div>
</dialog>'''
    return {
        'DOWNLOAD_BUTTON': '<button type="button" class="download-open" aria-haspopup="dialog" aria-controls="download-dialog">下载案例 ↓</button>',
        'DOWNLOAD_DIALOG': markup,
        'DOWNLOAD_CSS': (ROOT / 'research/templates/download.css').read_text(encoding='utf-8'),
        'DOWNLOAD_JS': (ROOT / 'research/templates/download.js').read_text(encoding='utf-8'),
    }
