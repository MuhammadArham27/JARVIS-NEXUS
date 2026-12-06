/* JARVIS NEXUS v3 / Opt-in integrations.
   No credential is stored in the browser; all sensitive actions require consent. */
const el = id => document.getElementById(id);
const API = 'http://127.0.0.1:8010/nexus';

async function api(path, method='GET', data) {
  const response = await fetch(API + path, {method, headers:{'Content-Type':'application/json'},
    ...(data===undefined?{}:{body:JSON.stringify(data)})});
  const result = await response.json();
  if (!response.ok || result.ok === false) {
    const problem = result.detail || result.message || 'Request failed';
    throw new Error(typeof problem==='string'?problem:JSON.stringify(problem));
  }
  return result;
}
function show(id, value) {const target=el(id); if(target) target.textContent=typeof value==='string'?value:JSON.stringify(value,null,2);}
function flash(message) {const node=el('toast');node.textContent=message;node.classList.add('show');setTimeout(()=>node.classList.remove('show'),3800);}
function attach(id, callback){el(id)?.addEventListener('click',callback);}
async function run(button, resultId, handler){const b=el(button);b.disabled=true;show(resultId,'Working...');try{await handler();}catch(err){show(resultId,'Error: '+err.message);}finally{b.disabled=false;}}

// Retrieval and private reasoning.
attach('nx-search-run',()=>run('nx-search-run','nx-search-result',async()=>{
 const value=el('nx-search-query').value.trim(); if(!value) throw Error('Enter a topic.');
 const data=await api('/search','POST',{query:value});
 const output=el('nx-search-result');output.replaceChildren();
 const heading=document.createElement('strong');heading.textContent='Engine: '+data.engine;output.append(heading);
 if(data.notice)output.append(document.createTextNode('\n'+data.notice+'\n'));
 for(const result of data.results||[]){
  const line=document.createElement('div');line.className='result-link';
  const a=document.createElement('a');a.textContent=result.title||result.url;a.href=result.url;a.target='_blank';a.rel='noopener noreferrer';
  const description=document.createElement('p');description.textContent=result.snippet||'';
  line.append(a,description);output.append(line);
 }
 if(!data.results?.length)output.append(document.createTextNode('No results found.'));
}));
attach('nx-screen-run',()=>run('nx-screen-run','nx-screen-result',async()=>{
 if(!confirm('JARVIS will capture your visible desktop once and send it only to your LOCAL Ollama vision model. Continue?')){show('nx-screen-result','Cancelled.');return;}
 const result=await api('/screen','POST',{question:el('nx-screen-query').value,confirmed:true});show('nx-screen-result',result.answer);
}));
attach('nx-code-run',()=>run('nx-code-run','nx-code-result',async()=>{
 const result=await api('/code','POST',{question:el('nx-code-task').value,code:el('nx-code-input').value,
  language:localStorage.getItem('jarvis_nexus_language')||'English'});show('nx-code-result',result.answer);
}));
attach('nx-file-browse',async()=>{
 if (!window.jarvisDesktop?.pickFile) {flash('File picker is available inside Electron. Otherwise paste a full file path.');return;}
 try {const selected=await window.jarvisDesktop.pickFile();if(selected)el('nx-file-path').value=selected;}
 catch(err){flash('File picker error: '+err.message);}
});
attach('nx-file-run',()=>run('nx-file-run','nx-file-result',async()=>{
 const result=await api('/document','POST',{path:el('nx-file-path').value,question:el('nx-file-question').value,
  language:localStorage.getItem('jarvis_nexus_language')||'English'});
 show('nx-file-result',result.answer+(result.truncated?'\n\nNote: Only the first part of this document was analyzed.':''));
}));

