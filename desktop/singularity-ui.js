/* JARVIS NEXUS SINGULARITY v6. Local, explicit interactions. No background capture. */
const sg = id => document.getElementById(id);
const SG_URL='http://127.0.0.1:8010/nexus/singularity';
const SG = {project:null,slides:null,docs:null,downloads:null,undo:null,xrSupported:false};
function sgToast(message){const root=sg('toast');if(!root)return;root.textContent=message;root.classList.add('show');setTimeout(()=>root.classList.remove('show'),3200);}
function sgWrite(id,obj){const el=sg(id);if(!el)return;el.textContent=typeof obj==='string'?obj:JSON.stringify(obj,null,2);}
async function sgFetch(path,method='GET',body){
 const controller=new AbortController();const timer=setTimeout(()=>controller.abort(),100000);
 try{const res=await fetch(SG_URL+path,{method,signal:controller.signal,headers:{'Content-Type':'application/json'},...(body===undefined?{}:{body:JSON.stringify(body)})});
  const data=await res.json();if(!res.ok||data.ok===false)throw Error(typeof data.detail==='string'?data.detail:JSON.stringify(data.detail||data));return data;
 }finally{clearTimeout(timer);}
}
function sgReview(text){return window.confirm(text+'\n\nThis operation will only run after your explicit approval.');}
function sgButton(id,enabled){if(sg(id))sg(id).disabled=!enabled;}
function sgRows(id,items,render){const root=sg(id);if(!root)return;root.replaceChildren();items.forEach(x=>{const row=document.createElement('div');row.className='sg-item';render(row,x);root.append(row);});if(!items.length){const none=document.createElement('p');none.className='sg-help';none.textContent='No items to display.';root.append(none);}}
function sgElement(tag,text){const e=document.createElement(tag);e.textContent=String(text??'');return e;}

