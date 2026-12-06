const api=window.jarvisDesktop;
document.querySelector('#close').addEventListener('click',()=>api?.closeOverlay());
document.querySelector('#open').addEventListener('click',()=>api?.focusChat());
const input=document.querySelector('#prompt');
function send(){const text=input.value.trim();if(text){api?.sendOverlayPrompt(text);input.value='';}}
document.querySelector('#send').addEventListener('click',send);
input.addEventListener('keydown',event=>{if(event.key==='Enter')send();});
