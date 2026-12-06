/* JARVIS NEXUS HUD: presentation and navigation only.
   API calls, memory, automation and voice remain in the original renderer.js. */
import {installNexusLayout, neutralTitles} from './nexus-shell.js';
const $ = (q) => document.querySelector(q);
const $$ = (q) => [...document.querySelectorAll(q)];
const titles = { v19:'TEST-READY INTEGRATIONS', pro:'PRO OPERATIONS BRIDGE', complete:'COMPLETE COMMAND CORE', stable:'STABLE COMMAND COCKPIT', completion:'INTEGRATION COMPLETION LAB', showcase:'COMPLETE FEATURE ATLAS', 'infinity-core':'INFINITY CORE', 'infinity-missions':'MISSION INTELLIGENCE', 'infinity-workspace':'WORKSPACE SUPERPOWERS', 'infinity-devices':'CONNECTED UNIVERSE', 'infinity-guardian':'GUARDIAN PROTOCOL', nebula:"NEBULA COMMAND","nebula-missions":"NEBULA MISSIONS","nebula-tools":"REAL-WORLD CONTROLS","nebula-connect":"NEBULA CONNECTED","nebula-guard":"PRODUCTION READINESS", horizon:'HORIZON COMMAND', 'horizon-studio':'CREATIVE STUDIO', 'horizon-devices':'CONNECTED DEVICES', 'horizon-archive':'MEMORY TIME MACHINE', 'horizon-lab':'EVALUATION LAB', eclipse:'ECLIPSE COMMAND', 'eclipse-missions':'ECLIPSE MISSIONS', 'eclipse-desktop':'DESKTOP INTELLIGENCE', 'eclipse-theater':'MISSION REPLAY', 'eclipse-guardian':'ECLIPSE GUARDIAN', apex:'APEX COMMAND', 'apex-missions':'MISSION AUTOPILOT', 'apex-engineering':'ENGINEERING ORACLE', 'apex-vision':'VISION 360', 'apex-guardian':'REALITY GUARDIAN', titan:'TITAN COMMAND', 'titan-mind':'TITAN INTELLIGENCE', 'titan-engineering':'TITAN DEVELOPER', 'titan-devices':'TITAN DEVICES', 'titan-guardian':'TITAN GUARDIAN', cosmos:'COSMOS BRIDGE','cosmos-workshop':'COSMOS WORKSHOP','cosmos-agents':'AGENT CONSTELLATION','cosmos-trust':'TRUST CENTER',prime:'OMEGA PRIME', 'prime-brain':'MISSION INTELLIGENCE', 'prime-engineering':'DEVELOPER LABORATORY', 'prime-guardian':'PRIME GUARDIAN', dashboard: 'COMMAND CENTER', chat: 'AI CONVERSATION', automation: 'DESKTOP AUTOMATION', memory: 'MEMORY VAULT', settings: 'PREFERENCES', intelligence: 'KNOWLEDGE LAB', productivity: 'MISSION CONTROL', vision: 'VISION STUDIO', connect: 'CONNECTED WORLD', omega: 'OMEGA LAB', infinity:'INFINITY STUDIO', security:'NEURAL VAULT', singularity:'SINGULARITY CORE', forge:'PROJECT FORGE', aegis:'AEGIS COMMAND', quantum:'QUANTUM NEXUS', 'quantum-lab':'QUANTUM LAB', 'quantum-guard':'QUANTUM GUARD' };
Object.assign(titles, neutralTitles);
const toast = $('#toast');
let toastTimer;
function notify(message){ toast.textContent=message; toast.classList.add('show'); clearTimeout(toastTimer); toastTimer=setTimeout(()=>toast.classList.remove('show'),3000); }

function navigate(view){
  if(!titles[view]) return;
  $$('.view').forEach(el=>el.classList.toggle('active',el.dataset.view===view));
  $$('[data-view-link]').forEach(el=>{
    const active=el.dataset.viewLink===view;
    el.classList.toggle('active',active);
    if(active) el.setAttribute('aria-current','page'); else el.removeAttribute('aria-current');
  });
  $('#viewTitle').textContent=titles[view];
  $('#scrollContent').scrollTo?.({top:0,behavior:'instant'});
  if(view==='memory') $('#jm-refresh')?.click();
  if(view==='chat') setTimeout(()=>$('#prompt')?.focus(),90);
  history.replaceState?.(null,'',`#${view}`);
  document.dispatchEvent(new CustomEvent('nexus-view-change',{detail:view}));
}
$$('[data-view-link]').forEach(el=>el.addEventListener('click',(e)=>{e.preventDefault();navigate(el.dataset.viewLink);}));
$$('[data-nav]').forEach(el=>el.addEventListener('click',()=>navigate(el.dataset.nav)));

