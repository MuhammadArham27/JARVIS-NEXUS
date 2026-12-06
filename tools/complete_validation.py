#!/usr/bin/env python3
"""Deterministic v17 integration + security tests (no hardware or external network)."""
import base64
import hashlib
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from fastapi import FastAPI
from fastapi.testclient import TestClient
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.hazmat.primitives.serialization import Encoding,PublicFormat
from backend import nexus_complete as c
from backend.nexus_complete_routes import router

class CompleteTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(prefix='jarvis-v17-test-')
        self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name); (self.root/'workspace').mkdir()
        self.ws=self.root/'workspace'
        (self.ws/'intro.md').write_text('hello',encoding='utf8')
        patches=[patch.object(c,'ROOT',self.root),patch.object(c,'DATA',self.root/'data'),
                 patch.object(c,'DB',self.root/'data'/'complete.db'),patch.object(c,'BACKUPS',self.root/'data'/'backups'),
                 patch.object(c.nexus_stable,'guard_flags',lambda:{'safe_mode':False,'airgap':False}),
                 patch.dict(os.environ,{'JARVIS_WORKSPACE':str(self.ws)})]
        for p in patches:p.start();self.addCleanup(p.stop)
        api=FastAPI();api.include_router(router)
        self.client=TestClient(api)

    def enroll_login(self):
        self.assertEqual(self.client.post('/nexus/complete/auth/enroll',json={'passphrase':'uniquely-long-secret-42','confirmed':True}).status_code,200)
        r=self.client.post('/nexus/complete/auth/login',json={'passphrase':'uniquely-long-secret-42'})
        self.assertEqual(r.status_code,200,r.text)
        return {'X-Jarvis-Session':r.json()['token']}

    def preview(self,steps):
        p=self.client.post('/nexus/complete/missions/preview',json={'steps':steps})
        self.assertEqual(p.status_code,200,p.text)
        return p.json()

    def test_health_is_honest(self):
        with patch.object(c.nexus_stable,'health',return_value={
            'features':[], 'resources':{'available':False},'models':{'connected':False},'safe_mode':False,'airgap':False}):
            h=self.client.get('/nexus/complete/health')
            self.assertEqual(h.status_code,200,h.text)
            checks={x['id']:x['state'] for x in h.json()['checks']}
            self.assertEqual(checks['windows_hello'],'not_implemented')
            self.assertEqual(checks['automatic_full_sync'],'partial')

    def test_passphrase_requires_approval_and_expires(self):
        self.assertEqual(self.client.post('/nexus/complete/auth/enroll',json={'passphrase':'uniquely-long-secret-42','confirmed':False}).status_code,403)
        headers=self.enroll_login()
        self.assertEqual(self.client.post('/nexus/complete/auth/login',json={'passphrase':'incorrect'}).status_code,403)
        self.assertEqual(self.client.post('/nexus/complete/auth/logout',headers=headers,json={}).status_code,200)
        p=self.preview([{'kind':'write_text','path':'new.md','content':'hello'}])
        self.assertEqual(self.client.post(f"/nexus/complete/missions/{p['id']}/run",json={'sha256':p['sha256'],'confirmed':True},headers=headers).status_code,403)

    def test_review_and_rollback(self):
        headers=self.enroll_login()
        p=self.preview([{'kind':'mkdir','path':'demo'},{'kind':'write_text','path':'demo/hello.md','content':'Created by safe test'}])
        endpoint=f"/nexus/complete/missions/{p['id']}/run"
        self.assertEqual(self.client.post(endpoint,json={'sha256':p['sha256'],'confirmed':False},headers=headers).status_code,403)
        self.assertEqual(self.client.post(endpoint,json={'sha256':'0'*64,'confirmed':True},headers=headers).status_code,403)
        r=self.client.post(endpoint,json={'sha256':p['sha256'],'confirmed':True},headers=headers)
        self.assertEqual(r.status_code,200,r.text)
        self.assertEqual((self.ws/'demo'/'hello.md').read_text(),'Created by safe test')
        self.assertEqual(self.client.post(endpoint,json={'sha256':p['sha256'],'confirmed':True},headers=headers).status_code,403)
        rollback=self.client.post(f"/nexus/complete/missions/{p['id']}/rollback",json={'confirmed':True},headers=headers)
        self.assertEqual(rollback.status_code,200,rollback.text)
        self.assertFalse((self.ws/'demo').exists())

    def test_stale_preview_does_not_overwrite_new_content(self):
        headers=self.enroll_login()
        p=self.preview([{'kind':'write_text','path':'intro.md','content':'suggested'}])
        (self.ws/'intro.md').write_text('important new edit',encoding='utf8')
        r=self.client.post(f"/nexus/complete/missions/{p['id']}/run",
                           json={'sha256':p['sha256'],'confirmed':True},headers=headers)
        self.assertEqual(r.status_code,403)
        self.assertEqual((self.ws/'intro.md').read_text(),'important new edit')

    def test_modified_files_block_rollback(self):
        headers=self.enroll_login()
        p=self.preview([{'kind':'write_text','path':'intro.md','content':'after'}])
        self.assertEqual(self.client.post(f"/nexus/complete/missions/{p['id']}/run",json={'sha256':p['sha256'],'confirmed':True},headers=headers).status_code,200)
        (self.ws/'intro.md').write_text('changed since task')
        r=self.client.post(f"/nexus/complete/missions/{p['id']}/rollback",json={'confirmed':True},headers=headers)
        self.assertEqual(r.status_code,403)
        self.assertEqual((self.ws/'intro.md').read_text(),'changed since task')

    def test_unsafe_workspace_paths(self):
        self.enroll_login()
        for bad in ['../secrets.md','data/private.md','.credentials/token.md','C:/Windows/test.md','no/../../file.md']:
            r=self.client.post('/nexus/complete/missions/preview',json={'steps':[{'kind':'write_text','path':bad,'content':'x'}]})
            self.assertIn(r.status_code,(400,403),bad)
        (self.ws/'link').symlink_to(self.root,target_is_directory=True)
        r=self.client.post('/nexus/complete/missions/preview',json={'steps':[{'kind':'write_text','path':'link/escape.md','content':'x'}]})
        self.assertEqual(r.status_code,403)

    def test_memory_and_notification_privacy(self):
        self.assertEqual(self.client.post('/nexus/complete/memory/search',json={'query':'remembered'}).status_code,200)
        self.assertEqual(self.client.post('/nexus/complete/notifications',json={'title':'Test','message':'Private'}).status_code,403)
        h=self.enroll_login()
        self.assertEqual(self.client.post('/nexus/complete/notifications',headers=h,json={'title':'Test','message':'Private'}).status_code,200)
        self.assertEqual(self.client.get('/nexus/complete/notifications').json()['items'][0]['title'],'Test')
        event=self.client.get('/nexus/complete/activity').json()
        self.assertNotIn('Private',json.dumps(event))

    def test_signed_update_requires_trusted_key_and_digest(self):
        h=self.enroll_login()
        d=self.ws/'updates';d.mkdir()
        archive=d/'release.zip';archive.write_bytes(b'fake archive for hashing and signature test')
        key=Ed25519PrivateKey.generate();(d/'trusted.pub').write_bytes(key.public_key().public_bytes(Encoding.PEM,PublicFormat.SubjectPublicKeyInfo))
        fields={'version':'17.0','filename':'release.zip','sha256':hashlib.sha256(archive.read_bytes()).hexdigest()}
        raw=json.dumps(fields,sort_keys=True,separators=(',',':')).encode()
        sig=key.sign(b'JARVIS-COMPLETE-UPDATE-V17\n'+raw)
        (d/'release.json').write_text(json.dumps({**fields,'signature':base64.b64encode(sig).decode()}))
        request={'manifest':'updates/release.json','archive':'updates/release.zip','public_key':'updates/trusted.pub','confirmed':True}
        response=self.client.post('/nexus/complete/update/verify',json=request,headers=h)
        self.assertEqual(response.status_code,200,response.text)
        self.assertEqual(response.json()['status'],'verified_not_installed')
        archive.write_bytes(b'tampered bytes')
        self.assertEqual(self.client.post('/nexus/complete/update/verify',json=request,headers=h).status_code,403)

if __name__=='__main__':
    suite=unittest.defaultTestLoader.loadTestsFromTestCase(CompleteTests)
    result=unittest.TextTestRunner(verbosity=2).run(suite)
    report={'release':'17.0','tests_run':result.testsRun,'failures':len(result.failures),'errors':len(result.errors),
            'passed':result.wasSuccessful(),'scope':'offline API and security checks; no Windows/hardware claims'}
    output=ROOT/'VALIDATION_COMPLETE_RUNTIME.json'
    output.write_text(json.dumps(report,indent=2))
    print('Wrote:',output)
    sys.exit(0 if result.wasSuccessful() else 1)
