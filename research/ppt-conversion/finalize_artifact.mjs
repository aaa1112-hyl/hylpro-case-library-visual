import fs from 'node:fs/promises';
import path from 'node:path';
import {fileURLToPath,pathToFileURL} from 'node:url';
const root=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'../..');
const skill=process.env.PRESENTATION_SKILL;
const {finalizePresentation}=await import(pathToFileURL(path.join(skill,'container_tools/artifact_tool_utils.mjs')).href);
const manifest=JSON.parse(await fs.readFile(path.join(root,'research/frontend-d-final/manifest.json'),'utf8'));
await fs.mkdir(path.join(root,'deliverables/frontend-d'),{recursive:true});
for(const item of manifest.cases.filter(c=>!process.argv[2]||c.id===process.argv[2])){
 const result=await finalizePresentation({
  workspaceDir:root,candidatePath:path.join(root,'release/frontend-d-draft',item.id+'.pptx'),
  finalPath:path.join(root,'deliverables/frontend-d',item.id+'.pptx'),
  pythonExecutable:process.env.RUNTIME_PYTHON,
  integrityValidatorPath:path.join(skill,'container_tools/inspect_presentation_package_integrity.py'),
  layoutValidatorPath:path.join(skill,'container_tools/inspect_presentation_layout_geometry.py'),
  layoutArgs:['--expected-slide-size-emu','12192000,6858000','--validate-bullet-geometry','--validate-heading-fit'],
  explicitTotalSlideCount:item.page_count,requiredNativeTableOwnerSlides:[],
  fontPolicy:{basis:'design',families:['Microsoft YaHei','Arial']},
  verifyArtifactToolImport:true,
  receiptPath:path.join(root,'release/frontend-d-qa',item.id+'.validation.json')
 });
 console.log(item.id,JSON.stringify(result));
}
