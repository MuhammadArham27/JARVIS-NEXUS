const base='http://127.0.0.1:8010/nexus/selftest';
const $=id=>document.getElementById(id);
let timer=null,busy=false;
async function request(path,body){
 const r=await fetch(base+path,{method:body===undefined?'GET':'POST',
  headers:{'Content-Type':'application/json'},
  body:body===undefined?undefined:JSON.stringify(body),
  signal:AbortSignal.timeout(10000),cache:'no-store'});
 if(!r.ok)throw Error(`HTTP ${r.status}. Check local security settings and unlock if required.`);
 return r.json();
}
async function refresh(){
 if(busy)return;
 busy=true;
 try{
  const s=await request('/report');
  $('nx-selftest-state').textContent=`${s.status} — ${s.stage}`;
  $('nx-selftest-report').textContent=JSON.stringify(s.report??s,null,2);
  const progress=$('nx-selftest-progress');
  progress.max=s.total_stages??1;progress.value=s.completed_stages??0;
  $('nx-selftest-run').disabled=Boolean(s.running);
  if(s.running&&!timer)timer=setInterval(refresh,2000);
  if(!s.running&&timer){clearInterval(timer);timer=null;}
 }catch(e){
  $('nx-selftest-state').textContent=`OFFLINE / UNAVAILABLE — ${e.message}`;
  if(timer){clearInterval(timer);timer=null;}
  $('nx-selftest-run').disabled=false;
 }finally{busy=false;}
}
$('nx-selftest-run')?.addEventListener('click',async()=>{
 if(!window.confirm('Run the isolated software diagnostics? No hardware or private files will be accessed. This may use CPU and disk resources.'))return;
 $('nx-selftest-run').disabled=true;
 try{await request('/run',{confirmed:true});await refresh();}
 catch(e){$('nx-selftest-state').textContent=e.message;$('nx-selftest-run').disabled=false;}
});
$('nx-selftest-refresh')?.addEventListener('click',refresh);
document.addEventListener('nexus-view-change',e=>{if(e.detail==='selftest')void refresh();});
