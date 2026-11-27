(() => {
  'use strict';
  const dialog = document.getElementById('download-dialog');
  if (!dialog) return;
  const cases = [...dialog.querySelectorAll('[name="download-case"]')];
  const formats = [...dialog.querySelectorAll('[name="download-format"]')];
  const start = document.getElementById('download-start');
  const status = document.getElementById('download-status');
  let controller = null;
  // Pages redirects .html to the same resource without its extension.
  function isDownloadResponse(response, requestedURL) {
    const finalURL = new URL(response.url);
    return response.ok && finalURL.origin === requestedURL.origin &&
      (finalURL.pathname === requestedURL.pathname ||
       (requestedURL.pathname.endsWith('.html') && finalURL.pathname === requestedURL.pathname.slice(0, -5)));
  }
  const selectedFiles = () => cases.filter(c => c.checked).flatMap(c => formats.filter(f => f.checked).map(f => ({
    path: dialog.dataset.prefix + c.dataset[f.value + 'Path'],
    size: Number(c.dataset[f.value + 'Size']), hash: c.dataset[f.value + 'Sha256'],
    name: c.dataset.name.replace(/[<>:"/\\|?*\x00-\x1f]/g, '-') + '.' + f.value
  })));
  const update = () => {
    const files = selectedFiles();
    document.getElementById('download-count').textContent = `已选 ${cases.filter(c => c.checked).length} / ${cases.length} 个案例`;
    if (controller) return;
    start.disabled = !files.length;
    status.dataset.error = 'false';
    status.textContent = files.length ? `${files.length} 个文件，约 ${(files.reduce((sum, f) => sum + f.size, 0) / 1048576).toFixed(1)} MB` : '请选择案例和下载格式';
  };
  document.querySelectorAll('.download-open').forEach(button => button.addEventListener('click', () => { update(); dialog.showModal(); }));
  document.getElementById('download-close').addEventListener('click', () => dialog.close());
  dialog.addEventListener('close', () => controller?.abort());
  dialog.addEventListener('cancel', () => controller?.abort());
  dialog.addEventListener('change', update);
  document.getElementById('download-all').addEventListener('click', () => { cases.forEach(c => { c.checked = true; }); update(); });
  document.getElementById('download-clear').addEventListener('click', () => { cases.forEach(c => { c.checked = false; }); update(); });

  // ZIP STORE with UTF-8 names, CRC32 and central directory; no external runtime.
  const crcTable = Uint32Array.from({length: 256}, (_, n) => {
    for (let bit = 0; bit < 8; bit++) n = (n >>> 1) ^ ((n & 1) ? 0xedb88320 : 0);
    return n >>> 0;
  });
  const crc32 = bytes => {
    let crc = 0xffffffff;
    for (const byte of bytes) crc = (crc >>> 8) ^ crcTable[(crc ^ byte) & 255];
    return (crc ^ 0xffffffff) >>> 0;
  };
  function makeZip(files) {
    const local = [], central = []; let offset = 0, centralSize = 0;
    const header = size => { const bytes = new Uint8Array(size); return [bytes, new DataView(bytes.buffer)]; };
    for (const file of files) {
      const name = new TextEncoder().encode(file.name), size = file.bytes.length, crc = crc32(file.bytes);
      const [lh, l] = header(30);
      l.setUint32(0, 0x04034b50, true); l.setUint16(4, 20, true); l.setUint16(6, 0x800, true);
      l.setUint16(12, 33, true); l.setUint32(14, crc, true); l.setUint32(18, size, true); l.setUint32(22, size, true); l.setUint16(26, name.length, true);
      const [ch, c] = header(46);
      c.setUint32(0, 0x02014b50, true); c.setUint16(4, 20, true); c.setUint16(6, 20, true); c.setUint16(8, 0x800, true);
      c.setUint16(14, 33, true); c.setUint32(16, crc, true); c.setUint32(20, size, true); c.setUint32(24, size, true); c.setUint16(28, name.length, true); c.setUint32(42, offset, true);
      local.push(lh, name, file.bytes); central.push(ch, name);
      offset += 30 + name.length + size; centralSize += 46 + name.length;
    }
    const [end, e] = header(22);
    e.setUint32(0, 0x06054b50, true); e.setUint16(8, files.length, true); e.setUint16(10, files.length, true); e.setUint32(12, centralSize, true); e.setUint32(16, offset, true);
    return new Blob([...local, ...central, end], {type: 'application/zip'});
  }
  start.addEventListener('click', async () => {
    const files = selectedFiles();
    if (!files.length || controller) return;
    if (location.protocol === 'file:') {
      status.dataset.error = 'true'; status.textContent = '请在案例库网站中下载，或通过本地 HTTP 服务打开此页面。'; return;
    }
    const active = controller = new AbortController();
    const controls = [...dialog.querySelectorAll('input, #download-all, #download-clear')];
    controls.forEach(c => { c.disabled = true; }); start.disabled = true;
    status.dataset.error = 'false'; dialog.setAttribute('aria-busy', 'true');
    try {
      for (const [index, file] of files.entries()) {
        status.textContent = `正在准备 ${index + 1} / ${files.length}：${file.name}`;
        const response = await fetch(file.path, {signal: active.signal, credentials: 'same-origin', cache: 'no-store'});
        if (!isDownloadResponse(response, new URL(file.path, location.href))) throw new Error('文件读取失败，请刷新页面确认登录后重试。');
        file.bytes = new Uint8Array(await response.arrayBuffer());
        if (file.bytes.length !== file.size) throw new Error('文件版本已更新或登录已过期，请刷新页面后重试。');
        if (crypto.subtle) {
          const hash = [...new Uint8Array(await crypto.subtle.digest('SHA-256', file.bytes))].map(n => n.toString(16).padStart(2, '0')).join('');
          if (hash !== file.hash) throw new Error('文件校验未通过，请刷新页面后重试。');
        }
      }
      if (active.signal.aborted) throw new DOMException('Cancelled', 'AbortError');
      const blob = files.length === 1 ? new Blob([files[0].bytes], {type: files[0].name.endsWith('.html') ? 'text/html;charset=utf-8' : 'application/vnd.openxmlformats-officedocument.presentationml.presentation'}) : makeZip(files);
      const url = URL.createObjectURL(blob), link = document.createElement('a');
      link.href = url; link.download = files.length === 1 ? files[0].name : `案例资料_${cases.filter(c => c.checked).length}案.zip`;
      document.body.append(link); link.click(); link.remove(); setTimeout(() => URL.revokeObjectURL(url), 60000);
      status.textContent = '已交给浏览器下载，请查看浏览器下载列表。';
    } catch (error) {
      status.dataset.error = error.name === 'AbortError' ? 'false' : 'true';
      status.textContent = error.name === 'AbortError' ? '已取消，可重新下载。' : (error instanceof TypeError ? '网络连接失败，请确认登录和网络后重试。' : error.message);
    } finally {
      controller = null; controls.forEach(c => { c.disabled = false; }); start.disabled = !selectedFiles().length; dialog.removeAttribute('aria-busy');
    }
  });
  update();
})();
