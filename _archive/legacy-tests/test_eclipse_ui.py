"""Structural and interaction validation for the additive ECLIPSE UI."""
from pathlib import Path
from html.parser import HTMLParser
import re,subprocess
ROOT=Path(__file__).resolve().parents[1]
html=(ROOT/'desktop/index.html').read_text('utf8')
js=(ROOT/'desktop/eclipse-ui.js').read_text('utf8')
class Capture(HTMLParser):
 def __init__(self):super().__init__();self.ids=[];self.views=[];self.links=[];self.actions=[]
 def handle_starttag(self,tag,attrs):
  d=dict(attrs)
  if d.get('id'):self.ids.append(d['id'])
  if d.get('data-view'):self.views.append(d['data-view'])
  if d.get('data-view-link'):self.links.append(d['data-view-link'])
  if d.get('data-ec-action'):self.actions.append(d['data-ec-action'])
p=Capture();p.feed(html)
assert len(p.ids)==len(set(p.ids)),f'Duplicate IDs: {[x for x in p.ids if p.ids.count(x)>1]}'
for view in ['eclipse','eclipse-missions','eclipse-desktop','eclipse-theater','eclipse-guardian']:
 assert view in p.views and view in p.links,view
 assert view in (ROOT/'desktop/hud.js').read_text(),view
assert len(p.actions)>=28,len(p.actions)
missing=[a for a in set(p.actions) if not re.search(r'\b(?:async\s+)?'+re.escape(a)+r'\s*\(',js)]
assert not missing,missing
for f in (ROOT/'desktop').glob('*.js'):
 subprocess.run(['node','--check',str(f)],check=True,capture_output=True)
for f in [ROOT/'desktop/main.js',ROOT/'desktop/preload.cjs']:
 subprocess.run(['node','--check',str(f)],check=True,capture_output=True)
assert 'app.include_router(eclipse_router)' in (ROOT/'backend/main.py').read_text()
assert 'eclipse.css' in html and 'eclipse-ui.js' in html
print(f'ECLIPSE structural UI checks PASSED ({len(p.actions)} connected controls).')