// Reminders are durable SQLite records, not simulated countdowns.
async function refreshReminders(){
 try{
  const result=await api('/reminders');const root=el('nx-reminders');root.replaceChildren();
  if(!result.reminders.length){root.textContent='No upcoming reminders.';return;}
  for(const reminder of result.reminders){
   const item=document.createElement('div');item.className='nexus-list-row';
   const body=document.createElement('div');const title=document.createElement('strong');title.textContent=reminder.title;
   const due=document.createElement('small');due.textContent=new Date(reminder.due_at).toLocaleString();body.append(title,due);
   const done=document.createElement('button');done.textContent='DONE';done.addEventListener('click',async()=>{
    try{await api('/reminders/'+reminder.id,'DELETE');refreshReminders();}catch(e){flash(e.message);}
   });item.append(body,done);
   if(reminder.action_steps && new Date(reminder.due_at)<=new Date()){
    const runButton=document.createElement('button');runButton.textContent='REVIEW & RUN';
    runButton.addEventListener('click',async()=>{
      const steps=JSON.parse(reminder.action_steps);
      if(!confirm('This scheduled workflow is DUE. Allow these steps to run NOW?\n\n'+steps.map((s,i)=>`${i+1}. ${JSON.stringify(s)}`).join('\n')))return;
      try{const result=await api('/schedules/'+reminder.id+'/run','POST',{confirmed:true});
        flash(result.message||'Scheduled workflow finished.');refreshReminders();
      }catch(e){flash(e.message);}
    });item.append(runButton);
   }
   root.append(item);
  }
 }catch(err){el('nx-reminders').textContent=err.message;}
}
attach('nx-task-add',async()=>{
 const title=el('nx-task-title').value.trim(),when=el('nx-task-when').value;
 if(!title||!when)return flash('Enter the task and date/time.');
 try{await api('/reminders','POST',{title,due_at:new Date(when).toISOString()});
  el('nx-task-title').value='';await refreshReminders();flash('Reminder scheduled and saved locally.');
 }catch(err){flash(err.message);}
});
refreshReminders();
setInterval(async()=>{
 try{
  const result=await api('/reminders/due');
  for(const reminder of result.due||[]){
   flash('REMINDER: '+reminder.title);
   if('Notification' in window && Notification.permission==='granted')new Notification('JARVIS REMINDER',{body:reminder.title});
  }
  if(result.due?.length)refreshReminders();
 }catch{ /* backend may be offline */ }
},12000);

// Supervised AI agent execution.
let pendingPlan=null;
attach('nx-agent-plan',()=>run('nx-agent-plan','nx-agent-result',async()=>{
 pendingPlan=null;el('nx-agent-execute').disabled=true;el('nx-agent-schedule').disabled=true;
 const data=await api('/agent/plan','POST',{task:el('nx-agent-task').value});
 pendingPlan=data;show('nx-agent-result',data.steps.map((s,i)=>`${i+1}. ${JSON.stringify(s)}`).join('\n')+'\n\nReview all actions carefully.');
 el('nx-agent-execute').disabled=false;el('nx-agent-schedule').disabled=false;
}));
attach('nx-agent-execute',()=>run('nx-agent-execute','nx-agent-result',async()=>{
 if(!pendingPlan)throw Error('Generate a plan first.');
 const summary=pendingPlan.steps.map((s,i)=>`${i+1}. ${JSON.stringify(s)}`).join('\n');
 if(!confirm('Allow JARVIS to execute EVERY step below?\n\n'+summary)){
  show('nx-agent-result','Cancelled. No actions executed.');return;
 }
 const id=pendingPlan.plan_id;pendingPlan=null;el('nx-agent-schedule').disabled=true;
 const result=await api('/agent/execute','POST',{plan_id:id,confirmed:true});show('nx-agent-result',result);
}));

attach('nx-agent-schedule',()=>run('nx-agent-schedule','nx-agent-result',async()=>{
 if(!pendingPlan)throw Error('Generate a plan first.');
 const when=el('nx-schedule-date').value;
 if(!when)throw Error('Choose a future date and time.');
 const title=el('nx-agent-task').value.trim().slice(0,200);
 const steps=pendingPlan.steps.map((s,i)=>`${i+1}. ${JSON.stringify(s)}`).join('\n');
 if(!confirm('Schedule this workflow for LATER approval? It will NOT run automatically.\n\n'+steps)){
  show('nx-agent-result','Scheduling cancelled.');return;
 }
 const result=await api('/schedules','POST',{plan_id:pendingPlan.plan_id, title,
  due_at:new Date(when).toISOString(),confirmed:true});
 pendingPlan=null;el('nx-agent-execute').disabled=true;
 show('nx-agent-result',result.message);refreshReminders();
}));

