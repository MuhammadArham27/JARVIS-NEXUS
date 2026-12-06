const vscode=require('vscode');
let token=null;
async function request(path,body){
 const response=await fetch('http://127.0.0.1:8000/nexus'+path,{method:'POST',headers:{'Content-Type':'application/json',...(token?{'X-Jarvis-Session':token}:{})},body:JSON.stringify(body),signal:AbortSignal.timeout(65000)});
 if(!response.ok)throw Error(`Local JARVIS returned HTTP ${response.status}. Check feature permission or session.`);
 return response.json();
}
function activate(context){
 context.subscriptions.push(vscode.commands.registerCommand('jarvis.reviewSelection',async()=>{
  const editor=vscode.window.activeTextEditor;if(!editor||editor.selection.isEmpty){vscode.window.showInformationMessage('Select only the code you want reviewed.');return;}
  const text=editor.document.getText(editor.selection);
  if(text.length>16000){vscode.window.showErrorMessage('Select at most 16,000 characters.');return;}
  if(await vscode.window.showWarningMessage('Send the explicitly selected code to your local JARVIS model for a text-only review?','Review')!=='Review')return;
  const model=await vscode.window.showInputBox({prompt:'Installed local Ollama model name',ignoreFocusOut:true});if(!model)return;
  try{
   if(!token){const passphrase=await vscode.window.showInputBox({prompt:'Local JARVIS passphrase',password:true,ignoreFocusOut:true});if(!passphrase)return;
    token=(await request('/complete/auth/login',{passphrase})).token;
   }
   const result=await request('/expansion/tools/bug-review',{text,model,confirmed:true});
   const doc=await vscode.workspace.openTextDocument({language:'markdown',content:'# JARVIS local review\n\n'+String(result.draft??'No draft')+'\n\nUnverified model output. No source changes made.'});
   await vscode.window.showTextDocument(doc,{preview:true});
  }catch(e){token=null;vscode.window.showErrorMessage('JARVIS review unavailable. Check local setup and approved feature permission.');}
 }));
}
function deactivate(){token=null;}
module.exports={activate,deactivate};