function executeQuick(text){
  if(!text.trim())return;
  navigate('chat');
  const input=$('#prompt');
  input.value=text.trim();
  $('#send').click();
}
$$('[data-quick]').forEach(el=>el.addEventListener('click',()=>executeQuick(el.dataset.quick)));
$('#quickSend').addEventListener('click',()=>{const input=$('#quickPrompt');executeQuick(input.value);input.value='';});
$('#quickPrompt').addEventListener('keydown',e=>{if(e.key==='Enter'){$('#quickSend').click();}});

const clock=()=>{
  const d=new Date();
  $('#currentTime').textContent=d.toLocaleTimeString(undefined,{hour12:false});
  $('#timeLarge').textContent=d.toLocaleTimeString(undefined,{hour:'2-digit',minute:'2-digit',hour12:false});
  $('#currentDate').textContent=d.toLocaleDateString(undefined,{weekday:'short',day:'2-digit',month:'short',year:'numeric'}).toUpperCase();
};
clock();setInterval(clock,1000);

const activityFeed=$('#activityFeed');
function activity(text){
  const row=document.createElement('div');
  const arrow=document.createElement('span');arrow.textContent='›';
  row.append(arrow,document.createTextNode(`${new Date().toLocaleTimeString(undefined,{hour12:false})}  ${text}`));
  activityFeed.prepend(row);
  while(activityFeed.children.length>4)activityFeed.lastElementChild.remove();
}
const status=$('#status');
let lastConnection='';
function syncStatus(){
  const online=status.classList.contains('online');
  $('#sideLed').classList.toggle('online',online);
  $('#statusDot').classList.toggle('online',online);
  $('#sideState').textContent=online?'BACKEND CONNECTED':'BACKEND OFFLINE';
  $('#diagApi').textContent=online?'CONNECTED':'OFFLINE';
  $('#diagApi').style.color=online?'var(--good)':'var(--danger)';
  $('#apiBar').style.width=online?'100%':'8%';
  $('#diagAgent').textContent=online?'READY':'WAITING';
  $('#detail').textContent=online?'Connected to local Python API':'Backend offline — start Python service';
  if(lastConnection!==String(online)){lastConnection=String(online);activity(online?'Local API connection established':'Waiting for local API (127.0.0.1:8010)');}
}
new MutationObserver(syncStatus).observe(status,{attributes:true,childList:true,subtree:true});
syncStatus();

const voiceStatus=$('#voiceStatus');
function syncVoice(){
  const text=voiceStatus.textContent.toLowerCase();
  const listening=/listening|connected|processing|command received|awake/.test(text)&&!/disconnected|stopped|error/.test(text);
  const speaking=/speaking/.test(text);
  document.body.classList.toggle('listening',listening&&!speaking);
  document.body.classList.toggle('speaking',speaking);
  $('#diagVoice').textContent=speaking?'SPEAKING':listening?'LISTENING':'IDLE';
  $('#voiceBar').style.width=speaking?'100%':listening?'86%':'12%';
  $('#coreLabel').textContent=speaking?'SYNTHESIZING':listening?'ACTIVE':'STANDBY';
  if(listening&&!syncVoice.wasListening){activity('Voice recognition activated');}
  syncVoice.wasListening=listening;
}
new MutationObserver(syncVoice).observe(voiceStatus,{childList:true,subtree:true,characterData:true});
syncVoice();

const messages=$('#messages');
function syncMessages(){
 const count=messages.querySelectorAll('.msg').length;
 const empty=$('#chatEmpty');
 if(empty) empty.hidden=count>0;
}
new MutationObserver(syncMessages).observe(messages,{childList:true});
syncMessages();

$('#copyChat').addEventListener('click',async()=>{
  const transcript=$$('#messages .msg').map(el=>`${el.classList.contains('user')?'YOU':'JARVIS'}: ${el.textContent}`).join('\n\n');
  if(!transcript){notify('No conversation to copy');return;}
  try{await navigator.clipboard.writeText(transcript);notify('Conversation copied to clipboard');}
  catch{notify('Clipboard unavailable. Select text in chat instead.');}
});
$('#clearChat').addEventListener('click',()=>{
 if(!$$('#messages .msg').length){notify('Conversation is already empty');return;}
 if(!window.confirm('Clear visible conversation messages? This does not delete saved memories.'))return;
 $$('#messages .msg').forEach(el=>el.remove());syncMessages();activity('Visible chat history cleared');notify('Chat view cleared');
});