async function refreshSystem(){
 try{
  const value=await api('/system');
  document.dispatchEvent(new CustomEvent('jarvis-system-data',{detail:value}));
  const parts=[['cpu',value.cpu_percent],['ram',value.memory_percent],['disk',value.disk_percent],['battery',value.battery_percent]];
  for(const [name,number] of parts){
   el('nx-'+name).textContent=number===null?'N/A':Math.round(number)+'%';
   el('nx-'+name+'-bar').style.width=(number===null?0:Math.max(0,Math.min(100,number)))+'%';
  }
  show('nx-system-details',value.platform+' • Up '+Math.floor((value.uptime_seconds||0)/3600)+' hours');
 }catch(err){show('nx-system-details','System metrics unavailable: '+err.message);}
}
refreshSystem();setInterval(refreshSystem,9000);

// Face recognition and hand gestures use deliberate client-side camera sessions.
let cameraStream=null, gestureInterval=null, gestureBusy=false, previousGesture='', lastGestureAt=0;
async function cameraOn(){
 if(cameraStream)return cameraStream;
 if(!navigator.mediaDevices?.getUserMedia)throw Error('Camera API unavailable. Run in Electron or a secure localhost browser.');
 cameraStream=await navigator.mediaDevices.getUserMedia({audio:false,video:{facingMode:'user',width:{ideal:640},height:{ideal:480}}});
 const video=el('nx-camera');video.srcObject=cameraStream;video.hidden=false;
 await video.play();el('nx-camera-off').disabled=false;
 show('nx-camera-status','Camera enabled locally. Only capture when you choose an action.');
 return cameraStream;
}
function cameraOff(){
 if(gestureInterval)clearInterval(gestureInterval);gestureInterval=null;el('nx-gesture-stop').disabled=true;
 if(cameraStream)cameraStream.getTracks().forEach(track=>track.stop());cameraStream=null;
 const video=el('nx-camera');video.srcObject=null;video.hidden=true;
 el('nx-camera-off').disabled=true;show('nx-camera-status','Camera is off. No webcam capture is active.');
}
attach('nx-camera-off',cameraOff);
async function frame(){
 await cameraOn();const video=el('nx-camera');
 if(!video.videoWidth)await new Promise(r=>setTimeout(r,280));
 const canvas=el('nx-canvas'),ctx=canvas.getContext('2d');
 ctx.drawImage(video,0,0,canvas.width,canvas.height);
 return canvas.toDataURL('image/jpeg',.76);
}
attach('nx-face-enroll',()=>run('nx-face-enroll','nx-face-result',async()=>{
 if(!confirm('Take and store ONE grayscale face crop locally for convenience matching? Biometric data stays on this PC.')){
  show('nx-face-result','Cancelled.');return;
 }
 try{const result=await api('/face/enroll','POST',{image:await frame(),confirmed:true});show('nx-face-result',result);
 }finally{cameraOff();}
}));
attach('nx-face-check',()=>run('nx-face-check','nx-face-result',async()=>{
 if(!confirm('Use the camera once to compare against locally enrolled face samples?')){
  show('nx-face-result','Cancelled.');return;
 }
 try{const result=await api('/face/check','POST',{image:await frame(),confirmed:true});
  show('nx-face-result',result.recognized?'Potential match (NOT secure authentication). Score: '+result.score:'No reliable match. Score: '+result.score);
 }finally{cameraOff();}
}));
attach('nx-face-delete',()=>run('nx-face-delete','nx-face-result',async()=>{
 if(!confirm('Permanently delete every locally enrolled face sample?'))return;
 const data=await api('/face/delete','POST',{confirmed:true});show('nx-face-result',`Deleted ${data.deleted} face samples.`);
}));
function actOnGesture(name){
 // Singularity v6: only allow local UI mapping; never turn gestures into OS keystrokes.
 const preset={open_palm:'stop',point:'chat',fist:'dashboard'};
 let chosen=preset[name]||'none';
 try{const saved=JSON.parse(localStorage.getItem('jarvis_v6_gestures')||'{}');
  if(['stop','chat','dashboard','forge','none'].includes(saved[name]))chosen=saved[name];
 }catch{console.warn("Gesture preferences unavailable; using defaults.");}
 const now=Date.now();if(name===previousGesture&&now-lastGestureAt<4500)return;
 previousGesture=name;lastGestureAt=now;
 if(chosen==='stop'){el('stopSpeech')?.click();flash('Gesture: stopped JARVIS speech');}
 if(['chat','dashboard','forge'].includes(chosen)){
  document.querySelector(`[data-view-link="${chosen}"]`)?.click();flash('Gesture navigation: '+chosen);
 }
}
async function scanGesture(apply){
 if(gestureBusy)return;
 gestureBusy=true;
 try{const result=await api('/gesture','POST',{image:await frame(),confirmed:true});
  show('nx-gesture-result',result);if(apply&&result.gesture!=='none')actOnGesture(result.gesture);
 }finally{gestureBusy=false;}
}
attach('nx-gesture-scan',()=>run('nx-gesture-scan','nx-gesture-result',async()=>{
 if(!confirm('Grant webcam access to detect one hand gesture?'))return;
 try{await scanGesture(false);}finally{cameraOff();}
}));
attach('nx-gesture-start',()=>run('nx-gesture-start','nx-gesture-result',async()=>{
 if(!confirm('Keep the camera on for gesture commands until you press STOP?'))return;
 await cameraOn();el('nx-gesture-stop').disabled=false;
 gestureInterval=setInterval(()=>scanGesture(true).catch(err=>{show('nx-gesture-result','Error: '+err.message);cameraOff();}),1900);
 show('nx-gesture-result','Live gesture mode running. Open palm / point / fist.');
}));
attach('nx-gesture-stop',()=>{cameraOff();show('nx-gesture-result','Gesture control stopped.');});

