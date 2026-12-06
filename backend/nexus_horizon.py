"""HORIZON v13 local-first tools. No automatic camera access, deletion, messaging or shell execution.

Use explicit approval for state mutations. Paths are limited to the existing approved
JARVIS roots. Hardware/network capabilities are opt-in and separately gated.
"""
from __future__ import annotations

import difflib
import hashlib
import html
import ipaddress
import json
import os
import platform
import re
import shutil
import socket
import sqlite3
import subprocess  # nosec B404
import sys
import time
import uuid
import zipfile
from collections import Counter
from contextlib import contextmanager
from datetime import UTC, datetime, timedelta
from pathlib import Path
from urllib.parse import urlsplit

from backend import nexus_eclipse as eclipse
from backend import nexus_singularity as sg
from backend import nexus_titan as titan
from backend.core.executables import resolve_executable

ROOT=Path(__file__).resolve().parent.parent
DATA=ROOT/'data'
DB=DATA/'horizon.db'
EXPORT=DATA/'horizon_exports'
MEDIA={'.wav','.mp3','.mp4','.m4a','.mov','.webm','.ogg'}
DOCS={'.txt','.md','.pdf','.docx','.xlsx','.csv','.html','.json','.log'}
TRANSFER={'.txt','.md','.pdf','.docx','.xlsx','.csv','.png','.jpg','.jpeg','.zip','.py','.js','.css','.html','.json'}
NAME=re.compile(r'[^a-zA-Z0-9_-]')

def now():return datetime.now(UTC).isoformat(timespec='seconds')
def clean(v,n=300):return str(v).replace('\x00','').strip()[:n]
def ident():return uuid.uuid4().hex

def confirm(approved,reason):
    if approved is not True:raise PermissionError('Explicit confirmation required: '+reason)
    if titan.setting('safe_mode')=='1':raise PermissionError('TITAN safe mode blocks changes.')

def source_file(path,suffixes,limit=25_000_000):
    sg.permitted('local_files')
    original=Path(path).expanduser()
    if original.is_symlink():raise PermissionError('Symbolic-link files are not allowed.')
    p=original.resolve(strict=True)
    if not p.is_file() or p.suffix.lower() not in suffixes:raise ValueError('Unsupported file type.')
    if not (any(p.is_relative_to(root) for root in sg.roots()) or (p.suffix.lower()=='.jhe' and p.is_relative_to(EXPORT.resolve()))):
        raise PermissionError('Select a file inside Documents, Downloads, Desktop, JARVIS_WORKSPACE, or a generated encrypted export.')
    if p.stat().st_size>limit:raise ValueError('File exceeds the size limit.')
    return p

def source_folder(path):
    sg.permitted('local_files')
    original=Path(path).expanduser()
    if original.is_symlink():raise PermissionError('Symbolic-link folders are not allowed.')
    p=original.resolve(strict=True)
    if not p.is_dir() or not any(p.is_relative_to(root) for root in sg.roots()):raise PermissionError('Folder must be inside an approved workspace.')
    return p

@contextmanager
def database():
    DATA.mkdir(exist_ok=True,parents=True)
    c=sqlite3.connect(DB,timeout=8)
    c.row_factory=sqlite3.Row
    c.executescript('''
    CREATE TABLE IF NOT EXISTS notifications (id TEXT PRIMARY KEY, title TEXT, body TEXT, urgency INTEGER, acknowledged INTEGER, created TEXT);
    CREATE TABLE IF NOT EXISTS lessons (id TEXT PRIMARY KEY, topic TEXT, minutes INTEGER, score INTEGER, note TEXT, created TEXT);
    CREATE TABLE IF NOT EXISTS websites (id TEXT PRIMARY KEY, url TEXT UNIQUE, title TEXT, digest TEXT, checked TEXT, changes INTEGER);
    CREATE TABLE IF NOT EXISTS performance (id TEXT PRIMARY KEY, cpu REAL, ram REAL, disk REAL, created TEXT);
    CREATE TABLE IF NOT EXISTS evaluations (id TEXT PRIMARY KEY, model TEXT, prompt TEXT, score INTEGER, elapsed_ms INTEGER, created TEXT);
    CREATE TABLE IF NOT EXISTS runs (id TEXT PRIMARY KEY, kind TEXT, outcome TEXT, created TEXT);
    ''')
    try:yield c;c.commit()
    finally:c.close()

def record(kind,outcome):
    with database() as c:c.execute('INSERT INTO runs VALUES(?,?,?,?)',(ident(),clean(kind,45),clean(outcome,45),now()))

