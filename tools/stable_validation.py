#!/usr/bin/env python3
"""Offline regression gate for JARVIS STABLE v16.

Does not open camera, mic, browser, accounts or network. Runs only local
TestClient and temporary-directory tests and records outcome to a local report.
"""
from __future__ import annotations
import hashlib
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
from contextlib import closing

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from fastapi import FastAPI
from fastapi.testclient import TestClient
from backend import nexus_stable as stable
from backend.nexus_stable_routes import router

class StableTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(prefix='jarvis-stable-')
        self.addCleanup(self.tmp.cleanup)
        root=Path(self.tmp.name)
        (root/'README.md').write_text('# Test workspace\nNo private information here.\n')
        (root/'subfolder').mkdir()
        (root/'subfolder'/'test.py').write_text('print(5)\n')
        (root/'data').mkdir()
        (root/'data'/'token.txt').write_text('sensitive')
        self.probepatch=[patch.object(stable,'ROOT',root),patch.object(stable,'DATA',root/'data'),
                         patch.object(stable,'DB',root/'data'/'nexus_stable.db'),
                         patch.object(stable,'model_probe',lambda:{'connected':False,'models':[],'detail':'simulated offline'}),
                         patch.dict(os.environ,{'JARVIS_WORKSPACE':str(root)})]
        for p in self.probepatch:p.start();self.addCleanup(p.stop)
        app=FastAPI();app.include_router(router)
        self.client=TestClient(app)

    def test_live_health_reports_not_guarantees(self):
        r=self.client.get('/nexus/stable/health');self.assertEqual(r.status_code,200)
        h=r.json();self.assertEqual(h['version'],'16.0-stable')
        self.assertIn('NOT proof',h['caution']);self.assertEqual(h['models']['connected'],False)
        self.assertTrue(any(x['id']=='voice_model_files' for x in h['features']))

    def test_offline_router_is_nonexecuting(self):
        data=self.client.post('/nexus/stable/command/route',json={'text':'I need help debug code'}).json()
        self.assertEqual(data['view'],'intelligence');self.assertFalse(data['executed'])
        self.assertFalse(self.client.post('/nexus/stable/command/offline',json={'text':'help'}).json()['generated_by_llm'])

    def test_two_step_review_execution_and_receipts(self):
        content=(Path(self.tmp.name)/'README.md').read_bytes()
        req={'steps':[{'kind':'workspace_scan','path':'subfolder'}, {'kind':'file_hash','path':'README.md'}]}
        p=self.client.post('/nexus/stable/missions/preview',json=req)
        self.assertEqual(p.status_code,200,p.text)
        plan=p.json();id_=plan['id'];digest=plan['sha256']
        self.assertEqual(self.client.post(f'/nexus/stable/missions/{id_}/execute',json={'sha256':digest,'confirmed':False}).status_code,403)
        self.assertEqual(self.client.post(f'/nexus/stable/missions/{id_}/execute',json={'sha256':'0'*64,'confirmed':True}).status_code,403)
        done=self.client.post(f'/nexus/stable/missions/{id_}/execute',json={'sha256':digest,'confirmed':True})
        self.assertEqual(done.status_code,200,done.text)
        self.assertEqual(done.json()['state'],'verified')
        self.assertEqual(done.json()['results'][1]['result']['sha256'],hashlib.sha256(content).hexdigest())
        self.assertEqual((Path(self.tmp.name)/'README.md').read_bytes(),content)
        self.assertEqual(self.client.post(f'/nexus/stable/missions/{id_}/execute',json={'sha256':digest,'confirmed':True}).status_code,403)
        logs=self.client.get('/nexus/stable/receipts').json()['items']
        self.assertTrue(any(x['outcome']=='verified' for x in logs))
        self.assertFalse(any('README.md' in json.dumps(x) for x in logs))

    def test_workspace_restrictions(self):
        for name in ['../outside','data','/etc/passwd','.git/config','jarvis.env','credentials.json','private.pem']:
            resp=self.client.post('/nexus/stable/missions/preview',json={'steps':[{'kind':'read_excerpt','path':name}]})
            self.assertIn(resp.status_code,(400,403),name)
        link=Path(self.tmp.name)/'linked';link.symlink_to(Path(self.tmp.name)/'README.md')
        self.assertEqual(self.client.post('/nexus/stable/missions/preview',json={'steps':[{'kind':'file_hash','path':'linked'}]}).status_code,403)
        self.assertIn(self.client.post('/nexus/stable/missions/preview',json={'steps':[{'kind':'run_shell','path':''}]}).status_code,(400,403))
        self.assertEqual(self.client.post('/nexus/stable/missions/preview',json={'steps':[]}).status_code,422)

    def test_stale_plan_after_file_removed(self):
        r=self.client.post('/nexus/stable/missions/preview',json={'steps':[{'kind':'read_excerpt','path':'README.md'}]}).json()
        (Path(self.tmp.name)/'README.md').unlink()
        resp=self.client.post(f"/nexus/stable/missions/{r['id']}/execute",json={'sha256':r['sha256'],'confirmed':True})
        self.assertIn(resp.status_code,(400,403))
        self.assertEqual(self.client.get(f"/nexus/stable/missions/{r['id']}").json()['state'],'awaiting_review')

    def test_legacy_safe_mode_blocks_execution(self):
        import sqlite3
        security_db=Path(self.tmp.name)/'data'/'nexus_titan.db'
        with closing(sqlite3.connect(security_db)) as conn, conn:
            conn.execute('CREATE TABLE config (key TEXT PRIMARY KEY, val TEXT)')
            conn.execute("INSERT INTO config VALUES('safe_mode','1')")
        self.assertTrue(stable.guard_flags()['safe_mode'])
        resp=self.client.post('/nexus/stable/missions/preview',json={'steps':[{'kind':'health_check'}]})
        self.assertEqual(resp.status_code,403)
        with closing(sqlite3.connect(security_db)) as conn, conn:
            conn.execute("UPDATE config SET val='0' WHERE key='safe_mode'")
            conn.execute("INSERT INTO config VALUES('airgap','1')")
        self.assertTrue(stable.guard_flags()['airgap'])
        self.assertEqual(self.client.post('/nexus/stable/missions/preview',json={'steps':[{'kind':'health_check'}]}).status_code,200)

    def test_recovery_report_does_not_modify_files(self):
        before=sorted(x.name for x in (Path(self.tmp.name)/'data').iterdir())
        report=self.client.get('/nexus/stable/recovery').json()
        self.assertIn('restored automatically',report['rollback'])
        self.assertEqual(before,sorted(x.name for x in (Path(self.tmp.name)/'data').iterdir()))

if __name__=='__main__':
    suite=unittest.defaultTestLoader.loadTestsFromTestCase(StableTests)
    result=unittest.TextTestRunner(verbosity=2).run(suite)
    report={'status':'passed' if result.wasSuccessful() else 'failed',
            'checks':[{'name':'STABLE offline API & permissions','passed':result.wasSuccessful(),
                       'run':result.testsRun,'failures':len(result.failures),'errors':len(result.errors)}],
            'note':'Offline temp-data tests only. Windows hardware and Ollama inference were not tested.'}
    path=ROOT/'VALIDATION_STABLE_RUNTIME.json'
    path.write_text(json.dumps(report,indent=2),encoding='utf8')
    print('Local validation report:',path)
    sys.exit(0 if result.wasSuccessful() else 1)
