"""Opt-in limited LAN web bridge. The main API stays loopback-only.

Not suitable for public internet or hostile Wi-Fi: LAN HTTP is unencrypted.
No desktop tools are invoked by remote clients.
"""
from __future__ import annotations
import asyncio
import os
import ssl
from pathlib import Path
import json
import secrets
import socket
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlsplit

from backend.models import generate

_server = None
_thread = None
_token = None
_commands = []
_lock = threading.Lock()

PHONE_HTML = '''<!doctype html><html lang="en"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta charset="utf-8"><title>JARVIS / PHONE</title><style>
:root{color-scheme:dark}body{font:16px system-ui;background:#06111f;color:#d5f6ff;max-width:650px;margin:0 auto;padding:24px}
h1{color:#36cdfc;letter-spacing:3px}article{border:1px solid #174764;background:#102439;border-radius:16px;padding:17px;margin-top:18px}
textarea,input,button{display:block;width:100%;box-sizing:border-box;margin:13px 0;padding:14px;background:#081b2c;color:white;border:1px solid #2678a0;border-radius:10px;font:inherit}
button{background:#20aad2;color:#051521;font-weight:bold;cursor:pointer}#result{white-space:pre-wrap;line-height:1.65}
small{color:#8fa8b9}</style><h1>◈ J.A.R.V.I.S.</h1><p>Local pairing: use only on trusted Wi-Fi. HTTPS is optional but required for private backup relay; HTTP pairing is not encrypted.</p>
<article><strong>Ask JARVIS</strong><textarea id="ask" rows="3" placeholder="What is on my schedule?"></textarea><button id="send">ASK AI</button><div id="result"></div></article>
<article><strong>Request desktop action</strong><small>Commands are queued for approval on the desktop; nothing runs remotely.</small><input id="command" placeholder="Open Notepad"/><button id="queue">QUEUE REQUEST</button><div id="queued"></div><button id="review">VIEW PENDING REQUESTS</button><div id="pending"></div></article>
<article><strong>Secure Notification Feed</strong><small>Available only when this phone bridge is started with HTTPS. Requires active pairing and trusted certificate.</small><button id="notifications">VIEW JARVIS NOTIFICATIONS</button><div id="notificationsList"></div></article>
<article><strong>Share a note with desktop</strong><small>Sends a local note to Aegis Command. Requires active phone pairing.</small><input id="noteTitle" placeholder="Note title"/><textarea id="noteBody" rows="2" placeholder="Reminder or handoff note..."></textarea><button id="noteSend">SEND TO JARVIS DESKTOP</button><div id="noteStatus"></div></article>
<script>const token=new URL(location.href).searchParams.get('token')||'';async function send(path,data,target){target.textContent='Working...';try{const r=await fetch(path,{method:'POST',headers:{'Content-Type':'application/json','X-Jarvis-Token':token},body:JSON.stringify(data)});const j=await r.json();target.textContent=j.answer||j.message||JSON.stringify(j);}catch(e){target.textContent=e.message}}
document.querySelector('#send').onclick=()=>send('/ask',{message:document.querySelector('#ask').value},document.querySelector('#result'));
document.querySelector('#queue').onclick=()=>send('/request',{command:document.querySelector('#command').value},document.querySelector('#queued'));
document.querySelector('#noteSend').onclick=()=>send('/note',{title:document.querySelector('#noteTitle').value,body:document.querySelector('#noteBody').value},document.querySelector('#noteStatus'));
async function loadPending(){const root=document.querySelector('#pending');root.replaceChildren();try{const r=await fetch('/pending',{headers:{'X-Jarvis-Token':token}}),data=await r.json();for(const item of data.requests||[]){const card=document.createElement('article');const title=document.createElement('p');title.textContent=item.command+' — '+(item.remote_vote||'awaiting review');card.append(title);for(const vote of ['approved','denied']){const btn=document.createElement('button');btn.textContent=vote.toUpperCase()+' (INTENT ONLY)';btn.onclick=async()=>{await send('/vote',{id:item.id,vote},title);loadPending();};card.append(btn);}root.append(card);}if(!data.requests?.length)root.textContent='No pending requests.';}catch(e){root.textContent=e.message;}}
document.querySelector('#review').onclick=loadPending;
document.querySelector('#notifications').onclick=async()=>{const out=document.querySelector('#notificationsList');out.textContent='Checking...';try{const r=await fetch('/notifications',{headers:{'X-Jarvis-Token':token}}),j=await r.json();out.textContent=r.ok?(j.items||[]).map(x=>x.title+' — '+x.message).join('\\n')||'No notifications.':j.message||'Unavailable';}catch(e){out.textContent=e.message}};</script></html>'''


