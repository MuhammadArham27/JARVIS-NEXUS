#!/usr/bin/env python3
"""PRO v18 local backend/security integration tests. Never opens mic/camera/network."""
import asyncio
import hashlib
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

from fastapi import FastAPI
from fastapi.testclient import TestClient
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from backend import nexus_pro as p, nexus_complete as c
from backend.nexus_pro_routes import router as pro_router
from backend.nexus_complete_routes import router as old_router

class ProTests(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory(prefix='jarvis-pro-test-');self.addCleanup(self.tmp.cleanup)
  self.folder=Path(self.tmp.name);self.ws=self.folder/'workspace';self.ws.mkdir()
  (self.ws/'project.md').write_text('Hello PRO 18 research workspace\n')
  self.patchers=[patch.object(p,'ROOT',self.folder),patch.object(p,'DATA',self.folder/'data'),patch.object(p,'DB',self.folder/'data'/'pro.db'),
                 patch.object(c,'ROOT',self.folder),patch.object(c,'DATA',self.folder/'data'),patch.object(c,'DB',self.folder/'data'/'complete.db'),patch.object(c,'BACKUPS',self.folder/'data'/'rollback'),
                 patch.object(c.nexus_stable,'guard_flags',return_value={'safe_mode':False,'airgap':False}),
                 patch.dict(os.environ,{'JARVIS_WORKSPACE':str(self.ws)})]
  for pt in self.patchers:pt.start();self.addCleanup(pt.stop)
  c.TOKENS.clear()
  app=FastAPI();app.include_router(pro_router);app.include_router(old_router)
  self.client=TestClient(app)
 def token(self):
  r=self.client.post('/nexus/complete/auth/enroll',json={'passphrase':'my-v18-secret-passphrase!','confirmed':True})
  self.assertEqual(r.status_code,200,r.text)
  resp=self.client.post('/nexus/complete/auth/login',json={'passphrase':'my-v18-secret-passphrase!'})
  self.assertEqual(resp.status_code,200,resp.text)
  return {'X-Jarvis-Session':resp.json()['token']}
 def test_health_is_truthful(self):
  r=self.client.get('/nexus/pro/readiness');self.assertEqual(r.status_code,200,r.text)
  d=r.json();self.assertEqual(d['version'],'18.0-development')
  self.assertIn('Legacy API routes do not all require authentication',d['limitations'])
  states={x['name']:x['state'] for x in d['checks']}
  self.assertIn(states['windows_hello'],{'not_available','detected_unverified'})
  self.assertNotIn('success',states.values())
 def test_permission_default_on_backward_compat(self):
  self.assertEqual(self.client.get('/nexus/pro/permissions').json()['tools']['camera'],True)
  self.assertIsNone(p.check_legacy_permission('/nexus/face/enroll','POST'))
 def test_permission_change_needs_auth_and_review(self):
  body={'tool':'camera','enabled':False,'confirmed':True}
  self.assertEqual(self.client.post('/nexus/pro/permissions',json=body).status_code,403)
  tok=self.token()
  self.assertEqual(self.client.post('/nexus/pro/permissions',headers=tok,json={**body,'confirmed':False}).status_code,403)
  r=self.client.post('/nexus/pro/permissions',headers=tok,json=body)
  self.assertEqual(r.status_code,200,r.text)
  self.assertEqual(p.check_legacy_permission('/nexus/face/enroll','POST'),'camera')
  self.assertIsNone(p.check_legacy_permission('/nexus/face/enroll','GET'))
  self.assertEqual(len(self.client.get('/nexus/pro/privacy/history').json()['items']),1)
 def test_file_and_microphone_blocks(self):
  tok=self.token()
  for tool in ('files','microphone'):
   r=self.client.post('/nexus/pro/permissions',headers=tok,json={'tool':tool,'enabled':False,'confirmed':True})
   self.assertEqual(r.status_code,200)
  self.assertEqual(p.check_legacy_permission('/nexus/complete/missions/abc/run','POST'),'files')
  self.assertFalse(p.permissions()['tools']['microphone'])
 def test_workspace_search_is_scoped_and_skips_private(self):
  (self.ws/'private').mkdir();(self.ws/'private'/'hidden.md').write_text('magictoken')
  (self.folder/'outside.md').write_text('magictoken')
  d=self.client.post('/nexus/pro/search',json={'query':'PRO 18','limit':20}).json()
  self.assertTrue(any(x.get('path')=='project.md' for x in d['items']))
  d2=self.client.post('/nexus/pro/search',json={'query':'magictoken'}).json()
  self.assertFalse(d2['items'])
  self.assertEqual(self.client.post('/nexus/pro/search',json={'query':'x'}).status_code,422)
 def test_strict_auth_opt_in_and_exceptions(self):
  self.assertFalse(p.strict_auth_required('/nexus/agent/execute','POST',flag=False))
  self.assertTrue(p.strict_auth_required('/nexus/agent/execute','POST',flag=True))
  self.assertTrue(p.strict_auth_required('/automation/workflows','POST',flag=True))
  self.assertFalse(p.strict_auth_required('/nexus/complete/auth/login','POST',flag=True))
  self.assertFalse(p.strict_auth_required('/health','GET',flag=True))
 def test_strict_auth_does_not_expose_tokens(self):
  self.token()
  r=self.client.get('/nexus/pro/readiness').json()
  self.assertNotIn('token',json.dumps(r).lower())

 def test_voice_enumeration_has_no_capture(self):
  r=self.client.get('/nexus/pro/voice/devices')
  self.assertEqual(r.status_code,200)
  self.assertEqual(r.json()['recorded'],False)
 def test_quality_record_auth_and_sanitized(self):
  self.assertEqual(self.client.post('/nexus/pro/quality',json={'component':'pro-smoke','status':'pass','duration_ms':19}).status_code,403)
  tok=self.token()
  r=self.client.post('/nexus/pro/quality',headers=tok,json={'component':'pro-smoke','status':'pass','duration_ms':19})
  self.assertEqual(r.status_code,200,r.text)
  self.assertEqual(self.client.get('/nexus/pro/quality').json()['items'][0]['component'],'pro-smoke')
  self.assertEqual(self.client.post('/nexus/pro/quality',headers=tok,json={'component':'../../passwd','status':'pass','duration_ms':20}).status_code,400)
 def test_windows_hello_cannot_be_faked(self):
  with patch.object(p.platform,'system',return_value='Linux'):
   r=self.client.post('/nexus/pro/auth/windows-hello',json={})
   self.assertEqual(r.status_code,501,r.text)
 def test_perf_metadata_only(self):
  p.measure('/nexus/pro/readiness','GET',12.5,200)
  report=self.client.get('/nexus/pro/performance').json()
  self.assertGreaterEqual(report['requests_sampled'],1)
  self.assertNotIn('path',report)
 def test_release_truth_and_sync(self):
  rel=self.client.get('/nexus/pro/release/status').json()
  self.assertFalse(rel['auto_update'])
  self.assertEqual(rel['installation'].startswith('Windows build recipe'),True)
  d=self.client.get('/nexus/pro/sync/status')
  self.assertEqual(d.status_code,200,d.text)
  self.assertEqual(d.json()['mode'],'manual_or_explicitly_reviewed')

if __name__=='__main__':
 unittest.main(verbosity=2)
