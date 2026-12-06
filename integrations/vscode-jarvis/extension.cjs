const vscode = require('vscode');
const http = require('node:http');
const {URL} = require('node:url');
function endpoint(){
  const raw=vscode.workspace.getConfiguration('jarvisTitan').get('endpoint','http://127.0.0.1:8000');
  const u=new URL(raw);
  if(u.protocol!=='http:'||!['127.0.0.1','localhost'].includes(u.hostname)||!['8000','8001'].includes(u.port))throw Error('Only loopback JARVIS on port 8000 or 8001 is supported.');
  return u;
}
function call(path,payload,timeoutMs=9000){
  return new Promise((resolve,reject)=>{
    const origin=endpoint();const body=payload?Buffer.from(JSON.stringify(payload)):null;
    const request=http.request({hostname:'127.0.0.1',port:origin.port,path,method:body?'POST':'GET',headers:body?{'Content-Type':'application/json','Content-Length':body.length}:{},timeout:timeoutMs},res=>{
      let response='';res.on('data',x=>{response+=x.toString('utf8');if(response.length>500000)request.destroy(Error('Response too large'));});
      res.on('end',()=>{try{const result=JSON.parse(response);if(res.statusCode>=400)reject(Error(String(result.detail||'HTTP '+res.statusCode)));else resolve(result);}catch(e){reject(e);}});
    });request.on('error',reject);request.on('timeout',()=>request.destroy(Error('JARVIS request timed out')));if(body)request.write(body);request.end();
  });
}
function activate(context){
  const channel=vscode.window.createOutputChannel('JARVIS TITAN');context.subscriptions.push(channel);
  context.subscriptions.push(vscode.commands.registerCommand('jarvisTitan.health',async()=>{
    try{const data=await call('/nexus/titan/status');vscode.window.showInformationMessage('JARVIS TITAN '+data.version+' — '+(data.safe_mode?'SAFE MODE':'READY'));}
    catch(error){vscode.window.showErrorMessage('JARVIS: '+error.message);}
  }));
  // NEBULA live pair-programming: no silent changes. Local Ollama supplies a
  // proposal, VS Code shows the diff, and the user must explicitly approve applying.
  context.subscriptions.push(vscode.commands.registerCommand('jarvisTitan.suggestPatch',async()=>{
    const editor=vscode.window.activeTextEditor;
    if(!editor || editor.document.uri.scheme!=='file')return vscode.window.showWarningMessage('Open a local file first.');
    if(editor.document.isDirty)return vscode.window.showWarningMessage('Save the file before requesting a code patch.');
    const instructions=await vscode.window.showInputBox({prompt:'Describe the changes JARVIS should propose (local Ollama)',placeHolder:'Improve error handling without changing behavior',validateInput:x=>x.length>1800?'Keep under 1800 characters':null});
    if(!instructions?.trim())return;
    const allow=await vscode.window.showWarningMessage('Send this authorized source file to your configured local JARVIS Ollama model for a code-change PREVIEW?','Preview change','Cancel');
    if(allow!=='Preview change')return;
    try{
      const preview=await call('/nexus/cosmos/pair/suggest',{path:editor.document.uri.fsPath,instructions},85000);
      channel.clear();channel.appendLine('Proposed code changes (not applied):');channel.appendLine(preview.diff||'No diff');channel.show(true);
      if(preview.truncated){vscode.window.showWarningMessage('JARVIS diff truncated; review in JARVIS COSMOS before applying.');return;}
      const decision=await vscode.window.showWarningMessage('Review the JARVIS diff in the output panel. Apply these proposed changes to your local file? An automatic backup will be kept.','Apply reviewed patch','Cancel');
      if(decision!=='Apply reviewed patch')return;
      const applied=await call('/nexus/cosmos/pair/apply',{token:preview.token,confirmed:true},16000);
      await editor.document.save();
      const refreshed=await vscode.workspace.openTextDocument(editor.document.uri);await vscode.window.showTextDocument(refreshed);
      vscode.window.showInformationMessage('JARVIS applied reviewed patch. Rollback receipt: '+applied.receipt);
      channel.appendLine('Rollback receipt: '+applied.receipt);
    }catch(error){vscode.window.showErrorMessage('JARVIS code review: '+error.message);}
  }));
  for(const [name,url] of [['inspect','/nexus/titan/security/injection-scan'],['summarize','/nexus/titan/context/compress']]){
    context.subscriptions.push(vscode.commands.registerCommand('jarvisTitan.'+name,async()=>{
      const editor=vscode.window.activeTextEditor;if(!editor)return vscode.window.showWarningMessage('Open a text file first.');
      const selection=editor.document.getText(editor.selection)||editor.document.getText();
      if(selection.length>30000)return vscode.window.showWarningMessage('Select at most 30,000 characters.');
      const choice=await vscode.window.showInformationMessage(`Send ${selection.length} characters to local JARVIS for ${name}?`,'Continue');if(choice!=='Continue')return;
      try{const result=await call(url,{text:selection});channel.clear();channel.appendLine(JSON.stringify(result,null,2));channel.show(true);}
      catch(error){vscode.window.showErrorMessage('JARVIS: '+error.message);}
    }));
  }
}
module.exports={activate,deactivate(){}};