const SG_ACTIONS={
 async architect(){const data=await sgFetch('/architect','POST',{task:sg('sgArchitectTask').value});sgWrite('sgArchitectResult',data.plan+'\n\n'+data.notice);},
 async projectPreview(){SG.project=null;sgButton('sgProjectCreate',false);const d=await sgFetch('/project/preview','POST',{name:sg('sgProjectName').value,template:sg('sgProjectType').value});SG.project=d.token;sgWrite('sgProjectResult',d.destination+'\n'+d.files.map(x=>x.name).join('\n')+'\n\n'+d.notice);sgButton('sgProjectCreate',true);},
 async projectCreate(){if(!SG.project)return;const t=SG.project;SG.project=null;sgButton('sgProjectCreate',false);if(!sgReview('Create the starter files inside your local project workspace?'))return;sgWrite('sgProjectResult',await sgFetch('/project/create','POST',{token:t,confirmed:true}));},
 async contextBrowse(){const file=await window.jarvisDesktop?.pickFile?.();if(file)sg('sgContextPath').value=file;else sgToast('File chooser is available in Electron; you can paste a path.');},
 async contextRead(){const d=await sgFetch('/context','POST',{path:sg('sgContextPath').value});sgWrite('sgContextResult',d.filename+'\n\n'+d.excerpt+(d.truncated?'\n[Excerpt truncated]':''));},
 async twin(){const steps=JSON.parse(sg('sgTwinSteps').value);const d=await sgFetch('/twin','POST',{steps});sgWrite('sgTwinResult',d.steps.map(s=>`${s.index}. ${s.action}: ${s.effect} (${s.risk})`).join('\n')+'\n\nNo actions executed.');},
 async dbBrowse(){const file=await window.jarvisDesktop?.pickFile?.();if(file)sg('sgDbPath').value=file;else sgToast('Paste the database path in the field.');},
 async dbSchema(){sgWrite('sgDbResult',await sgFetch('/database/schema','POST',{path:sg('sgDbPath').value}));},
 async dbSuggest(){const d=await sgFetch('/database/suggest','POST',{path:sg('sgDbPath').value,query:sg('sgDbQuestion').value});sg('sgSql').value=d.suggested_sql;sgWrite('sgDbResult',d.notice+'\n'+d.suggested_sql);},
 async dbQuery(){const query=sg('sgSql').value.trim();if(!sgReview('Run this read-only SQLite SELECT query?\n\n'+query.slice(0,300)))return;sgWrite('sgDbResult',await sgFetch('/database/query','POST',{path:sg('sgDbPath').value,query,confirmed:true}));},
 async slidesPreview(){SG.slides=null;sgButton('sgSlidesCreate',false);const d=await sgFetch('/slides/preview','POST',{title:sg('sgSlideTitle').value,topics:sg('sgSlideTopics').value});SG.slides=d.token;sgButton('sgSlidesCreate',true);sgWrite('sgSlidesResult',d.slides.map((x,i)=>`${i+1}. ${x}`).join('\n')+'\n\n'+d.notice);},
 async slidesCreate(){if(!SG.slides)return;const token=SG.slides;SG.slides=null;sgButton('sgSlidesCreate',false);if(!sgReview('Create this editable PowerPoint outline under your local JARVIS_Projects/JARVIS_Exports?'))return;sgWrite('sgSlidesResult',await sgFetch('/slides/create','POST',{token,confirmed:true}));},
 async docsPreview(){SG.docs=null;sgButton('sgDocsCreate',false);const d=await sgFetch('/documentation/preview','POST',{path:sg('sgDocsFolder').value});SG.docs=d.token;sgButton('sgDocsCreate',true);sgWrite('sgDocsResult',d.document+'\n\n'+d.notice);},
 async docsCreate(){if(!SG.docs)return;const token=SG.docs;SG.docs=null;sgButton('sgDocsCreate',false);if(!sgReview('Create JARVIS_PROJECT_GUIDE.md in the selected folder? Existing files are never overwritten.'))return;sgWrite('sgDocsResult',await sgFetch('/documentation/create','POST',{token,confirmed:true}));},
 async git(){sgWrite('sgGitResult',await sgFetch('/git','POST',{path:sg('sgGitFolder').value}));},
 async study(){const d=await sgFetch('/study','POST',{notes:sg('sgStudyNotes').value});sgRows('sgStudyResult',d.cards,(row,card)=>{row.append(sgElement('strong',card.question),sgElement('p',card.answer));});},
 async quiz(){const d=await sgFetch('/study/quiz','POST',{notes:sg('sgStudyNotes').value});sgRows('sgStudyResult',d.questions,(row,q)=>{
  row.append(sgElement('strong',q.question));const select=document.createElement('select');select.setAttribute('aria-label','Quiz answer');
  const prompt=sgElement('option','Choose an answer');prompt.value='';select.append(prompt);q.options.forEach((option,i)=>{const o=sgElement('option',option);o.value=i;select.append(o);});
  const reveal=sgElement('button','CHECK ANSWER');reveal.type='button';const result=sgElement('small','');reveal.addEventListener('click',()=>{result.textContent=select.value===''?'Select an answer first.':Number(select.value)===q.answer_index?'Correct.':'Try again — review your source notes.';});row.append(select,reveal,result);
 });},
 async search(){sgWrite('sgSearchResult',await sgFetch('/universal-search','POST',{query:sg('sgSearchText').value}));},
 async downloadsPreview(){SG.downloads=null;sgButton('sgDownloadsApply',false);const d=await sgFetch('/organizer/preview');SG.downloads=d.token;sgWrite('sgDownloadsResult',d.items.length?d.items.map(x=>`${x.name} → JARVIS_Sorted/${x.category}`).join('\n')+'\n\nNo files changed.':'Nothing to sort.');sgButton('sgDownloadsApply',!!d.items.length);},
 async downloadsApply(){if(!SG.downloads)return;const token=SG.downloads;SG.downloads=null;sgButton('sgDownloadsApply',false);if(!sgReview('Move every listed Downloads file into a category folder? You can undo unmodified moves.'))return;const d=await sgFetch('/organizer/apply','POST',{token,confirmed:true});SG.undo=d.receipt;sgButton('sgDownloadsUndo',!!d.moved);sgWrite('sgDownloadsResult',d);},
 async downloadsUndo(){if(!SG.undo)return;if(!sgReview('Restore the previously sorted Downloads files, if not modified since the move?'))return;const receipt=SG.undo;SG.undo=null;sgButton('sgDownloadsUndo',false);sgWrite('sgDownloadsResult',await sgFetch('/organizer/undo','POST',{receipt,confirmed:true}));},
 async analytics(){const d=await sgFetch('/analytics');const all=Object.entries({...d.prior_actions,...d.singularity_actions}).sort((a,b)=>b[1]-a[1]);sgRows('sgAnalytics',all.slice(0,18),(root,[name,count])=>{root.append(sgElement('strong',name),sgElement('b',count));});},
 async history(){const d=await sgFetch('/history');sgRows('sgHistory',d.events,(row,e)=>{row.append(sgElement('strong',e.kind),sgElement('span',e.description),sgElement('small',new Date(e.created_at).toLocaleString()));});},
 async diagnostics(){sgWrite('sgDiagnostics',await sgFetch('/diagnostics'));},
 async permissions(){const d=await sgFetch('/permissions');sgRows('sgPermissions',d.items,(row,x)=>{
   row.classList.add('sg-permission');const title=sgElement('span',x.name);const label=document.createElement('label');label.className='sg-switch';const cb=document.createElement('input');cb.type='checkbox';cb.checked=x.enabled;cb.setAttribute('aria-label',x.name);cb.addEventListener('change',async()=>{
    if(!cb.checked&&!sgReview(`Disable ${x.name}? This blocks the related new v6 API endpoints.`)){cb.checked=true;return;}
    cb.disabled=true;try{await sgFetch('/permissions/'+encodeURIComponent(x.key),'PUT',{enabled:cb.checked});sgToast(x.name+' updated');}catch(e){cb.checked=!cb.checked;sgToast(e.message);}finally{cb.disabled=false;}
   });label.append(cb,sgElement('span',x.enabled?'':' '));row.append(title,label);
  });},
 async sessions(){document.querySelector('[data-view-link="omega"]')?.click();sg('omegaEndSessions')?.focus();sgToast('Use END ACTIVE SESSIONS to stop voice, camera, and pairing.');},
 async deviceNotes(){const d=await sgFetch('/device-notes');sgRows('sgDeviceNotes',d.notes,(row,n)=>row.append(sgElement('strong',n.title),sgElement('span',n.body),sgElement('small',new Date(n.created_at).toLocaleString())));},
 async extensions(){const d=await sgFetch('/extensions');sgRows('sgExtensions',d.extensions,(row,x)=>row.append(sgElement('strong',x.name),sgElement('small',x.description),sgElement('span',x.steps.length+' approved steps — review in Omega Lab')));},
 async videoAnalyze(){if(!sgReview('Activate camera, capture ONE frame, send it to your configured Ollama vision model, then immediately turn the camera off?'))return;
   if(!navigator.mediaDevices?.getUserMedia)throw Error('Camera requires Electron or a secure localhost origin.');
   const stream=await navigator.mediaDevices.getUserMedia({video:{width:640,height:480},audio:false});
   try{const video=sg('sgVideo');video.srcObject=stream;await video.play();const canvas=sg('sgVideoCanvas');canvas.getContext('2d').drawImage(video,0,0,640,480);
    const d=await sgFetch('/video/frame','POST',{image:canvas.toDataURL('image/jpeg',0.72),question:sg('sgVideoQuestion').value,confirmed:true});sgWrite('sgVideoResult',d.answer+'\n\n'+d.notice);
   }finally{stream.getTracks().forEach(t=>t.stop());sg('sgVideo').srcObject=null;}
 },
 async xrCheck(){const xr=navigator.xr;let yes=false;try{yes=!!xr&&await xr.isSessionSupported('immersive-vr');}catch{yes=false;}
  SG.xrSupported=yes;sgButton('sgXRLaunch',yes);sgWrite('sgXRResult',yes?'Immersive-VR runtime detected. Connect a headset and launch via user gesture.':'No compatible immersive VR runtime detected. Standard 3D JARVIS remains available.');},
 async xrLaunch(){if(!SG.xrSupported)throw Error('Check immersive support first.');await sgStartXR();},
 boot(){sgBoot(true);},
 spatialReset(){localStorage.removeItem('jarvis_v6_spatial');document.querySelectorAll('.sg-float').forEach(el=>{el.style.left=el.dataset.initialLeft;el.style.top=el.dataset.initialTop;});sgToast('Spatial layout reset.');},
 keyboardSend(){const text=sg('sgKeyboardText').value.trim();if(!text)return sgToast('Type a command first.');document.querySelector('[data-view-link="chat"]')?.click();const input=sg('prompt');if(input){input.value=text;input.focus();}sgToast('Prompt transferred to chat; press Send when ready.');},
 keyboardClear(){sg('sgKeyboardText').value='';},
 moodPreview(){document.body.classList.add('sg-thinking');sg('sgMood').textContent='◈ SIMULATED THINKING';setTimeout(()=>{document.body.classList.remove('sg-thinking');sgMood();},2800);},
 moodReset(){document.body.classList.remove('sg-thinking');sgMood();},
 gestureSave(){const gesture=sg('sgGesture').value;const mapping=JSON.parse(localStorage.getItem('jarvis_v6_gestures')||'{}');mapping[gesture]=sg('sgGestureAction').value;localStorage.setItem('jarvis_v6_gestures',JSON.stringify(mapping));sg('sgGestureResult').textContent=`Saved ${gesture} → ${mapping[gesture]} on this computer. Activate Vision Studio gestures separately.`;},
};

