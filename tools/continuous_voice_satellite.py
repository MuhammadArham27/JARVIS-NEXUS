#!/usr/bin/env python3
"""Explicit opt-in, bounded voice satellite (local microphone, wake phrase, TEXT only).

Use on a trusted second PC/Raspberry Pi. Requires a pinned HTTPS JARVIS phone
bridge. Mic samples remain local; desktop actions always require approval.
"""
from __future__ import annotations
import argparse
import getpass
import json
import queue
import time
from pathlib import Path

WAKE=('hey jarvis','hello jarvis')

def extract_wake(text: str) -> str | None:
    normalized=' '.join(text.lower().split())
    for phrase in WAKE:
        if normalized.startswith(phrase+' '):
            command=normalized[len(phrase):].strip()
            return command[:275] if command else None
    return None

def check_settings(args):
    if not args.enable_mic or not args.ack_consent:
        raise PermissionError('Microphone permission requires BOTH --enable-mic and --ack-consent.')
    if not args.url.startswith('https://') or not len(args.cert_sha256)==64:
        raise ValueError('Pinned HTTPS URL and SHA-256 certificate fingerprint are required.')
    if not Path(args.model).is_dir():raise ValueError('Vosk model directory is missing.')
    if args.max_minutes<1 or args.max_minutes>120:raise ValueError('Limit listening to 1–120 minutes.')

def listen(args, token):
    check_settings(args)
    import vosk
    import sounddevice as sd
    from voice_satellite import queue_text
    frames=queue.Queue(maxsize=45)
    rec=vosk.KaldiRecognizer(vosk.Model(args.model),16000)
    stop=time.monotonic()+60*args.max_minutes
    sent=0;last_sent=0.0;dropped=0
    def callback(indata,nframes,time_info,status):
        nonlocal dropped
        try:frames.put_nowait(bytes(indata))
        except queue.Full:dropped+=1
    print('MICROPHONE ACTIVE: voice satellite is listening on THIS device only.')
    print('Say "Hey Jarvis" followed by a short command. Requests require desktop approval.')
    print('Press Ctrl+C to stop. Hard limit: '+str(args.max_minutes)+' minutes. No raw audio is transmitted.')
    try:
        with sd.RawInputStream(samplerate=16000,blocksize=4000,channels=1,dtype='int16',callback=callback):
            while time.monotonic()<stop:
                try:chunk=frames.get(timeout=.5)
                except queue.Empty:continue
                if rec.AcceptWaveform(chunk):
                    text=json.loads(rec.Result()).get('text','').strip()
                    command=extract_wake(text)
                    if not command or time.monotonic()-last_sent<4:continue
                    print('Recognized (local):',command)
                    # Even approved text is queued, never executed.
                    try:
                        result=queue_text(args.url,token,command,args.cert_sha256)
                        print('Queued for approval:',result)
                        sent+=1;last_sent=time.monotonic()
                    except Exception as exc:
                        print('Could not queue request:',str(exc)[:200])
    except KeyboardInterrupt:print('Stopped by operator.')
    print('Microphone stopped. Queued:',sent,'; dropped local frames:',dropped)

def main():
    parser=argparse.ArgumentParser(description='JARVIS voice satellite (manual opt-in; privacy first)')
    parser.add_argument('--model',required=True,help='Local Vosk model directory')
    parser.add_argument('--url',required=True,help='Pinned HTTPS phone bridge URL')
    parser.add_argument('--cert-sha256',required=True,help='Verified TLS certificate fingerprint')
    parser.add_argument('--max-minutes',type=int,default=15)
    parser.add_argument('--enable-mic',action='store_true')
    parser.add_argument('--ack-consent',action='store_true')
    args=parser.parse_args();check_settings(args)
    print('Consent is required from everyone whose voices may be recorded nearby.')
    if input('Activate this device microphone NOW? [type YES] ').strip()!='YES':return
    token=getpass.getpass('JARVIS phone pairing token: ')
    if not token:raise ValueError('Pairing token is required.')
    listen(args,token)

if __name__=='__main__':main()
