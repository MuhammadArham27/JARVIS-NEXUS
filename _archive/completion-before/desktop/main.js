import { app, BrowserWindow, session, dialog, ipcMain, clipboard, shell, screen, Tray, Menu, nativeImage } from "electron";
import { fileURLToPath } from "node:url";
import path from "node:path";
import fs from "node:fs/promises";
import { spawn } from "node:child_process";

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);
let mainWindow=null;
let packagedBackend=null;
function startPackagedBackend(){
 if(!app.isPackaged || packagedBackend)return;
 const exe=path.join(process.resourcesPath,"backend","JarvisBackend","JarvisBackend.exe");
 packagedBackend=spawn(exe,[],{cwd:path.dirname(exe),windowsHide:true,stdio:"ignore",
   env:{...process.env,JARVIS_PRO_STRICT_AUTH:"1",JARVIS_ALLOW_DESKTOP_ACTIONS:"0"}});
 packagedBackend.on("error",error=>{console.error("JARVIS backend start failed",error.message);});
 packagedBackend.on("exit",()=>{packagedBackend=null;});
}
app.on("before-quit",()=>{if(packagedBackend){packagedBackend.kill();packagedBackend=null;}});
let overlayWindow=null;
let annotationWindow=null;
let eclipseTray=null;
let eclipseTrayEnabled=false;
let eclipseQuitting=false;

function securePrefs(){return {preload:path.join(__dirname,'preload.cjs'),contextIsolation:true,nodeIntegration:false,sandbox:true};}
function createWindow(){
  mainWindow=new BrowserWindow({
    width:1360,height:860,minWidth:960,minHeight:620,
    title:'J.A.R.V.I.S. — TEST-READY v19.0',backgroundColor:'#050b15',
    webPreferences:securePrefs()
  });
  mainWindow.loadURL(app.isPackaged?'http://127.0.0.1:8000/ui/':'http://127.0.0.1:5173');
  mainWindow.on('close',e=>{if(eclipseTrayEnabled&&!eclipseQuitting){e.preventDefault();mainWindow.hide();}});
  mainWindow.on('closed',()=>{mainWindow=null;if(overlayWindow&&!overlayWindow.isDestroyed())overlayWindow.close();if(annotationWindow&&!annotationWindow.isDestroyed())annotationWindow.close();});
  mainWindow.webContents.setWindowOpenHandler(()=>({action:'deny'}));
}
function toggleOverlay(){
  if(overlayWindow&&!overlayWindow.isDestroyed()){
    overlayWindow.close();overlayWindow=null;return false;
  }
  overlayWindow=new BrowserWindow({
    width:395,height:235,minWidth:395,minHeight:235,maxWidth:395,maxHeight:235,
    transparent:true,frame:false,resizable:false,alwaysOnTop:true,
    skipTaskbar:true,show:false,backgroundColor:'#00000000',title:'JARVIS Floating HUD',
    webPreferences:securePrefs()
  });
  overlayWindow.setAlwaysOnTop(true,'floating');
  overlayWindow.loadFile(path.join(__dirname,'overlay.html'));
  overlayWindow.once('ready-to-show',()=>{if(overlayWindow&&!overlayWindow.isDestroyed())overlayWindow.show();});
  overlayWindow.on('closed',()=>{overlayWindow=null;});
  return true;
}

function launchAnnotator(){
  if(annotationWindow&&!annotationWindow.isDestroyed()){annotationWindow.focus();return {ok:true,opened:false,note:'Annotation already active.'};}
  const bounds=screen.getPrimaryDisplay().bounds;
  annotationWindow=new BrowserWindow({x:bounds.x,y:bounds.y,width:bounds.width,height:bounds.height,
    frame:false,transparent:true,alwaysOnTop:true,skipTaskbar:true,backgroundColor:'#00000000',
    title:'JARVIS Quantum Annotation',webPreferences:securePrefs()});
  annotationWindow.setAlwaysOnTop(true,'screen-saver');
  annotationWindow.loadFile(path.join(__dirname,'annotate.html'));
  annotationWindow.on('closed',()=>annotationWindow=null);
  return {ok:true,opened:true,note:'Draw annotations; press Escape or EXIT OVERLAY when finished. No screen capture.'};
}
function layoutJarvisWindows(){
  if(!mainWindow||mainWindow.isDestroyed())return {ok:false,error:'Main window unavailable'};
  const bounds=screen.getPrimaryDisplay().workArea;
  const available=Math.max(960,Math.floor(bounds.width*.73));
  mainWindow.setBounds({x:bounds.x,y:bounds.y,width:Math.min(available,bounds.width),height:bounds.height});
  mainWindow.show();
  if(overlayWindow&&!overlayWindow.isDestroyed())overlayWindow.setPosition(bounds.x+bounds.width-395,bounds.y+20);
  return {ok:true,note:'Arranged only JARVIS Electron windows. Other applications are untouched.'};
}

