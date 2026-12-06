/* OMEGA 4.0: original Electron+Python project extension. No external libraries.
   This UI does not perform automated desktop actions without a user confirmation. */
const oe = id => document.getElementById(id);
const OMEGA_API = 'http://127.0.0.1:8010/nexus/omega';
const omegaState = {draft:[], blueprints:[], metrics:[]};

async function omegaRequest(path, method='GET', body){
  const response=await fetch(OMEGA_API+path,{method,headers:{'Content-Type':'application/json'},...(body===undefined?{}:{body:JSON.stringify(body)})});
  const result=await response.json();
  if(!response.ok||result.ok===false){throw Error(result.detail||result.message||'Backend error');}
  return result;
}
function omegaNotify(text){
  const toast=oe('toast');toast.textContent=text;toast.classList.add('show');
  setTimeout(()=>toast.classList.remove('show'),3700);
}
function omegaText(parent,tag,value,cls){const node=document.createElement(tag);node.textContent=value;if(cls)node.className=cls;parent.append(node);return node;}
function omegaButton(parent,label,callback){const b=document.createElement('button');b.textContent=label;b.addEventListener('click',callback);parent.append(b);return b;}
function omegaDate(value){const time=new Date(value);return Number.isNaN(time.valueOf())?'UNKNOWN':time.toLocaleString();}
function omegaError(id,err){oe(id).replaceChildren();omegaText(oe(id),'div',err.message||String(err),'omega-empty');}

async function omegaModels(){
  const btn=oe('omegaScanModels');btn.disabled=true;oe('omegaModelHeadline').textContent='SCANNING...';
  try{
    const result=await omegaRequest('/models');
    const online=Boolean(result.online);oe('omegaModelLight').classList.toggle('online',online);
    oe('omegaModelIndicator').textContent=online?(result.models.length+' INSTALLED'):'OFFLINE';
    oe('omegaModelHeadline').textContent=online?'OLLAMA ONLINE':'OLLAMA OFFLINE';
    oe('omegaModelInfo').textContent=result.message;
    const root=oe('omegaModelList');root.replaceChildren();
    if(result.models.length){
      for(const model of result.models){const row=document.createElement('div');row.className='omega-item';
        const d=document.createElement('div');omegaText(d,'strong',model.name);omegaText(d,'small',model.size_gb+' GB • INSTALLED LOCALLY');row.append(d);root.append(row);}
    }else omegaText(root,'div',online?'No installed models found. Install a model using Ollama.':'Check that Ollama is running at its configured local address.','omega-empty');
  }catch(err){oe('omegaModelHeadline').textContent='CONNECTION ERROR';oe('omegaModelInfo').textContent=err.message;oe('omegaModelIndicator').textContent='UNAVAILABLE';}
  finally{btn.disabled=false;}
}
oe('omegaScanModels').addEventListener('click',omegaModels);

const optionSets={
  open_app:[['notepad','Notepad'],['calculator','Calculator'],['paint','Paint'],['file_explorer','File Explorer']],
  hotkey:[['volume_up','Volume up'],['volume_down','Volume down'],['volume_mute','Mute'],['play_pause','Play / pause'],['switch_window','Switch window'],['copy','Copy'],['paste','Paste'],['select_all','Select all'],['save','Save'],['undo','Undo'],['new_tab','New browser tab']],
  wait:[['1','1 second'],['2','2 seconds'],['3','3 seconds'],['5','5 seconds']],
  screenshot:[['','No options']]
};
function omegaStepControls(){
 const action=oe('omegaStepAction').value, preset=oe('omegaStepPreset'),input=oe('omegaStepValue');
 preset.replaceChildren();
 const requiresText=action==='open_website'||action==='search_files';
 input.hidden=!requiresText;preset.hidden=requiresText;
 if(requiresText){input.value='';input.placeholder=action==='open_website'?'https://example.com':'Filename keyword';}
 else for(const [value,label] of optionSets[action]||[]){const option=document.createElement('option');option.value=value;option.textContent=label;preset.append(option);}
}
oe('omegaStepAction').addEventListener('change',omegaStepControls);
omegaStepControls();
function omegaRenderDraft(){
 const root=oe('omegaDraftSteps');root.replaceChildren();
 if(!omegaState.draft.length){omegaText(root,'small','No steps in your blueprint.');return;}
 omegaState.draft.forEach((step,i)=>{
  const row=document.createElement('div');row.className='omega-draft-step';
  omegaText(row,'code',`${String(i+1).padStart(2,'0')} / ${step.action.toUpperCase()}  ${Object.entries(step).filter(([key])=>key!=='action').map(([,value])=>String(value)).join(' • ')}`);
  omegaButton(row,'REMOVE',()=>{omegaState.draft.splice(i,1);omegaRenderDraft();});root.append(row);
 });
}
oe('omegaStepAdd').addEventListener('click',()=>{
 if(omegaState.draft.length>=8)return omegaNotify('A blueprint may contain at most 8 steps.');
 const action=oe('omegaStepAction').value, value=(action==='open_website'||action==='search_files'?oe('omegaStepValue'):oe('omegaStepPreset')).value.trim();
 const step={action};
 if(action==='open_app')step.app=value;
 else if(action==='hotkey')step.name=value;
 else if(action==='wait')step.seconds=Number(value);
 else if(action==='search_files')step.query=value;
 else if(action==='open_website')step.url=value;
 if(['search_files','open_website'].includes(action)&&!value)return omegaNotify('Enter a value for this step.');
 omegaState.draft.push(step);omegaRenderDraft();
});
oe('omegaSkillReset').addEventListener('click',()=>{omegaState.draft=[];omegaRenderDraft();oe('omegaSkillName').value='';});

