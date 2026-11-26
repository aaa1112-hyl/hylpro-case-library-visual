// Run via Playwright browser_run_code_unsafe with filename after navigating to
// a case's ?capture=1 page. Geometry is the browser's final layout, not a second
// independently authored template.
async (page) => {
  await page.setViewportSize({width: 1600, height: 1000});
  await page.waitForFunction(() => window.__CASE_READY__ === true, undefined, {timeout: 30000});
  return await page.evaluate(async () => {
    await document.fonts.ready;
    await Promise.all([...document.images].map(image => image.decode()));
    const errors = [];
    const pages = [...document.querySelectorAll('.slide')].map((slide, pageIndex) => {
      const origin = slide.getBoundingClientRect();
      const rect = box => ({x:box.x-origin.x,y:box.y-origin.y,w:box.width,h:box.height});
      if (Math.abs(origin.width-1600)>.2 || Math.abs(origin.height-900)>.2) errors.push(`Page ${pageIndex+1} must be 1600x900; got ${origin.width}x${origin.height}`);
      const elements = [...slide.querySelectorAll('[data-ppt]')].filter(el => {
        const cs = getComputedStyle(el);
        return cs.display !== 'none' && cs.visibility !== 'hidden' && Number(cs.opacity)>0;
      }).map((el, index) => {
        const cs = getComputedStyle(el), box = el.getBoundingClientRect();
        const common = {index,kind:el.dataset.ppt,...rect(box),opacity:Number(cs.opacity),zIndex:cs.zIndex==='auto'?0:Number(cs.zIndex)};
        if (box.left<origin.left-.5 || box.top<origin.top-.5 || box.right>origin.right+.5 || box.bottom>origin.bottom+.5) errors.push(`Page ${pageIndex+1}, element ${index} outside slide: ${el.textContent.slice(0,60)}`);
        if (cs.transform !== 'none') errors.push(`Page ${pageIndex+1}, element ${index}: unsupported transform`);
        if (common.kind === 'shape') return {...common,shape:el.dataset.shape||'rect',fill:cs.backgroundColor,borders:['Top','Right','Bottom','Left'].map(side=>({width:parseFloat(cs['border'+side+'Width']),color:cs['border'+side+'Color'],style:cs['border'+side+'Style']}))};
        if (common.kind === 'image') return {...common,src:el.currentSrc||el.src,naturalWidth:el.naturalWidth,naturalHeight:el.naturalHeight,fit:cs.objectFit,position:cs.objectPosition,alt:el.alt};
        if (common.kind !== 'text') {errors.push(`Unknown data-ppt ${common.kind}`); return common;}
        const walker = document.createTreeWalker(el,NodeFilter.SHOW_TEXT);
        const fragments = [];
        while (walker.nextNode()) {
          const node=walker.currentNode, parent=node.parentElement, style=getComputedStyle(parent);
          if (style.display==='none'||style.visibility==='hidden') continue;
          const styleData={font:style.fontFamily,fontSize:parseFloat(style.fontSize),weight:Number(style.fontWeight),italic:style.fontStyle!=='normal',color:style.color,letterSpacing:style.letterSpacing==='normal'?0:parseFloat(style.letterSpacing),decoration:style.textDecorationLine};
          let current=null;
          for(let offset=0;offset<node.length;offset++) {
            const range=document.createRange(); range.setStart(node,offset); range.setEnd(node,offset+1);
            const b=range.getBoundingClientRect();
            const char=node.data[offset];
            if (!b.width || !b.height) continue;
            if (current && Math.abs(b.y-current.rawY)<.5 && Math.abs(b.x-(current.x+origin.x+current.w))<1.2) {
              current.text+=char; current.w=b.right-(current.x+origin.x); current.h=Math.max(current.h,b.height);
            } else {
              current={...rect(b),rawY:b.y,text:char,...styleData}; fragments.push(current);
            }
          }
        }
        for (const fragment of fragments) {
          delete fragment.rawY;
          if(fragment.x<-.5||fragment.y<-.5||fragment.x+fragment.w>1600.5||fragment.y+fragment.h>900.5) errors.push(`Page ${pageIndex+1}: text overflow ${fragment.text.slice(0,50)}`);
        }
        return {...common,text:el.innerText,fragments};
      });
      // Text left without a conversion marker must not silently disappear.
      const unmarked = document.createTreeWalker(slide,NodeFilter.SHOW_TEXT);
      while(unmarked.nextNode()) {
        const node=unmarked.currentNode;
        if(node.data.trim() && !node.parentElement.closest('[data-ppt="text"]') && !node.parentElement.closest('script,style')) {
          const r=document.createRange();r.selectNode(node);
          if(r.getBoundingClientRect().height) errors.push(`Page ${pageIndex+1}: unmarked text ${node.data.trim().slice(0,60)}`);
        }
      }
      return {page:pageIndex+1,width:1600,height:900,background:getComputedStyle(slide).backgroundColor,elements};
    });
    if(!pages.length||pages.length>5) errors.push(`Expected 1-5 pages; got ${pages.length}`);
    const metadata = JSON.parse(document.querySelector('#case-metadata')?.textContent || '{}');
    return {format:1,url:location.href,title:document.title,metadata,pages,errors};
  });
}