// Phone and email integrations.
attach('nx-phone-on',()=>run('nx-phone-on','nx-phone-link',async()=>{
 if(!confirm('Enable an UNENCRYPTED local Wi-Fi bridge on port 8765? Anyone with the pairing URL can chat with the AI.')){
  show('nx-phone-link','Cancelled.');return;
 }
 const result=await api('/phone/start','POST',{confirmed:true});
 const container=el('nx-phone-link');container.replaceChildren();
 const note=document.createElement('p');note.textContent='Open this on your phone on the same Wi-Fi:';
 const a=document.createElement('a');a.href=result.url;a.textContent=result.url;a.target='_blank';a.rel='noopener noreferrer';
 const warn=document.createElement('small');warn.textContent=result.warning;
 container.append(note,a,warn);
 if(result.qr_data_uri){const qr=document.createElement('img');qr.src=result.qr_data_uri;
  qr.alt='Scan to pair your phone with JARVIS';qr.className='nexus-qr';container.append(qr);}
 refreshPhoneRequests();
}));
attach('nx-phone-off',async()=>{
 try{await api('/phone/stop','POST');el('nx-phone-link').textContent='Phone bridge is disabled.';el('nx-phone-requests').replaceChildren();}
 catch(err){flash(err.message);}
});
async function refreshPhoneRequests(){
 try{const data=await api('/phone/requests');const root=el('nx-phone-requests');root.replaceChildren();
  for(const request of data.requests){
   const row=document.createElement('div');row.className='nexus-list-row';
   const text=document.createElement('span');text.textContent=request.command+(request.remote_vote?' [phone: '+request.remote_vote+' intent; desktop approval required]':'');
   const action=document.createElement('button');action.textContent='REVIEW';
   action.addEventListener('click',async()=>{
    if(!confirm('Open this phone request as a local AI command? Review any resulting actions.\n'+request.command))return;
    await api('/phone/requests/'+encodeURIComponent(request.id),'DELETE');
    document.querySelector('[data-view-link="chat"]')?.click();
    el('prompt').value=request.command;el('send').click();refreshPhoneRequests();
   });row.append(text,action);root.append(row);
  }
 }catch{/* backend offline */}
}
refreshPhoneRequests();setInterval(refreshPhoneRequests,13000);
attach('nx-mail-send',()=>run('nx-mail-send','nx-mail-result',async()=>{
 const payload={to:el('nx-mail-to').value.trim(),subject:el('nx-mail-subject').value,
  body:el('nx-mail-body').value,confirmed:true};
 if(!confirm(`SEND EMAIL?\n\nTo: ${payload.to}\nSubject: ${payload.subject}\n\n${payload.body.slice(0,1200)}\n\nThis sends a real email.`)){
  show('nx-mail-result','Cancelled.');return;
 }
 const result=await api('/email/send','POST',payload);show('nx-mail-result',result);
}));
attach('nx-mail-inbox',()=>run('nx-mail-inbox','nx-mail-result',async()=>{
 if(!confirm('Fetch the latest email headers from your configured IMAP inbox?')){
  show('nx-mail-result','Cancelled.');return;
 }
 const result=await api('/email/inbox');show('nx-mail-result',result.messages);
}));
attach('nx-whatsapp',()=>{
 const text=el('nx-mail-body').value.trim();
 if(!text)return flash('Write a message to create a WhatsApp draft.');
 if(!confirm('Open WhatsApp Web with this prefilled message? You will review and send it yourself.'))return;
 window.open('https://wa.me/?text='+encodeURIComponent(text),'_blank','noopener,noreferrer');
 show('nx-mail-result','WhatsApp draft opened. JARVIS did not send any message.');
});

