import fs from 'node:fs/promises';
import path from 'node:path';
import {pathToFileURL} from 'node:url';
const work=path.resolve(process.argv[2]), root=path.resolve(work,'../../..');
const skill=path.join(process.env.USERPROFILE,'.codex/plugins/cache/openai-primary-runtime/presentations/26.1203.11240/skills/presentations');
const {Presentation,PresentationFile}=await import(pathToFileURL(path.join(process.env.RUNTIME_NODE_MODULES,'@oai/artifact-tool/dist/artifact_tool.mjs')));
const {defineLayoutSlot,fillLayoutSlot}=await import(pathToFileURL(path.join(skill,'container_tools/native_layout_slots.mjs')));
const {finalizePresentation,makeSpeakerNotesParagraphs}=await import(pathToFileURL(path.join(skill,'container_tools/artifact_tool_utils.mjs')));
const cases=JSON.parse(await fs.readFile(path.join(work,'content.json'),'utf8'));
await fs.mkdir(path.join(work,'final'),{recursive:true});
for(const item of cases){
 const deck=Presentation.create({slideSize:{width:1280,height:720}});
 const layout=deck.layouts.add('方案 B 研究图版');
 const sample=item.pages[0].elements.find(e=>e.role==='title');
 const title=defineLayoutSlot(layout,{name:'Title',type:'title',index:0,position:{left:sample.x,top:sample.y,width:sample.w,height:sample.h},style:{typeface:'Microsoft YaHei',fontSize:(sample.size*.75)+'pt',bold:true,color:'#FFFFFF',insets:0}});
 const sources=[...item.evidence,...item.sources.map(s=>s.title+(s.url?'\n'+s.url:'')),...item.images.map(im=>Object.entries(im).filter(([k])=>['caption','kind','originLabel','sourceUrl','credit','license','licenseUrl','modification','ai_label'].includes(k)).map(([k,v])=>k+' '+v).join('\n'))];
 for(const [pi,page] of item.pages.entries()){
  const slide=deck.slides.add({layoutId:layout.id});slide.background.fill='#F1F5FA';
  let n=0;
  for(const el of [...page.elements,...page.panels.flatMap(p=>p.elements)]){
   n++;const position={left:el.x,top:el.y,width:el.w,height:el.h};
   if(el.type==='rect'){
    slide.shapes.add({name:'Panel background '+n,geometry:'rect',position,fill:el.fill,line:{style:'solid',fill:el.border,width:1}});
   }else if(el.type==='image'){
    const bytes=await fs.readFile(item.prepared_images[el.index]);
    slide.images.add({blob:bytes.buffer.slice(bytes.byteOffset,bytes.byteOffset+bytes.byteLength),contentType:'image/png',alt:item.images[el.index].caption,fit:el.fit,position});
   }else if(el.role==='title'){
    fillLayoutSlot(slide,title,el.text);
   }else{
    // One editable paragraph with intentional, font-measured line breaks.
    const name=el.role==='heading'?'Panel heading '+n:el.role==='body'?'Case body '+n:el.role+' '+n;
    const shape=slide.shapes.add({name,geometry:'textbox',position,fill:'none',line:{style:'solid',fill:'none',width:0}});
    shape.text=el.lines.join('\n');
    shape.text.style={typeface:'Microsoft YaHei',fontSize:(Math.round(el.size*.75*2)/2)+'pt',color:el.color,bold:el.bold,insets:0,verticalAlignment:'top',autoFit:'none',wrap:'none',lineSpacing:el.line_height/el.size/1.2};
   }
  }
  slide.speakerNotes.text=makeSpeakerNotesParagraphs({sources:[...sources,...item.required_blocks.map(b=>b.ref+'\n'+b.heading+'\n'+b.text)]});
 }
 const candidatePath=path.join(work,item.id+'.pptx');
 await (await PresentationFile.exportPptx(deck)).save(candidatePath);
 await finalizePresentation({workspaceDir:root,candidatePath,finalPath:path.join(work,'final',item.id+'.pptx'),pythonExecutable:process.env.RUNTIME_PYTHON,integrityValidatorPath:path.join(skill,'container_tools/inspect_presentation_package_integrity.py'),layoutValidatorPath:path.join(skill,'container_tools/inspect_presentation_layout_geometry.py'),layoutArgs:['--expected-slide-size-emu','12192000,6858000','--cover-role','none'],requestedSlideCount:item.pages.length,maxTotalSlideCount:2,coverOmissionRequestQuote:'每个案例就1页，最多2页，把核心内容写上去即可',fontPolicy:{basis:'design',families:['Microsoft YaHei']},verifyArtifactToolImport:true,receiptPath:path.join(work,item.id+'.validation.json')});
 console.log('Research plate '+item.id+' '+item.pages.length+' pages / '+item.images.length+' images');
}
