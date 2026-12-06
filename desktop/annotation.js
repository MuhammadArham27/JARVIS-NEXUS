/* Desktop-wide transparent drawings stay in memory and disappear when closed. */
const canvas=document.getElementById('draw'),ctx=canvas.getContext('2d');let active=false,last=null;
function size(){const old=ctx.getImageData(0,0,canvas.width||1,canvas.height||1);canvas.width=innerWidth*devicePixelRatio;canvas.height=innerHeight*devicePixelRatio;ctx.putImageData(old,0,0);ctx.lineCap='round';ctx.lineJoin='round';}
size();window.addEventListener('resize',size);
canvas.addEventListener('pointerdown',e=>{if(e.button!==0)return;active=true;last=[e.clientX*devicePixelRatio,e.clientY*devicePixelRatio];canvas.setPointerCapture(e.pointerId);});
canvas.addEventListener('pointermove',e=>{if(!active||!last)return;const next=[e.clientX*devicePixelRatio,e.clientY*devicePixelRatio];ctx.beginPath();ctx.strokeStyle=document.getElementById('ink').value;ctx.lineWidth=Number(document.getElementById('size').value)*devicePixelRatio;ctx.moveTo(...last);ctx.lineTo(...next);ctx.stroke();last=next;});
canvas.addEventListener('pointerup',()=>{active=false;last=null;});canvas.addEventListener('pointercancel',()=>{active=false;last=null;});
document.getElementById('clear').addEventListener('click',()=>ctx.clearRect(0,0,canvas.width,canvas.height));
function exit(){window.jarvisDesktop?.closeAnnotator?.();}
document.getElementById('exit').addEventListener('click',exit);window.addEventListener('keydown',e=>{if(e.key==='Escape')exit();});
