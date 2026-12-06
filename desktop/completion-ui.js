/* JARVIS 15.2: explicit, opt-in integration controls. No automatic audio access. */
const cpId=x=>document.getElementById(x);
const cpBase='http://127.0.0.1:8010/nexus/completion';
const cpVal=id=>String(cpId(id)?.value||'').trim();
const cpShow=(id,data)=>{const el=cpId(id);if(el)el.textContent=typeof data==='string'?data:JSON.stringify(data,null,2)};
async function cpCall(path, payload){
 const c=new AbortController(),timer=setTimeout(()=>c.abort(),90000);
 try{
  const r=await fetch(cpBase+path,{method:payload===undefined?'GET':'POST',
   headers:{'Content-Type':'application/json'},
   body:payload===undefined?undefined:JSON.stringify(payload),signal:c.signal});
  const data=await r.json();if(!r.ok)throw Error(data.detail||`HTTP ${r.status}`);return data;
 }finally{clearTimeout(timer)}
}
async function cpAction(name){
 switch(name){
 case 'status': cpShow('cpStatusOut',await cpCall('/status'));return;
 case 'sync': cpShow('cpSyncOut',await cpCall('/sync/status'));return;
 case 'inspect':{
  if(!confirm('Inspect the specified local WAV file inside your approved workspace? No microphone will be activated.'))return;
  cpShow('cpAudioOut',await cpCall('/audio/inspect',{path:cpVal('cpWav'),confirmed:true}));return;
 }
 case 'diarize':{
  if(!confirm('Analyze the specified WAV file to distinguish anonymous speaker segments? Only use audio recorded with permission.'))return;
  cpShow('cpAudioOut',await cpCall('/audio/diarize',{path:cpVal('cpWav'),confirmed:true}));return;
 }
 case 'similarity':{
  if(!confirm('Compare two consented local voice recordings? The result must NOT be used to authenticate or unlock the system.'))return;
  cpShow('cpVoiceOut',await cpCall('/audio/similarity',{reference:cpVal('cpVoiceA'),sample:cpVal('cpVoiceB'),confirmed:true}));return;
 }
 case 'guide':cpShow('cpSyncOut','1. Generate a private LAN TLS certificate using tools/create_phone_tls_cert.py.\n2. Configure JARVIS_PHONE_TLS_CERT and JARVIS_PHONE_TLS_KEY in your private environment.\n3. Pair a trusted device, verify the server certificate fingerprint locally.\n4. On both PCs run tools/secure_note_sync.py with matching encryption passphrases.\n5. Use send, pull or watch. Only explicit text notes sync, never commands or settings.');return;
 case 'satellite':cpShow('cpSatOut','Use tools/voice_satellite.py on a Raspberry Pi or another PC with a locally installed Vosk model.\nIt transcribes a manually recorded WAV on that device and sends TEXT ONLY to the paired desktop approval queue. It never streams microphone audio or runs commands remotely.');return;
 default:throw Error('Unknown completion action');
 }
}
document.querySelectorAll('[data-cp-action]').forEach(button=>button.addEventListener('click',async()=>{
 button.disabled=true;const before=button.textContent;button.textContent='CHECKING…';
 try{await cpAction(button.dataset.cpAction)}catch(e){const output=button.closest('.completion-card')?.querySelector('pre')||cpId('cpStatusOut');cpShow(output.id,'Unavailable: '+(e?.message||e))}
 finally{button.textContent=before;button.disabled=false}
}));
document.querySelector('[data-view-link="completion"]')?.addEventListener('click',()=>cpAction('status').catch(e=>cpShow('cpStatusOut',e.message)));

document.querySelectorAll('[data-cp-nav]').forEach(b=>b.addEventListener('click',()=>document.querySelector(`[data-view-link="${b.dataset.cpNav}"]`)?.click()));
