import {renderMemoryGraph} from './memory-graph.js';
// Local session is held in memory only. Never render model or document content as HTML.
const BASE='http://127.0.0.1:8010/nexus';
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
  target.append(button('EMERGENCY LOCKDOWN',()=>handle(p,async()=>{
   if(!confirm('Block new API actions, revoke expansion permissions and stop the phone bridge? Active operations might finish.'))return;
   output(p,await api('/expansion/lockdown','POST',{confirmed:true}));
   document.dispatchEvent(new Event('nexus-emergency-stop'));await refresh();
  })));
  target.append(button('UNLOCK APPLICATION',()=>handle(p,async()=>{
   if(!confirm('Allow API requests again? Revoked feature permissions stay disabled.'))return;
   output(p,await api('/expansion/unlock','POST',{confirmed:true}));await refresh();
  })));
  for(const value of [true,false])target.append(button(value?'ENABLE PRIVACY MODE':'DISABLE PRIVACY MODE',()=>handle(p,async()=>{
   if(!confirm('Change the conservative application privacy gate? Existing operations may finish.'))return;
   output(p,await api('/expansion/privacy','POST',{enabled:value,confirmed:true}));if(value)document.dispatchEvent(new Event('nexus-emergency-stop'));await refresh();
  })));
 }
 if(group==='COMMUNICATIONS'){
  const messaging=node('section');messaging.append(node('h3','Reviewed outbound messaging'));
  messaging.append(node('p','Optional official providers. A separate reviewed draft, local passphrase and confirmation are required; delivery is not guaranteed.'));
  messaging.append(button('ENABLE MESSAGING',()=>handle(p,async()=>{
   if(!confirm('Enable outbound messaging permission? Every send still needs review and reauthentication.'))return;
   await api('/expansion/features/outbound-message','POST',{enabled:true,permitted:true,confirmed:true});
   output(p,{enabled:true});
  })));
  messaging.append(button('DISABLE MESSAGING',()=>handle(p,async()=>{
   if(!confirm('Disable outbound messaging?'))return;
   await api('/expansion/features/outbound-message','POST',{enabled:false,permitted:false,confirmed:true});output(p,{enabled:false});
  })));
  const contactForm=node('form'), label=field(contactForm,'label'), address=field(contactForm,'destination');
  const provider=node('select');provider.setAttribute('aria-label','Message provider');
  for(const v of ['email','telegram','slack','sms','whatsapp']){const o=node('option',v);o.value=v;provider.append(o);}contactForm.append(provider);
  const add=node('button','APPROVE CONTACT');add.type='submit';contactForm.append(add);messaging.append(contactForm);
  contactForm.addEventListener('submit',e=>{e.preventDefault();void handle(p,async()=>{
   if(!confirm('Allowlist this exact contact and destination?'))return;
   output(p,await api('/messages/contacts','POST',{label:label.value,provider:provider.value,destination:address.value,confirmed:true}));contactForm.reset();
  });});
  const contacts=node('div');messaging.append(button('LIST APPROVED CONTACTS',()=>handle(p,async()=>{
   contacts.replaceChildren();const result=await api('/messages/contacts');
   for(const item of result.contacts){const line=node('div');line.append(node('p',`${item.label} • ${item.provider} • ${item.destination} • ID ${item.id}`));
    line.append(button('REVOKE',()=>handle(p,async()=>{if(confirm('Revoke this contact?')){await api('/messages/contacts/'+item.id,'DELETE',{confirmed:true});line.remove();}})));contacts.append(line);}
   if(!result.contacts.length)contacts.append(node('p','No approved contacts.'));
  })),contacts);
  const draftForm=node('form'),id=field(draftForm,'contact_id','Approved contact ID'),subject=field(draftForm,'subject'),body=field(draftForm,'text','Message body');
  body.maxLength=1600;const review=node('button','REVIEW MESSAGE');review.type='submit';draftForm.append(review);messaging.append(draftForm);
  const reviewBox=node('div');messaging.append(reviewBox);
  draftForm.addEventListener('submit',e=>{e.preventDefault();void handle(p,async()=>{
   if(!confirm('Prepare a preview only? Nothing will be sent yet.'))return;
   const result=await api('/messages/preview','POST',{contact_id:id.value,subject:subject.value,body:body.value,confirmed:true});
   reviewBox.replaceChildren(node('pre',JSON.stringify(result,null,2)));
   const sendForm=node('form'),password=field(sendForm,'passphrase','Re-enter local passphrase');password.type='password';password.autocomplete='current-password';password.maxLength=128;
   const send=node('button','CONFIRM AND SEND');send.type='submit';sendForm.append(send);reviewBox.append(sendForm);
   sendForm.addEventListener('submit',ev=>{ev.preventDefault();void handle(p,async()=>{
    if(!confirm('Send exactly the reviewed message to the approved destination?'))return;
    const passphrase=password.value;password.value='';send.disabled=true;
    try{output(p,await api('/messages/send','POST',{review_id:result.review_id,passphrase,confirmed:true}));}finally{reviewBox.replaceChildren();}
   });});
  });});
  target.append(messaging);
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
     if(['traits','applications','learning','library','decisions','contacts','questions','calendar','expenses','subscriptions','research','focus'].includes(f.id)){
      const editForm=node('form');const inputs={};
      for(const name of f.fields){inputs[name]=field(editForm,name);inputs[name].value=String(r[name]??'');}
      const apply=node('button','SAVE EDIT');apply.type='submit';editForm.append(apply);
      editForm.addEventListener('submit',e=>{e.preventDefault();void handle(p,async()=>{
       if(!confirm('Save the reviewed edit?'))return;
       const fields=Object.fromEntries(Object.entries(inputs).map(([key,input])=>[key,input.value]));
       output(p,await api('/expansion/records/'+f.id+'/'+r.id,'PUT',{fields,confirmed:true}));card.remove();
      });});card.append(editForm);
     }
     if(f.id==='temporal'&&!r.valid_to){
      const revision=node('form');const text=field(revision,'text','Replacement fact');const effective=field(revision,'effective_at','ISO date/time with offset');text.value=r.text;
      const save=node('button','REVISE FACT');save.type='submit';revision.append(save);
      revision.addEventListener('submit',e=>{e.preventDefault();void handle(p,async()=>{
       if(!confirm('Close the old fact and create a new revision?'))return;
       output(p,await api('/expansion/temporal/'+r.id+'/revise','POST',{text:text.value,effective_at:effective.value,confirmed:true}));card.remove();
      });});card.append(revision);
     }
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
   if(['index-file','retrieve-file'].includes(f.id))values.model=field(form,'model','Optional local embedding model (blank = lexical)');
   if(['transcribe-file','detect-image','image-question'].includes(f.id))values.model=field(form,'model','Installed local model name');
   if(f.id==='image-question')values.text=field(form,'text','Question about selected image');
   if(f.id==='question-grade')values.text.placeholder='{"id":"question-record-id","answer":"Your answer"}';
   if(f.id==='branch-compare')values.text.placeholder='["first-branch-id","second-branch-id"]';
   if(f.model){
    if(f.id==='council')values.models=field(form,'models','2–3 comma-separated installed local models');
    else values.model=field(form,'model','Installed Ollama model name');
   }
   const run=node('button','REVIEW & RUN');run.type='submit';form.append(run);
   form.addEventListener('submit',e=>{e.preventDefault();void handle(p,async()=>{
    if(!confirm(`Run ${f.label}? Selected content stays local to this application and the local model.`))return;
    const body={confirmed:true};for(const [k,v] of Object.entries(values))body[k]=k==='models'?v.value.split(',').map(x=>x.trim()).filter(Boolean):v.value;
    const result=await api('/expansion/tools/'+f.id,'POST',body);
    if(f.id==='memory-graph'){
     output(p,{nodes:result.nodes.length,edges:result.edges.length,note:result.note});
     detail.querySelector('[data-graph-result]')?.remove();
     const graph=node('div');graph.dataset.graphResult='';detail.append(graph);renderMemoryGraph(graph,result);
    }else if(f.id==='safe-website-preview'){
     output(p,result);detail.querySelector('[data-website-preview]')?.remove();
     const frame=node('iframe');frame.dataset.websitePreview='';frame.title='Inert local site preview';frame.setAttribute('sandbox','');
     frame.srcdoc=result.html;detail.append(frame);
    }else output(p,result);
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
