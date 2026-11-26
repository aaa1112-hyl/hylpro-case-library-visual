
() => {
  const slides = Array.from(document.querySelectorAll('.slide'));
  const report = {
    ready: Boolean(window.__CASE_READY__),
    slideCount: slides.length,
    issues: [],
    slides: []
  };

  const rectsOverlap = (a, b, tol = 2) => {
    return !(a.right <= b.left + tol || b.right <= a.left + tol || a.bottom <= b.top + tol || b.bottom <= a.top + tol);
  };

  slides.forEach((slide, idx) => {
    const pageNum = Number(slide.dataset.page || idx + 1);
    const sr = slide.getBoundingClientRect();
    const sInfo = {
      page: pageNum,
      width: Math.round(sr.width),
      height: Math.round(sr.height),
      textCount: 0,
      imageCount: 0,
      shapeCount: 0,
      maxBottom: 0,
      issues: []
    };

    if (Math.abs(sr.width - 1600) > 1 || Math.abs(sr.height - 900) > 1) {
      sInfo.issues.push(`slide size ${sr.width}x${sr.height} != 1600x900`);
    }

    const texts = Array.from(slide.querySelectorAll('[data-ppt="text"]'));
    const imgs = Array.from(slide.querySelectorAll('[data-ppt="image"]'));
    const shapes = Array.from(slide.querySelectorAll('[data-ppt="shape"]'));
    sInfo.textCount = texts.length;
    sInfo.imageCount = imgs.length;
    sInfo.shapeCount = shapes.length;

    const textRects = [];
    for (const el of texts) {
      if (el.querySelector('[data-ppt="text"]')) {
        sInfo.issues.push(`nested data-ppt="text": ${el.textContent.slice(0, 30)}`);
      }
      const r = el.getBoundingClientRect();
      const relBottom = r.bottom - sr.top;
      if (relBottom > sInfo.maxBottom) sInfo.maxBottom = Math.round(relBottom);

      if (r.left < sr.left - 2 || r.top < sr.top - 2 || r.right > sr.right + 2 || r.bottom > sr.bottom + 2) {
        sInfo.issues.push(
          `text out of slide bounds (bottom=${Math.round(relBottom)}/900, right=${Math.round(r.right - sr.left)}/1600): "${el.textContent.trim().slice(0, 35)}"`
        );
      }
      if (el.scrollHeight > el.clientHeight + 3 && el.clientHeight > 0) {
        sInfo.issues.push(`text vertical overflow (${el.scrollHeight}>${el.clientHeight}): "${el.textContent.trim().slice(0, 35)}"`);
      }
      textRects.push({ el, r, text: el.textContent.trim().slice(0, 28) });
    }

    const imgRects = [];
    for (const img of imgs) {
      const r = img.getBoundingClientRect();
      const relBottom = r.bottom - sr.top;
      if (relBottom > sInfo.maxBottom) sInfo.maxBottom = Math.round(relBottom);
      if (!img.complete || img.naturalWidth === 0) {
        sInfo.issues.push(`broken image: ${img.getAttribute('src')}`);
      }
      if (r.left < sr.left - 2 || r.top < sr.top - 2 || r.right > sr.right + 2 || r.bottom > sr.bottom + 2) {
        sInfo.issues.push(`image out of slide bounds (bottom=${Math.round(relBottom)}/900): ${img.dataset.asset}`);
      }
      imgRects.push({ img, r, asset: img.dataset.asset });
    }

    // Check text-text overlaps
    for (let i = 0; i < textRects.length; i++) {
      for (let j = i + 1; j < textRects.length; j++) {
        if (rectsOverlap(textRects[i].r, textRects[j].r, 2)) {
          sInfo.issues.push(`text overlap: "${textRects[i].text}" <-> "${textRects[j].text}"`);
        }
      }
    }

    // Check text-image overlaps
    for (const t of textRects) {
      for (const im of imgRects) {
        if (rectsOverlap(t.r, im.r, 2)) {
          sInfo.issues.push(`text-image overlap: "${t.text}" <-> ${im.asset}`);
        }
      }
    }

    // Check footer position inside slide
    const footer = slide.querySelector('.slide-footer');
    if (footer) {
      const fr = footer.getBoundingClientRect();
      if (fr.bottom > sr.bottom + 2) {
        sInfo.issues.push(`footer pushed outside slide: bottom=${Math.round(fr.bottom - sr.top)}/900`);
      }
    }

    // Check slide scrollHeight vs 900
    if (slide.scrollHeight > 902) {
      sInfo.issues.push(`slide scrollHeight=${slide.scrollHeight} > 900`);
    }

    report.slides.push(sInfo);
    if (sInfo.issues.length) {
      report.issues.push({ page: pageNum, issues: sInfo.issues });
    }
  });

  return report;
}
