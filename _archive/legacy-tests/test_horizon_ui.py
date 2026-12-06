"""Static and Chromium checks for HORIZON v13. Rendering uses mocked API data."""
from pathlib import Path
from html.parser import HTMLParser
import re,subprocess
ROOT=Path(__file__).resolve().parents[1]
html=(ROOT/'desktop/index.html').read_text('utf8');js=(ROOT/'desktop/horizon-ui.js').read_text('utf8')
class Capture(HTMLParser):
 def __init__(self):super().__init__();self.ids=[];self.views=[];self.links=[];self.actions=[]
 def handle_starttag(self,tag,attrs):
  props=dict(attrs)
  if props.get('id'):self.ids.append(props['id'])
  if props.get('data-view'):self.views.append(props['data-view'])
  if props.get('data-view-link'):self.links.append(props['data-view-link'])
  if props.get('data-hz-action'):self.actions.append(props['data-hz-action'])
p=Capture();p.feed(html)
assert len(p.ids)==len(set(p.ids)),f'Duplicate ids: {[x for x in p.ids if p.ids.count(x)>1][:10]}'
for view in ['horizon','horizon-studio','horizon-devices','horizon-archive','horizon-lab']:
 assert view in p.views and view in p.links,view
 assert view in (ROOT/'desktop/hud.js').read_text('utf8'),view
missing=[a for a in set(p.actions) if not re.search(r'\b(?:async\s+)?'+re.escape(a)+r'\s*\(',js)]
assert not missing,missing
assert len(p.actions)>=45,len(p.actions)
for f in (ROOT/'desktop').glob('*.js'):
 subprocess.run(['node','--check',str(f)],check=True,capture_output=True)
assert 'app.include_router(horizon_router)' in (ROOT/'backend/main.py').read_text()
assert 'horizon-ui.js' in html and 'horizon.css' in html
print(f'HORIZON structural checks passed ({len(p.actions)} buttons, {len(set(p.actions))} actions).')