// Delegate to one action dispatcher; errors always display to the relevant tool.
const sgOutput={architect:'sgArchitectResult',projectPreview:'sgProjectResult',projectCreate:'sgProjectResult',contextRead:'sgContextResult',twin:'sgTwinResult',dbSuggest:'sgDbResult',dbSchema:'sgDbResult',dbQuery:'sgDbResult',slidesPreview:'sgSlidesResult',slidesCreate:'sgSlidesResult',docsPreview:'sgDocsResult',docsCreate:'sgDocsResult',git:'sgGitResult',search:'sgSearchResult',downloadsPreview:'sgDownloadsResult',downloadsApply:'sgDownloadsResult',downloadsUndo:'sgDownloadsResult',videoAnalyze:'sgVideoResult',xrCheck:'sgXRResult',xrLaunch:'sgXRResult',diagnostics:'sgDiagnostics'};
document.querySelectorAll('[data-sg-action]').forEach(btn=>btn.addEventListener('click',async()=>{
 const a=btn.dataset.sgAction;const action=SG_ACTIONS[a];if(!action)return;
 btn.disabled=true;const old=btn.textContent;if(!['spatialReset','keyboardSend','keyboardClear','moodPreview','moodReset','gestureSave','boot'].includes(a))btn.textContent='PROCESSING...';
 try{await action();}catch(e){const msg=e?.message||String(e);sgWrite(sgOutput[a],`Error: ${msg}`);sgToast(`JARVIS: ${msg}`);}finally{btn.textContent=old;if(!['projectCreate','slidesCreate','docsCreate','downloadsApply','downloadsUndo','xrLaunch'].includes(a))btn.disabled=false;}
}));