async function omegaBlueprints(){
 try{
  const result=await omegaRequest('/blueprints');omegaState.blueprints=result.blueprints;
  oe('omegaBlueprintCount').textContent=String(result.blueprints.length).padStart(2,'0');
  const root=oe('omegaSavedSkills');root.replaceChildren();
  if(!result.blueprints.length){omegaText(root,'div','No saved blueprints yet. Design one above.','omega-empty');return;}
  for(const skill of result.blueprints){
   const row=document.createElement('div');row.className='omega-item';const d=document.createElement('div');
   omegaText(d,'strong',skill.name);omegaText(d,'small',skill.steps.length+' APPROVED STEPS • '+omegaDate(skill.created_at));
   const actions=document.createElement('div');actions.className='omega-actions';
   omegaButton(actions,'REVIEW & RUN',async()=>{
    const summary=skill.steps.map((step,i)=>`${i+1}. ${JSON.stringify(step)}`).join('\n');
    if(!window.confirm(`Execute "${skill.name}"?\n\nThese desktop actions will run NOW:\n${summary}\n\nApprove every step?`))return;
    try{const result=await omegaRequest('/blueprints/'+skill.id+'/run','POST',{confirmed:true});
      omegaNotify(result.ok?'Blueprint completed.':'Blueprint stopped; check the result.');
      if(!result.ok)window.alert(JSON.stringify(result,null,2));
      await omegaJournal();
    }catch(err){omegaNotify('Execution error: '+err.message);}
   });
   omegaButton(actions,'DELETE',async()=>{
    if(!window.confirm('Delete blueprint "'+skill.name+'" permanently?'))return;
    try{await omegaRequest('/blueprints/'+skill.id,'DELETE',{confirmed:true});await omegaBlueprints();await omegaJournal();}
    catch(err){omegaNotify('Deletion error: '+err.message);}
   });
   row.append(d,actions);root.append(row);
  }
 }catch(err){omegaError('omegaSavedSkills',err);oe('omegaBlueprintCount').textContent='—';}
}
oe('omegaSkillRefresh').addEventListener('click',omegaBlueprints);
oe('omegaSkillSave').addEventListener('click',async()=>{
 const name=oe('omegaSkillName').value.trim();
 if(!name||!omegaState.draft.length)return omegaNotify('Enter a blueprint name and add at least one step.');
 const btn=oe('omegaSkillSave');btn.disabled=true;
 try{await omegaRequest('/blueprints','POST',{name,steps:omegaState.draft});omegaState.draft=[];omegaRenderDraft();oe('omegaSkillName').value='';
  omegaNotify('Blueprint saved locally. Execution still requires your approval.');await omegaBlueprints();await omegaJournal();
 }catch(err){omegaNotify('Save failed: '+err.message);}finally{btn.disabled=false;}
});

