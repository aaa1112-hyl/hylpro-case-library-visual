import fs from 'node:fs/promises';
import path from 'node:path';
import {pathToFileURL} from 'node:url';

const work = path.resolve(process.argv[2]);
const root = path.resolve(work, '../../..');
const runtime = process.env.RUNTIME_NODE_MODULES;
const skill = path.join(process.env.USERPROFILE, '.codex/plugins/cache/openai-primary-runtime/presentations/26.1203.11240/skills/presentations');
const {Presentation, PresentationFile} = await import(pathToFileURL(path.join(runtime, '@oai/artifact-tool/dist/artifact_tool.mjs')));
const {defineLayoutSlot, fillLayoutSlot} = await import(pathToFileURL(path.join(skill, 'container_tools/native_layout_slots.mjs')));
const {finalizePresentation, makeSpeakerNotesParagraphs} = await import(pathToFileURL(path.join(skill, 'container_tools/artifact_tool_utils.mjs')));
const cases = JSON.parse(await fs.readFile(path.join(work, 'content.json'), 'utf8'));
await fs.mkdir(path.join(work, 'final'), {recursive:true});

function text(slide, name, value, left, top, width, height, size, color='#243042', bold=false) {
  const shape = slide.shapes.add({name, geometry:'textbox', position:{left,top,width,height}, fill:'none', line:{style:'solid',fill:'none',width:0}});
  shape.text = value;
  shape.text.style = {typeface:'Microsoft YaHei',fontSize:`${size}pt`,color,bold,insets:0,verticalAlignment:'top',autoFit:'none',wrap:'square'};
  return shape;
}

for (const item of cases) {
  const deck = Presentation.create({slideSize:{width:1280,height:720}});
  const layout = deck.layouts.add('案例关键段落');
  const title = defineLayoutSlot(layout,{name:'Title',type:'title',index:0,position:{left:48,top:65,width:1184,height:60},style:{typeface:'Microsoft YaHei',fontSize:'32pt',bold:true,color:'#111827',insets:0}});
  const sources = [...item.evidence, ...item.sources.map(s=>s.title+(s.url?'\n'+s.url:'')),
    ...item.images.map(image=>Object.entries(image).filter(([k])=>['caption','kind','originLabel','sourceUrl','credit','license','licenseUrl','modification','ai_label'].includes(k)).map(([k,v])=>k+' '+v).join('\n')),
    'PPT配图等比缩至1800×1400像素范围内，转换为PNG，完整保留画面。'];
  for (const [pageIndex,blocks] of item.ppt_pages.entries()) {
    const slide = deck.slides.add({layoutId:layout.id});
    slide.background.fill = '#F5F7FA';
    fillLayoutSlot(slide,title,item.name);
    text(slide,'Location',item.location + '　' + item.category,48,30,1030,25,11,'#1644C4');
    text(slide,'Page number',`${pageIndex+1} / ${item.ppt_pages.length}`,1155,30,77,25,11,'#526071');
    text(slide,'Reference points','借鉴点：'+item.points.map(p=>p.label).join(' · '),48,122,1184,30,12,'#1644C4');
    let top=166;
    for (const [i,block] of blocks.entries()) {
      const bodyHeight=block.height;
      text(slide,'Panel heading '+(i+1),block.heading,48,top,692,30,16,'#1644C4',true);
      text(slide,'Case body '+(i+1),block.display_text,48,top+32,692,bodyHeight,16);
      top+=32+bodyHeight+18;
    }
    const imageIndices=item.ppt_pages.length===1 ? item.images.map((_,i)=>i) : [Math.min(pageIndex,item.images.length-1)];
    const imageStep=480/imageIndices.length;
    for (const [i,imageIndex] of imageIndices.entries()) {
      const image=item.images[imageIndex];
      const bytes=await fs.readFile(item.prepared_images[imageIndex]);
      slide.images.add({blob:bytes.buffer.slice(bytes.byteOffset,bytes.byteOffset+bytes.byteLength),contentType:'image/png',alt:image.caption,fit:'contain',position:{left:780,top:166+i*imageStep,width:452,height:imageStep-66}});
      text(slide,'Image caption '+(i+1),image.caption+'\n'+image.kind,780,166+(i+1)*imageStep-58,452,54,10,'#526071');
    }
    text(slide,'Source footer','城市设计小组案例库　文案依据、图片性质与许可见备注',48,675,1184,22,10,'#526071');
    slide.speakerNotes.text = makeSpeakerNotesParagraphs({sources:[...sources,...item.points.map(p=>p.label+'：'+p.text)]});
  }
  const candidatePath=path.join(work,item.id+'.pptx');
  await (await PresentationFile.exportPptx(deck)).save(candidatePath);
  await finalizePresentation({workspaceDir:root,candidatePath,finalPath:path.join(work,'final',item.id+'.pptx'),
    pythonExecutable:process.env.RUNTIME_PYTHON,
    integrityValidatorPath:path.join(skill,'container_tools/inspect_presentation_package_integrity.py'),
    layoutValidatorPath:path.join(skill,'container_tools/inspect_presentation_layout_geometry.py'),
    layoutArgs:['--expected-slide-size-emu','12192000,6858000','--cover-role','none'],
    requestedSlideCount:item.ppt_pages.length,maxTotalSlideCount:2,
    coverOmissionRequestQuote:'每个案例就1页，最多2页，把核心内容写上去即可',
    fontPolicy:{basis:'design',families:['Microsoft YaHei']},verifyArtifactToolImport:true,
    receiptPath:path.join(work,item.id+'.validation.json')});
  console.log('Compact PPTX '+item.id);
}
