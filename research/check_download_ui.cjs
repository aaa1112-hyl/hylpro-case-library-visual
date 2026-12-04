const {chromium}=require('C:/Users/HYL/.codex/skills/html-report-stable-base/node_modules/playwright-core');
const fs=require('node:fs');const path=require('node:path');const http=require('node:http');
(async()=>{
 const root=process.cwd();fs.mkdirSync('release/plate-ui',{recursive:true});
 const server=http.createServer((req,res)=>{
  const name=decodeURIComponent(new URL(req.url,'http://localhost').pathname);
  const file=path.resolve(root,'.'+name+(name.endsWith('/')?'index.html':''));
  if(!file.startsWith(root+path.sep)||!fs.existsSync(file)||!fs.statSync(file).isFile()){res.writeHead(404);res.end();return;}
  const types={'.html':'text/html; charset=utf-8','.css':'text/css','.js':'application/javascript','.png':'image/png','.jpg':'image/jpeg','.jpeg':'image/jpeg','.webp':'image/webp','.json':'application/json'};
  res.writeHead(200,{'Content-Type':types[path.extname(file)]||'application/octet-stream'});fs.createReadStream(file).pipe(res);
 });
 await new Promise(resolve=>server.listen(0,'127.0.0.1',resolve));
 const browser=await chromium.launch({channel:'msedge',headless:true});
 try{
  const page=await browser.newPage();const errors=[];page.on('pageerror',e=>errors.push(e.message));
  const manifest=JSON.parse(fs.readFileSync('downloads/manifest.json'));
  const points=JSON.parse(fs.readFileSync('research/lesson-points.json'));
  for(const width of [1440,390,320]){
   await page.setViewportSize({width,height:1000});
   await page.goto('http://127.0.0.1:'+server.address().port+'/');
   if(await page.locator('.case-card:visible').count()!==16)throw Error('Initial case count');
   await page.evaluate(async()=>{for(const i of document.querySelectorAll('.case-card img'))i.loading='eager';await Promise.all([...document.querySelectorAll('.case-card img')].map(i=>i.decode()));});
   if(await page.evaluate(()=>document.documentElement.scrollWidth>innerWidth))throw Error('Overflow '+width);
   await page.screenshot({path:'release/plate-ui/home-b-'+width+'.png'});
   for(const p of points){
    if(width<800)await page.locator('.mobile-drawer summary').click();
    await page.locator('[data-point="'+p.id+'"]:visible').click();
    const ids=await page.locator('.case-card:visible').evaluateAll(cs=>cs.map(c=>c.dataset.id).sort());
    if(JSON.stringify(ids)!==JSON.stringify(p.examples.map(e=>e.project).sort()))throw Error('Wrong point '+p.id);
    if(await page.locator('.case-card:visible .card-practice:visible').count()!==ids.length)throw Error('Missing practices');
   }
   await page.locator('[data-filter="all"]:visible').click();
   if(await page.locator('.case-card:visible').count()!==16)throw Error('All reset');
   await page.locator('input[type="search"]:visible').fill('漕泾');
   if(await page.locator('.case-card:visible').count()!==1)throw Error('Search');
   await page.locator('input[type="search"]:visible').fill('不存在xyz');
   if(!await page.locator('#empty').isVisible())throw Error('Empty state');
   await page.locator('#reset-all').click();
   await page.locator('.download-open:visible').click();
   await page.locator('#download-all').click();
   const labels=await page.locator('.download-case small').allTextContents();
   if(labels.length!==16||labels.some((t,i)=>!t.endsWith('PPT '+manifest.cases[i].slides+' 页')))throw Error('Incorrect page labels');
   if(await page.locator('#download-dialog').evaluate(e=>e.scrollWidth>e.clientWidth))throw Error('Dialog overflow');
   await page.screenshot({path:'release/plate-ui/download-b-'+width+'.png'});
   await page.locator('#download-close').click();
  }
  await page.setViewportSize({width:1440,height:1000});
  await page.goto('http://127.0.0.1:'+server.address().port+'/');
  await page.locator('.download-open:visible').click();
  await page.locator('#download-all').click();
  const labels=await page.locator('.download-case small').allTextContents();
  const pending=page.waitForEvent('download',{timeout:60000});
  await page.locator('#download-start').click();
  const download=await pending;await download.saveAs('release/plate-ui/website-download.zip');
  if(await download.failure()||errors.length)throw Error(JSON.stringify(errors));
  const result={status:'passed',cases:labels.length,viewports:[1440,390,320],point_mappings:9,filename:download.suggestedFilename(),errors};
  fs.writeFileSync('release/plate-ui/home-b-qa.json',JSON.stringify(result,null,2));
  console.log(JSON.stringify(result));
 }finally{await browser.close();await new Promise(r=>server.close(r));}
})().catch(e=>{console.error(e);process.exit(1);});