def status():
    return {'ok':True,'version':'13.0','release':'HORIZON','requested_feature_areas':25,
            'safety':'local-first; operations requiring changes demand confirmation',
            'hardware':'not verified on this device','background_capture':False,
            'backend':'FastAPI loopback; does not provide OS-user authentication'}

# 1. Daily briefing: local sources only; it never pretends to read a calendar account.
def briefing():
    from backend import nexus_services
    items=[]
    try:
        results=nexus_services.list_reminders()
        for row in results[:12]:
            items.append({'kind':'reminder','title':eclipse.redact(row.get('title','Reminder'))[:140],'due_at':str(row.get('due_at',''))[:36]})
    except (sqlite3.Error, OSError, ValueError, TypeError, AttributeError):
        items.append({'kind':'notice','title':'Local reminders unavailable','due_at':''})
    with database() as c:
        pending=c.execute('SELECT COUNT(*) FROM notifications WHERE acknowledged=0').fetchone()[0]
        latest=[dict(x) for x in c.execute('SELECT topic,score,created FROM lessons ORDER BY created DESC LIMIT 3')]
        changed=[dict(x) for x in c.execute('SELECT title,checked FROM websites WHERE changes>0 ORDER BY checked DESC LIMIT 5')]
    return {'ok':True,'date':now()[:10],'reminders':items,'unread_notifications':pending,'recent_learning':latest,
            'changed_websites':changed,'calendar':'No calendar account was accessed. Import or connect a calendar separately.'}

# 2. Local opt-in notifications.
def notification_add(title,body,urgency,approved=False):
    confirm(approved,'save notification')
    if not title.strip() or not 1<=urgency<=3:raise ValueError('Title and priority 1-3 required.')
    row={'id':ident(),'title':eclipse.redact(title)[:120],'body':eclipse.redact(body)[:500],'urgency':urgency,'acknowledged':0,'created':now()}
    with database() as c:c.execute('INSERT INTO notifications VALUES(?,?,?,?,?,?)',tuple(row.values()))
    record('notification','saved')
    return {'ok':True,'notification':row}

def notification_list():
    with database() as c:rows=[dict(x) for x in c.execute('SELECT * FROM notifications ORDER BY acknowledged ASC,urgency DESC,created DESC LIMIT 100')]
    return {'ok':True,'items':rows,'scope':'JARVIS notifications only, not all Windows notifications'}

def notification_ack(identifier,approved=False):
    confirm(approved,'acknowledge notification')
    with database() as c:
        result=c.execute('UPDATE notifications SET acknowledged=1 WHERE id=?',(identifier,))
        if result.rowcount!=1:raise ValueError('Notification not found.')
    return {'ok':True,'id':identifier}

# 3. FFprobe metadata, FFmpeg user-directed trimming, local subtitle generation from user-provided SRT.
def media_probe(path):
    p=source_file(path,MEDIA,500_000_000)
    executable=resolve_executable('ffprobe')
    if not executable:raise RuntimeError('Install FFmpeg with ffprobe first.')
    x=subprocess.run([executable,'-v','error','-protocol_whitelist','file,pipe','-show_entries','format=duration,size:stream=codec_type,codec_name',  # nosec B603
        '-of','json',str(p)],capture_output=True,text=True,timeout=20,check=False)
    if x.returncode:raise ValueError('Unable to inspect this media file.')
    result=json.loads(x.stdout)
    return {'ok':True,'file':p.name,'metadata':result,'transcription':'No audio recognition was performed.'}

def media_clip(path,start,duration,approved=False):
    confirm(approved,'export an FFmpeg clip')
    p=source_file(path,MEDIA,500_000_000)
    if not 0<=start<=86400 or not .2<=duration<=120:raise ValueError('Clip must be 0.2–120 seconds, starting within 24 hours.')
    executable=resolve_executable('ffmpeg')
    if not executable:raise RuntimeError('FFmpeg is not installed.')
    EXPORT.mkdir(parents=True,exist_ok=True)
    target=EXPORT/f'clip_{ident()[:12]}{p.suffix.lower()}'
    cmd=[executable,'-nostdin','-hide_banner','-loglevel','error','-protocol_whitelist','file,pipe','-ss',str(start),'-i',str(p),'-t',str(duration),'-map_metadata','-1','-y',str(target)]
    try:
        x=subprocess.run(cmd,capture_output=True,text=True,timeout=180,check=False)  # nosec B603
        if x.returncode or not target.is_file() or not target.stat().st_size:raise RuntimeError('FFmpeg clip failed: '+clean(x.stderr,180))
        record('media','clip_exported')
        return {'ok':True,'output':str(target),'bytes':target.stat().st_size,'note':'A selected clip was exported; no AI highlights were inferred.'}
    except Exception:
        target.unlink(missing_ok=True)
        raise