const omegaLabels={
 blueprint_saved:'BLUEPRINT SAVED',blueprint_deleted:'BLUEPRINT DELETED',blueprint_executed:'BLUEPRINT EXECUTED',
 screen_review:'SCREEN ANALYSIS APPROVED', document_analysis:'DOCUMENT ANALYZED', code_assistance:'CODING ASSISTANCE',
 online_search:'WEB SEARCH',agent_plan:'AGENT PLAN CREATED',agent_execute:'AGENT PLAN EXECUTED',
 agent_schedule:'WORKFLOW SCHEDULED',reminder_created:'REMINDER ADDED',reminder_completed:'REMINDER COMPLETED',
 email_send:'EMAIL SEND APPROVED',camera_face_enroll:'FACE SAMPLE ENROLLED',
 camera_face_check:'FACE CHECK',camera_face_delete:'FACE DATA DELETED',gesture_recognition:'GESTURE SCAN',
 phone_bridge_start:'PHONE BRIDGE ENABLED',phone_bridge_stop:'PHONE BRIDGE DISABLED',automation_action:'DESKTOP ACTION',memory_change:'MEMORY UPDATED'
};
async function omegaJournal(){
 try{
  const result=await omegaRequest('/events');const root=oe('omegaJournal');root.replaceChildren();
  if(!result.events.length){omegaText(root,'div','No activity recorded. Your action details stay private.','omega-empty');return;}
  for(const entry of result.events){
   const row=document.createElement('div');row.className='omega-event';
   const dot=document.createElement('span');dot.className='omega-indicator';if(entry.outcome==='success')dot.classList.add('online');
   omegaText(row,'strong',omegaLabels[entry.action]||entry.action.replaceAll('_',' ').toUpperCase());
   omegaText(row,'small',omegaDate(entry.timestamp));row.prepend(dot);root.append(row);
  }
 }catch(err){omegaError('omegaJournal',err);}
}
oe('omegaJournalRefresh').addEventListener('click',omegaJournal);
oe('omegaJournalExport').addEventListener('click',async()=>{
 try{
  const data=await omegaRequest('/events');
  const safe={exported_at:new Date().toISOString(),description:'JARVIS action metadata only, never private content',events:data.events};
  const blob=new Blob([JSON.stringify(safe,null,2)],{type:'application/json'});
  const href=URL.createObjectURL(blob);const link=document.createElement('a');link.href=href;
  link.download='jarvis-activity-'+new Date().toISOString().slice(0,10)+'.json';
  document.body.append(link);link.click();link.remove();setTimeout(()=>URL.revokeObjectURL(href),1000);
  omegaNotify('Activity log exported to your downloads.');
 }catch(err){omegaNotify('Export failed: '+err.message);}
});
oe('omegaJournalClear').addEventListener('click',async()=>{
 if(!window.confirm('Permanently clear the local activity timeline? This does not delete saved blueprints or reminders.'))return;
 try{await omegaRequest('/events/clear','POST',{confirmed:true});await omegaJournal();omegaNotify('Activity history cleared.');}
 catch(err){omegaNotify('Unable to clear history: '+err.message);}
});

// Live scope receives the same readings already used by Mission Control.
const scope=oe('omegaScope');
function omegaScopeDraw(){
 const dpr=Math.min(window.devicePixelRatio||1,2), rect=scope.getBoundingClientRect();
 const w=Math.max(200,Math.round(rect.width)),h=Math.max(130,Math.round(rect.height));
 scope.width=Math.round(w*dpr);scope.height=Math.round(h*dpr);
 const ctx=scope.getContext('2d');ctx.scale(dpr,dpr);ctx.clearRect(0,0,w,h);
 ctx.strokeStyle='rgba(130,178,207,.13)';ctx.lineWidth=1;
 for(let j=0;j<=4;j++){let y=18+(h-35)*j/4;ctx.beginPath();ctx.moveTo(12,y);ctx.lineTo(w-12,y);ctx.stroke();}
 for(let j=0;j<=8;j++){let x=12+(w-24)*j/8;ctx.beginPath();ctx.moveTo(x,18);ctx.lineTo(x,h-17);ctx.stroke();}
 if(!omegaState.metrics.length)return;
 const channels=[['cpu_percent','#42d0ff'],['memory_percent','#8e82ff'],['disk_percent','#3ce2a9']];
 for(const [key,color] of channels){ctx.beginPath();ctx.strokeStyle=color;ctx.lineWidth=2.5;ctx.shadowBlur=9;ctx.shadowColor=color;
  const samples=omegaState.metrics.length===1?[omegaState.metrics[0],omegaState.metrics[0]]:omegaState.metrics;
  samples.forEach((item,index)=>{
   const x=12+(w-24)*(index/Math.max(1,samples.length-1));
   const y=h-17-(h-35)*Math.max(0,Math.min(100,Number(item[key])||0))/100;
   if(index===0)ctx.moveTo(x,y);else ctx.lineTo(x,y);
  });ctx.stroke();ctx.shadowBlur=0;
 }
}
document.addEventListener('jarvis-system-data',event=>{
 const d=event.detail||{};omegaState.metrics.push(d);if(omegaState.metrics.length>45)omegaState.metrics.shift();
 oe('omegaScopeText').textContent=`CPU ${Math.round(d.cpu_percent||0)}%    /    RAM ${Math.round(d.memory_percent||0)}%    /    DISK ${Math.round(d.disk_percent||0)}%    •    LIVE`;
 omegaScopeDraw();
});
window.addEventListener('resize',omegaScopeDraw);

