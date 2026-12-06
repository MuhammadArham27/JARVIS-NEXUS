#!/usr/bin/env python3
"""Offline release installer; run with JARVIS fully closed. No background execution."""
import argparse,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from backend import nexus_release_v19 as u
p=argparse.ArgumentParser(description='Install or roll back a verified, staged update after exiting JARVIS')
p.add_argument('action',choices=['apply','rollback'])
p.add_argument('--stage-id',required=True)
p.add_argument('--confirmed',action='store_true',help='I closed all JARVIS windows and processes and approve the change')
a=p.parse_args()
if not a.confirmed:p.error('You must close all JARVIS processes and provide --confirmed.')
try:
 result=(u.apply_stopped if a.action=='apply' else u.rollback_stopped)(a.stage_id,confirmed=True)
 print(result)
except (PermissionError,ValueError,OSError) as e:
 print('Update refused:',str(e),file=sys.stderr);sys.exit(1)
