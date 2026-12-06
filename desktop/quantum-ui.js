/* Quantum v7 real controls. All external inputs rendered with textContent only. */
const q=id=>document.getElementById(id);
const QAPI='http://127.0.0.1:8010/nexus/quantum';
let qBrowserChecked='',qMicStream=null,qMicContext=null,qLastTranslation='',qAudio=0,qCityFrame=0;
const qSafeError=e=>e?.message||String(e);
async function qFetch(path,method='GET',body){
 const controller=new AbortController();const timer=setTimeout(()=>controller.abort(),110000);
 try{const response=await fetch(QAPI+path,{method,signal:controller.signal,headers:{'Content-Type':'application/json'},...(body===undefined?{}:{body:JSON.stringify(body)})});
  const data=await response.json();if(!response.ok||data.ok===false)throw Error(typeof data.detail==='string'?data.detail:data.summary||data.message||JSON.stringify(data));return data;
 }finally{clearTimeout(timer);}
}
function qPrint(id,value){if(q(id))q(id).textContent=typeof value==='string'?value:JSON.stringify(value,null,2);}
function qToast(message){const root=q('toast');if(root){root.textContent=message;root.classList.add('show');setTimeout(()=>root.classList.remove('show'),4000);}}
function qDiv(parent,classes,text){const e=document.createElement('div');e.className=classes;if(text!==undefined)e.textContent=text;parent.appendChild(e);return e;}
function qApproval(message){return window.confirm(message+'\n\nThis operation requires your explicit approval.');}
const QACT={
 async diagnostics(){const d=await qFetch('/diagnostics');qPrint('qCpu',d.cpu_percent+'%');qPrint('qRam',d.ram_percent+'%');qPrint('qPower',d.energy_mode==='normal'?'NORMAL':'ECO');qPrint('qDesktopResult',`SYSTEM / CPU ${d.cpu_percent}% · RAM ${d.ram_percent}% · DISK ${d.disk_percent}%`);if(d.energy_mode==='battery_saver')qToast('Low battery: consider Energy Saver');},
 async annotate(){if(!window.jarvisDesktop?.openAnnotator)throw Error('Annotation overlay requires the Electron desktop build.');if(!qApproval('Open a desktop-wide transparent drawing overlay? The overlay does not capture or upload your screen.'))return;qPrint('qDesktopResult',await window.jarvisDesktop.openAnnotator());},
 async overlay(){if(!window.jarvisDesktop?.toggleOverlay)throw Error('Open inside Electron.');qPrint('qDesktopResult',{floatingHUD:await window.jarvisDesktop.toggleOverlay()});},
 async windows(){if(!window.jarvisDesktop?.layoutWindows)throw Error('Open inside Electron.');if(!qApproval('Arrange JARVIS windows only (no control over other apps)?'))return;qPrint('qDesktopResult',await window.jarvisDesktop.layoutWindows('workspace'));},
 stopSpeech(){q('stopSpeech')?.click();q('ja-stop-speaking')?.click();qToast('Speech stop requested.');},
 voiceMode(){q('mic')?.click();document.querySelector('[data-view-link="dashboard"]')?.click();},
 voiceSave(){localStorage.setItem('jarvis_v7_voice_rate',q('qRate').value);localStorage.setItem('jarvis_v7_voice_pitch',q('qPitch').value);qToast('Voice style saved locally.');},
 voiceTest(){if(!('speechSynthesis' in window))throw Error('System speech not available.');speechSynthesis.cancel();const u=new SpeechSynthesisUtterance('JARVIS Quantum systems online. Ready for your instructions.');u.rate=Number(q('qRate').value);u.pitch=Number(q('qPitch').value);speechSynthesis.speak(u);},
 async micPreview(){if(qMicStream)throw Error('Preview already active.');if(!navigator.mediaDevices?.getUserMedia)throw Error('Microphone preview needs HTTPS or localhost.');qMicStream=await navigator.mediaDevices.getUserMedia({audio:{echoCancellation:true,noiseSuppression:q('qNoise').checked,autoGainControl:true},video:false});qMicContext=new AudioContext();const media=qMicContext.createMediaStreamSource(qMicStream);const analyser=qMicContext.createAnalyser();analyser.fftSize=512;media.connect(analyser);const data=new Uint8Array(analyser.frequencyBinCount);qPrint('qMicResult','Preview active. Audio stays local and is not recorded.');const update=()=>{if(!qMicStream)return;analyser.getByteFrequencyData(data);const rms=Math.round(Math.sqrt(data.reduce((a,b)=>a+b*b,0)/data.length));qPrint('qMicResult',`MICROPHONE PREVIEW / SIGNAL ${rms} · NOISE SUPPRESSION ${q('qNoise').checked?'REQUESTED':'OFF'}`);requestAnimationFrame(update);};update();},
 async micStop(){qMicStream?.getTracks().forEach(t=>t.stop());qMicStream=null;await qMicContext?.close();qMicContext=null;qPrint('qMicResult','Microphone preview stopped.');},
 async research(){q('qResearchSources').replaceChildren();const d=await qFetch('/research','POST',{query:q('qResearch').value,synthesis:q('qSynthesis').checked,model:q('qModelSelect').value||null});qPrint('qResearchResult',d.summary+'\n\n'+d.notice);for(const [i,item]of(d.sources||[]).entries()){const row=qDiv(q('qResearchSources'),'q-source');const a=document.createElement('a');a.href=item.url;a.textContent=`[${i+1}] ${item.title}`;a.target='_blank';a.rel='noopener noreferrer';row.appendChild(a);qDiv(row,'',item.snippet);}},
 async modelRoute(){const d=await qFetch('/models/route','POST',{task:q('qModelTask').value});qPrint('qModelResult',d);const sel=q('qModelSelect');sel.replaceChildren();for(const name of d.alternatives||[]){const option=document.createElement('option');option.value=name;option.textContent=name;sel.appendChild(option);}if(d.available)sel.value=d.model;},
 async modelAsk(){const model=q('qModelSelect').value;if(!model)throw Error('Discover and choose an installed model first.');qPrint('qModelResult',await qFetch('/models/ask','POST',{model,prompt:q('qModelPrompt').value}));},
 async semantic(){qPrint('qSearchResult',await qFetch('/files/search','POST',{folder:q('qSearchFolder').value,query:q('qSearchQuery').value}));},
 async embeddings(){qPrint('qSearchResult',await qFetch('/files/semantic','POST',{folder:q('qSearchFolder').value,query:q('qSearchQuery').value}));},
 async fileBrowse(){const selected=await window.jarvisDesktop?.pickFile?.();if(selected)q('qTestPath').value=selected;else qToast('Paste an approved code file path.');},
 async staticTest(){qPrint('qTestResult',await qFetch('/files/inspect','POST',{path:q('qTestPath').value}));},
 async testSuggest(){qPrint('qTestResult',await qFetch('/files/test-suggestions','POST',{path:q('qTestPath').value}));},
 async browser(){const d=await qFetch('/browser/preview','POST',{url:q('qBrowserUrl').value});qBrowserChecked=d.url;qPrint('qBrowserResult',[d.title,...d.headings.slice(0,20)].join('\n• ')+'\n\n'+d.notice+'\nLINKS:\n'+d.links.slice(0,6).map(l=>l.text+' — '+l.url).join('\n'));},
 async browserSummary(){qPrint('qBrowserResult',await qFetch('/browser/summary','POST',{url:q('qBrowserUrl').value}));},
 async browserOpen(){if(!qBrowserChecked||qBrowserChecked!==q('qBrowserUrl').value.trim())throw Error('Preview the public HTTPS site first.');if(!qApproval('Open '+qBrowserChecked+' in your browser?'))return;
  if(window.jarvisDesktop?.openExternal)await window.jarvisDesktop.openExternal(qBrowserChecked);else window.open(qBrowserChecked,'_blank','noopener,noreferrer');},
 async sandboxPreview(){qPrint('qSandboxResult',await qFetch('/sandbox/preview','POST',{language:q('qSandboxLang').value,source:q('qSandboxCode').value}));},
 async sandboxRun(){const body={language:q('qSandboxLang').value,source:q('qSandboxCode').value};const plan=await qFetch('/sandbox/preview','POST',body);if(!plan.available)throw Error('Docker is not available. Code will NOT run on your host.');if(!qApproval('Execute the reviewed code inside Docker (network off, no mounted files)?\n\n'+body.source.slice(0,1000)))return;qPrint('qSandboxResult',await qFetch('/sandbox/run','POST',{...body,confirmed:true}));},
 async taskAdd(){const kind=q('qTaskKind').value,query=q('qTaskQuery').value.trim();const payload=kind==='research'?{query}:kind==='file_search'?{query,folder:q('qSearchFolder').value}:{};const data=await qFetch('/tasks','POST',{kind,payload});qToast('Task queued: '+data.id.slice(0,8));await QACT.taskRefresh();},
 async queueAuto(){if(!qApproval('Enable an in-app worker that automatically processes QUEUED READ-ONLY jobs while JARVIS is open?'))return;qPrint('qTasks',await qFetch('/tasks/auto-mode','POST',{enabled:true,confirmed:true}));},
 async queueStop(){if(!qApproval('Stop automatic queued work?'))return;qPrint('qTasks',await qFetch('/tasks/auto-mode','POST',{enabled:false,confirmed:true}));},
 async taskRefresh(){const d=await qFetch('/tasks');const root=q('qTasks');root.replaceChildren();for(const t of d.tasks){const row=qDiv(root,'q-item');const info=qDiv(row,'q-task-info');qDiv(info,'',t.kind+' · '+t.status);qDiv(info,'',t.created);if(t.status==='pending'){const btn=document.createElement('button');btn.textContent='REVIEW & RUN';btn.onclick=async()=>{if(!qApproval('Run this queued '+t.kind+' task NOW?'))return;btn.disabled=true;try{const res=await qFetch('/tasks/'+encodeURIComponent(t.id)+'/run','POST',{confirmed:true});qToast(res.status+' · '+t.kind);QACT.taskRefresh();}catch(e){qToast(qSafeError(e));btn.disabled=false;}};row.appendChild(btn);}else if(t.result){const btn=document.createElement('button');btn.textContent='VIEW';btn.onclick=()=>{qToast(t.result.slice(0,220));};row.appendChild(btn);}}if(!d.tasks.length)qDiv(root,'','No tasks queued.');},
 async interpret(){const d=await qFetch('/interpret','POST',{text:q('qInterpText').value,language:q('qInterpLanguage').value});qLastTranslation=d.translation;qPrint('qInterpResult',d.translation);},
 interpretSpeak(){if(!qLastTranslation)throw Error('Translate first.');if(!('speechSynthesis' in window))throw Error('Text-to-speech unavailable.');speechSynthesis.cancel();const u=new SpeechSynthesisUtterance(qLastTranslation);u.rate=Number(q('qRate').value)||1;speechSynthesis.speak(u);},
 async meeting(){qPrint('qMeetingResult',await qFetch('/meeting/extract','POST',{transcript:q('qMeeting').value}));},
 async meetingWav(){const file=q('qMeetingWav').files[0];if(!file)throw Error('Choose a local WAV file first.');if(file.size>3000000)throw Error('WAV must be less than 3 MB.');if(!qApproval('Send this WAV to the LOCAL Vosk server for transcription, without saving it?'))return;
  const audio=await new Promise((resolve,reject)=>{const reader=new FileReader();reader.onload=()=>resolve(reader.result);reader.onerror=reject;reader.readAsDataURL(file);});
  const result=await qFetch('/meeting/wav','POST',{audio,confirmed:true});qPrint('qMeetingResult',result);q('qMeeting').value=result.transcript;},
 async benchmark(){qPrint('qBenchResult',await qFetch('/benchmarks/local','POST',{prompt:q('qBenchPrompt').value}));},
 async permissions(){const d=await qFetch('/permissions');const root=q('qPermissions');root.replaceChildren();for(const x of d.items){const row=qDiv(root,'q-item');const label=document.createElement('label');label.textContent=x.name;const cb=document.createElement('input');cb.type='checkbox';cb.checked=x.enabled;cb.setAttribute('aria-label',x.name);cb.onchange=async()=>{const value=cb.checked;if(!qApproval(`${value?'Enable':'Disable'} ${x.name}?`)){cb.checked=!value;return;}cb.disabled=true;try{await qFetch('/permissions/'+encodeURIComponent(x.key),'PUT',{enabled:value});qToast(x.name+' updated.');}catch(e){cb.checked=!value;qToast(qSafeError(e));}finally{cb.disabled=false;}};label.appendChild(cb);row.appendChild(label);}},
 async redact(){qPrint('qRedactResult',await qFetch('/redact','POST',{text:q('qRedactText').value}));},
 async backupStatus(){qPrint('qBackupResult',await qFetch('/backup/status'));},
 async backupCreate(){if(!qApproval('Create a locally encrypted backup of selected JARVIS databases? The password is not recoverable.'))return;qPrint('qBackupResult',await qFetch('/backup/create','POST',{password:q('qBackupPass').value,confirmed:true}));},
 async backupPreview(){qPrint('qBackupResult',await qFetch('/backup/preview','POST',{password:q('qBackupPass').value,path:q('qBackupPath').value}));},
 async backupRestore(){if(!qApproval('RESTORE database files from this encrypted backup? Existing database files will be saved aside. Close other JARVIS instances first.'))return;qPrint('qBackupResult',await qFetch('/backup/restore','POST',{password:q('qBackupPass').value,path:q('qBackupPath').value,confirmed:true}));},
 async skills(){qPrint('qSkillsResult',await qFetch('/skills/scan'));},
 async doctor(){qPrint('qDoctorResult',await qFetch('/doctor'));},
 async timeline(){const d=await qFetch('/timeline');const root=q('qTimeline');root.replaceChildren();for(const item of d.events){const row=qDiv(root,'q-item');const info=qDiv(row,'q-task-info');qDiv(info,'',item.capability+' / '+item.outcome);qDiv(info,'',item.at+' · '+item.notes);}},
 cityReset(){qCityFrame=performance.now();qToast('Neural map reset.');}
};
const QOUTPUT={diagnostics:'qDesktopResult',annotate:'qDesktopResult',overlay:'qDesktopResult',windows:'qDesktopResult',micPreview:'qMicResult',micStop:'qMicResult',research:'qResearchResult',modelRoute:'qModelResult',modelAsk:'qModelResult',semantic:'qSearchResult',embeddings:'qSearchResult',staticTest:'qTestResult',testSuggest:'qTestResult',browser:'qBrowserResult',browserOpen:'qBrowserResult',browserSummary:'qBrowserResult',sandboxPreview:'qSandboxResult',sandboxRun:'qSandboxResult',taskAdd:'qTasks',taskRefresh:'qTasks',queueAuto:'qTasks',queueStop:'qTasks',interpret:'qInterpResult',meeting:'qMeetingResult',meetingWav:'qMeetingResult',benchmark:'qBenchResult',permissions:'qPermissions',redact:'qRedactResult',backupStatus:'qBackupResult',backupCreate:'qBackupResult',backupPreview:'qBackupResult',backupRestore:'qBackupResult',skills:'qSkillsResult',doctor:'qDoctorResult',timeline:'qTimeline'};
document.querySelectorAll('[data-q-action]').forEach(btn=>btn.addEventListener('click',async()=>{
 const name=btn.dataset.qAction,fn=QACT[name];if(!fn)return;const previous=btn.textContent;btn.disabled=true;btn.textContent='PROCESSING…';
 try{await fn();}catch(e){const msg=qSafeError(e);if(QOUTPUT[name])qPrint(QOUTPUT[name],'Error: '+msg);qToast('QUANTUM / '+msg.slice(0,180));}
 finally{btn.disabled=false;btn.textContent=previous;}
}));
for(const [id,key]of [['qRate','jarvis_v7_voice_rate'],['qPitch','jarvis_v7_voice_pitch']]){q(id).value=localStorage.getItem(key)||1;q(id).addEventListener('input',()=>q(id+'Value').textContent=Number(q(id).value).toFixed(2));q(id).dispatchEvent(new Event('input'));}
for(const [id,key,cls]of [['qEnergySaver','jarvis_v7_eco','q-energy-saver'],['qAccessMode','jarvis_v7_access','q-accessibility']]){
 const el=q(id);el.checked=localStorage.getItem(key)==='true';document.body.classList.toggle(cls,el.checked);
 el.addEventListener('change',()=>{localStorage.setItem(key,String(el.checked));document.body.classList.toggle(cls,el.checked);});
}
document.addEventListener('jarvis-audio-level',e=>qAudio=Number(e.detail)||0);
// Neural city: visible custom Canvas renderer, links, tool labels, and hover/click navigation.
const qCity=q('qCity'),qc=qCity.getContext('2d');const qNodes=[['CORE','quantum',.50,.5],['RESEARCH','quantum-lab',.2,.28],['PROJECTS','forge',.37,.20],['SECURITY','quantum-guard',.77,.23],['TOOLS','omega',.84,.52],['VAULT','security',.76,.78],['MEMORY','memory',.30,.77],['VISION','vision',.51,.83],['AGENTS','infinity',.13,.56]];
// Perspective-projected 3D constellation, with depth shading and animated packets.
let qProjected=[];
function qDrawCity(t){
 t=Math.max(0,t-qCityFrame);
 const w=qCity.width,h=qCity.height;qc.clearRect(0,0,w,h);qc.fillStyle='#061524';qc.fillRect(0,0,w,h);
 const eco=document.body.classList.contains('q-energy-saver')||window.matchMedia('(prefers-reduced-motion: reduce)').matches;
 const angle=eco?.28:Math.sin(t*.00016)*.32;
 for(let i=0;i<17;i++){
  const y=h*.15+i*20;qc.strokeStyle='rgba(63,198,255,.07)';qc.beginPath();qc.moveTo(20,y);qc.lineTo(w-20,y);qc.stroke();
 }
 qProjected=qNodes.map((node,i)=>{
  const px=(node[2]-.5)*w*.82,pz=Math.sin(i*2.1)*110;
  const xx=px*Math.cos(angle)-pz*Math.sin(angle),zz=px*Math.sin(angle)+pz*Math.cos(angle);
  const scale=580/(580+zz);
  return {node,x:w/2+xx*scale,y:h/2+(node[3]-.5)*h*.83*scale+zz*.075,r:(i?10:23)*scale,depth:zz};
 });
 for(let i=1;i<qProjected.length;i++){
  const a=qProjected[0],b=qProjected[i];const gradient=qc.createLinearGradient(a.x,a.y,b.x,b.y);
  gradient.addColorStop(0,'rgba(78,217,255,.7)');gradient.addColorStop(1,'rgba(169,105,255,.35)');
  qc.strokeStyle=gradient;qc.lineWidth=1.7;qc.beginPath();qc.moveTo(a.x,a.y);qc.lineTo(b.x,b.y);qc.stroke();
  if(!eco){const phase=(t*.00011+i/9)%1;qc.fillStyle='#93f4ff';qc.beginPath();qc.arc(a.x+(b.x-a.x)*phase,a.y+(b.y-a.y)*phase,2.9,0,7);qc.fill();}
 }
 for(const n of [...qProjected].sort((a,b)=>b.depth-a.depth)){
  qc.beginPath();qc.fillStyle='rgba(46,198,255,.07)';qc.arc(n.x,n.y,n.r+13,0,7);qc.fill();
  const glow=qc.createRadialGradient(n.x,n.y,0,n.x,n.y,n.r+5);
  glow.addColorStop(0,'#d4f8ff');glow.addColorStop(.28,'#1dcbe9');glow.addColorStop(1,'#064a9a55');
  qc.fillStyle=glow;qc.beginPath();qc.arc(n.x,n.y,n.r+4,0,7);qc.fill();
  qc.fillStyle='#c3efff';qc.textAlign='center';qc.font='700 12px Rajdhani, sans-serif';qc.fillText(n.node[0],n.x,n.y+n.r+25);
 }
 if(!eco&&!document.hidden&&qCity.isConnected)requestAnimationFrame(qDrawCity);
}
requestAnimationFrame(qDrawCity);
qCity.addEventListener('click',event=>{
 const rect=qCity.getBoundingClientRect(),x=(event.clientX-rect.left)/rect.width*qCity.width,y=(event.clientY-rect.top)/rect.height*qCity.height;
 const point=qProjected.find(p=>Math.hypot(p.x-x,p.y-y)<32);
 if(point){q('qCityInfo').textContent=point.node[0]+' selected';document.querySelector(`[data-view-link="${point.node[1]}"]`)?.click();}
});
// Reactor visual is decorative, never a substitute for actual health evidence.
const qCanvas=q('qReactor'),qr=qCanvas.getContext('2d');const qMotion=window.matchMedia('(prefers-reduced-motion: reduce)').matches;
function qDrawReactor(time){const W=qCanvas.width=qCanvas.clientWidth*devicePixelRatio,H=qCanvas.height=qCanvas.clientHeight*devicePixelRatio;const x=W/2,y=H/2,r=Math.min(W,H)*.25;qr.clearRect(0,0,W,H);
 const theta=qMotion?0:time*.00025;
 for(let k=0;k<4;k++){const rad=r*(.7+k*.22);qr.beginPath();qr.strokeStyle=`rgba(${k%2?'140,110,255':'68,208,245'},${.5-k*.06})`;qr.lineWidth=2+(k===0?2:0);qr.setLineDash(k%2?[7,9]:[]);qr.ellipse(x,y,rad,rad*(.5+k*.12),theta*(k%2?-1:1)+k*.6,0,Math.PI*2);qr.stroke();}
 qr.setLineDash([]);const grad=qr.createRadialGradient(x,y,2,x,y,r);grad.addColorStop(0,'#2bbce933');grad.addColorStop(.6,'#1378a822');grad.addColorStop(1,'#04326400');qr.fillStyle=grad;qr.beginPath();qr.arc(x,y,r,0,7);qr.fill();
 for(let i=0;i<95;i++){const a=i*2.399+theta*(i%3===0?-1:1);const radius=r*(.9+(i%11)/16);const xx=x+Math.cos(a)*radius,yy=y+Math.sin(a)*radius*.9;qr.fillStyle=i%4?'#44c9f099':'#e3aaffba';qr.fillRect(xx,yy,i%6===0?2.6:1.4,i%6===0?2.6:1.4);}
 const audio=Math.min(1,qAudio);for(let i=0;i<38;i++){const a=i*Math.PI*2/38+theta;const length=(6+audio*28)*(i%3===0?1.5:1);const ri=r*.61;qr.strokeStyle='#40dfff8c';qr.lineWidth=2;qr.beginPath();qr.moveTo(x+Math.cos(a)*ri,y+Math.sin(a)*ri);qr.lineTo(x+Math.cos(a)*(ri+length),y+Math.sin(a)*(ri+length));qr.stroke();}
 q('qReactorState').textContent=(q('voiceStatus')?.textContent||'STANDBY').slice(0,44).toUpperCase();
 if(!qMotion&&!document.body.classList.contains('q-energy-saver')&&document.visibilityState==='visible')requestAnimationFrame(qDrawReactor);
}
requestAnimationFrame(qDrawReactor);
function qFaceStatus(){const t=(q('voiceStatus')?.textContent||'').toLowerCase(),speaking=t.includes('speaking');const wrap=document.querySelector('.q-avatar-wrap');wrap.classList.toggle('speaking',speaking);q('qVoiceIndicator').textContent='VOICE SIGNAL / '+(speaking?'SPEAKING':t.includes('listening')?'LISTENING':'STANDBY');q('qAvatarMouth').setAttribute('d',speaking?'M83 116 Q100 137 117 116':'M83 116 Q100 122 117 116');}
if(q('voiceStatus')){new MutationObserver(qFaceStatus).observe(q('voiceStatus'),{characterData:true,subtree:true,childList:true});qFaceStatus();}
document.querySelector('[data-view-link="quantum-guard"]')?.addEventListener('click',()=>QACT.permissions().catch(e=>qToast(e.message)));
document.querySelector('[data-view-link="quantum"]')?.addEventListener('click',()=>QACT.diagnostics().catch(()=>{}));
document.querySelector('[data-view-link="quantum-lab"]')?.addEventListener('click',()=>QACT.taskRefresh().catch(()=>{}));

window.addEventListener('beforeunload',()=>{qMicStream?.getTracks().forEach(track=>track.stop());});
for(const nav of document.querySelectorAll('[data-view-link]'))nav.addEventListener('click',()=>{if(qMicStream){qMicStream.getTracks().forEach(track=>track.stop());qMicStream=null;qMicContext?.close();qMicContext=null;qPrint('qMicResult','Preview stopped on navigation.');}});
