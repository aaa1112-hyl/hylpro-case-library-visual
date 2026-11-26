// Map captured browser geometry to editable PowerPoint objects.
import fs from 'node:fs/promises';
import path from 'node:path';
import {pathToFileURL, fileURLToPath} from 'node:url';
const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../..');
const runtime = process.env.ARTIFACT_MODULE;
if (!runtime) throw new Error('Set ARTIFACT_MODULE to the bundled artifact_tool.mjs');
const {Presentation, PresentationFile} = await import(pathToFileURL(runtime).href);
const id = process.argv[2] || 'taoxichuan';
const qa = path.join(root, 'release/frontend-d-qa');
const output = path.join(root, 'release/frontend-d-draft');
await fs.mkdir(output, {recursive:true});
const capture = JSON.parse(await fs.readFile(path.join(qa, id+'.capture.json'), 'utf8'));
if(capture.errors.length || capture.geometry.issues.length) throw new Error('Capture audit failed');
const S=.8;
const presentation = Presentation.create({slideSize:{width:1280,height:720}});
function color(css) {
  const vals=(css||'').match(/[\d.]+/g)?.map(Number);
  if(!vals || vals[3]===0) return 'none';
  if(vals.length>3 && vals[3]!==1) throw new Error('Unsupported opacity '+css);
  return '#'+vals.slice(0,3).map(x=>Math.round(x).toString(16).padStart(2,'0')).join('');
}
function pos(e){return {left:e.x*S,top:e.y*S,width:e.w*S,height:e.h*S};}
function rect(slide,name,e,fill){return slide.shapes.add({geometry:'rect',name,position:pos(e),fill,line:{fill:'none',width:0}});}
for(const p of capture.pages){
 const slide=presentation.slides.add();slide.background.fill=color(p.background);
 for(const e of [...p.elements].sort((a,b)=>a.zIndex-b.zIndex||a.index-b.index)){
  const name='HTML element '+e.index;
  if(e.kind==='shape'){
   rect(slide,name,e,color(e.fill));
   const edges=[{x:e.x,y:e.y,w:e.w,h:0},{x:e.x+e.w,y:e.y,w:0,h:e.h},{x:e.x,y:e.y+e.h,w:e.w,h:0},{x:e.x,y:e.y,w:0,h:e.h}];
   e.borders.forEach((b,i)=>{if(b.width && b.style!=='none'){const r={...edges[i]};if(i%2) {r.x-=b.width/2;r.w=b.width;} else {r.y-=b.width/2;r.h=b.width;}rect(slide,name+' border '+i,r,color(b.color));}});
  } else if(e.kind==='text'){
   e.fragments.forEach((f,i)=>{
    const box=slide.shapes.add({geometry:'textbox',name:name+' line '+i,position:pos({...f,w:f.w+2,h:f.h+2}),fill:'none',line:{fill:'none',width:0}});
    box.text=f.text;
    box.text.style={fontSize:f.fontSize*S,typeface:f.font.split(',')[0].replace(/["']/g,'').trim(),bold:f.weight>=600,italic:f.italic,color:color(f.color),wrap:'none',autoFit:'none',insets:0,verticalAlignment:'top',lineSpacing:1};
   });
  } else if(e.kind==='image'){
   const local=fileURLToPath(e.src);const basename=path.basename(path.dirname(local))+'-'+path.basename(local,path.extname(local))+'.png';
   const blob=await fs.readFile(path.join(qa,'images',basename));
   const [fx,fy]=e.position.split(' ').map(x=>parseFloat(x)/100);
   let frame={...e},crop;
   const iw=e.naturalWidth,ih=e.naturalHeight;
   if(e.fit==='contain'){const scale=Math.min(e.w/iw,e.h/ih);frame={...e,x:e.x+(e.w-iw*scale)*fx,y:e.y+(e.h-ih*scale)*fy,w:iw*scale,h:ih*scale};}
   else if(e.fit==='cover'){const scale=Math.max(e.w/iw,e.h/ih),pw=iw*scale,ph=ih*scale;crop={left:(pw-e.w)*fx/pw,right:(pw-e.w)*(1-fx)/pw,top:(ph-e.h)*fy/ph,bottom:(ph-e.h)*(1-fy)/ph};}
   slide.images.add({blob,contentType:'image/png',alt:e.alt||name,position:pos(frame),fit:'contain',...(crop?{crop}: {})});
  }
 }
 slide.speakerNotes.text=p.elements.filter(e=>e.kind==='text').map(e=>e.text).join('\n')+'\n\n来源、图片许可及 AI 标记：\n'+JSON.stringify(capture.metadata,null,2);
}
await (await PresentationFile.exportPptx(presentation)).save(path.join(output,id+'.pptx'));
for(let i=0;i<presentation.slides.items.length;i++){
 const png=await presentation.export({slide:presentation.slides.items[i],format:'png',scale:1.25});
 await fs.writeFile(path.join(qa,id+'-artifact-'+(i+1)+'.png'),new Uint8Array(await png.arrayBuffer()));
}
console.log(JSON.stringify({id,pages:capture.pages.length,output:path.join(output,id+'.pptx')}));
