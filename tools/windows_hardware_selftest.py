#!/usr/bin/env python3
"""Windows integration self-test; explicit opt-in and NO private data uploads.

Default mode inspects versions/dependencies only. Hardware probes require CLI
flags and individual confirmations, and never save camera/audio recordings.
"""
from __future__ import annotations
import argparse
import importlib.util
import json
import math
import os
import platform
import sys
import time
from pathlib import Path


def installed(module):
    try:return bool(importlib.util.find_spec(module))
    except Exception:return False

def consent(message):
    return input(message+' Type YES to allow: ').strip()=='YES'

def check_microphone():
    if not consent('Capture 2 seconds of microphone AUDIO locally in memory only?'):
        return {'status':'not_tested','reason':'permission_declined'}
    import sounddevice as sd
    import array
    # No file writes; small buffer discarded after calculating RMS.
    frames=sd.rec(32000,samplerate=16000,channels=1,dtype='int16',blocking=True)
    values=frames.reshape(-1)
    rms=math.sqrt(sum(int(x)**2 for x in values)/max(1,len(values)))/32768
    del frames
    return {'status':'tested','duration_seconds':2,'peak_audio_discarded':True,'rms_normalized':round(rms,5)}

def check_camera():
    if not consent('Open your DEFAULT WEBCAM briefly for a single frame (not saved)?'):
        return {'status':'not_tested','reason':'permission_declined'}
    import cv2
    cap=cv2.VideoCapture(0)
    try:
        if not cap.isOpened():return {'status':'failed','reason':'camera_unavailable'}
        good,frame=cap.read()
        if not good:return {'status':'failed','reason':'camera_read_failed'}
        height,width=frame.shape[:2]
        del frame
        return {'status':'tested','frame_read':True,'resolution':[width,height],'image_saved':False}
    finally:cap.release()

def check_ollama():
    if not consent('Query locally installed Ollama models at 127.0.0.1:11434?'):
        return {'status':'not_tested','reason':'permission_declined'}
    import urllib.request
    with urllib.request.urlopen('http://127.0.0.1:11434/api/tags',timeout=4) as r:
        data=json.loads(r.read(200_000))
    return {'status':'tested','model_count':len(data.get('models',[])),'inference_tested':False}

def check_serial():
    if not consent('Enumerate available serial ports (without sending commands)?'):
        return {'status':'not_tested','reason':'permission_declined'}
    from serial.tools import list_ports
    return {'status':'tested','ports':[{'device':x.device,'description':x.description[:70]} for x in list_ports.comports()][:25],
            'commands_sent':0}

def check_uia():
    if platform.system()!='Windows':return {'status':'not_applicable','reason':'Windows required'}
    if not consent('Enumerate up to 10 visible Windows UI window titles (not recorded)?'):
        return {'status':'not_tested','reason':'permission_declined'}
    from pywinauto import Desktop
    return {'status':'tested','visible_window_count':len(Desktop(backend='uia').windows()[:10]),'clicked':False}

def main():
    p=argparse.ArgumentParser(description='JARVIS real-device integration test (all opt-in, no recordings saved)')
    for key in ('mic','camera','ollama','serial','uia'):p.add_argument('--'+key,action='store_true')
    p.add_argument('--report',help='Optional explicit JSON output file (sanitize before sharing)')
    args=p.parse_args()
    output={'timestamp_utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),
            'system':platform.system(),'python':platform.python_version(),
            'package_detected':{n:installed(n) for n in ('fastapi','uvicorn','vosk','sounddevice','cv2','pywinauto','serial','cryptography')},
            'note':'Detected packages are not proof of functioning hardware. Only explicitly requested probes are tested.'}
    for flag,fn in [('mic',check_microphone),('camera',check_camera),('ollama',check_ollama),('serial',check_serial),('uia',check_uia)]:
        if not getattr(args,flag):continue
        try:output[flag]=fn()
        except Exception as e:output[flag]={'status':'failed','error_type':type(e).__name__,'error':str(e)[:180]}
    result=json.dumps(output,indent=2)
    print(result)
    if args.report:
        dest=Path(args.report).expanduser().resolve()
        if dest.exists():raise FileExistsError('Refusing to overwrite an existing report.')
        dest.write_text(result,encoding='utf8')
        print('Saved report:',dest)
if __name__=='__main__':main()
