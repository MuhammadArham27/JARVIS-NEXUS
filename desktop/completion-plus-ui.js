/* JARVIS 15.3: opt-in encrypted memory transfer and supervised static-app validation. */
(()=>{'use strict';
const by=id=>document.getElementById(id);
const val=id=>by(id)?.value?.trim()||'';
const out=(id,value)=>{const el=by(id);if(el)el.textContent=typeof value==='string'?value:JSON.stringify(value,null,2)};
const base='http://127.0.0.1:8010/nexus/completion-plus';
let verifiedDigest='';let previewPath='';let challengeId='';
async function api(path,data){
 const controller=new AbortController();const timer=setTimeout(()=>controller.abort(),25000);
 try{const r=await fetch(base+path,{method:data?'POST':'GET',headers:{'Content-Type':'application/json'},body:data?JSON.stringify(data):undefined,signal:controller.signal});
  const result=await r.json();if(!r.ok)throw Error(result.detail||`HTTP ${r.status}`);return result
 }finally{clearTimeout(timer)}
}
async function act(name){
 switch(name){
 case 'status':out('cp3Status',await api('/status'));return;
 case 'prefs':out('cp3PrefsOut',await api('/preferences'));return;
 case 'prefs-save':{
  if(!confirm('Save this non-secret preference locally? Permissions, network settings and credentials are excluded.'))return;
  out('cp3PrefsOut',await api('/preferences',{key:val('cp3PrefKey'),value:val('cp3PrefValue'),confirmed:true}));return;
 }
 case 'export':{
  const pass=val('cp3ExportPass');if(pass.length<14)throw Error('Encryption passphrase must be at least 14 characters.');
  if(!confirm('Encrypt saved memories, selected compartments and non-secret preferences into a local .jvpack file?'))return;
  const result=await api('/sync/export',{passphrase:pass,confirmed:true,include_legacy:by('cp3IncludeLegacy').checked});
  out('cp3ExportOut',result);by('cp3ExportPass').value='';return;
 }
 case 'preview':{
  verifiedDigest='';previewPath='';const path=val('cp3ImportPath');
  const result=await api('/sync/preview',{path,passphrase:val('cp3ImportPass')});
  verifiedDigest=result.sha256;previewPath=path;out('cp3ImportOut',result);return;
 }
 case 'import':{
  if(!verifiedDigest||previewPath!==val('cp3ImportPath'))throw Error('Preview this exact encrypted package before importing.');
  if(!confirm('Import new memories after review? Existing records are not overwritten. Conflicting IDs are skipped.'))return;
  const result=await api('/sync/import',{path:previewPath,passphrase:val('cp3ImportPass'),sha256:verifiedDigest,confirmed:true,apply_preferences:by('cp3ApplyPrefs').checked});
  out('cp3ImportOut',result);by('cp3ImportPass').value='';verifiedDigest='';return;
 }
 case 'appverify':{
  if(!confirm('Read the selected static app folder, check its files and create a ZIP only if checks pass? No generated code will run.'))return;
  out('cp3AppOut',await api('/apps/verify-release',{folder:val('cp3AppFolder'),confirmed:true}));return;
 }
 case 'challenge':{
  if(!confirm('Create a 90-second local voice challenge? This does not authorize access.'))return;
  const result=await api('/voice/challenge',{confirmed:true});challengeId=result.challenge_id;
  out('cp3ChallengeOut',result);return;
 }
 case 'challenge-check':{
  if(!challengeId)throw Error('Generate a new challenge first.');
  if(!confirm('Analyze consented WAV files? Voice comparison cannot unlock JARVIS.'))return;
  out('cp3ChallengeOut',await api('/voice/check',{challenge_id:challengeId,reference:val('cp3ChallengeRef'),sample:val('cp3ChallengeWav'),model_dir:val('cp3ChallengeModel'),confirmed:true}));return;
 }
 case 'satellite':out('cp3SatelliteOut','On a trusted second PC or Raspberry Pi:\n1. Install vosk and sounddevice with a local Vosk model.\n2. Set up the JARVIS pinned HTTPS phone bridge and verify its certificate fingerprint.\n3. Run python tools/continuous_voice_satellite.py --model MODEL_DIR --url https://PC:8765 --cert-sha256 VERIFIED_HASH --enable-mic --ack-consent\n4. Type YES at the prompt to activate listening. Say “Hey Jarvis” followed by a command.\n5. Stop with Ctrl+C. The local microphone stops automatically after 15 minutes by default. No audio is transmitted. Requests require separate desktop approval.');return;
 default:throw Error('Unknown action.');
 }}
document.querySelectorAll('[data-cp3-action]').forEach(button=>button.addEventListener('click',async()=>{
 const label=button.textContent;button.disabled=true;button.textContent='PROCESSING…';
 try{await act(button.dataset.cp3Action)}catch(e){out(button.dataset.cp3Output||'cp3Status','Not completed: '+(e.message||e))}
 finally{button.disabled=false;button.textContent=label}
}));
document.querySelector('[data-view-link="completion"]')?.addEventListener('click',()=>act('status').catch(()=>{}));
})();
