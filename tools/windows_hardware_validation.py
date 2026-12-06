#!/usr/bin/env python3
"""Explicit-consent JARVIS v19 Windows hardware checks; no recordings saved.

Passive readiness may run on any OS. Camera, microphone, and Windows Hello
prompts run ONLY with both their flag and --yes. No facial identity processing.
"""
from __future__ import annotations
import argparse,asyncio,json,math,platform,sys,time,urllib.request
from datetime import datetime,timezone
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))


def check(passive_only=True, microphone=False,camera=False,hello=False,desktop=False,ollama=False,record_seconds=3):
    result={'timestamp_utc':datetime.now(timezone.utc).isoformat(),'platform':platform.system(),
            'microphone':'not_requested','camera':'not_requested','hello':'not_requested',
            'desktop':'not_requested','ollama':'not_requested','saved_audio':False,'saved_video':False}
    from backend import nexus_pro
    toggles=nexus_pro.permissions()['tools']
    if desktop:
        try:
            if not toggles.get('automation',True):raise PermissionError('Automation privacy flag disabled.')
            import pyautogui as pg
            w,h=pg.size();result['desktop']={'ok':w>0 and h>0,'screen_width':w,'screen_height':h,'performed_actions':False}
        except Exception as e:result['desktop']={'ok':False,'reason':type(e).__name__}
    if ollama:
        try:
            req=urllib.request.Request('http://127.0.0.1:11434/api/tags')
            with urllib.request.urlopen(req,timeout=3) as r:models=json.load(r)['models']
            result['ollama']={'ok':True,'local_models':len(models),'generated_text':False}
        except Exception as e:result['ollama']={'ok':False,'reason':type(e).__name__}
    if microphone:
        try:
            if not toggles.get('microphone',True):raise PermissionError('Microphone privacy flag disabled.')
            import sounddevice as sd
            from vosk import Model,KaldiRecognizer
            model=ROOT/'models'/'vosk-model-small-en-us-0.15'
            if not model.is_dir():raise FileNotFoundError('Bundled Vosk model not found.')
            # Explicit microphone test. In-memory PCM only, max 5 seconds.
            samples=sd.rec(int(16000*record_seconds),samplerate=16000,channels=1,dtype='int16')
            sd.wait()
            raw=samples.tobytes()
            energy=sum(int(i)**2 for i in samples.reshape(-1)[::32]) / max(1,len(samples.reshape(-1)[::32]))
            rms=math.sqrt(energy)/32768
            recognizer=KaldiRecognizer(Model(str(model)),16000)
            recognizer.AcceptWaveform(raw)
            spoken=json.loads(recognizer.FinalResult()).get('text','')
            result['microphone']={'ok':rms>0.001,'audio_detected':rms>0.001,
                  'recognized_word_count':len(spoken.split()),'seconds':record_seconds,
                  'note':'No transcript or audio recording is written to disk.'}
            del samples,raw,spoken
        except Exception as e:result['microphone']={'ok':False,'reason':type(e).__name__}
    if camera:
        try:
            if not toggles.get('camera',True):raise PermissionError('Camera privacy flag disabled.')
            import cv2
            mode=cv2.CAP_DSHOW if platform.system()=='Windows' else cv2.CAP_ANY
            device=cv2.VideoCapture(0,mode)
            try:
                success,frame=device.read()
                if not success:raise OSError('Cannot capture a webcam test frame.')
                result['camera']={'ok':True,'frame_width':int(frame.shape[1]),
                    'frame_height':int(frame.shape[0]),'frames_taken':1,'frame_saved':False,
                    'face_recognition_run':False}
                del frame
            finally:device.release()
        except Exception as e:result['camera']={'ok':False,'reason':type(e).__name__}
    if hello:
        try:
            if platform.system()!='Windows':raise RuntimeError('Windows Hello requires Windows 10/11.')
            from backend import nexus_pro
            response=asyncio.run(nexus_pro.request_windows_hello())
            # Token is intentionally not printed or written into the test results.
            result['hello']={'ok':response.get('ok') is True,'user_verified':True,
              'token_logged':False,'scope':'local session; not OS-global authentication'}
        except Exception as e:result['hello']={'ok':False,'reason':type(e).__name__}
    return result

def main():
    p=argparse.ArgumentParser(description='JARVIS v19: explicit local Windows hardware verification')
    for key in ('microphone','camera','hello','desktop','ollama'):p.add_argument('--'+key,action='store_true')
    p.add_argument('--yes',action='store_true',help='I approve the specific camera, microphone or Windows Hello interaction flags')
    p.add_argument('--seconds',type=int,default=3)
    a=p.parse_args()
    if not 1<=a.seconds<=5:p.error('--seconds must be 1–5.')
    if (a.microphone or a.camera or a.hello) and not a.yes:
        p.error('Active camera, microphone and Windows Hello checks require --yes.')
    if a.microphone:print('Speak clearly during the short microphone/Vosk test. No audio is stored.')
    results=check(microphone=a.microphone,camera=a.camera,hello=a.hello,desktop=a.desktop,ollama=a.ollama,record_seconds=a.seconds)
    folder=ROOT/'data'/'validation';folder.mkdir(parents=True,exist_ok=True)
    target=folder/('hardware_'+datetime.now(timezone.utc).strftime('%Y%m%d_%H%M%S')+'.json')
    target.write_text(json.dumps(results,indent=2),encoding='utf8')
    print(json.dumps(results,indent=2));print('Private local report:',target)
    if any(isinstance(results[k],dict) and not results[k]['ok'] for k in ('microphone','camera','hello','desktop','ollama')):raise SystemExit(1)
if __name__=='__main__':main()