# Optional on-device captions from a user-selected media file. No live microphone is used.
def media_captions(path,approved=False):
    confirm(approved,'transcribe selected media to local captions')
    p=source_file(path,MEDIA,500_000_000)
    executable=resolve_executable('ffmpeg')
    if not executable:raise RuntimeError('FFmpeg is required for audio decoding.')
    model_dir=ROOT/'models'/'vosk-model-small-en-us-0.15'
    if not model_dir.is_dir():raise RuntimeError('Bundled English Vosk speech model not found.')
    from vosk import KaldiRecognizer, Model
    model=Model(str(model_dir));recognizer=KaldiRecognizer(model,16000)
    recognizer.SetWords(True)
    cmd=[executable,'-nostdin','-v','error','-protocol_whitelist','file,pipe','-i',str(p),'-t','300','-vn','-ac','1','-ar','16000','-f','s16le','pipe:1']
    pipe=subprocess.Popen(cmd,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL)  # nosec B603
    words=[];decoded=0
    try:
        while True:
            buf=pipe.stdout.read(32000)
            if not buf:break
            decoded+=len(buf)
            if decoded>10_000_000:raise ValueError('Caption audio exceeds 5-minute limit.')
            if recognizer.AcceptWaveform(buf):
                words.extend(json.loads(recognizer.Result()).get('result',[]))
        words.extend(json.loads(recognizer.FinalResult()).get('result',[]))
        if pipe.wait(timeout=10):raise RuntimeError('FFmpeg could not decode the media.')
    finally:
        if pipe.poll() is None:pipe.kill();pipe.wait(timeout=5)
        if pipe.stdout:pipe.stdout.close()
    def timecode(value):
        ms=max(0,int(float(value)*1000));hours,ms=divmod(ms,3600000);mins,ms=divmod(ms,60000);secs,ms=divmod(ms,1000)
        return f'{hours:02d}:{mins:02d}:{secs:02d},{ms:03d}'
    subtitles=[]
    for offset in range(0,min(len(words),5000),9):
        group=words[offset:offset+9]
        if not group:continue
        text=' '.join(clean(w.get('word',''),45) for w in group if isinstance(w,dict)).strip()
        if not text:continue
        subtitles.extend([str(len(subtitles)//4+1),f"{timecode(group[0].get('start',0))} --> {timecode(group[-1].get('end',0))}",text,''])
    EXPORT.mkdir(parents=True,exist_ok=True)
    target=EXPORT/f'captions_{ident()[:12]}.srt'
    target.write_text('\n'.join(subtitles),encoding='utf8')
    record('media','captions_generated')
    return {'ok':True,'path':str(target),'segments':len(subtitles)//4,'language':'en-US',
            'max_audio_minutes':5,'note':'Offline Vosk transcription is approximate; proofread before publishing.'}

# 4. Document comparison, including PDF/DOCX/XLSX optional packages.
def doc_text(p):
    suffix=p.suffix.lower()
    if suffix=='.pdf':
        from io import BytesIO

        from pypdf import PdfReader
        reader=PdfReader(BytesIO(p.read_bytes()))
        return '\n'.join((page.extract_text() or '') for page in reader.pages[:60])[:180000]
    if suffix=='.docx':
        from docx import Document
        doc=Document(str(p))
        return '\n'.join(x.text for x in doc.paragraphs)[:180000]
    if suffix=='.xlsx':
        from openpyxl import load_workbook
        wb=load_workbook(str(p),read_only=True,data_only=True)
        result=[]
        for sheet in wb.worksheets[:8]:
            result.append('### '+sheet.title)
            for row in sheet.iter_rows(max_row=250,max_col=24,values_only=True):result.append(' | '.join(clean(x,120) if x is not None else '' for x in row))
        wb.close()
        return '\n'.join(result)[:180000]
    return p.read_text(encoding='utf8',errors='replace')[:180000]

def compare_documents(left,right):
    a,b=source_file(left,DOCS),source_file(right,DOCS)
    old,new=doc_text(a).splitlines(),doc_text(b).splitlines()
    diff=list(difflib.unified_diff(old,new,fromfile=a.name,tofile=b.name,lineterm='',n=2))
    ratio=difflib.SequenceMatcher(None,'\n'.join(old)[:20000],'\n'.join(new)[:20000],autojunk=True).ratio()
    return {'ok':True,'similarity_estimate':round(ratio,3),'removed_lines':sum(line.startswith('-') and not line.startswith('---') for line in diff),
            'added_lines':sum(line.startswith('+') and not line.startswith('+++') for line in diff),
            'diff':'\n'.join(diff[:450])[:30000],'truncated':len(diff)>450,
            'limitations':'Extraction compares text/cell values, not formatting, images, formulas or charts.'}

# 5. iCalendar export and mail draft; no external messages sent.
def _ical_escape(s):return clean(s,700).replace('\\','\\\\').replace(',','\\,').replace(';','\\;').replace('\n','\\n')
def calendar_draft(title,start_iso,minutes,description,approved=False):
    confirm(approved,'create an iCalendar event')
    when=datetime.fromisoformat(start_iso)
    if when.tzinfo is None:raise ValueError('Start time must include timezone offset.')
    if not 5<=minutes<=1440:raise ValueError('Duration must be 5-1440 minutes.')
    stamp=lambda d:d.astimezone(UTC).strftime('%Y%m%dT%H%M%SZ')
    payload='\r\n'.join(['BEGIN:VCALENDAR','VERSION:2.0','PRODID:-//JARVIS HORIZON//EN','BEGIN:VEVENT',
        'UID:'+ident()+'@jarvis-local','DTSTAMP:'+stamp(datetime.now(UTC)),
        'DTSTART:'+stamp(when),'DTEND:'+stamp(when+timedelta(minutes=minutes)),
        'SUMMARY:'+_ical_escape(title),'DESCRIPTION:'+_ical_escape(description),'END:VEVENT','END:VCALENDAR',''])
    EXPORT.mkdir(parents=True,exist_ok=True)
    target=EXPORT/f'event_{ident()[:12]}.ics';target.write_text(payload,encoding='utf8')
    return {'ok':True,'file':str(target),'note':'Calendar invitation exported; no remote account was modified.'}

def email_draft(subject,recipient,context):
    if not re.fullmatch(r'[^\s@]+@[^\s@]+\.[^\s@]+',recipient.strip()):raise ValueError('Valid recipient address required.')
    return {'ok':True,'to':clean(recipient,180),'subject':clean(subject,180),
            'body':'Hello,\n\n'+clean(context,1100)+'\n\nBest regards',
            'sent':False,'note':'Draft only; explicit account connection and send approval required elsewhere.'}

# 6. User-controlled learning progress and basic reproducible coding practice.
def learning_record(topic,minutes,score,note,approved=False):
    confirm(approved,'save learning session')
    if not topic.strip() or not 1<=minutes<=480 or not 0<=score<=100:raise ValueError('Invalid learning session.')
    with database() as c:c.execute('INSERT INTO lessons VALUES(?,?,?,?,?,?)',(ident(),clean(topic,180),minutes,score,clean(note,600),now()))
    return learning_summary()
def learning_summary():
    with database() as c:rows=[dict(x) for x in c.execute('SELECT topic,minutes,score,note,created FROM lessons ORDER BY created DESC LIMIT 40')]
    return {'ok':True,'sessions':rows,'minutes_total':sum(x['minutes'] for x in rows),
            'next_practice':'Review your lowest-scoring topic and write one unit test; suggestions are heuristic.'}

def learning_exercise(topic,language):
    if language not in {'Python','Java','JavaScript'}:raise ValueError('Choose Python, Java or JavaScript.')
    return {'ok':True,'language':language,'topic':clean(topic,100),'exercise':f'Create a {language} function for {clean(topic,80)}. Include a normal input, an empty input and an edge case.',
            'rubric':['Correctness','Input validation','Readable naming','At least three tests'],'generated_by':'deterministic template'}

# 7. Content drafts - simple, clearly labeled template.
def content_kit(topic,format):
    if format not in {'social','script','presentation','thumbnail'}:raise ValueError('Unsupported content type.')
    title=clean(topic,150)
    if not title:raise ValueError('Topic required.')
    variants={'social':f'Introducing {title}! Here is what I built, the challenge it solves, and what I learned. Share your feedback. #Projects #AI',
      'script':f'SCENE 1: Introduce {title}.\nSCENE 2: Show the problem.\nSCENE 3: Demonstrate the solution.\nSCENE 4: Show results and invite feedback.',
      'presentation':f'1. {title}: the problem\n2. Background\n3. Architecture\n4. Demo\n5. Impact\n6. Next steps',
      'thumbnail':f'Headline: {title}\nVisual: one central illustration, high contrast, short words, no invented performance claims.'}
    return {'ok':True,'type':format,'draft':variants[format],'note':'Template draft, not an AI-generated photo or validated publication.'}

# 8. Website change checks, only opt-in HTTPS; no unrestricted scraping or background monitoring.
def _validate_url(raw):
    url=urlsplit(raw)
    if url.scheme!='https' or not url.hostname or url.username or url.password or url.port not in (None,443):raise ValueError('Use a standard public HTTPS URL without credentials.')
    if titan.setting('airgap')=='1':raise PermissionError('Airgap enabled; network access blocked.')
    sg.permitted('ai_network')
    host=url.hostname.lower()
    if host in ('localhost',) or host.endswith(('.local','.internal','.localhost')):raise PermissionError('Local network hosts are forbidden.')
    try:
        addresses=socket.getaddrinfo(host,443,type=socket.SOCK_STREAM)
        if not addresses:raise ValueError('DNS resolution failed.')
        for addr in addresses:
            ip=ipaddress.ip_address(addr[4][0])
            if not ip.is_global:raise PermissionError('Nonpublic destination forbidden.')
    except socket.gaierror as exc:raise ValueError('DNS lookup failed.') from exc
    return raw

def website_check(url,approved=False):
    confirm(approved,'fetch a selected public website')
    _validate_url(url)
    import httpx
    with httpx.Client(trust_env=False,follow_redirects=False,timeout=12) as client, client.stream('GET',url,headers={'User-Agent':'JARVIS-Horizon-ChangeChecker/1.0','Accept':'text/html,text/plain'}) as response:
        if response.status_code!=200:raise ValueError(f'HTTP {response.status_code}; redirects not followed.')
        if not any(t in response.headers.get('content-type','').lower() for t in ('text/html','text/plain')):raise ValueError('Only HTML/text permitted.')
        chunks=[];size=0
        for chunk in response.iter_bytes():
            size+=len(chunk)
            if size>350000:raise ValueError('Website response exceeded size limit.')
            chunks.append(chunk)
    payload=b''.join(chunks)
    digest=hashlib.sha256(payload).hexdigest()
    title=re.search(r'<title[^>]*>(.*?)</title>',payload.decode('utf8','replace'),flags=re.IGNORECASE|re.DOTALL)
    title=html.unescape(re.sub(r'<[^>]+>','',title.group(1))).strip()[:130] if title else urlsplit(url).hostname
    with database() as c:
        old=c.execute('SELECT digest,changes FROM websites WHERE url=?',(url,)).fetchone()
        changed=bool(old and old['digest']!=digest)
        c.execute('INSERT INTO websites VALUES(?,?,?,?,?,?) ON CONFLICT(url) DO UPDATE SET title=excluded.title,digest=excluded.digest,checked=excluded.checked,changes=excluded.changes',
                  (ident(),url,title,digest,now(),(old['changes'] if old else 0)+(1 if changed else 0)))
    record('website','changed' if changed else 'checked')
    return {'ok':True,'url':url,'title':title,'changed':changed,'sha256':digest,'first_check':old is None,'note':'Manual check only; content changes can include incidental page updates.'}

def website_list():
    with database() as c:rows=[dict(x) for x in c.execute('SELECT title,url,checked,changes FROM websites ORDER BY checked DESC LIMIT 30')]
    return {'ok':True,'items':rows}

# 11. Password-encrypted offline file handoff, not automatic remote file exchange.
def transfer_encrypt(paths,passphrase,approved=False):
    confirm(approved,'create encrypted file transfer package')
    if not 1<=len(paths)<=8 or len(passphrase)<12:raise ValueError('Choose 1-8 files and a passphrase of 12+ characters.')
    from io import BytesIO

    from cryptography.hazmat.primitives import hashes
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM
    from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
    files=[source_file(item,TRANSFER,12_000_000) for item in paths]
    if sum(x.stat().st_size for x in files)>25_000_000:raise ValueError('Package limit 25 MB.')
    buffer=BytesIO();names=set()
    with zipfile.ZipFile(buffer,'w',zipfile.ZIP_DEFLATED) as z:
        for p in files:
            name=NAME.sub('_',p.stem)[:70]+p.suffix.lower()
            if name in names:name=ident()[:7]+'_'+name
            names.add(name)
            z.write(p,'files/'+name)
    salt=os.urandom(16);nonce=os.urandom(12)
    key=PBKDF2HMAC(algorithm=hashes.SHA256(),length=32,salt=salt,iterations=240000).derive(passphrase.encode('utf8'))
    blob=AESGCM(key).encrypt(nonce,buffer.getvalue(),b'JARVIS-HORIZON-13')
    EXPORT.mkdir(parents=True,exist_ok=True)
    out=EXPORT/f'transfer_{ident()[:12]}.jhe'
    out.write_bytes(b'JHE1'+salt+nonce+blob)
    record('transfer','encrypted')
    return {'ok':True,'path':str(out),'file_count':len(files),'bytes':out.stat().st_size,
            'note':'AES-GCM encrypted offline handoff; share the passphrase through a different secure channel.'}

def transfer_decrypt(path,passphrase,approved=False):
    confirm(approved,'decrypt a transfer package')
    p=source_file(path,{'.jhe'},35_000_000)
    from io import BytesIO

    from cryptography.hazmat.primitives import hashes
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM
    from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
    raw=p.read_bytes()
    if not raw.startswith(b'JHE1') or len(raw)<64:raise ValueError('Unknown encrypted package.')
    key=PBKDF2HMAC(algorithm=hashes.SHA256(),length=32,salt=raw[4:20],iterations=240000).derive(passphrase.encode('utf8'))
    archive=AESGCM(key).decrypt(raw[20:32],raw[32:],b'JARVIS-HORIZON-13')
    dest=EXPORT/('received_'+ident()[:12]);dest.mkdir(parents=True,exist_ok=False)
    try:
        with zipfile.ZipFile(BytesIO(archive)) as z:
            infos=z.infolist()
            if len(infos)>8 or sum(i.file_size for i in infos)>25_000_000:raise ValueError('Package contains too much data.')
            for info in infos:
                if info.is_dir() or not info.filename.startswith('files/') or '/' in info.filename[6:] or '\\' in info.filename or info.filename.endswith('/'):
                    raise ValueError('Unsafe packaged file path.')
                if Path(info.filename).suffix.lower() not in TRANSFER:raise ValueError('Unsupported received type.')
                with z.open(info) as src,(dest/Path(info.filename).name).open('xb') as output:
                    shutil.copyfileobj(src,output)
    except Exception:
        shutil.rmtree(dest,ignore_errors=True)
        raise
    return {'ok':True,'folder':str(dest),'files':[x.name for x in dest.iterdir()],
            'note':'Only a local staging folder was populated; files are not executed.'}

# 12. Storage scan only; destructive clean-up is intentionally not provided.
def storage_scan(folder,min_mb=5):
    target=source_folder(folder)
    if not 1<=min_mb<=1024:raise ValueError('Minimum size must be 1-1024 MB.')
    large=[];groups={};total=0;scanned=0
    for current,dirs,files in os.walk(target,followlinks=False):
        dirs[:]=[d for d in dirs if not (Path(current)/d).is_symlink() and d not in {'.git','node_modules','.venv','__pycache__'}]
        for filename in files:
            p=Path(current)/filename
            if p.is_symlink():continue
            try:size=p.stat().st_size
            except OSError:continue
            scanned+=1;total+=size
            if size>=min_mb*1024**2:large.append({'name':p.name,'relative_path':str(p.relative_to(target)),'bytes':size})
            if size<=15_000_000 and size>0 and scanned<=3500:
                groups.setdefault(size,[]).append(p)
            if scanned>=3500:break
        if scanned>=3500:break
    duplicates=[]
    for size,paths in groups.items():
        if len(paths)<2:continue
        hashed={}
        for p in paths[:40]:
            try:
                with p.open('rb') as handle:dig=hashlib.file_digest(handle,'sha256').hexdigest()
                hashed.setdefault(dig,[]).append(p)
            except OSError:continue
        for names in hashed.values():
            if len(names)>1:duplicates.append({'bytes_each':size,'paths':[str(n.relative_to(target)) for n in names[:12]]})
    return {'ok':True,'scanned_files':scanned,'total_bytes':total,'large_files':sorted(large,key=lambda x:-x['bytes'])[:30],
            'duplicate_groups':duplicates[:20],'truncated':scanned>=3500,'deleted':0}

# 14. JARVIS-only workspace metadata snapshots; no other app recording.
def workspace_snapshot(view,layout,approved=False):
    confirm(approved,'record a JARVIS workspace state')
    if not re.fullmatch(r'[a-z][a-z0-9_-]{1,45}',view):raise ValueError('Invalid view identifier.')
    if not isinstance(layout,dict) or len(json.dumps(layout))>3000:raise ValueError('Small layout metadata object required.')
    data={'view':view,'layout':layout,'timestamp':now()}
    EXPORT.mkdir(parents=True,exist_ok=True)
    path=EXPORT/f'workspace_{ident()[:12]}.json'
    path.write_text(json.dumps(data,indent=2),encoding='utf8')
    record('workspace','snapshot')
    return {'ok':True,'path':str(path),'metadata':data,'note':'Only JARVIS view/layout metadata; no third-party screen recording.'}

# 15. Static local HTML accessibility checks. Not a full WCAG audit.
def accessibility_audit(path):
    from html.parser import HTMLParser
    p=source_file(path,{'.html','.htm'},2_000_000)
    class Audit(HTMLParser):
        def __init__(self):super().__init__();self.images=[];self.inputs=[];self.labels=set();self.headings=[];self.buttons=0
        def handle_starttag(self,tag,attrs):
            a=dict(attrs)
            if tag=='img' and not a.get('alt'):self.images.append(a.get('src','')[:70])
            if tag=='input' and a.get('type') not in ('hidden','submit','button'):
                self.inputs.append({'id':a.get('id',''),'has_label':bool(a.get('aria-label') or a.get('aria-labelledby') or a.get('title'))})
            if tag=='label' and a.get('for'):self.labels.add(a['for'])
            if tag in ('h1','h2','h3','h4','h5','h6'):self.headings.append(int(tag[1]))
            if tag=='button':self.buttons+=1
    parser=Audit();parser.feed(p.read_text(encoding='utf8',errors='replace'))
    missing=[x['id'] or '(no id)' for x in parser.inputs if not (x['has_label'] or x['id'] in parser.labels)]
    skipped=[f'{a} to {b}' for a,b in zip(parser.headings,parser.headings[1:]) if b>a+1]
    return {'ok':True,'missing_image_alt':len(parser.images),'unlabeled_inputs':missing[:50],
            'heading_level_skips':skipped[:30],'button_count':parser.buttons,
            'notice':'Static HTML heuristics only. Interactive behavior, computed contrast and screen-reader UX require browser testing.'}

# 16. Application performance historian: snapshots only, no background surveillance.
def performance_sample(approved=False):
    confirm(approved,'save a resource snapshot')
    import psutil
    cpu=psutil.cpu_percent(interval=0.1);ram=psutil.virtual_memory().percent
    disk=psutil.disk_usage(str(ROOT)).percent
    with database() as c:
        c.execute('INSERT INTO performance VALUES(?,?,?,?,?)',(ident(),cpu,ram,disk,now()))
        c.execute('DELETE FROM performance WHERE id NOT IN (SELECT id FROM performance ORDER BY created DESC LIMIT 500)')
    return {'ok':True,'cpu_percent':cpu,'ram_percent':ram,'disk_percent':disk,'saved':True}

def performance_history():
    with database() as c:rows=[dict(x) for x in c.execute('SELECT cpu,ram,disk,created FROM performance ORDER BY created DESC LIMIT 100')]
    return {'ok':True,'items':rows[::-1],'scope':'System-level snapshots sampled only when requested.'}

# 19. Local timeline from v12 metadata history and new v13 events.
def memory_timeline():
    base=eclipse.action_timeline(80)
    with database() as c:new=[dict(x) for x in c.execute('SELECT kind,outcome,created FROM runs ORDER BY created DESC LIMIT 80')]
    return {'ok':True,'horizon_events':new,'eclipse_events':base,
            'scope':'Recorded metadata only; not a full replay of older conversations.'}

# 21. AI evaluation arena: optional local Ollama and an exact-match public rubric.
def evaluation_models():
    import httpx
    try:
        with httpx.Client(trust_env=False,timeout=3) as client:
            r=client.get('http://127.0.0.1:11434/api/tags');r.raise_for_status()
        return {'ok':True,'models':[clean(m.get('name',''),120) for m in r.json().get('models',[])][:40]}
    except (httpx.HTTPError, ValueError, TypeError, AttributeError):return {'ok':True,'models':[],'notice':'Ollama not reachable on loopback.'}

def evaluation_run(model,prompt,expected,approved=False):
    confirm(approved,'evaluate a local AI model')
    if titan.setting('airgap')=='1':raise PermissionError('Airgap prevents invoking model endpoints in this release.')
    sg.permitted('ai_network')
    if model not in evaluation_models()['models']:raise ValueError('Choose an installed Ollama model.')
    if not 1<=len(prompt)<=1500 or not 1<=len(expected)<=200:raise ValueError('Prompt/expected result required.')
    import httpx
    started=time.monotonic()
    with httpx.Client(trust_env=False,timeout=75) as client:
        resp=client.post('http://127.0.0.1:11434/api/generate',json={'model':model,'prompt':prompt,'stream':False,'options':{'temperature':0}})
        resp.raise_for_status();answer=clean(resp.json().get('response',''),4500)
    elapsed=int((time.monotonic()-started)*1000)
    score=int(expected.lower() in answer.lower())
    with database() as c:c.execute('INSERT INTO evaluations VALUES(?,?,?,?,?,?)',(ident(),clean(model,140),clean(prompt,300),score,elapsed,now()))
    return {'ok':True,'model':model,'response':answer,'expected_match':bool(score),'latency_ms':elapsed,
            'rubric':'literal case-insensitive expected-substring match; not a calibrated model-quality score'}

def evaluation_history():
    with database() as c:rows=[dict(x) for x in c.execute('SELECT model,score,elapsed_ms,created FROM evaluations ORDER BY created DESC LIMIT 50')]
    return {'ok':True,'items':rows}

# 22. Recovery drill on scratch copies only: simulated disaster recovery doesn't touch real data.
def recovery_drill(approved=False):
    confirm(approved,'run scratch backup and restore drill')
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM
    seed=os.urandom(1024*8);key=AESGCM.generate_key(bit_length=256);nonce=os.urandom(12)
    blob=AESGCM(key).encrypt(nonce,seed,b'jarvis-horizon-drill')
    restored=AESGCM(key).decrypt(nonce,blob,b'jarvis-horizon-drill')
    if hashlib.sha256(seed).digest() != hashlib.sha256(restored).digest():
        raise RuntimeError('Scratch recovery integrity check failed.')
    record('recovery','scratch_verified')
    return {'ok':True,'encrypted_backup_checked':True,'restored_sha256_matches':True,
            'scope':'8 KB scratch test; does not verify actual user database backup or OS recovery.'}

# 23. Skill certification is static permission/format scanning, not a secure code sandbox.
def skill_certify(path):
    p=source_file(path,{'.json'},1_000_000)
    data=json.loads(p.read_text(encoding='utf8'))
    if not isinstance(data,dict):raise TypeError('Skill must be a JSON object.')
    permissions=data.get('permissions',[])
    if not isinstance(permissions,list) or not all(isinstance(x,str) for x in permissions):raise ValueError('Permissions must be a string array.')
    allowed={'read_selected_files','search_selected_files','read_metadata','draft_text','local_model'}
    unknown=sorted(set(permissions)-allowed)
    executable=bool(set(data.keys()) & {'script','command','exec','shell','python','javascript'})
    passed=not unknown and not executable and bool(data.get('name')) and len(data.get('name',''))<=80
    return {'ok':True,'certified_declarative_format':passed,'requested_permissions':permissions,
            'unsupported_permissions':unknown,'executable_fields_detected':executable,
            'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),
            'notice':'Static screening only; does not certify arbitrary code safety or cryptographic publisher identity.'}

# 24. Network connections metadata: no packet inspection, no cross-app blocker.
def network_snapshot():
    import psutil
    states=Counter();ports=Counter();total=0
    try:entries=psutil.net_connections(kind='inet')
    except (PermissionError,psutil.AccessDenied):entries=[]
    for conn in entries[:4000]:
        states[conn.status]+=1;total+=1
        if conn.raddr:ports[conn.raddr.port]+=1
    return {'ok':True,'visible_connections':total,'connection_states':dict(states),
            'top_destination_ports':dict(ports.most_common(10)),
            'limit':'OS visibility varies. Monitoring is a one-time snapshot; cannot firewall other applications.'}

# 25. Setup wizard: read-only readiness checks, no hidden installations.
def install_check():
    import importlib.util
    packages=['fastapi','uvicorn','vosk','sounddevice','pypdf','docx','openpyxl','cryptography','psutil','httpx']
    deps={}
    for package in packages:
        try:deps[package]=bool(importlib.util.find_spec(package))
        except (ValueError,ImportError):deps[package]=False
    cmds={p:bool(shutil.which(p)) for p in ['node','npm','ffmpeg','ffprobe','ollama','docker']}
    voice=(ROOT/'models'/'vosk-model-small-en-us-0.15').is_dir()
    return {'ok':True,'platform':platform.platform(),'python':sys.version.split()[0],
            'dependencies':deps,'commands':cmds,'offline_voice_model_present':voice,
            'hardware':{'camera':'not tested','microphone':'not tested','gamepad':'not tested','eye_tracking':'not tested'},
            'next_steps':['Run SETUP_WINDOWS.bat to install supported dependencies',
                         'Install Ollama and a local model if desired','Optional: install FFmpeg for media export',
                         'Only enable camera/gamepad and linked accounts when needed'],
            'claim':'Dependency discovery does not demonstrate working Windows hardware or API credentials.'}
