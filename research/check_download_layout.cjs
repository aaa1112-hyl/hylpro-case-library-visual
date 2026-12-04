const {chromium}=require('C:/Users/HYL/.codex/skills/html-report-stable-base/node_modules/playwright-core');
const fs=require('node:fs');const path=require('node:path');
(async()=>{
 const root=process.cwd(),out=path.join(root,'release/plate-qa');fs.mkdirSync(out,{recursive:true});
 const manifest=JSON.parse(fs.readFileSync('downloads/manifest.json'));
 const browser=await chromium.launch({channel:'msedge',headless:true});const rows=[];
 try{
  const page=await browser.newPage();const errors=[];page.on('pageerror',e=>errors.push(e.message));
  for(const c of manifest.cases){
   await page.setViewportSize({width:1440,height:950});await page.goto('file:///'+path.join(root,c.files.html.path).replaceAll('\\','/'));
   await page.locator('img').evaluateAll(async imgs=>{await Promise.all(imgs.map(i=>i.decode()))});
   const desktop=await page.evaluate(()=>{
    const problems=[];
    for(const t of document.querySelectorAll('.text')){
     const r=t.getBoundingClientRect();const range=document.createRange();range.selectNodeContents(t);const b=range.getBoundingClientRect();
     if(b.right>r.right+2||b.bottom>r.bottom+2)problems.push({text:t.textContent.slice(0,40),issue:'text bounds',r:{x:r.x,y:r.y,w:r.width,h:r.height},b:{x:b.x,y:b.y,w:b.width,h:b.height}});
     const parent=t.closest('.panel');if(parent){const p=parent.getBoundingClientRect();if(r.bottom>p.bottom+1)problems.push({text:t.textContent.slice(0,40),issue:'panel bounds',bottom:r.bottom-parent.getBoundingClientRect().bottom});}
    }
    const a=[...document.querySelectorAll('.text,.visual')].filter(e=>e.getBoundingClientRect().width);
    for(let i=0;i<a.length;i++)for(let j=i+1;j<a.length;j++){
     const r=a[i].getBoundingClientRect(),s=a[j].getBoundingClientRect();
     if(Math.min(r.right,s.right)-Math.max(r.left,s.left)>2&&Math.min(r.bottom,s.bottom)-Math.max(r.top,s.top)>2)problems.push({issue:'overlap',a:a[i].textContent.slice(0,24),b:a[j].textContent.slice(0,24)});
    }
    return {pages:document.querySelectorAll('.sheet').length,images:document.images.length,overflow:document.documentElement.scrollWidth>innerWidth,problems};
   });
   for(let i=0;i<c.chapters;i++)await page.locator('.sheet').nth(i).screenshot({path:path.join(out,c.id+'-'+(i+1)+'.png')});
   await page.pdf({path:path.join(out,c.id+'.pdf'),preferCSSPageSize:true,printBackground:true});
   const mobiles=[];
   for(const width of [390,768,1024]){
    await page.setViewportSize({width,height:844});
    mobiles.push(await page.evaluate(()=>({width:innerWidth,overflow:document.documentElement.scrollWidth>innerWidth,missing:[...document.images].filter(i=>!i.complete||!i.naturalWidth).length})));
   }
   rows.push({id:c.id,desktop,mobiles});console.log(c.id+': '+desktop.pages+' pages; '+desktop.problems.length+' geometry issues');
  }
  const report={status:rows.every(r=>!r.desktop.overflow&&!r.desktop.problems.length&&r.mobiles.every(m=>!m.overflow&&!m.missing))&&!errors.length?'passed':'failed',cases:rows,errors};
  fs.writeFileSync('docs/download-plate-browser-qa.json',JSON.stringify(report,null,2));
  if(report.status!=='passed')process.exitCode=1;
 }finally{await browser.close();}
})().catch(e=>{console.error(e);process.exit(1)});
