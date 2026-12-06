import { app, BrowserWindow, session, dialog, ipcMain, clipboard, shell, screen, Tray, Menu, nativeImage } from "electron";
import { fileURLToPath } from "node:url";
import path from "node:path";
import fs from "node:fs/promises";
import { spawn, execFile } from "node:child_process";
import http from "node:http";
import net from "node:net";

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);
let mainWindow=null;

/* JARVIS_STARTUP_GATE_V1 */

let packagedBackend=null;
let startupQuitting=false;

const BACKEND_PORT=8010;
const BACKEND_ORIGIN='http://127.0.0.1:8010';

const primaryInstance=
 !app.isPackaged || app.requestSingleInstanceLock();

if(!primaryInstance)app.exit(0);

const sleep=ms=>new Promise(resolve=>setTimeout(resolve,ms));

function checkPortAvailable(){
 return new Promise((resolve,reject)=>{
  const server=net.createServer();

  server.once('error',()=>{
   reject(Error(
    'Port 8010 is occupied. Close the conflicting service and retry.'
   ));
  });

  server.listen({
   host:'127.0.0.1',
   port:BACKEND_PORT,
   exclusive:true
  },()=>{
   server.close(error=>error?reject(error):resolve());
  });
 });
}

async function startPackagedBackend(){

 if(!app.isPackaged||startupQuitting)return null;

 if(packagedBackend &&
    packagedBackend.exitCode===null &&
    !packagedBackend.killed){
  return packagedBackend;
 }

 await checkPortAvailable();

 if(startupQuitting)return null;

 const exe=path.join(
  process.resourcesPath,
  'backend',
  'JarvisBackend',
  'JarvisBackend.exe'
 );

 await fs.access(exe);

 if(startupQuitting)return null;

 const child=spawn(exe,[],{
  cwd:path.dirname(exe),
  windowsHide:true,
  stdio:'ignore',
  env:{
   ...process.env,
   JARVIS_PRO_STRICT_AUTH:'1',
   JARVIS_ALLOW_DESKTOP_ACTIONS:'0'
  }
 });

 packagedBackend=child;

 child.on('error',error=>{
  console.error('JARVIS backend launch failed:',error.message);
  if(packagedBackend===child&&!child.pid){
   packagedBackend=null;
  }
 });

 child.on('exit',()=>{
  if(packagedBackend===child)packagedBackend=null;
 });

 return child;
}

/* JARVIS_BACKEND_RECOVERY_V2 */

function backendHasExited(child){
 return !child ||
        !child.pid ||
        child.exitCode!==null ||
        child.signalCode!=null;
}

async function stopFailedBackend(child){

 if(backendHasExited(child))return;

 if(packagedBackend!==child){
  throw Error('Failed backend ownership could not be confirmed.');
 }

 await new Promise((resolve,reject)=>{

  let timer;
  let settled=false;

  function finish(error){

   if(settled)return;

   settled=true;

   clearTimeout(timer);

   child.removeListener('exit',onExit);
   child.removeListener('error',onError);

   if(error)reject(error);
   else resolve();
  }

  function onExit(){
   finish();
  }

  function onError(){
   finish(Error('Could not terminate the failed JARVIS backend.'));
  }

  child.once('exit',onExit);
  child.once('error',onError);

  timer=setTimeout(()=>{
   finish(Error(
    'Failed backend did not exit. Retry or exit JARVIS.'
   ));
  },10000);

  if(backendHasExited(child)){
   finish();
   return;
  }

  try{

   if(!child.killed && !child.kill()){

    if(backendHasExited(child))finish();
    else finish(Error(
     'Could not terminate the failed JARVIS backend.'
    ));
   }

  }catch{
   finish(Error(
    'Could not terminate the failed JARVIS backend.'
   ));
  }
 });

 if(!backendHasExited(child)){
  throw Error('Backend termination could not be confirmed.');
 }

 if(packagedBackend===child){
  packagedBackend=null;
 }

 console.log('Failed JARVIS backend termination: PASS');
}

