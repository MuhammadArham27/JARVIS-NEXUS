/* HORIZON v13. UI actions require direct user interaction. No device starts automatically. */
const hz = id => document.getElementById(id);
const hzVal = id => String(hz(id)?.value ?? '').trim();
const hzBase = 'http://127.0.0.1:8010/nexus/horizon';
const hzConfirm = text => window.confirm('J.A.R.V.I.S. HORIZON / LOCAL APPROVAL\n\n' + text + '\n\nContinue?');
function hzOutput(id,value){const node=hz(id);if(node)node.textContent=typeof value==='string'?value:JSON.stringify(value,null,2);}
async function hzApi(path,method='GET',payload){
  const controller=new AbortController();const timeout=setTimeout(()=>controller.abort(),95000);
  try{
    const r=await fetch(hzBase+path,{method,headers:{'Content-Type':'application/json'},signal:controller.signal,body:payload===undefined?undefined:JSON.stringify(payload)});
    const data=await r.json().catch(()=>({detail:'Backend sent invalid JSON'}));
    if(!r.ok)throw Error((typeof data.detail==='string'?data.detail:'HTTP '+r.status));
    return data;
  }finally{clearTimeout(timeout);}
}
const hzPost=(url,body)=>hzApi(url,'POST',body);
const hzApproved=message=>{if(!hzConfirm(message))throw Error('Action cancelled. Nothing was changed.');return true;};
let hzCamera=null,hzDetector=null,hzCameraTimer=null,hzGamepadFrame=0,hzGamepadOn=false,hzGamepadLast=0,hzReduceMotion=matchMedia('(prefers-reduced-motion: reduce)').matches,hzReactorResume=null;
const hzPages=['horizon','horizon-studio','horizon-devices','horizon-archive','horizon-lab'];
function hzNavigate(page){document.querySelector(`[data-view-link="${page}"]`)?.click();}
function hzDisplayTimeline(data){
  const host=hz('hzTimeline');if(!host)return;
  host.replaceChildren();
  const rows=[...(data.horizon_events||[]).map(x=>({at:x.created,title:`${x.kind} / ${x.outcome}`})),...((data.eclipse_events?.events||[]).map(x=>({at:x.created,title:`${x.category} / ${x.outcome}`})))];
  rows.sort((a,b)=>String(b.at).localeCompare(String(a.at)));
  for(const x of rows.slice(0,40)){
    const row=document.createElement('div');row.className='hz-timeline-row';
    const date=document.createElement('time');date.textContent=x.at||'';
    const text=document.createElement('span');text.textContent=x.title;
    row.append(date,text);host.append(row);
  }
  if(!rows.length)host.textContent='No recorded local activity yet.';
}
function hzRenderHistory(data){
  const canvas=hz('hzPerformance');if(!canvas)return;
  const ctx=canvas.getContext('2d');if(!ctx)return;
  const w=canvas.width,h=canvas.height;ctx.clearRect(0,0,w,h);
  const rows=(data.items||[]).slice(-40);if(rows.length<2)return;
  ctx.lineWidth=2.2;
  for(const [key,color] of [['cpu','#52e6ff'],['ram','#a682ff'],['disk','#ffe29b']]){
    ctx.beginPath();ctx.strokeStyle=color;
    rows.forEach((r,i)=>{const x=12+i*(w-24)/(rows.length-1);const y=h-12-Math.max(0,Math.min(100,Number(r[key])))*(h-24)/100;if(i===0)ctx.moveTo(x,y);else ctx.lineTo(x,y);});ctx.stroke();
  }
}
function hzAvatarUpdate(){
  const node=hz('hzAvatar');if(!node)return;
  const hue=Math.max(0,Math.min(360,Number(hzVal('hzAvatarHue'))||187));
  node.style.setProperty('--hz-avatar-hue',String(hue));node.dataset.style=hzVal('hzAvatarStyle');
}
function hzLoadAvatar(){try{const state=JSON.parse(localStorage.getItem('horizon-avatar-v13')||'{}');if(state.hue!=null)hz('hzAvatarHue').value=state.hue;if(state.style)hz('hzAvatarStyle').value=state.style;}catch{console.warn('Avatar preferences unavailable.')}hzAvatarUpdate();}
const HA={
 async briefing(){hzOutput('hzBriefingOut',await hzApi('/briefing'));},
 async saveNotification(){hzApproved('Store this note in the JARVIS priority inbox?');hzOutput('hzNotifOut',await hzPost('/notifications',{title:hzVal('hzNotifTitle'),body:hzVal('hzNotifBody'),urgency:Number(hzVal('hzNotifUrgency')),confirmed:true}));},
 async listNotifications(){hzOutput('hzNotifOut',await hzApi('/notifications'));},
 async ackNotification(){hzApproved('Mark only this local notification as acknowledged?');hzOutput('hzNotifOut',await hzPost('/notifications/'+encodeURIComponent(hzVal('hzAckId'))+'/ack',{confirmed:true}));},
 async mediaProbe(){hzOutput('hzMediaOut',await hzPost('/media/probe',{path:hzVal('hzMediaPath')}));},
 async mediaClip(){hzApproved('Use FFmpeg to export the selected media clip to local HORIZON exports?');hzOutput('hzMediaOut',await hzPost('/media/clip',{path:hzVal('hzMediaPath'),start:Number(hzVal('hzClipStart')),duration:Number(hzVal('hzClipDuration')),confirmed:true}));},
 async mediaCaptions(){hzApproved('Transcribe up to five minutes of the selected audio/video using the bundled offline Vosk English model? The output will be saved locally.');hzOutput('hzMediaOut',await hzPost('/media/captions',{path:hzVal('hzMediaPath'),confirmed:true}));},
 async compareDocs(){hzOutput('hzDocOut',await hzPost('/documents/compare',{left:hzVal('hzDocLeft'),right:hzVal('hzDocRight')}));},
 async calendar(){hzApproved('Create a calendar .ics file locally? This does not update your cloud calendar.');hzOutput('hzCalendarOut',await hzPost('/calendar/export',{title:hzVal('hzEventTitle'),start:hzVal('hzEventStart'),minutes:Number(hzVal('hzEventMinutes')),description:'Created by JARVIS HORIZON',confirmed:true}));},
 async emailDraft(){hzOutput('hzCalendarOut',await hzPost('/email/draft',{subject:hzVal('hzEventTitle'),recipient:hzVal('hzEmailRecipient'),context:'I would like to arrange a meeting about '+hzVal('hzEventTitle')+'.'}));},
 async content(){hzOutput('hzContentOut',await hzPost('/content',{topic:hzVal('hzContentTopic'),format:hzVal('hzContentFormat')}));},
 async lessonSave(){hzApproved('Save this coding study session in your local learning history?');hzOutput('hzLessonOut',await hzPost('/learning',{topic:hzVal('hzLessonTopic'),minutes:Number(hzVal('hzLessonMinutes')),score:Number(hzVal('hzLessonScore')),note:'Recorded through HORIZON Studio',confirmed:true}));},
 async lessonList(){hzOutput('hzLessonOut',await hzApi('/learning'));},
 async exercise(){hzOutput('hzLessonOut',await hzPost('/learning/exercise',{topic:hzVal('hzLessonTopic'),language:hzVal('hzLessonLanguage')}));},
 async website(){hzApproved('Connect to this public HTTPS website and store its content hash?');hzOutput('hzWebsiteOut',await hzPost('/websites/check',{url:hzVal('hzWebsite'),confirmed:true}));},
 async websiteList(){hzOutput('hzWebsiteOut',await hzApi('/websites'));},
 async transferEncrypt(){hzApproved('Create an encrypted offline transfer package from ONLY these approved files?');hzOutput('hzTransferOut',await hzPost('/transfer/encrypt',{paths:hzVal('hzTransferFiles').split('\n').map(x=>x.trim()).filter(Boolean),passphrase:hzVal('hzTransferPass'),confirmed:true}));},
 async transferDecrypt(){hzApproved('Decrypt this offline package into a NEW private staging folder? Nothing will be executed.');hzOutput('hzTransferOut',await hzPost('/transfer/decrypt',{path:hzVal('hzDecryptPath'),passphrase:hzVal('hzTransferPass'),confirmed:true}));},
 async storage(){hzOutput('hzStorageOut',await hzPost('/storage/scan',{folder:hzVal('hzStorageFolder'),min_mb:Number(hzVal('hzStorageMin'))}));},
 async network(){hzOutput('hzNetworkOut',await hzApi('/network'));},
 async timeline(){const d=await hzApi('/timeline');hzOutput('hzTimelineOut',{scope:d.scope,horizon_events:d.horizon_events?.length,eclipse:d.eclipse_events?.events?.length});hzDisplayTimeline(d);},
 async sample(){hzApproved('Take one system-level resource measurement and store a small local history row?');hzOutput('hzPerfOut',await hzPost('/performance/sample',{confirmed:true}));const d=await hzApi('/performance');hzRenderHistory(d);},
 async sampleHistory(){const d=await hzApi('/performance');hzOutput('hzPerfOut',d);hzRenderHistory(d);},
 async workspace(){hzApproved('Save HORIZON workspace metadata only? No screenshot or other-app state is collected.');const layout={order:[...hz('hzSpatial').children].map(n=>n.dataset.hzNav),viewport:{width:window.innerWidth,height:window.innerHeight},date:new Date().toISOString()};hzOutput('hzWorkspaceOut',await hzPost('/workspace/snapshot',{view:document.querySelector('.view.active')?.dataset.view||'horizon',layout,confirmed:true}));},
 async saveWorkspace(){hzApproved('Save the current HORIZON tile order and viewport metadata?');const layout={order:[...hz('hzSpatial').children].map(n=>n.dataset.hzNav)};hzOutput('hzSpatialOut',await hzPost('/workspace/snapshot',{view:'horizon',layout,confirmed:true}));},
 resetWorkspace(){try{localStorage.removeItem('horizon-spatial-v13');}catch{console.warn('Could not clear saved layout.')}const host=hz('hzSpatial');const order=hzPages.slice(1);order.forEach(name=>{const el=host.querySelector(`[data-hz-nav="${name}"]`);if(el)host.append(el);});hzOutput('hzSpatialOut','Local tile order reset.');},
 async models(){hzOutput('hzEvalOut',await hzApi('/evaluation/models'));},
 async evaluation(){hzApproved('Send the chosen prompt to a local Ollama model and store literal-match results?');hzOutput('hzEvalOut',await hzPost('/evaluation/run',{model:hzVal('hzEvalModel'),prompt:hzVal('hzEvalPrompt'),expected:hzVal('hzEvalExpected'),confirmed:true}));},
 async evalHistory(){hzOutput('hzEvalOut',await hzApi('/evaluation/history'));},
 async recovery(){hzApproved('Perform an 8 KB scratch AES-GCM backup and restoration drill? User databases will NOT be touched.');hzOutput('hzRecoveryOut',await hzPost('/recovery/drill',{confirmed:true}));},
 async certify(){hzOutput('hzSkillOut',await hzPost('/skills/certify',{path:hzVal('hzSkillPath')}));},
 async audit(){hzOutput('hzAuditOut',await hzPost('/accessibility/audit',{path:hzVal('hzAuditPath')}));},
 async install(){const data=await hzApi('/installation/check');hzOutput('hzInstallOut',data);const host=hz('hzInstallTiles');if(host){host.replaceChildren();for(const [,entries] of [['Python packages',data.dependencies],['System tools',data.commands],['Hardware',data.hardware]]){for(const [name,value] of Object.entries(entries||{})){const item=document.createElement('div');item.className='hz-install-item';const status=document.createElement('strong');status.textContent=(value===true?'●':value===false?'○':'◌')+' '+name;const summary=document.createElement('span');summary.textContent=value===true?'Installed / detected':value===false?'Missing':String(value);item.append(status,summary);host.append(item);}}}},
 installerInfo(){hzOutput('hzInstallerOut','Windows package builder: open BUILD_HORIZON_INSTALLER_WINDOWS.bat after installing Inno Setup 6. It packages the complete project source and setup scripts; Python, Node, Ollama and optional models still require setup. The generated installer is not code-signed and must be tested on Windows.');},
 avatarSave(){const s={hue:Number(hzVal('hzAvatarHue')),style:hzVal('hzAvatarStyle')};let stored=true;try{localStorage.setItem('horizon-avatar-v13',JSON.stringify(s));}catch{stored=false;}hzAvatarUpdate();hzOutput('hzAvatarOut',{ok:stored,...s,stored:stored?'only on this device':'not saved — local storage unavailable'});},
 avatarSpeak(){if(!('speechSynthesis' in window))throw Error('No browser speech engine.');hzApproved('Speak a short local status message?');window.speechSynthesis.cancel();const msg=new SpeechSynthesisUtterance('JARVIS HORIZON online. All devices remain under your control.');msg.onstart=()=>hz('hzAvatar')?.classList.add('hz-speaking');msg.onend=()=>hz('hzAvatar')?.classList.remove('hz-speaking');msg.onerror=()=>hz('hzAvatar')?.classList.remove('hz-speaking');window.speechSynthesis.speak(msg);},
 speak(){return HA.avatarSpeak();},
 motion(){hzReduceMotion=!hzReduceMotion;if(!hzReduceMotion)hzReactorResume?.();hz('hzReactor')?.classList.toggle('hz-static',hzReduceMotion);hzOutput('hzReactorOut',hzReduceMotion?'Reduced motion enabled in HORIZON':'HORIZON motion enabled');},
 fullscreen(){document.querySelector('[data-view-link="horizon"]')?.click();const btn=hz('omegaFocus');btn?.click();hzOutput('hzReactorOut','Focus mode toggled through the existing JARVIS control.');},
 async startEye(){
    if(hzCamera)throw Error('Camera already active.');
    hzApproved('Activate your webcam locally to preview your face and, if supported, use approximate head position to highlight HORIZON navigation? No video is sent to Python.');
    if(!navigator.mediaDevices?.getUserMedia)throw Error('Camera API unavailable. Use an Electron or secure browser context.');
    hzCamera=await navigator.mediaDevices.getUserMedia({video:{facingMode:'user',width:{ideal:320},height:{ideal:240}},audio:false});
    const video=hz('hzEyeVideo');video.srcObject=hzCamera;await video.play();
    hz('hzEyeTarget').textContent='CAMERA ACTIVE • LOCAL PREVIEW';
    hzDetector=typeof window.FaceDetector==='function'?new window.FaceDetector({fastMode:true,maxDetectedFaces:1}):null;
    if(hzDetector){hzCameraTimer=setInterval(async()=>{if(!hzCamera||video.readyState<2)return;try{const faces=await hzDetector.detect(video);if(!faces.length)return;
      const face=faces[0].boundingBox;const x=(face.x+face.width/2)/video.videoWidth;
      const i=Math.max(0,Math.min(hzPages.length-1,Math.floor((1-x)*hzPages.length)));
      hz('hzEyeTarget').textContent='APPROXIMATE HEAD TARGET: '+hzPages[i].toUpperCase()+' (no click)';
    }catch{hz('hzEyeTarget').textContent='LOCAL FACE DETECTOR UNAVAILABLE';}},850);}
    hzOutput('hzEyeOut',{ok:true,preview:true,face_detector:Boolean(hzDetector),eye_tracking_calibrated:false,note:'Head-position preview only. No gaze detection or automatic clicks.'});
 },
 stopEye(){if(hzCameraTimer)clearInterval(hzCameraTimer);hzCameraTimer=null;hzCamera?.getTracks().forEach(t=>t.stop());hzCamera=null;hzDetector=null;hz('hzEyeVideo').srcObject=null;hz('hzEyeTarget').textContent='CAMERA OFF';hzOutput('hzEyeOut','Camera disconnected and tracks stopped.');},
 gamepadOn(){if(hzGamepadOn)return;if(!navigator.getGamepads)throw Error('Gamepad API unavailable.');hzGamepadOn=true;hzGamepadLast=0;hzGamepadFrame=requestAnimationFrame(hzPollGamepad);hz('hzGamepadStatus').textContent='GAMEPAD POLLING ENABLED';hzOutput('hzGamepadOut','Connect a controller and press a button. Shoulder buttons navigate HORIZON views, A opens highlighted view.');},
 gamepadOff(){hzGamepadOn=false;cancelAnimationFrame(hzGamepadFrame);hz('hzGamepadStatus').textContent='CONTROLLER INACTIVE';hzOutput('hzGamepadOut','Gamepad polling disabled.');},
};
let hzGamepadIndex=0;
function hzPollGamepad(){
  if(!hzGamepadOn)return;
  const pads=navigator.getGamepads?.()||[];const pad=[...pads].find(Boolean);
  if(pad){hz('hzGamepadStatus').textContent=`${pad.id.slice(0,46)} · ACTIVE`;
    const at=performance.now();if(at-hzGamepadLast>320){
      if(pad.buttons[4]?.pressed){hzGamepadIndex=(hzGamepadIndex+hzPages.length-1)%hzPages.length;hzGamepadLast=at;}
      else if(pad.buttons[5]?.pressed){hzGamepadIndex=(hzGamepadIndex+1)%hzPages.length;hzGamepadLast=at;}
      else if(pad.buttons[0]?.pressed){hzNavigate(hzPages[hzGamepadIndex]);hzGamepadLast=at;}
      hzOutput('hzGamepadOut','Target: '+hzPages[hzGamepadIndex]);
    }
  }
  hzGamepadFrame=requestAnimationFrame(hzPollGamepad);
}
for(const button of document.querySelectorAll('[data-hz-action]'))button.addEventListener('click',async()=>{
  const action=button.dataset.hzAction;button.disabled=true;
  try{if(typeof HA[action]!=='function')throw Error('Unconnected action: '+action);await HA[action]();}
  catch(error){const target=button.closest('article')?.querySelector('.hz-out')||hz('hzReactorOut');if(target)target.textContent='ERROR: '+String(error?.message||error);}
  finally{button.disabled=false;}
});
for(const button of document.querySelectorAll('[data-hz-nav]'))button.addEventListener('click',()=>hzNavigate(button.dataset.hzNav));
// Drag and drop is optional. Keyboard/button navigation works independently.
(function initSpatial(){const host=hz('hzSpatial');if(!host)return;let dragged=null;
  for(const tile of host.children){tile.addEventListener('dragstart',()=>{dragged=tile;tile.classList.add('hz-dragged');});tile.addEventListener('dragend',()=>{tile.classList.remove('hz-dragged');dragged=null;});tile.addEventListener('dragover',e=>e.preventDefault());tile.addEventListener('drop',e=>{e.preventDefault();if(dragged&&dragged!==tile){host.insertBefore(dragged,tile);try{localStorage.setItem('horizon-spatial-v13',JSON.stringify([...host.children].map(t=>t.dataset.hzNav)));}catch{console.warn('Could not save tile order.');}}});}
  try{const order=JSON.parse(localStorage.getItem('horizon-spatial-v13')||'[]');if(Array.isArray(order)){for(const page of order){const tile=[...host.children].find(el=>el.dataset.hzNav===page);if(tile)host.append(tile);}}}catch{console.warn('Could not restore tile order.');}
})();
hz('hzAvatarHue')?.setAttribute('min','0');hz('hzAvatarHue')?.setAttribute('max','360');hz('hzAvatarHue')?.addEventListener('input',hzAvatarUpdate);
hz('hzAvatarStyle')?.addEventListener('change',hzAvatarUpdate);
hzLoadAvatar();
// Only dispose of hardware when the user navigates away or closes the window.
window.addEventListener('beforeunload',()=>{HA.stopEye();HA.gamepadOff();});
// Reactive Canvas reactor: purely visual, never implies actual AI inference.
(function horizonReactor(){const canvas=hz('hzReactor');if(!canvas)return;const ctx=canvas.getContext('2d');if(!ctx)return;
 function paint(ts){
   if(document.hidden||!hz('view-horizon')?.classList.contains('active')){if(!hzReduceMotion)requestAnimationFrame(paint);return;}
   const w=canvas.width,h=canvas.height,cx=w*.5,cy=h*.48,r=Math.min(h*.36,w*.23),t=hzReduceMotion?0:ts*.00031;
   ctx.clearRect(0,0,w,h);
   const glow=ctx.createRadialGradient(cx,cy,8,cx,cy,r*2.7);glow.addColorStop(0,'#52eaff12');glow.addColorStop(.43,'#115c7954');glow.addColorStop(1,'#01091600');ctx.fillStyle=glow;ctx.fillRect(0,0,w,h);
   for(let k=0;k<9;k++){
     const radius=r*(.38+k*.155),arc=.34+k*.06,start=t*(k%2?-.65:1)+(k*.8);
     ctx.beginPath();ctx.arc(cx,cy,radius,start,start+Math.PI*arc);ctx.lineWidth=k%3===0?3:1.4;
     ctx.strokeStyle=k%2?'#947bff92':'#4debffc0';ctx.shadowBlur=16;ctx.shadowColor=k%2?'#947bff':'#24cbff';ctx.stroke();
   }
   for(let j=0;j<74;j++){
     const angle=j*Math.PI*2/74+t*.5,rr=r*(1.7+Math.sin(j*5)*.5),x=cx+Math.cos(angle)*rr,y=cy+Math.sin(angle)*rr*.7;
     ctx.fillStyle=j%4?'#8de8ff44':'#d2b4ff90';ctx.fillRect(x,y,j%6?1:2,j%6?1:2);
   }
   ctx.shadowBlur=26;ctx.shadowColor='#46e3ff';ctx.beginPath();ctx.arc(cx,cy,r*.38,0,Math.PI*2);ctx.strokeStyle='#61ddff';ctx.lineWidth=3.5;ctx.stroke();ctx.shadowBlur=0;
   if(!hzReduceMotion)requestAnimationFrame(paint);
 }
 hzReactorResume=()=>requestAnimationFrame(paint);
 requestAnimationFrame(paint);
})();
