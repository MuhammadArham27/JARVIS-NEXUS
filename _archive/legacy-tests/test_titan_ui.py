"""TITAN UI structural contract; no network or hardware required."""
from html.parser import HTMLParser
from pathlib import Path
import re,subprocess
ROOT=Path(__file__).resolve().parents[1]
HTML=(ROOT/'desktop/index.html').read_text('utf-8');JS=(ROOT/'desktop/titan-ui.js').read_text('utf-8')
class Parser(HTMLParser):
 def __init__(self):super().__init__();self.ids=[];self.views=[];self.nav=[];self.actions=[]
 def handle_starttag(self,tag,attrs):
  a=dict(attrs)
  if 'id' in a:self.ids.append(a['id'])
  if 'data-view' in a:self.views.append(a['data-view'])
  if 'data-view-link' in a:self.nav.append(a['data-view-link'])
  if 'data-titan-action' in a:self.actions.append(a['data-titan-action'])
p=Parser();p.feed(HTML)
assert len(p.ids)==len(set(p.ids)), 'Duplicate IDs'
for v in ('titan','titan-mind','titan-engineering','titan-devices','titan-guardian'):
 assert v in p.views and v in p.nav,v
assert len(p.actions)>=40,len(p.actions)
missing=[a for a in set(p.actions) if not re.search(r'\b(?:async\s+)?'+re.escape(a)+r'\s*\(',JS)]
assert not missing,'Unwired TITAN buttons: '+str(missing)
for name in ('main.js','preload.cjs','hud.js','renderer.js','titan-ui.js','prime-ui.js','cosmos-ui.js'):
 subprocess.run(['node','--check',str(ROOT/'desktop'/name)],check=True,capture_output=True)
assert 'app.include_router(titan_router)' in (ROOT/'backend/main.py').read_text()
assert 'titan' in (ROOT/'desktop/hud.js').read_text()
print('TITAN UI STRUCTURE PASSED',len(p.actions),'controls')