// Independent text and voice locale preferences.
const locales={English:'en-IN',Hindi:'hi-IN',Telugu:'te-IN',Spanish:'es-ES',French:'fr-FR',Japanese:'ja-JP'};
el('nx-language').value=localStorage.getItem('jarvis_nexus_language')||'English';
el('nx-locale').value=localStorage.getItem('jarvis_nexus_speech_locale')||'en-IN';
el('nx-language').addEventListener('change',()=>{
 const lang=el('nx-language').value;localStorage.setItem('jarvis_nexus_language',lang);
 const locale=locales[lang]||'en-IN';el('nx-locale').value=locale;
 localStorage.setItem('jarvis_nexus_speech_locale',locale);flash('JARVIS response language: '+lang);
});
el('nx-locale').addEventListener('change',()=>{
 localStorage.setItem('jarvis_nexus_speech_locale',el('nx-locale').value);flash('Speech locale updated.');
});
(async()=>{
 try{
  const data=await api('/voice-models');const sel=el('nx-vosk-model');
  for(const name of data.models){const option=document.createElement('option');option.value=name;option.textContent=name;sel.append(option);}
  sel.value=localStorage.getItem('jarvis_nexus_vosk_model')||'';
 }catch{show('nx-lang-status','Start the Python backend to discover installed voice models.');}
})();
el('nx-vosk-model').addEventListener('change',()=>{
 const model=el('nx-vosk-model').value;
 if(model)localStorage.setItem('jarvis_nexus_vosk_model',model);
 else localStorage.removeItem('jarvis_nexus_vosk_model');
 show('nx-lang-status','Model saved. Stop and restart voice listening to use the selected Vosk model.');
});

// A small genuinely interactive 3D HUD effect: mouse tilt of layered CSS rings.
const stage=el('coreStage');
stage?.addEventListener('pointermove',event=>{
 if(document.body.classList.contains('reduced-motion'))return;
 const rect=stage.getBoundingClientRect();
 const x=(event.clientX-rect.left)/rect.width-.5,y=(event.clientY-rect.top)/rect.height-.5;
 el('orb').style.transform=`perspective(850px) rotateX(${(-y*15).toFixed(1)}deg) rotateY(${(x*18).toFixed(1)}deg)`;
});
stage?.addEventListener('pointerleave',()=>{el('orb').style.transform='';});
const bars=[...document.querySelectorAll('#equalizer i')];
document.addEventListener('jarvis-audio-level',event=>{
 const l=Math.min(1,Math.max(.03,event.detail));
 bars.forEach((bar,i)=>{
  const wave=Math.abs(Math.sin(i*.88+Date.now()*.004));
  bar.style.height=`${Math.max(5,Math.round(6+l*38*(.42+wave*.58)))}px`;
  bar.style.animation='none';
 });
});
window.addEventListener('beforeunload',cameraOff);

// Saved hologram intensity and zoom, applied in Chromium/Electron.
const glowSlider=el('nx-glow'),zoomSlider=el('nx-zoom');
function applyGlow(v){const n=Math.max(10,Math.min(65,Number(v)||30));
  el('orb').style.filter=`drop-shadow(0 0 ${n}px rgba(49,202,255,.3))`;
  localStorage.setItem('jarvis_nexus_glow',String(n));}
function applyZoom(v){const n=Math.max(90,Math.min(115,Number(v)||100));
  document.body.style.zoom=(n/100).toFixed(2);localStorage.setItem('jarvis_nexus_zoom',String(n));}
glowSlider.value=localStorage.getItem('jarvis_nexus_glow')||'30';
zoomSlider.value=localStorage.getItem('jarvis_nexus_zoom')||'100';
applyGlow(glowSlider.value);applyZoom(zoomSlider.value);
glowSlider.addEventListener('input',()=>applyGlow(glowSlider.value));
zoomSlider.addEventListener('input',()=>applyZoom(zoomSlider.value));
// End-of-file marker: v6 gesture routing is handled through the original actOnGesture function.

document.addEventListener('nexus-emergency-stop',()=>{cameraOff();});
