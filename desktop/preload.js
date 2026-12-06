import { contextBridge, ipcRenderer } from 'electron';
contextBridge.exposeInMainWorld('jarvisDesktop',{
  platform:process.platform,
  pickFile:()=>ipcRenderer.invoke('jarvis:choose-document'),
  readClipboard:()=>ipcRenderer.invoke('jarvis:clipboard:read'),
  toggleOverlay:()=>ipcRenderer.invoke('jarvis:overlay:toggle'),
  closeOverlay:()=>ipcRenderer.invoke('jarvis:overlay:close'),
  focusChat:()=>ipcRenderer.invoke('jarvis:overlay:focus'),
  sendOverlayPrompt:text=>ipcRenderer.invoke('jarvis:overlay:prompt',String(text||'').slice(0,1800)),
  onOverlayPrompt:callback=>ipcRenderer.on('jarvis:overlay:prompt',(_event,text)=>callback(String(text||''))),
  onOverlayChat:callback=>ipcRenderer.on('jarvis:overlay:chat',()=>callback()),
});