class Handler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        pass

    def _reply(self, code, payload, html=False):
        content = payload.encode('utf-8') if html else json.dumps(payload).encode('utf-8')
        self.send_response(code)
        self.send_header('Content-Type', 'text/html; charset=utf-8' if html else 'application/json')
        self.send_header('Cache-Control','no-store')
        self.send_header('X-Content-Type-Options','nosniff')
        self.send_header('Content-Security-Policy', "default-src 'self' 'unsafe-inline'; connect-src 'self'")
        self.send_header('Content-Length',str(len(content)))
        self.end_headers()
        self.wfile.write(content)

    def _valid(self):
        query = parse_qs(urlsplit(self.path).query)
        supplied = self.headers.get('X-Jarvis-Token','') or query.get('token',[''])[0]
        with _lock:
            active = _token
        return bool(active and secrets.compare_digest(supplied, active))

    def do_GET(self):
        if not self._valid():return self._reply(403, {'message':'Pair from your JARVIS desktop interface.'})
        if urlsplit(self.path).path == '/pending':
            return self._reply(200,requests())
        if urlsplit(self.path).path == '/notifications':
            # HTTPS-only: no private inbox text on unencrypted LAN HTTP.
            if not isinstance(self.connection,ssl.SSLSocket):
                return self._reply(403,{'message':'Notification feed requires HTTPS.'})
            from backend.nexus_complete import notifications
            return self._reply(200,notifications(20))
        if urlsplit(self.path).path == '/sync/bundle/pull':
            if not isinstance(self.connection,ssl.SSLSocket):
                return self._reply(403,{'message':'Encrypted backup transfer requires HTTPS.'})
            from backend.nexus_bundle_relay import pull
            query=parse_qs(urlsplit(self.path).query)
            try:
                after=int(query.get('after',['0'])[0]); device=query.get('device',[''])[0]
                return self._reply(200,pull(after,device))
            except ValueError as exc:return self._reply(400,{'message':str(exc)})
        if urlsplit(self.path).path == '/sync/pull':
            from backend.device_crypto import pull
            query=parse_qs(urlsplit(self.path).query)
            try:
                after=int(query.get('after',['0'])[0]); device=query.get('device',[''])[0][:32]
                return self._reply(200,pull(after,device))
            except ValueError as exc:
                return self._reply(400,{'message':str(exc)})
        if urlsplit(self.path).path == '/':return self._reply(200, PHONE_HTML, True)
        return self._reply(404,{'message':'Not found'})

    def do_POST(self):
        if not self._valid(): return self._reply(403,{'message':'Unauthorized'})
        if self.headers.get('Content-Type','').split(';')[0].strip()!='application/json':
            return self._reply(415,{'message':'JSON required'})
        try:
            length = int(self.headers.get('Content-Length','0'))
            bundle_route=urlsplit(self.path).path=='/sync/bundle/push'
            if length<1 or length>(14_000_512 if bundle_route else 8192):
                return self._reply(413,{'message':'Request too large'})
            if bundle_route and not isinstance(self.connection,ssl.SSLSocket):
                return self._reply(403,{'message':'Encrypted backup transfer requires HTTPS.'})
            body = json.loads(self.rfile.read(length))
            if bundle_route:
                from backend.nexus_bundle_relay import publish
                try:return self._reply(200,publish(body.get('device'),body.get('bundle'),body.get('sha256')))
                except (ValueError,TypeError) as exc:return self._reply(400,{'message':str(exc)})
            if self.path=='/sync/push':
                from backend.device_crypto import publish
                try:return self._reply(200,publish(body.get('device'),body.get('envelope')))
                except (ValueError,TypeError) as exc:return self._reply(400,{'message':str(exc)})
            if self.path=='/note':
                from backend.nexus_singularity import save_device_note
                result=save_device_note(str(body.get('title',''))[:100],str(body.get('body',''))[:1200])
                return self._reply(200,{'ok':True,'message':'Note added to local Aegis inbox.','id':result['id']})
            if self.path=='/vote':
                request_id=str(body.get('id',''))[:32]
                vote=body.get('vote')
                if vote not in ('approved','denied'):return self._reply(400,{'message':'Invalid review choice'})
                with _lock:
                    item=next((x for x in _commands if x['id']==request_id),None)
                    if not item:return self._reply(404,{'message':'Request not found'})
                    item['remote_vote']=vote
                return self._reply(200,{'ok':True,'message':'Review intention saved. Desktop confirmation is still required.'})
            value = (body.get('message','') if self.path=='/ask' else body.get('command','')).strip()
            if not value or len(value)>1800: return self._reply(400,{'message':'Enter a shorter request'})
            if self.path=='/request':
                with _lock:
                    item = {'id':secrets.token_hex(6), 'command':value[:300]}
                    _commands.append(item)
                    _commands[:] = _commands[-30:]
                return self._reply(200,{'ok':True,'message':'Queued for desktop approval. Nothing executed.'})
            if self.path=='/ask':
                # IMPORTANT: no run_agent: that function may execute OS tools.
                answer = asyncio.run(generate('You are the JARVIS personal assistant accessed from an untrusted phone client. '
                        'Answer the question in text only. Do not use any desktop tools or claim you did.\nUser: '+value))
                return self._reply(200,{'ok':True,'answer':answer})
            return self._reply(404,{'message':'Not found'})
        except Exception as exc:
            self._reply(500,{'message':str(exc)[:200]})