// First-party visual effects: no camera/microphone/clipboard access.
function sgMood(){const t=(sg('voiceStatus')?.textContent||'').toLowerCase();const mode=t.includes('speaking')?'SPEAKING':/listening|awake|connected/.test(t)?'LISTENING':t.includes('error')?'SERVICE ERROR':'STANDBY';
 sg('sgMood').textContent=`◉ ${mode}`;sg('sgCoreState').textContent=`◉ ${mode}`;document.body.dataset.sgMood=mode.toLowerCase();}
new MutationObserver(sgMood).observe(sg('voiceStatus'),{subtree:true,childList:true,characterData:true});sgMood();
function sgAmbient(){const value=sg('sgAmbient').value;localStorage.setItem('jarvis_v6_ambient',value);let chosen=value;if(value==='auto'){const hour=new Date().getHours();chosen=hour>=6&&hour<17?'aurora':'night';}document.body.dataset.sgAmbient=chosen;sg('sgAmbientState').textContent=`Environment: ${chosen.toUpperCase()}. Your selected setting stays on this device.`;sg('sgEnvironment').textContent=chosen.toUpperCase()+' ENVIRONMENT';}
sg('sgAmbient').value=localStorage.getItem('jarvis_v6_ambient')||'auto';sg('sgAmbient').addEventListener('change',sgAmbient);sgAmbient();setInterval(()=>{if(sg('sgAmbient').value==='auto')sgAmbient();},120000);
function sgBoot(force=false){const layer=sg('sgBoot');if(!force&&sessionStorage.getItem('jarvis_v7_boot_seen'))return;
 layer.hidden=false;sessionStorage.setItem('jarvis_v7_boot_seen','true');const phases=['Loading JARVIS command environment','Initializing holographic projection','Restoring local workspace preferences','QUANTUM INTERFACE READY'];
 let index=0;sg('sgBootLine').textContent=phases[0];const progress=layer.querySelector('.sg-boot-meter span');progress.style.width='5%';
 if(window.matchMedia('(prefers-reduced-motion:reduce)').matches){clearInterval(sgBoot.timer);sg('sgBootLine').textContent=phases[phases.length-1];progress.style.width='100%';layer.hidden=true;return;}
 clearInterval(sgBoot.timer);sgBoot.timer=setInterval(()=>{index++;if(index>=phases.length){clearInterval(sgBoot.timer);setTimeout(()=>{layer.hidden=true;},480);return;}sg('sgBootLine').textContent=phases[index];progress.style.width=(index+1)*25+'%';},570);
}
sg('sgBootSkip').addEventListener('click',()=>{clearInterval(sgBoot.timer);sg('sgBoot').hidden=true;});
setTimeout(()=>sgBoot(),450);
// The keyboard only writes to its own textarea. It never synthesizes OS keystrokes.
for(const line of ['QWERTYUIOP','ASDFGHJKL','ZXCVBNM']){
 const row=document.createElement('div');row.className='sg-key-row';for(const letter of line){const button=sgElement('button',letter);button.type='button';button.addEventListener('click',()=>sg('sgKeyboardText').value+=letter.toLowerCase());row.append(button);}sg('sgKeyboard').append(row);
}for(const [label,value] of [['SPACE',' '],['BACK','BACK'],['↵','\n'],['.','.'],['?','?']]){
 const btn=sgElement('button',label);btn.type='button';btn.addEventListener('click',()=>{const e=sg('sgKeyboardText');e.value=value==='BACK'?e.value.slice(0,-1):e.value+value;});sg('sgKeyboard').append(btn);
}
// Spatial panels: dragging within a bounded arena. Not external OS windows.
const bounds=sg('sgSpatial');let drag=null;
for(const tile of bounds.querySelectorAll('.sg-float')){
 tile.dataset.initialLeft=tile.style.left;tile.dataset.initialTop=tile.style.top;
 const saved=JSON.parse(localStorage.getItem('jarvis_v6_spatial')||'{}')[tile.dataset.target];if(saved){tile.style.left=saved[0]+'%';tile.style.top=saved[1]+'%';}
 tile.setAttribute('role','button');tile.tabIndex=0;
 tile.addEventListener('keydown',e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();document.querySelector(`[data-view-link="${tile.dataset.target}"]`)?.click();}});
 tile.addEventListener('pointerdown',e=>{if(e.button!==0)return;const b=bounds.getBoundingClientRect();const item=tile.getBoundingClientRect();drag={tile,startX:e.clientX,startY:e.clientY,left:item.left-b.left,top:item.top-b.top,moved:false};tile.setPointerCapture(e.pointerId);tile.classList.add('dragging');});
 tile.addEventListener('pointermove',e=>{if(!drag||drag.tile!==tile)return;const b=bounds.getBoundingClientRect();const dx=e.clientX-drag.startX,dy=e.clientY-drag.startY;if(Math.hypot(dx,dy)>5)drag.moved=true;
 const x=Math.min(b.width-tile.offsetWidth,Math.max(0,drag.left+dx));const y=Math.min(b.height-tile.offsetHeight,Math.max(0,drag.top+dy));tile.style.left=x/b.width*100+'%';tile.style.top=y/b.height*100+'%';});
 tile.addEventListener('pointerup',()=>{if(!drag||drag.tile!==tile)return;tile.classList.remove('dragging');if(!drag.moved){document.querySelector(`[data-view-link="${tile.dataset.target}"]`)?.click();}else{
  const val=JSON.parse(localStorage.getItem('jarvis_v6_spatial')||'{}');val[tile.dataset.target]=[parseFloat(tile.style.left),parseFloat(tile.style.top)];localStorage.setItem('jarvis_v6_spatial',JSON.stringify(val));}
  drag=null;});tile.addEventListener('pointercancel',()=>{tile.classList.remove('dragging');drag=null;});
}
// Actual module topology with Canvas, dynamic animation, and click navigation.
const map=sg('sgMap'),ctx=map.getContext('2d');const positions=[['dashboard',.5,.5],['chat',.22,.25],['forge',.78,.25],['omega',.17,.7],['aegis',.83,.7],['vision',.52,.15],['security',.48,.85],['connect',.74,.47]];
function mapFrame(t){if(!map.isConnected)return;const w=map.width,h=map.height;ctx.clearRect(0,0,w,h);ctx.fillStyle='#061626';ctx.fillRect(0,0,w,h);
 ctx.strokeStyle='rgba(57,189,235,.07)';for(let x=0;x<w;x+=31){ctx.beginPath();ctx.moveTo(x,0);ctx.lineTo(x,h);ctx.stroke();}for(let y=0;y<h;y+=31){ctx.beginPath();ctx.moveTo(0,y);ctx.lineTo(w,y);ctx.stroke();}
 for(let i=1;i<positions.length;i++){const a=positions[0],b=positions[i];ctx.strokeStyle=`rgba(49,207,255,${.16+.09*Math.sin(t*.001+i)})`;ctx.lineWidth=1.4;ctx.beginPath();ctx.moveTo(a[1]*w,a[2]*h);ctx.lineTo(b[1]*w,b[2]*h);ctx.stroke();}
 for(const [name,x,y] of positions){const radius=name==='dashboard'?16:10;ctx.beginPath();ctx.fillStyle='rgba(32,212,255,.10)';ctx.arc(x*w,y*h,radius+9,0,7);ctx.fill();ctx.beginPath();ctx.fillStyle=name==='dashboard'?'#72edff':'#37c9ed';ctx.arc(x*w,y*h,radius*.5,0,7);ctx.fill();ctx.font='11px Rajdhani, sans-serif';ctx.textAlign='center';ctx.fillStyle='#c2e7f6';ctx.fillText(name.toUpperCase(),x*w,Math.min(h-5,y*h+radius+20));}
 if(!window.matchMedia('(prefers-reduced-motion:reduce)').matches&&document.visibilityState==='visible')requestAnimationFrame(mapFrame);
}
requestAnimationFrame(mapFrame);
map.addEventListener('click',event=>{const b=map.getBoundingClientRect();const x=(event.clientX-b.left)/b.width,y=(event.clientY-b.top)/b.height;
 const hit=positions.find(([,px,py])=>Math.hypot(px-x,py-y)<.06);if(hit)document.querySelector(`[data-view-link="${hit[0]}"]`)?.click();});
