#!/usr/bin/env python3
"""Opt-in Raspberry Pi/second-PC voice satellite: locally transcribes and queues TEXT ONLY.

No audio is sent to the desktop. Remote requests can never execute PC actions.
For safe pairing, prefer a pinned HTTPS bridge instead of HTTP on an open LAN.
"""
from __future__ import annotations
import argparse
import getpass
import json
import urllib.request
import wave
from pathlib import Path


def transcript_from_wav(path, model_dir):
    from vosk import Model, KaldiRecognizer
    with wave.open(str(path),'rb') as wav:
        if wav.getnchannels()!=1 or wav.getframerate()!=16000 or wav.getsampwidth()!=2:
            raise ValueError('Expected 16kHz mono 16-bit PCM WAV. Convert locally with FFmpeg first.')
        if wav.getnframes()/16000>60:
            raise ValueError('Satellite recordings must be 60 seconds or shorter.')
        rec=KaldiRecognizer(Model(str(model_dir)),16000)
        while True:
            frames=wav.readframes(4000)
            if not frames:break
            rec.AcceptWaveform(frames)
        return json.loads(rec.FinalResult()).get('text','').strip()


def queue_text(url, token, text, expected_cert_hash):
    from secure_note_sync import fingerprint_context, request
    opener=fingerprint_context(url,expected_cert_hash)
    if not text or len(text)>300:raise ValueError('Satellite text must be 1–300 characters.')
    return request(url,token,'/request',{'command':'[VOICE SATELLITE] '+text[:280]},context=opener)


def main():
    p=argparse.ArgumentParser(description='Consent-controlled audio to reviewed desktop request')
    p.add_argument('--wav',required=True,help='A local WAV that YOU recorded with consent')
    p.add_argument('--model',required=True,help='Installed local Vosk model directory')
    p.add_argument('--url',required=True,help='https://LAN_HOST:8765 with pinned TLS')
    p.add_argument('--cert-sha256',required=True)
    args=p.parse_args()
    text=transcript_from_wav(Path(args.wav),Path(args.model))
    print('Recognized local text:',text or '(silence)')
    if text and input('Queue this as a desktop approval request? [y/N] ').strip().lower()=='y':
        token=getpass.getpass('Phone pairing token: ')
        print(queue_text(args.url,token,text,args.cert_sha256))

if __name__=='__main__':main()