// Focus and cinema do not affect backend permissions, speech recognition or user data.
function omegaSetMode(mode,enabled){
 document.body.classList.toggle('omega-'+mode,enabled);
 localStorage.setItem('jarvis_omega_'+mode,String(enabled));
 const button=oe(mode==='focus'?'omegaFocus':'omegaCinema');button.setAttribute('aria-pressed',String(enabled));
}
for(const mode of ['focus','cinema'])omegaSetMode(mode,localStorage.getItem('jarvis_omega_'+mode)==='true');
oe('omegaFocus').addEventListener('click',()=>omegaSetMode('focus',!document.body.classList.contains('omega-focus')));
oe('omegaCinema').addEventListener('click',()=>omegaSetMode('cinema',!document.body.classList.contains('omega-cinema')));
oe('omegaPresetFocus').addEventListener('click',()=>oe('omegaFocus').click());
oe('omegaPresetCinema').addEventListener('click',()=>oe('omegaCinema').click());
oe('omegaEndSessions').addEventListener('click',async()=>{
 // Release only active sessions using their existing STOP controls.
 const mic=oe('mic');
 if(mic && /stop listening/i.test(oe('micButtonText')?.textContent||''))mic.click();
 if(oe('nx-camera-off') && !oe('nx-camera-off').disabled)oe('nx-camera-off').click();
 oe('stopSpeech')?.click();
 try{oe('nx-phone-off')?.click();}catch{console.warn('Phone stop control unavailable.');}
 omegaNotify('Stop requested for voice, camera, speech and phone bridge.');
});
function omegaTheme(theme){
 document.body.dataset.theme=theme;localStorage.setItem('jarvis_nexus_theme',theme);
 document.querySelectorAll('.theme-picker .swatch').forEach(button=>button.classList.toggle('active',button.dataset.theme===theme));
 omegaNotify('OMEGA colorway updated.');
}
oe('omegaPresetCyber').addEventListener('click',()=>omegaTheme('blue'));
oe('omegaPresetCrimson').addEventListener('click',()=>omegaTheme('crimson'));
oe('omegaPresetIce').addEventListener('click',()=>omegaTheme('ice'));

// Interactive particle telemetry. Draws decorative graphics only; no screenshot/network use.
const field=oe('omegaField');let lastDraw=0;
const motes=Array.from({length:44},(_,i)=>({radius:.13+(i*47%84)/105,phase:i*2.399,twinkle:(i%5+1)*.0005}));
function omegaMotes(now){
 requestAnimationFrame(omegaMotes);
 if(now-lastDraw<35||document.body.classList.contains('reduced-motion')||window.matchMedia('(prefers-reduced-motion: reduce)').matches||!oe('view-dashboard').classList.contains('active'))return;
 lastDraw=now;
 const rect=field.getBoundingClientRect();if(rect.width<80||rect.height<80)return;
 const dpr=Math.min(window.devicePixelRatio||1,2),w=rect.width,h=rect.height;
 if(field.width!==Math.round(w*dpr)||field.height!==Math.round(h*dpr)){field.width=Math.round(w*dpr);field.height=Math.round(h*dpr);}
 const ctx=field.getContext('2d');ctx.setTransform(dpr,0,0,dpr,0,0);ctx.clearRect(0,0,w,h);
 const color=getComputedStyle(document.documentElement).getPropertyValue('--accent-rgb').trim()||'49,202,255';
 const radius=Math.min(w,h)*.45;
 motes.forEach((dot,i)=>{
  const theta=dot.phase+(now*.00010)*(i%2?1:-1);const r=dot.radius*radius;
  const x=w/2+Math.cos(theta)*r,y=h/2+Math.sin(theta)*r*.82;
  const opacity=.19+Math.sin(now*dot.twinkle+i)*.15;
  ctx.fillStyle=`rgba(${color},${opacity.toFixed(3)})`;ctx.beginPath();ctx.arc(x,y,i%9===0?1.8:1,0,Math.PI*2);ctx.fill();
 });
}
requestAnimationFrame(omegaMotes);

// Local startup probes do not change credentials, execute actions, or activate devices.
omegaBlueprints();omegaJournal();omegaModels();
document.querySelector('[data-view-link="omega"]')?.addEventListener('click',()=>{omegaScopeDraw();omegaJournal();omegaBlueprints();});
