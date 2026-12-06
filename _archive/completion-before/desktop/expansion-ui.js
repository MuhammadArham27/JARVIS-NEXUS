// Local session is held in memory only. Never render model or document content as HTML.
const BASE='http://127.0.0.1:8000/nexus';
let session=null, catalog=null;
const panels=[...document.querySelectorAll('[data-expansion-group]')];
function node(tag,text){const n=document.createElement(tag);if(text!==undefined)n.textContent=text;return n;}
function button(text,action){const n=node('button',text);n.type='button';n.addEventListener('click',action);return n;}
async function api(path,method='GET',body){
 const res=await fetch(BASE+path,{method,headers:{'Content-Type':'application/json',...(session?{'X-Jarvis-Session':session}:{})},body:body===undefined?undefined:JSON.stringify(body),cache:'no-store',signal:AbortSignal.timeout(160000)});
 if(!res.ok)throw Error(`HTTP ${res.status} — check permissions, selected input or local dependency.`);
 return res.json();
}
const status=(p,v)=>p.querySelector('[data-exp-status]').textContent=v;
const output=(p,v)=>p.querySelector('[data-exp-output]').textContent=JSON.stringify(v,null,2);
async function handle(p,fn){
 status(p,'PROCESSING');p.setAttribute('aria-busy','true');
 try{await fn();status(p,'Local response received (functional tests pending).')}
 catch(e){status(p,'ERROR / UNAVAILABLE — '+e.message);}
 finally{p.removeAttribute('aria-busy');}
}
async function refresh(){
 catalog=await api('/expansion/catalog');
 for(const p of panels)render(p);
}
function field(form,name,placeholder=''){
 const label=node('label',name.replaceAll('_',' ')+' ');
 const input=node(name==='text'||name==='answer'?'textarea':'input');
 input.name=name;input.maxLength=name==='text'||name==='answer'?16000:1024;input.placeholder=placeholder;
 label.append(input);form.append(label);return input;
}
function render(p){
 const target=p.querySelector('[data-exp-tools]');target.replaceChildren();
 if(!catalog||!session){status(p,'NEEDS PERMISSION');return;}
 const group=p.dataset.expansionGroup;
 const all=[...catalog.records.map(x=>({...x,record:true})),...catalog.tools];
 const list=all.filter(x=>x.group===group);
 if(group==='COMMAND CORE'||group==='SYSTEM & GUARDIAN'){
  target.append(button('CAPABILITY REGISTRY',()=>handle(p,async()=>output(p,await api('/expansion/capabilities')))));
 }
 if(group==='SYSTEM & GUARDIAN'){
  target.append(button('SANITIZED EVENTS',()=>handle(p,async()=>output(p,await api('/expansion/events')))));
  target.append(node('p',`Expansion audit chain ${catalog.audit_valid?'matches stored hashes':'does not match'}; not externally anchored.`));
  target.append(button('LOCK EXPANSION ACTIONS',()=>handle(p,async()=>{
   if(!confirm('Revoke all expansion feature permissions? This does not stop legacy modules. No UI unlock implemented.'))return;
   output(p,await api('/expansion/lockdown','POST',{confirmed:true}));await refresh();
  })));
  for(const value of [true,false])target.append(button(value?'ENABLE EXPANSION PRIVACY':'DISABLE EXPANSION PRIVACY',()=>handle(p,async()=>{
   if(!confirm('Change expansion privacy policy? Legacy integrations are unaffected.'))return;
   output(p,await api('/expansion/privacy','POST',{enabled:value,confirmed:true}));await refresh();
  })));
 }
 if(!list.length)return;
 const label=node('label','Local tool ');
 const select=node('select');select.setAttribute('aria-label','Choose local tool');
 for(const f of list){const o=node('option',f.label);o.value=f.id;select.append(o);}
 label.append(select);target.append(label);
 const detail=node('div');target.append(detail);
 function draw(){
  detail.replaceChildren();const f=list.find(x=>x.id===select.value);if(!f)return;
  detail.append(node('p',f.enabled&&f.permitted?'ENABLED — explicit confirmation still required.':'NEEDS PERMISSION / DISABLED'));
  detail.append(button(f.enabled&&f.permitted?'DISABLE FEATURE':'ENABLE FEATURE',()=>handle(p,async()=>{
   const on=!(f.enabled&&f.permitted);if(!confirm(`${on?'Enable':'Disable'} ${f.label}?`))return;
   await api('/expansion/features/'+f.id,'POST',{enabled:on,permitted:on,confirmed:true});await refresh();
  })));
  if(!f.enabled||!f.permitted)return;
  const form=node('form');detail.append(form);
  if(f.record){
   const fields={};for(const name of f.fields)fields[name]=field(form,name,['start','end','valid_from','due'].includes(name)?'2026-12-05T10:00:00+05:30':'');
   if(f.id==='temporal')fields.valid_to=field(form,'valid_to','Optional end timestamp with offset');
   if(f.id==='branches')fields.parent_id=field(form,'parent_id','Optional parent record ID');
   const save=node('button','SAVE APPROVED RECORD');save.type='submit';form.append(save);
   form.addEventListener('submit',e=>{e.preventDefault();void handle(p,async()=>{
    const values={};for(const [k,v] of Object.entries(fields))if(v.value.trim())values[k]=v.value;
    if(!confirm('Save these selected fields locally?'))return;
    output(p,await api('/expansion/records/'+f.id,'POST',{confirmed:true,fields:values}));form.reset();
   });});
   const rows=node('div');detail.append(rows);
   detail.prepend(button('LIST RECORDS',()=>handle(p,async()=>{
    const result=await api('/expansion/records/'+f.id);rows.replaceChildren();
    if(!result.records.length){rows.append(node('p','No saved records.'));return;}
    for(const r of result.records){
     const card=node('section');card.append(node('pre',JSON.stringify(r,null,2)));
     card.append(button('DELETE RECORD',()=>handle(p,async()=>{
      if(!confirm('Delete this local record?'))return;
      output(p,await api('/expansion/records/'+f.id+'/'+r.id,'DELETE',{confirmed:true}));card.remove();
     })));
     if(f.id==='flashcards')for(const correct of [true,false])card.append(button(correct?'RECALL CORRECT':'REVIEW AGAIN',()=>handle(p,async()=>{
      if(!confirm('Save this review result?'))return;
      output(p,await api('/expansion/flashcards/'+r.id+'/review','POST',{confirmed:true,correct}));
     })));
     rows.append(card);
    }
   })));
  }else{
   const values={};
   if(f.field)values[f.field]=field(form,f.field,f.field==='date'?'2026-12-05T10:00:00+05:30':'');
   if(f.model){
    if(f.id==='council')values.models=field(form,'models','2–3 comma-separated installed local models');
    else values.model=field(form,'model','Installed Ollama model name');
   }
   const run=node('button','REVIEW & RUN');run.type='submit';form.append(run);
   form.addEventListener('submit',e=>{e.preventDefault();void handle(p,async()=>{
    if(!confirm(`Run ${f.label}? Selected content stays local to this application and the local model.`))return;
    const body={confirmed:true};for(const [k,v] of Object.entries(values))body[k]=k==='models'?v.value.split(',').map(x=>x.trim()).filter(Boolean):v.value;
    output(p,await api('/expansion/tools/'+f.id,'POST',body));
   });});
  }
 }
 select.addEventListener('change',draw);draw();
}
for(const p of panels){
 p.querySelector('.exp-login').addEventListener('submit',e=>{e.preventDefault();void handle(p,async()=>{
  const input=e.target.querySelector('input');const passphrase=input.value;input.value='';
  const result=await api('/complete/auth/login','POST',{passphrase});if(!result.token)throw Error('Local authentication failed');
  session=result.token;await refresh();
 });});
 p.querySelector('[data-exp-action=logout]').addEventListener('click',()=>handle(p,async()=>{
  try{if(session)await api('/complete/auth/logout','POST',{});}finally{session=null;catalog=null;for(const panel of panels){panel.querySelector('[data-exp-output]').textContent='';render(panel);}}
 }));
 p.querySelector('[data-exp-action=refresh]').addEventListener('click',()=>handle(p,refresh));
}