const cosmosViews = new Set(['v19','pro','complete','stable','showcase','infinity-core','infinity-missions','infinity-workspace','infinity-devices','infinity-guardian','nebula','nebula-missions','nebula-tools','nebula-connect','nebula-guard','horizon','horizon-studio','horizon-devices','horizon-archive','horizon-lab','titan','titan-mind','titan-engineering','titan-devices','titan-guardian','prime','prime-brain','prime-engineering','prime-guardian','dashboard','cosmos','cosmos-workshop','cosmos-agents','cosmos-trust','chat','forge','quantum-lab','quantum-guard']);
// Retain the existing session file so COSMOS v8 preferences survive upgrading.
function cosmosSessionFile(){return path.join(app.getPath('userData'),'cosmos-session-v8.json');}
async function cosmosSessionRead(){
  try{const data=JSON.parse(await fs.readFile(cosmosSessionFile(),'utf8'));
    return {view:cosmosViews.has(data.view)?data.view:'titan',bounds:data.bounds};
  }catch{return {view:'v19'};}
}
async function cosmosSessionWrite(event,request){
  if(!mainWindow||mainWindow.isDestroyed()||event.sender!==mainWindow.webContents)throw Error('Only the main desktop window may save sessions.');
  const view=cosmosViews.has(request?.view)?request.view:'cosmos';
  const b=mainWindow.getNormalBounds();
  const bounds={x:b.x,y:b.y,width:b.width,height:b.height};
  await fs.writeFile(cosmosSessionFile(),JSON.stringify({version:10,view,bounds}),'utf8');
  return {ok:true,view,bounds,notice:'Saved only this JARVIS window and current view. Other apps unaffected.'};
}
function primeFullScreen(event){
  if(!mainWindow || mainWindow.isDestroyed() || event.sender!==mainWindow.webContents) throw Error('Only the main JARVIS window may change fullscreen.');
  const active=!mainWindow.isFullScreen();mainWindow.setFullScreen(active);
  return {ok:true,full_screen:active,note:'Only the JARVIS main window is affected.'};
}
function primeMonitorLayout(event){
  if(!mainWindow || mainWindow.isDestroyed() || event.sender!==mainWindow.webContents) throw Error('Only the main JARVIS window may change display.');
  const monitors=screen.getAllDisplays();
  if(monitors.length<2) return {ok:true,displays:1,notice:'Only one monitor available; window not moved.'};
  const current=screen.getDisplayMatching(mainWindow.getBounds());
  const idx=monitors.findIndex(item=>item.id===current.id);
  const next=monitors[(idx+1)%monitors.length].workArea;
  mainWindow.setFullScreen(false);
  mainWindow.setBounds({x:next.x+30,y:next.y+30,width:Math.min(next.width-60,1300),height:Math.min(next.height-60,840)});
  mainWindow.focus();
  return {ok:true,displays:monitors.length,notice:'Moved JARVIS only. Other application windows untouched.'};
}
function createEclipseTray(){
  if(eclipseTray)return;
  const icon=nativeImage.createFromPath(path.join(__dirname,'eclipse-tray.png'));
  eclipseTray=new Tray(icon.resize({width:18,height:18}));
  eclipseTray.setToolTip('JARVIS ECLIPSE — local desktop assistant');
  const show=()=>{if(!mainWindow||mainWindow.isDestroyed())createWindow();mainWindow.show();mainWindow.focus();};
  eclipseTray.on('double-click',show);
  eclipseTray.setContextMenu(Menu.buildFromTemplate([
    {label:'Open JARVIS ECLIPSE',click:show},
    {label:'Keep in tray on window close',type:'checkbox',checked:eclipseTrayEnabled,click:menu=>{eclipseTrayEnabled=menu.checked;}},
    {type:'separator'},
    {label:'Quit JARVIS desktop',click:()=>{eclipseQuitting=true;app.quit();}}
  ]));
}
app.whenReady().then(()=>{
  startPackagedBackend();
  createEclipseTray();
  ipcMain.handle('jarvis:eclipse:tray',event=>{
    if(!mainWindow||event.sender!==mainWindow.webContents)throw Error('Only JARVIS main window can set tray preference.');
    eclipseTrayEnabled=!eclipseTrayEnabled;
    createEclipseTray();
    eclipseTray.setContextMenu(Menu.buildFromTemplate([
      {label:'Open JARVIS',click:()=>{mainWindow?.show();mainWindow?.focus();}},
      {label:'Keep in tray on window close',type:'checkbox',checked:eclipseTrayEnabled,click:menu=>{eclipseTrayEnabled=menu.checked;}},
      {type:'separator'},{label:'Quit JARVIS desktop',click:()=>{eclipseQuitting=true;app.quit();}}
    ]));
    return {enabled:eclipseTrayEnabled,notice:'Changes only how Electron closes; Python background processes are managed by the launch scripts.'};
  });
  ipcMain.handle('jarvis:prime:fullscreen',primeFullScreen);
  ipcMain.handle('jarvis:prime:monitor-layout',primeMonitorLayout);
  ipcMain.handle('jarvis:cosmos:session:save',cosmosSessionWrite);
  ipcMain.handle('jarvis:cosmos:session:load',event=>{if(!mainWindow||event.sender!==mainWindow.webContents)throw Error('Main JARVIS window required.');return cosmosSessionRead();});
  ipcMain.handle('jarvis:choose-document',async()=>{
    const chosen=await dialog.showOpenDialog(mainWindow||undefined,{
      title:'Choose a document for local JARVIS analysis',properties:['openFile'],
      filters:[{name:'Source code, PDFs and documents',extensions:['pdf','docx','txt','md','py','js','ts','jsx','tsx','json','csv','html','css','java','c','cpp','log','sqlite','sqlite3','db']}]
    });
    return chosen.canceled?null:chosen.filePaths[0];
  });
  ipcMain.handle('jarvis:overlay:toggle',()=>toggleOverlay());
  ipcMain.handle('jarvis:quantum:annotate',event=>{
    if(event.sender!==mainWindow?.webContents)throw Error('Main JARVIS window required.');return launchAnnotator();
  });
  ipcMain.handle('jarvis:quantum:annotate-close',event=>{
    if(!annotationWindow||event.sender!==annotationWindow.webContents)return false;
    annotationWindow.close();return true;
  });
  ipcMain.handle('jarvis:quantum:layout',event=>{
    if(event.sender!==mainWindow?.webContents)throw Error('Main JARVIS window required.');return layoutJarvisWindows();
  });
  ipcMain.handle('jarvis:quantum:external',async(event,raw)=>{
    if(event.sender!==mainWindow?.webContents)throw Error('Main JARVIS window required.');
    const url=new URL(String(raw).slice(0,1200));
    if(url.protocol!=='https:'||url.username||url.password||!url.hostname||url.port&&url.port!=='443')throw Error('Only public HTTPS sites can be opened.');
    if(url.hostname.toLowerCase()==='localhost'||url.hostname.endsWith('.local'))throw Error('Local destinations not supported.');
    await shell.openExternal(url.toString());return true;
  });
  ipcMain.handle('jarvis:overlay:close',()=>{if(overlayWindow&&!overlayWindow.isDestroyed())overlayWindow.close();return true;});
  ipcMain.handle('jarvis:overlay:focus',()=>{if(!mainWindow||mainWindow.isDestroyed())return false;
    mainWindow.show();mainWindow.focus();mainWindow.webContents.send('jarvis:overlay:chat');return true;});
  ipcMain.handle('jarvis:overlay:prompt',(_event,text)=>{
    if(!mainWindow||mainWindow.isDestroyed())return false;
    const prompt=String(text||'').slice(0,1800).trim();if(!prompt)return false;
    mainWindow.show();mainWindow.focus();mainWindow.webContents.send('jarvis:overlay:prompt',prompt);return true;
  });
  ipcMain.handle('jarvis:clipboard:read',event=>{
    if(!mainWindow||mainWindow.isDestroyed()||event.sender!==mainWindow.webContents||!mainWindow.isFocused()){
      throw new Error('Focus the JARVIS main window and click Read Clipboard.');
    }
    return clipboard.readText().slice(0,10000);
  });
  session.defaultSession.setPermissionRequestHandler((contents,permission,callback)=>{
    // Camera and microphone permission still require a visible browser request.
    const trusted=contents.getURL().startsWith('http://127.0.0.1:5173/');
    callback(trusted&&permission==='media');
  });
  createWindow();
  app.on('activate',()=>{if(!mainWindow||mainWindow.isDestroyed())createWindow();});
});
app.on('window-all-closed',()=>{if(process.platform!=='darwin'&&!eclipseTrayEnabled)app.quit();});
