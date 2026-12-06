"""APEX v11 structural UI test — no browser/network/device needed."""
from html.parser import HTMLParser
from pathlib import Path
import re,subprocess
ROOT=Path(__file__).resolve().parents[1]
html=(ROOT/'desktop/index.html').read_text('utf-8')
js=(ROOT/'desktop/apex-ui.js').read_text('utf-8')
class P(HTMLParser):
 def __init__(self):super().__init__();self.ids=[];self.views=[];self.nav=[];self.actions=[]
 def handle_starttag(self,tag,attrs):
  d=dict(attrs)
  if 'id'in d:self.ids.append(d['id'])
  if 'data-view'in d:self.views.append(d['data-view'])
  if 'data-view-link'in d:self.nav.append(d['data-view-link'])
  if 'data-apex-action'in d:self.actions.append(d['data-apex-action'])
p=P();p.feed(html)
assert len(p.ids)==len(set(p.ids)),f'Duplicate HTML IDs: {[x for x in p.ids if p.ids.count(x)>1]}'
for name in ['apex','apex-missions','apex-engineering','apex-vision','apex-guardian']:
 assert name in p.views and name in p.nav,name
 assert f"'{name}':" in (ROOT/'desktop/hud.js').read_text() or name=='apex',name
assert len(p.actions)>=20,len(p.actions)
missing=[x for x in set(p.actions) if not re.search(r'\b(?:async\s+)?'+re.escape(x)+r'\s*\(',js)]
assert not missing,missing
for script in (ROOT/'desktop').glob('*.js'):
 subprocess.run(['node','--check',str(script)],check=True,capture_output=True)
assert 'app.include_router(apex_router)' in (ROOT/'backend/main.py').read_text()
assert 'apex.css' in html and 'apex-ui.js' in html
print('APEX v11 UI structural test passed',len(p.actions),'APEX action controls')