function setTheme(theme){
 if(!['blue','violet','green','amber','crimson','ice'].includes(theme))return;
 document.body.dataset.theme=theme;
 $$('.swatch').forEach(el=>el.classList.toggle('active',el.dataset.theme===theme));
 localStorage.setItem('jarvis_nexus_theme',theme);
}
setTheme(localStorage.getItem('jarvis_nexus_theme')||'blue');
$$('[data-theme]').forEach(el=>el.addEventListener('click',()=>{setTheme(el.dataset.theme);notify('Accent updated');}));
const motionToggle=$('#motionToggle');
function setMotion(value){
 document.body.classList.toggle('reduced-motion',!value);
 motionToggle.classList.toggle('on',value);
 motionToggle.setAttribute('aria-checked',String(value));
 localStorage.setItem('jarvis_nexus_motion',String(value));
}
setMotion(localStorage.getItem('jarvis_nexus_motion')!=='false' && !matchMedia('(prefers-reduced-motion: reduce)').matches);
motionToggle.addEventListener('click',()=>setMotion(!motionToggle.classList.contains('on')));
const voiceToggle=$('#voiceToggle');
function syncVoiceSetting(){
  const original=$('#ja-speech-toggle');
  if(!original)return;
  const enabled=original.textContent.includes('ON');
  voiceToggle.classList.toggle('on',enabled);
  voiceToggle.setAttribute('aria-checked',String(enabled));
}
voiceToggle.addEventListener('click',()=>{ $('#ja-speech-toggle')?.click(); syncVoiceSetting(); notify(voiceToggle.classList.contains('on')?'Spoken replies enabled':'Spoken replies disabled'); });
$('#stopSpeech').addEventListener('click',()=>{ $('#ja-stop-speaking')?.click();notify('Speech stopped'); });
const speechObserver=new MutationObserver(syncVoiceSetting);
if($('#ja-speech-toggle'))speechObserver.observe($('#ja-speech-toggle'),{childList:true});
syncVoiceSetting();
$('#checkNow').addEventListener('click',async()=>{
 $('#settingsStatus').textContent='Checking backend...';
 try{
   const res=await fetch('http://127.0.0.1:8010/health',{signal:AbortSignal.timeout(4000)});
   if(!res.ok)throw new Error(`HTTP ${res.status}`);
   const payload=await res.json();
   $('#settingsStatus').textContent=`Connected to ${payload.agent||'JARVIS AI'}. Voice, chat, and automation services are served by your local backend.`;
   notify('Backend connection successful');
 }catch(e){$('#settingsStatus').textContent=`Backend unavailable: ${e.message}. Run START_JARVIS.bat or start the Python server manually.`;notify('Backend not reachable');}
});