def local_ip():
    try:
        sock=socket.socket(socket.AF_INET,socket.SOCK_DGRAM)
        sock.connect(('192.0.2.1',1))
        ip=sock.getsockname()[0]
        sock.close()
        return ip
    except OSError: return 'YOUR_PC_IP'


def _pairing_details():
    import base64,io
    scheme='https' if os.getenv('JARVIS_PHONE_TLS_CERT','').strip() and os.getenv('JARVIS_PHONE_TLS_KEY','').strip() else 'http'
    url=f'{scheme}://{local_ip()}:8765/?token={_token}'
    result={'ok':True,'enabled':True,'url':url,
        'warning':'Encrypted relay note contents do not protect pairing tokens sent over HTTP. Enable pinned HTTPS on untrusted networks; stop when not using.'}
    try:
        import qrcode
        buf=io.BytesIO()
        qrcode.make(url).save(buf,format='PNG')
        result['qr_data_uri']='data:image/png;base64,'+base64.b64encode(buf.getvalue()).decode('ascii')
    except ImportError:
        pass
    return result


def start():
    global _server, _thread, _token
    with _lock:
        if _server:
            return _pairing_details()
        _token=secrets.token_urlsafe(20)
        _server=ThreadingHTTPServer(('0.0.0.0',8765),Handler)
        cert=os.getenv('JARVIS_PHONE_TLS_CERT','').strip()
        key=os.getenv('JARVIS_PHONE_TLS_KEY','').strip()
        if bool(cert)!=bool(key):
            _server.server_close();_server=None;_token=None
            raise ValueError('For HTTPS configure both JARVIS_PHONE_TLS_CERT and JARVIS_PHONE_TLS_KEY.')
        if cert and key:
            context=ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
            context.minimum_version=ssl.TLSVersion.TLSv1_2
            context.load_cert_chain(cert,key)
            _server.socket=context.wrap_socket(_server.socket,server_side=True)
        _thread=threading.Thread(target=_server.serve_forever,daemon=True)
        _thread.start()
        return _pairing_details()


def stop():
    global _server,_token
    with _lock:
        server=_server
        _server=None
        _token=None
        _commands.clear()
    if server:
        from backend.device_crypto import reset
        reset()
        from backend.nexus_bundle_relay import reset as bundle_reset
        bundle_reset()
        server.shutdown()
        server.server_close()
    return {'ok':True,'enabled':False}


def requests():
    with _lock: return {'ok':True,'requests':[dict(x) for x in _commands]}


def dismiss(request_id):
    with _lock:
        count=len(_commands)
        _commands[:]=[x for x in _commands if x['id']!=request_id]
        return {'ok':True,'removed':count!=len(_commands)}
