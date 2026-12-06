"""Offline structure and route-link wiring checks for COSMOS v8."""
from html.parser import HTMLParser
from collections import Counter
from pathlib import Path
import re,subprocess
root=Path(__file__).resolve().parents[1]
html=(root/'desktop/index.html').read_text('utf-8')
js=(root/'desktop/cosmos-ui.js').read_text('utf-8')
main=(root/'backend/main.py').read_text('utf-8')
routes=(root/'backend/nexus_cosmos_routes.py').read_text('utf-8')
class Extract(HTMLParser):
 def __init__(self):super().__init__();self.ids=[];self.views=[];self.actions=[]
 def handle_starttag(self,tag,attrs):
  a=dict(attrs)
  if a.get('id'):self.ids.append(a['id'])
  if a.get('data-view-link'):self.views.append(a['data-view-link'])
  if a.get('data-cx-action'):self.actions.append(a['data-cx-action'])
p=Extract();p.feed(html)
assert len(p.ids)==len(set(p.ids)),'Duplicate DOM IDs'
for view in ('cosmos','cosmos-workshop','cosmos-agents','cosmos-trust'):
 assert view in p.views and 'id="view-'+view+'"' in html
for filename in ('cosmos.css','cosmos-ui.js'):
 assert (root/'desktop'/filename).exists() and '/'+filename in html
for action in set(p.actions):
 assert re.search(r'\b'+re.escape(action)+r'\s*\(',js),f'Missing handler for {action}'
assert 'app.include_router(cosmos_router)' in main
assert "'/nexus/quantum/'" in main and "'/nexus/cosmos/'" in main
assert routes.count('@router.')>=33
for filename in ['main.js','cosmos-ui.js','renderer.js','nexus-ui.js','quantum-ui.js']:
 subprocess.run(['node','--check',str(root/'desktop'/filename)],check=True,capture_output=True)
print('COSMOS UI STRUCTURE + JS SYNTAX TESTS PASSED',len(p.actions),'buttons',len(p.views),'views')