function localProbe(route,timeout=2500){

 return new Promise((resolve,reject)=>{

  const request=http.get({
   hostname:'127.0.0.1',
   port:BACKEND_PORT,
   path:route,
   agent:false,
   headers:{Accept:'application/json'}
  },response=>{

   if(response.statusCode!==200){
    response.resume();
    reject(Error('Backend returned HTTP '+response.statusCode));
    return;
   }

   const parts=[];
   let size=0;

   response.on('data',chunk=>{

    size+=chunk.length;

    if(size>4*1024*1024){
     request.destroy(Error('Response size exceeded'));
     return;
    }

    parts.push(chunk);
   });

   response.on('end',()=>{
    resolve(Buffer.concat(parts).toString('utf8'));
   });

   response.on('error',reject);
   response.on('aborted',()=>{
    reject(Error('Backend response aborted'));
   });
  });

  const timer=setTimeout(()=>{
   request.destroy(Error('Backend probe timeout'));
  },timeout);

  request.on('error',reject);
  request.on('close',()=>clearTimeout(timer));
 });
}

function verifyPortOwner(child){

 return new Promise((resolve,reject)=>{

  const powershell=path.join(
   process.env.SystemRoot||'C:\\Windows',
   'System32',
   'WindowsPowerShell',
   'v1.0',
   'powershell.exe'
  );

  const command=
   '$c=@(Get-NetTCPConnection -LocalPort 8010 -State Listen -ErrorAction Stop);'+
   'if($c.Count -ne 1 -or $c[0].LocalAddress -ne "127.0.0.1"){exit 3};'+
   '[Console]::WriteLine($c[0].OwningProcess)';

  execFile(
   powershell,
   ['-NoProfile','-NonInteractive','-Command',command],
   {windowsHide:true,timeout:12000},
   (error,stdout)=>{

    if(error){
     reject(Error('Could not verify backend port ownership.'));
     return;
    }

    if(Number(stdout.trim())!==child.pid){
     reject(Error('Port 8010 belongs to an unexpected process.'));
     return;
    }

    resolve();
   }
  );
 });
}

async function waitForBackend(child,win){

 if(!child)throw Error('Backend process unavailable.');

 const deadline=Date.now()+90000;

 while(Date.now()<deadline){

  if(startupQuitting||win.isDestroyed()){
   throw Error('Startup cancelled.');
  }

  if(packagedBackend!==child||
     child.exitCode!==null||
     child.killed){
   throw Error('JARVIS backend exited during startup.');
  }

  try{
   await localProbe('/health');
  }catch{
   await sleep(500);
   continue;
  }

  await verifyPortOwner(child);

  const schema=JSON.parse(
   await localProbe('/openapi.json',10000)
  );

  if(schema.info?.title!=='JARVIS AI'){
   throw Error('Unexpected API identity on port 8010.');
  }

  await localProbe('/nexus/complete/auth/status',5000);

  if(packagedBackend!==child||child.exitCode!==null){
   throw Error('Backend exited before HUD initialization.');
  }

  console.log('JARVIS backend readiness: PASS');
  return;
 }

 throw Error('JARVIS backend startup timed out.');
}

const startupHTML=`
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta http-equiv="Content-Security-Policy"
 content="default-src 'none'; style-src 'unsafe-inline'">
<title>JARVIS initialization</title>
<style>
body{
 margin:0;background:#050b15;color:#d2f4ff;
 font-family:system-ui;min-height:100vh;
 display:grid;place-items:center;text-align:center;
}
main{width:min(520px,85vw)}
h1{color:#67e8f9;letter-spacing:5px}
.core{
 width:128px;height:128px;
 margin:0 auto 36px;border-radius:50%;
 border:3px solid #164e63;
 border-top-color:#67e8f9;
 box-shadow:0 0 45px #0891b255;
 animation:spin 2s linear infinite;
}
@keyframes spin{to{transform:rotate(360deg)}}
@media(prefers-reduced-motion:reduce){.core{animation:none}}
p{color:#91bacb}
small{color:#67e8f9;letter-spacing:2px}
progress{width:80%;accent-color:#22d3ee}
</style>
</head>
<body>
<main>
<div class="core" aria-hidden="true"></div>
<h1>J.A.R.V.I.S. NEXUS</h1>
<small>SYSTEM INITIALIZATION</small>
<p>Establishing secure local backend connection...</p>
<progress aria-label="Initializing backend"></progress>
<p>Verifying backend identity and loading the HUD.</p>
<small>LOCAL CORE - PORT 8010</small>
</main>
</body>
</html>`;

