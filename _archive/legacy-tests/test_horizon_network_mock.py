"""HTTPX mock tests: no real internet, cloud models or device hardware used."""
from pathlib import Path
import sys,tempfile,types
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
if 'pyautogui' not in sys.modules:
 m=types.ModuleType('pyautogui');m.FAILSAFE=True;m.PAUSE=.25;m.hotkey=lambda *x:None;sys.modules['pyautogui']=m
from backend import nexus_horizon as h
import httpx
class FakeResponse:
    def __init__(self,text='one'):
        self.status_code=200;self.headers={'content-type':'text/html'};self.text=text
    def iter_bytes(self):yield self.text.encode('utf8')
    def json(self):return {'models':[{'name':'local-demo:3b'}]}
    def raise_for_status(self):pass
class FakeClient:
    content='<html><title>Release</title><body>version one</body></html>'
    def __init__(self,**kw):
        assert kw.get('trust_env') is False
        assert kw.get('follow_redirects',False) is False
    def __enter__(self):return self
    def __exit__(self,*args):pass
    def stream(self,method,url,**kwargs):
        assert method=='GET' and url=='https://example.com/'
        return FakeStream(FakeResponse(self.content))
    def get(self,url):return FakeResponse()
    def post(self,url,json=None):
        assert url=='http://127.0.0.1:11434/api/generate'
        assert json['model']=='local-demo:3b'
        return FakeGenerate()
class FakeStream:
    def __init__(self,res):self.res=res
    def __enter__(self):return self.res
    def __exit__(self,*args):pass
class FakeGenerate(FakeResponse):
    def json(self):return {'response':'The answer is 4.'}

def test_network_mocks():
    with tempfile.TemporaryDirectory() as td:
        root=Path(td)
        with patch.object(h,'DATA',root),patch.object(h,'DB',root/'horizon.db'),patch.object(h.titan,'setting',return_value=''),patch.object(httpx,'Client',FakeClient),patch.object(h,'_validate_url',return_value='https://example.com/'),patch.object(h.sg,'permitted',return_value=None):
            item=h.website_check('https://example.com/',True)
            assert item['first_check'] and not item['changed']
            FakeClient.content='<html><title>Release</title><body>version two</body></html>'
            assert h.website_check('https://example.com/',True)['changed'] is True
            assert h.website_list()['items'][0]['changes']==1
            assert h.evaluation_models()['models']==['local-demo:3b']
            review=h.evaluation_run('local-demo:3b','What is 2+2?','4',True)
            assert review['expected_match'] and review['latency_ms']>=0
            assert h.evaluation_history()['items'][0]['score']==1
if __name__=='__main__':test_network_mocks();print('HORIZON mocked network change/model evaluation checks PASSED')
