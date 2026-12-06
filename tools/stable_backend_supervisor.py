#!/usr/bin/env python3
"""Opt-in backend watchdog. Only the local API process is restarted; never tasks.

Run from the JARVIS project root using a configured virtual environment. Does
not start microphone, browser, robotics, email or other external integrations.
"""
from __future__ import annotations
import collections
import http.client
import os
from pathlib import Path
import signal
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
PORT = 8010
STOP = False


def stop(_signum, _frame):
    global STOP
    STOP = True


def alive():
    try:
        connection = http.client.HTTPConnection('127.0.0.1', PORT, timeout=1)
        connection.request('GET','/health')
        response=connection.getresponse()
        connection.close()
        return response.status==200
    except (OSError, TimeoutError):return False


def main():
    signal.signal(signal.SIGINT,stop)
    signal.signal(signal.SIGTERM,stop)
    if alive():
        print('Backend already answers on port 8010; watchdog will not start a duplicate.',flush=True)
        return 2
    restarts=collections.deque()
    child=None
    try:
        while not STOP:
            now=time.monotonic()
            while restarts and now-restarts[0]>600:restarts.popleft()
            if len(restarts)>=5:
                print('Safety stop: more than five backend launches in ten minutes. Inspect logs before restarting.',flush=True)
                return 1
            restarts.append(now)
            print(f'Launching supervised JARVIS backend (attempt {len(restarts)}/5 in rolling 10 minutes).',flush=True)
            child=subprocess.Popen([sys.executable,'-m','uvicorn','backend.main:app','--host','127.0.0.1','--port',str(PORT)],
                                   cwd=str(ROOT), env=os.environ.copy())
            for tick in range(120):
                if STOP or child.poll() is not None:break
                time.sleep(1)
                if tick>=12 and tick%8==0 and not alive():
                    print('Backend health check failed: monitoring process and logs.',flush=True)
            if STOP:break
            if child.poll() is None:
                # After warmup, observe until exit; no unsafe auto-replay.
                missed=0
                while not STOP and child.poll() is None:
                    if alive():missed=0
                    else:missed+=1
                    if missed>=3:
                        print('Three consecutive health-check failures. Restarting backend only.',flush=True)
                        child.terminate()
                        break
                    time.sleep(4)
            if child.poll() is None:
                try:child.wait(timeout=7)
                except subprocess.TimeoutExpired:child.kill();child.wait(timeout=3)
            if not STOP:
                print(f'Backend exit status {child.returncode}. Automatic actions remain paused.',flush=True)
                time.sleep(min(2**len(restarts),25))
    finally:
        if child is not None and child.poll() is None:
            child.terminate()
            try:child.wait(timeout=7)
            except subprocess.TimeoutExpired:child.kill()
    return 0

if __name__=='__main__':sys.exit(main())