// Allow selecting gesture mappings without granting camera access on this screen.
sg('sgGesture').addEventListener('change',()=>{const map=JSON.parse(localStorage.getItem('jarvis_v6_gestures')||'{}');const fallbacks={open_palm:'stop',point:'chat',fist:'dashboard'};sg('sgGestureAction').value=map[sg('sgGesture').value]||fallbacks[sg('sgGesture').value];});sg('sgGesture').dispatchEvent(new Event('change'));
// Experimental WebXR: render a minimal blue-wireframe environment if immersive VR is available.
async function sgStartXR(){const session=await navigator.xr.requestSession('immersive-vr',{optionalFeatures:['local-floor']});
 const canvas=document.createElement('canvas');const gl=canvas.getContext('webgl',{xrCompatible:true});if(!gl){await session.end();throw Error('WebGL XR context unavailable.');}
 await gl.makeXRCompatible();session.updateRenderState({baseLayer:new XRWebGLLayer(session,gl)});const ref=await session.requestReferenceSpace('local');
 const vs=gl.createShader(gl.VERTEX_SHADER);gl.shaderSource(vs,'attribute vec3 p;uniform mat4 m;void main(){gl_Position=m*vec4(p,1.0);}');gl.compileShader(vs);
 const fs=gl.createShader(gl.FRAGMENT_SHADER);gl.shaderSource(fs,'precision mediump float;void main(){gl_FragColor=vec4(0.18,0.85,1.,1.);}');gl.compileShader(fs);
 const program=gl.createProgram();gl.attachShader(program,vs);gl.attachShader(program,fs);gl.linkProgram(program);
 const vertices=[];for(let i=0;i<36;i++){const a=i*Math.PI/18,b=(i+1)*Math.PI/18;vertices.push(Math.cos(a),Math.sin(a),-2,Math.cos(b),Math.sin(b),-2);}const buf=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,buf);gl.bufferData(gl.ARRAY_BUFFER,new Float32Array(vertices),gl.STATIC_DRAW);const pos=gl.getAttribLocation(program,'p'),mat=gl.getUniformLocation(program,'m');
 function multiply(a,b){const r=new Float32Array(16);for(let c=0;c<4;c++)for(let row=0;row<4;row++)for(let k=0;k<4;k++)r[c*4+row]+=a[k*4+row]*b[c*4+k];return r;}
 function frame(_t,f){const pose=f.getViewerPose(ref);if(!pose)return session.requestAnimationFrame(frame);gl.bindFramebuffer(gl.FRAMEBUFFER,session.renderState.baseLayer.framebuffer);gl.clearColor(.01,.04,.09,1);gl.clear(gl.COLOR_BUFFER_BIT);gl.useProgram(program);gl.bindBuffer(gl.ARRAY_BUFFER,buf);gl.enableVertexAttribArray(pos);gl.vertexAttribPointer(pos,3,gl.FLOAT,false,0,0);
  for(const view of pose.views){const vp=session.renderState.baseLayer.getViewport(view);gl.viewport(vp.x,vp.y,vp.width,vp.height);gl.uniformMatrix4fv(mat,false,multiply(view.projectionMatrix,view.transform.inverse.matrix));gl.drawArrays(gl.LINES,0,vertices.length/3);}session.requestAnimationFrame(frame);}
 session.requestAnimationFrame(frame);sgWrite('sgXRResult','Immersive ring demo launched. Exit using the headset system controls.');session.addEventListener('end',()=>sgWrite('sgXRResult','Immersive session ended.'));
}
// Lazy-load private lists only when user opens Aegis, with explicit user control.
document.querySelector('[data-view-link="aegis"]')?.addEventListener('click',()=>{SG_ACTIONS.permissions().catch(e=>sgToast(e.message));});
