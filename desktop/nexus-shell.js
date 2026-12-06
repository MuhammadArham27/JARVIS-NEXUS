// Consolidated navigation: move the existing buttons, retain their handlers and IDs.
export const groups = [
  [
    "COMMAND CORE",
    {
      "dashboard": "Main HUD",
      "automation": "Desktop actions",
      "v19": "Integration tools",
      "complete": "Command workflows",
      "stable": "Supervised operations",
      "singularity": "Spatial controls",
      "cosmos": "Workspace cockpit",
      "prime": "Command console",
      "titan": "Control center",
      "apex": "Operations console",
      "eclipse": "Desktop cockpit",
      "horizon": "Extended controls",
      "nebula": "Advanced controls",
      "infinity-core": "Intelligence cockpit",
      "quantum": "Tool hub",
      "exp-command": "Capability checks"
    }
  ],
  [
    "AI BRAIN",
    {
      "chat": "Conversation",
      "memory": "Saved memory",
      "infinity": "AI studio",
      "cosmos-agents": "Agent teams",
      "titan-mind": "Model intelligence",
      "exp-brain": "Personal intelligence"
    }
  ],
  [
    "MISSIONS",
    {
      "productivity": "Reminders and plans",
      "omega": "Workflow builder",
      "prime-brain": "Mission planning",
      "apex-missions": "Goal planning",
      "eclipse-missions": "Mission checkpoints",
      "nebula-missions": "Reviewed missions",
      "infinity-missions": "Mission intelligence",
      "exp-missions": "Planning tools"
    }
  ],
  [
    "WORKSPACE & KNOWLEDGE",
    {
      "intelligence": "Knowledge and code",
      "forge": "Project creation",
      "quantum-lab": "Research laboratory",
      "cosmos-workshop": "Workspace tools",
      "prime-engineering": "Developer tools",
      "titan-engineering": "Engineering workspace",
      "apex-engineering": "Code assistance",
      "horizon-studio": "Creative studio",
      "horizon-archive": "Memory time machine",
      "infinity-workspace": "Workspace extensions",
      "exp-workspace": "Knowledge and career tools"
    }
  ],
  [
    "COMMUNICATIONS",
    {
      "connect": "Phone and email",
      "nebula-connect": "Connected services",
      "completion": "Integration laboratory",
      "exp-communications": "Contact and draft tools"
    }
  ],
  [
    "VISION & DEVICES",
    {
      "vision": "Camera and gestures",
      "titan-devices": "Device integrations",
      "apex-vision": "Vision tools",
      "horizon-devices": "Device laboratory",
      "infinity-devices": "Connected devices",
      "eclipse-desktop": "Desktop integration",
      "nebula-tools": "Reviewed device controls",
      "exp-vision": "Text and diagram tools"
    }
  ],
  [
    "ANALYTICS",
    {
      "eclipse-theater": "Mission replay",
      "horizon-lab": "Evaluation and health",
      "showcase": "Feature inventory",
      "exp-analytics": "Local analytics"
    }
  ],
  [
    "SYSTEM & GUARDIAN",
    {
      "settings": "Preferences",
      "security": "Vault and recovery",
      "aegis": "Privacy and diagnostics",
      "quantum-guard": "Tool permissions",
      "cosmos-trust": "Trust controls",
      "prime-guardian": "Quality controls",
      "titan-guardian": "Safety controls",
      "apex-guardian": "Readiness checks",
      "eclipse-guardian": "Plugin and update security",
      "nebula-guard": "Production readiness",
      "infinity-guardian": "Guardian controls",
      "pro": "System operations",
      "selftest": "Self-test center",
      "exp-guardian": "Expansion permissions and integrity"
    }
  ]
];
export const neutralTitles = Object.assign({}, ...groups.map(([, views])=>views));