const commandActions=[
 {label:'Open APEX Command Ascension',hint:'NAVIGATE',run:()=>navigate('apex')},
 {label:'Open Mission Autopilot',hint:'NAVIGATE',run:()=>navigate('apex-missions')},
 {label:'Open Engineering Oracle',hint:'NAVIGATE',run:()=>navigate('apex-engineering')},
 {label:'Open Vision 360',hint:'NAVIGATE',run:()=>navigate('apex-vision')},
 {label:'Run Reality Check Dashboard',hint:'HEALTH',run:()=>navigate('apex-guardian')},
 {label:'Open command center',hint:'NAVIGATE',run:()=>navigate('dashboard')},
 {label:'Open AI conversation',hint:'NAVIGATE',run:()=>navigate('chat')},
 {label:'Open automations',hint:'NAVIGATE',run:()=>navigate('automation')},
 {label:'Open memory vault',hint:'NAVIGATE',run:()=>navigate('memory')},
 {label:'Open preferences',hint:'NAVIGATE',run:()=>navigate('settings')},
 {label:'Open knowledge lab',hint:'NAVIGATE',run:()=>navigate('intelligence')},
 {label:'Open mission control',hint:'NAVIGATE',run:()=>navigate('productivity')},
 {label:'Open Infinity Studio',hint:'NAVIGATE',run:()=>navigate('infinity')},
 {label:'Open Neural Vault',hint:'NAVIGATE',run:()=>navigate('security')},
 {label:'Open Quantum Nexus',hint:'NAVIGATE',run:()=>navigate('quantum')},
 {label:'HORIZON Command Center',hint:'HORIZON v13',run:()=>navigate('horizon')},
 {label:'HORIZON Studio',hint:'Media and documents',run:()=>navigate('horizon-studio')},
 {label:'HORIZON Device Lab',hint:'Webcam, gamepad and secure transfer',run:()=>navigate('horizon-devices')},
 {label:'HORIZON Memory Time Machine',hint:'Timeline and avatar',run:()=>navigate('horizon-archive')},
 {label:'HORIZON Evaluation Lab',hint:'Model and health checks',run:()=>navigate('horizon-lab')},
 {label:'ECLIPSE Command Center',hint:'ECLIPSE v12',run:()=>navigate('eclipse')},
 {label:'ECLIPSE Mission Checkpoints',hint:'ECLIPSE v12',run:()=>navigate('eclipse-missions')},
 {label:'ECLIPSE Guardian',hint:'ECLIPSE v12',run:()=>navigate('eclipse-guardian')},
 {label:'Open Quantum Laboratory',hint:'NAVIGATE',run:()=>navigate('quantum-lab')},
 {label:'Open Quantum Guard',hint:'NAVIGATE',run:()=>navigate('quantum-guard')},
 {label:'Open vision studio',hint:'NAVIGATE',run:()=>navigate('vision')},
 {label:'Open connected world',hint:'NAVIGATE',run:()=>navigate('connect')},
 {label:'Start or stop microphone',hint:'VOICE',run:()=>$('#mic').click()},
 {label:'What can you do?',hint:'ASK',run:()=>executeQuick('What can you do?')},
 {label:'Help me plan my day',hint:'ASK',run:()=>executeQuick('Help me plan my day.')},
 {label:'Check backend',hint:'SYSTEM',run:()=>{navigate('settings');$('#checkNow').click();}},
];
const backdrop=$('#paletteBackdrop'),paletteSearch=$('#paletteSearch'),paletteList=$('#paletteList');
let filtered=[],selected=0;
function renderPalette(){
 const query=paletteSearch.value.trim().toLowerCase();
 filtered=commandActions.filter(item=>item.label.toLowerCase().includes(query));
 if(query&&!filtered.length) filtered=[{label:`Ask JARVIS: “${paletteSearch.value.trim()}”`,hint:'AI PROMPT',run:()=>executeQuick(paletteSearch.value.trim())}];
 selected=Math.min(selected,Math.max(filtered.length-1,0));
 paletteList.replaceChildren();
 filtered.forEach((item,index)=>{
  const b=document.createElement('button');b.className='palette-row'+(index===selected?' selected':'');b.type='button';
  const name=document.createElement('span');name.textContent=item.label;
  const hint=document.createElement('small');hint.textContent=item.hint;
  b.append(name,hint);
  b.addEventListener('mouseenter',()=>{selected=index;$$('.palette-row').forEach((e,i)=>e.classList.toggle('selected',i===selected));});
  b.addEventListener('click',()=>{closePalette();item.run();});paletteList.appendChild(b);
 });
}
function openPalette(){backdrop.hidden=false;paletteSearch.value='';selected=0;renderPalette();setTimeout(()=>paletteSearch.focus(),0);}
function closePalette(){backdrop.hidden=true;}
$('#openPalette').addEventListener('click',openPalette);
backdrop.addEventListener('pointerdown',e=>{if(e.target===backdrop)closePalette();});
paletteSearch.addEventListener('input',()=>{selected=0;renderPalette();});
paletteSearch.addEventListener('keydown',e=>{
 if(e.key==='ArrowDown'){e.preventDefault();selected=(selected+1)%Math.max(1,filtered.length);renderPalette();}
 if(e.key==='ArrowUp'){e.preventDefault();selected=(selected+Math.max(1,filtered.length)-1)%Math.max(1,filtered.length);renderPalette();}
 if(e.key==='Enter'){e.preventDefault();const action=filtered[selected];if(action){closePalette();action.run();}}
});
document.addEventListener('keydown',e=>{
 if((e.ctrlKey||e.metaKey)&&e.key.toLowerCase()==='k'){e.preventDefault();backdrop.hidden?openPalette():closePalette();}
 else if(e.key==='Escape'&&!backdrop.hidden){closePalette();}
 else if((e.ctrlKey||e.metaKey)&&e.key.toLowerCase()==='l'){e.preventDefault();navigate('chat');$('#prompt').focus();}
 else if((e.ctrlKey||e.metaKey)&&e.shiftKey&&e.key.toLowerCase()==='v'){e.preventDefault();$('#mic').click();}
});
installNexusLayout(navigate);
const hash=location.hash.replace('#','');navigate(titles[hash]?hash:'dashboard');
activity('Neural HUD initialized');
