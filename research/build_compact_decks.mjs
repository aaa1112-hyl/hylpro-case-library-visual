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
  const layout = deck.layouts.add('案例摘要');
  const title = defineLayoutSlot(layout,{name:'Title',type:'title',index:0,position:{left:48,top:65,width:1184,height:60},style:{typeface:'Microsoft YaHei',fontSize:'32pt',bold:true,color:'#111827',insets:0}});
  const slide = deck.slides.add({layoutId:layout.id});
  slide.background.fill = '#F5F7FA';
  fillLayoutSlot(slide,title,item.name);
  text(slide,'Location',item.location + '　' + item.category,48,30,1184,25,11,'#1644C4');
  text(slide,'Case overview',item.overview,48,145,520,93,17);
  const step = Math.min(130, 400 / item.points.length);
  item.points.forEach((point,i)=>{
    const top=248+i*step;
    text(slide,'Panel heading '+(i+1),point.label,48,top,520,30,17,'#1644C4',true);
    text(slide,'Case body '+(i+1),point.text,48,top+34,520,step-38,17);
  });
  const imageStep=500/item.images.length;
  for (const [i,image] of item.images.entries()) {
    const bytes=await fs.readFile(item.prepared_images[i]);
    slide.images.add({blob:bytes.buffer.slice(bytes.byteOffset,bytes.byteOffset+bytes.byteLength),contentType:'image/png',alt:image.caption,fit:'contain',position:{left:608,top:145+i*imageStep,width:624,height:imageStep-54}});
    text(slide,'Image caption '+(i+1),image.caption+'\n'+image.kind,608,145+(i+1)*imageStep-48,624,44,10,'#526071');
  }
  text(slide,'Source footer','城市设计小组案例库　案例摘要　图片性质与许可见备注',48,675,1184,22,10,'#526071');
  const sources = [...item.evidence, ...item.sources.map(s=>s.title+(s.url?'\n'+s.url:'')),
    ...item.images.map(image=>Object.entries(image).filter(([k])=>['caption','kind','originLabel','sourceUrl','credit','license','licenseUrl','modification','ai_label'].includes(k)).map(([k,v])=>k+' '+v).join('\n')),
    'PPT配图等比缩至1800×1400像素范围内，转换为PNG，完整保留画面。'];
  slide.speakerNotes.text = makeSpeakerNotesParagraphs({sources});
  const candidatePath=path.join(work,item.id+'.pptx');
  await (await PresentationFile.exportPptx(deck)).save(candidatePath);
  await finalizePresentation({workspaceDir:root,candidatePath,finalPath:path.join(work,'final',item.id+'.pptx'),
    pythonExecutable:process.env.RUNTIME_PYTHON,
    integrityValidatorPath:path.join(skill,'container_tools/inspect_presentation_package_integrity.py'),
    layoutValidatorPath:path.join(skill,'container_tools/inspect_presentation_layout_geometry.py'),
    layoutArgs:['--expected-slide-size-emu','12192000,6858000','--cover-role','none'],
    requestedSlideCount:1,maxTotalSlideCount:2,
    coverOmissionRequestQuote:'每个案例就1页，最多2页，把核心内容写上去即可',
    fontPolicy:{basis:'design',families:['Microsoft YaHei']},verifyArtifactToolImport:true,
    receiptPath:path.join(work,item.id+'.validation.json')});
  console.log('Compact PPTX '+item.id);
}