const $=id=>document.getElementById(id);
const API='http://127.0.0.1:8010';
async function read(path){
 const response=await fetch(API+path,{signal:AbortSignal.timeout(3500),cache:'no-store'});
 if(!response.ok) throw Error(`HTTP ${response.status}`);
 return response.json();
}
function set(id,value){const node=$(id);if(node)node.textContent=value;}
function percent(key,value){
 const valid=typeof value==='number'&&Number.isFinite(value)&&value>=0&&value<=100;
 set('nxhud-'+key,valid?`${Math.round(value)}%`:'NOT AVAILABLE');
 const meter=$('nxhud-meter-'+key);if(meter){meter.value=valid?value:0;meter.hidden=!valid;}
}
export function installNexusLayout(navigate){
 const sidebar=document.querySelector('.sidebar');
 const original=[...sidebar.querySelectorAll('.nav-group button[data-view-link]')];
 const nav=document.createElement('nav');
 nav.className='nxhud-main-nav';nav.setAttribute('aria-label','Main options');
 const sub=document.createElement('nav');
 sub.className='nxhud-sub-nav';sub.setAttribute('aria-label','Selected option tools');
 sidebar.querySelector('.nav-group').before(nav,sub);
 const byView=new Map(original.map(b=>[b.dataset.viewLink,b]));
 const all=[];
 for(const [name, views] of groups){
  const main=document.createElement('button');main.type='button';main.textContent=name;
  main.className='nxhud-group';main.setAttribute('aria-pressed','false');nav.append(main);
  const panel=document.createElement('div');panel.hidden=true;sub.append(panel);
  for(const [key,label] of Object.entries(views)){
   let button=byView.get(key);
   if(!button){
    button=document.createElement('button');button.type='button';button.className='nav-link';
    button.dataset.viewLink=key;
    button.addEventListener('click',()=>navigate(key));
   }
   button.textContent=label;panel.append(button);
  }
  main.addEventListener('click',()=>navigate(Object.keys(views)[0]));
  all.push({main,panel,views});
 }
 // Do not silently discard a newly added, unclassified entry.
 for(const button of original){
  if(!Object.hasOwn(neutralTitles,button.dataset.viewLink)){
   sub.append(button);
  }
 }
 sidebar.querySelectorAll('.nav-group,.sidebar-label').forEach(n=>n.hidden=true);
 const version=sidebar.querySelector('.version');if(version)version.hidden=true;
 function reflect(event){
  const key=event.detail;
  for(const {main,panel,views} of all){
   const active=Object.hasOwn(views,key);
   main.setAttribute('aria-pressed',String(active));panel.hidden=!active;
  }
 }
 document.addEventListener('nexus-view-change',reflect);
 // Existing shortcuts and palette still use the original navigate function.
 document.querySelectorAll('[data-nxhud-nav]').forEach(button=>{
  button.addEventListener('click',()=>navigate(button.dataset.nxhudNav));
 });
 $('nxhud-mic')?.addEventListener('click',()=>$('mic')?.click());
 const copyVoice=()=>set('nxhud-voice',$('voiceStatus')?.textContent||'NOT CONFIGURED');
 if($('voiceStatus'))new MutationObserver(copyVoice).observe($('voiceStatus'),{subtree:true,childList:true,characterData:true});
 copyVoice();
 let lastAudio=0;
 document.addEventListener('jarvis-audio-level',event=>{
  const level=Number(event.detail);
  if(!Number.isFinite(level))return;
  lastAudio=Date.now();
  const v=Math.max(0,Math.min(1,level));
  $('nxhud-wave').value=v;
  set('nxhud-level',`Microphone level ${Math.round(v*100)}%`);
 });
 let updating=false;
 async function refreshSafety(){
  try{
   const state=await read('/nexus/expansion/safety');
   set('nxhud-safety',state.lockdown?'LOCKDOWN':state.privacy?'PRIVACY ACTIVE':'SAFETY GATE READY');
   if(state.lockdown||state.privacy)document.dispatchEvent(new Event('nexus-emergency-stop'));
  }catch{set('nxhud-safety','SAFETY STATE UNAVAILABLE');}
 }
 void refreshSafety();setInterval(refreshSafety,3000);
 async function refresh(){
  if(document.hidden||!document.getElementById('view-dashboard')?.classList.contains('active')||updating)return;
  updating=true;
  try{
   const result=await read('/nexus/system');
   if(!result.ok)throw Error('Unavailable');
   for(const [key,field] of [['cpu','cpu_percent'],['memory','memory_percent'],['storage','disk_percent'],['battery','battery_percent']])percent(key,result[field]);
   set('nxhud-connection','LOCAL API CONNECTED');
  }catch{
   for(const key of ['cpu','memory','storage','battery'])percent(key,null);
   set('nxhud-connection','OFFLINE');
  }
  try{
   const result=await read('/nexus/reminders');
   const list=$('nxhud-missions');list.replaceChildren();
   if(!Array.isArray(result.reminders))throw Error('Unavailable');
   for(const item of result.reminders.slice(0,5)){
    const li=document.createElement('li');li.textContent=String(item.title??'Untitled reminder');list.append(li);
   }
   if(!list.children.length){const li=document.createElement('li');li.textContent='No upcoming reminders';list.append(li);}
  }catch{$('nxhud-missions').textContent='OFFLINE / UNAVAILABLE';}
  finally{updating=false;}
 }
 setInterval(()=>{
  set('nxhud-clock',new Date().toLocaleString());
  if(Date.now()-lastAudio>1800){$('nxhud-wave').value=0;set('nxhud-level','No current audio samples');}
 },1000);
 set('nxhud-clock',new Date().toLocaleString());
 document.addEventListener('nexus-view-change',event=>{if(event.detail==='dashboard')void refresh();});
 setInterval(refresh,5000);
}