async function loadPackagedHud(win){

 let failedBackend=null;

 while(!startupQuitting&&!win.isDestroyed()){

  let child=null;
  let backendReady=false;

  try{

   if(failedBackend){

    await stopFailedBackend(failedBackend);

    failedBackend=null;
   }

   await win.loadURL(
    'data:text/html;charset=utf-8,'+
    encodeURIComponent(startupHTML)
   );

   child=await startPackagedBackend();

   await waitForBackend(child,win);

   backendReady=true;

   if(startupQuitting||win.isDestroyed())return;

   let navigationTimer;

   try{
    await Promise.race([
     win.loadURL(BACKEND_ORIGIN+'/ui/'),
     new Promise((_,reject)=>{
      navigationTimer=setTimeout(()=>{
       reject(Error('HUD loading timed out.'));
      },20000);
     })
    ]);
   }finally{
    clearTimeout(navigationTimer);
   }

   console.log('JARVIS HUD loaded after backend readiness.');
   return;

  }catch(error){

   if(startupQuitting||win.isDestroyed())return;

   if(child&&!backendReady){
    failedBackend=child;
   }

   win.webContents.stop();

   const result=await dialog.showMessageBox(win,{
    type:'error',
    title:'JARVIS startup recovery',
    message:'JARVIS could not initialize.',
    detail:String(error.message).slice(0,500),
    buttons:['Retry','Exit JARVIS'],
    defaultId:0,
    cancelId:1,
    noLink:true
   });

   if(result.response!==0){
    eclipseQuitting=true;
    app.quit();
    return;
   }
  }
 }
}

app.on('before-quit',()=>{

 startupQuitting=true;
 eclipseQuitting=true;

 const child=packagedBackend;

 if(child&&child.exitCode===null&&!child.killed){
  child.kill();
 }
});

let overlayWindow=null;
let annotationWindow=null;
let eclipseTray=null;
let eclipseTrayEnabled=false;
let eclipseQuitting=false;

function securePrefs(){return {preload:path.join(__dirname,'preload.cjs'),contextIsolation:true,nodeIntegration:false,sandbox:true};}
function createWindow(){
  mainWindow=new BrowserWindow({
    width:1360,height:860,minWidth:960,minHeight:620,
    title:'J.A.R.V.I.S. NEXUS',backgroundColor:'#050b15',icon:path.join(__dirname,'jarvis-icon.ico'),
    webPreferences:securePrefs()
  });

  mainWindow.on('close',e=>{if(eclipseTrayEnabled&&!eclipseQuitting){e.preventDefault();mainWindow.hide();}});
  mainWindow.on('closed',()=>{mainWindow=null;if(overlayWindow&&!overlayWindow.isDestroyed())overlayWindow.close();if(annotationWindow&&!annotationWindow.isDestroyed())annotationWindow.close();});
  mainWindow.webContents.setWindowOpenHandler(()=>({action:'deny'}));

  if(app.isPackaged){
   void loadPackagedHud(mainWindow);
  }else{
   mainWindow.loadURL('http://127.0.0.1:5173');
  }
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
  if(!primaryInstance)return;

  app.on('second-instance',()=>{
   if(!mainWindow||mainWindow.isDestroyed())createWindow();
   if(mainWindow.isMinimized())mainWindow.restore();
   mainWindow.show();
   mainWindow.focus();
  });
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
