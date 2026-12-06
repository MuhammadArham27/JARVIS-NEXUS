/* INFINITY CORE Faculty Showcase: read-only searchable inventory and rehearsal mode.
   Labels come from release matrices, not inferred from the ability to navigate. */
const SC=document.getElementById.bind(document);
let scCatalog=[],scFiltered=[],scVisible=45;
let scRehearsed=new Set();
const SC_STATES={'local-tested':'Local test covered','requires-setup':'Requires setup','limited':'Limited/partial','visual':'Visual interface','documented':'Documented — verify','not-ready':'Not ready'};
function scNode(tag,cls,text){const el=document.createElement(tag);if(cls)el.className=cls;if(text!==undefined)el.textContent=String(text);return el}
function scMove(view){const link=document.querySelector(`[data-view-link="${view}"]`);if(link)link.click()}
function scCount(){
 SC('scCount').textContent=String(scCatalog.length);
 SC('scVersions').textContent=String(new Set(scCatalog.map(x=>x.version)).size);
 SC('scVerified').textContent=String(scCatalog.filter(x=>x.status==='local-tested').length);
 SC('scAwaiting').textContent=String(scCatalog.filter(x=>x.status!=='local-tested').length);
}
function scFilter(){
 const q=SC('scSearch').value.trim().toLowerCase(),v=SC('scVersion').value,s=SC('scStatus').value;
 scFiltered=scCatalog.filter(item=>(!v||item.version===v)&&(!s||item.status===s)&&(!q||[item.name,item.summary,item.technical_note,item.category,item.version].join(' ').toLowerCase().includes(q)));
 scVisible=45;scRender();
}
function scRender(){
 const wrap=SC('scList');wrap.replaceChildren();
 for(const feature of scFiltered.slice(0,scVisible)){
  const card=scNode('article','sc-feature');
  const body=scNode('div');body.append(scNode('h4','',`${feature.name}`),scNode('p','',feature.summary||'See documentation for details.'),scNode('small','',`${feature.version.toUpperCase()} • ${feature.release} • ${feature.category}`));
  const side=scNode('div');side.append(scNode('div','sc-status',SC_STATES[feature.status]||feature.status));side.firstChild.dataset.status=feature.status;
  const more=scNode('button','sc-btn','Details');more.type='button';more.style.marginTop='7px';more.addEventListener('click',()=>scDetail(feature));
  side.append(more);card.append(body,side);wrap.append(card);
 }
 SC('scShown').textContent=`Showing ${Math.min(scVisible,scFiltered.length)} of ${scFiltered.length} entries`;
 SC('scMore').hidden=scVisible>=scFiltered.length;
}
function scDetail(feature){
 const full=`${feature.name} (${feature.version.toUpperCase()})\n\nSummary: ${feature.summary||'Not stated'}\n\nImplementation notes: ${feature.technical_note||'Earlier release; consult source and verify locally.'}\n\nDocumentation: ${feature.matrix}\nStatus: ${SC_STATES[feature.status]||feature.status}\n\nThese labels do not prove real hardware or provider integrations work on this PC.`;
 SC('scDetails').textContent=full;
 SC('scOpenModule').disabled=false;SC('scOpenModule').onclick=()=>scMove(feature.view);
 SC('scDetails').closest('.sc-panel').scrollIntoView({behavior:'smooth',block:'nearest'});
}
function scCSV(){
 const rows=[['Version','Feature','Category','Status','Summary','Implementation notes'],...scFiltered.map(x=>[x.version,x.name,x.category,SC_STATES[x.status],x.summary,x.technical_note])];
 const safe=v=>{let t=String(v??'');if(/^[\s]*[=+\-@]/.test(t))t="'"+t;return '"'+t.replace(/"/g,'""')+'"';};
 const blob=new Blob([rows.map(row=>row.map(safe).join(',')).join('\r\n')],{type:'text/csv;charset=utf-8'});
 const link=document.createElement('a');const url=URL.createObjectURL(blob);link.href=url;link.download='JARVIS_FEATURE_CATALOG.csv';document.body.append(link);link.click();link.remove();setTimeout(()=>URL.revokeObjectURL(url),3000);
}
async function scHealth(){
 const holder=SC('scReadiness');holder.replaceChildren(scNode('p','', 'Checking local runtime without accessing your camera, microphone, or connected devices...'));
 try{
  const ctl=new AbortController();const timeout=setTimeout(()=>ctl.abort(),5000);
  let data;
  try{const r=await fetch('http://127.0.0.1:8010/nexus/showcase/readiness',{signal:ctl.signal});if(!r.ok)throw Error(`HTTP ${r.status}`);data=await r.json()}
  finally{clearTimeout(timeout)}
  holder.replaceChildren();
  Object.entries(data.checks).forEach(([name,item])=>{
    const line=scNode('div','sc-readyline');const title=scNode('span','',name.replaceAll('_',' ').toUpperCase());title.title=item.detail;
    const state=scNode('em','',item.status);state.dataset.status=item.status;line.append(title,state);holder.append(line)
  });
  SC('scCheckStatus').textContent='Live local dependency scan completed. Detected ≠ fully working.';
 }catch(e){holder.replaceChildren(scNode('p','',`Backend unavailable or check timed out. Start JARVIS Python backend and retry. ${e.message}`));SC('scCheckStatus').textContent='Backend readiness could not be verified.';}
}
const SC_DEMOS=[
 ['Open futuristic command center','dashboard'],
 ['Inspect local AI chat','chat'],
 ['Show memory management','memory'],
 ['Open document and code tools','intelligence'],
 ['Show planning and milestones','infinity-missions'],
 ['Show restricted desktop automation','automation'],
 ['Open vision tools','vision'],
 ['Review privacy and permissions','infinity-guardian'],
 ['Inspect AI model and integration status','omega'],
 ['Return to complete feature catalog','showcase']
];
function scInitDemo(){
 const target=SC('scDemo');target.replaceChildren();
 SC_DEMOS.forEach(([title,view],i)=>{
  const row=scNode('li'),input=document.createElement('input');input.type='checkbox';input.setAttribute('aria-label',`Rehearsed: ${title}`);input.checked=scRehearsed.has(i);input.addEventListener('change',()=>{if(input.checked)scRehearsed.add(i);else scRehearsed.delete(i);scDemoCount()});
  const label=scNode('label','',`${i+1}. ${title}`),open=scNode('button','','Open');open.type='button';open.addEventListener('click',()=>scMove(view));row.append(input,label,open);target.append(row);
 });scDemoCount();
}
function scDemoCount(){SC('scDemoCount').textContent=`${scRehearsed.size}/${SC_DEMOS.length} demo steps rehearsed (not a hardware verification)`}
async function scLoad(){
 try{
  const r=await fetch('/feature-catalog.json');if(!r.ok)throw Error('Missing feature catalog JSON');const data=await r.json();scCatalog=data.features;
  const versions=[...new Set(scCatalog.map(item=>item.version))];versions.forEach(v=>{const opt=document.createElement('option');opt.value=v;opt.textContent=v.toUpperCase();SC('scVersion').append(opt)});
  SC('scCatalogNotice').textContent=data.scope;
  scCount();scFilter();
 }catch(e){SC('scList').textContent=`Catalog could not load: ${e.message}. Try starting through START_JARVIS.bat.`}
}
SC('scSearch').addEventListener('input',scFilter);SC('scVersion').addEventListener('change',scFilter);SC('scStatus').addEventListener('change',scFilter);
SC('scMore').addEventListener('click',()=>{scVisible+=50;scRender()});
SC('scDownloadCSV').addEventListener('click',scCSV);
SC('scHealthBtn').addEventListener('click',scHealth);
SC('scPresentation').addEventListener('click',()=>{const on=document.body.classList.toggle('sc-presentation');SC('scPresentation').textContent=on?'EXIT PRESENTATION MODE':'PRESENTATION MODE'});
document.querySelectorAll('[data-showcase-nav]').forEach(button=>button.addEventListener('click',()=>scMove(button.dataset.showcaseNav)));
SC('scResetDemo').addEventListener('click',()=>{scRehearsed=new Set();scInitDemo()});
SC('scOpenModule').disabled=true;
scInitDemo();scLoad();
