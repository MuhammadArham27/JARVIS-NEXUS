from pathlib import Path
from html.parser import HTMLParser
import re,subprocess
ROOT=Path(__file__).resolve().parents[1];html=(ROOT/'desktop/index.html').read_text();js=(ROOT/'desktop/nebula-ui.js').read_text()
class Capture(HTMLParser):
 def __init__(self):super().__init__();self.ids=[];self.views=[];self.links=[];self.actions=[]
 def handle_starttag(self,tag,attrs):
  data=dict(attrs)
  for name,collector in [('id',self.ids),('data-view',self.views),('data-view-link',self.links),('data-nb-action',self.actions)]:
   if data.get(name):collector.append(data[name])
p=Capture();p.feed(html)
assert len(p.ids)==len(set(p.ids)),[x for x in p.ids if p.ids.count(x)>1][:20]
for name in ['nebula','nebula-missions','nebula-tools','nebula-connect','nebula-guard']:
 assert name in p.views and name in p.links
 assert name in (ROOT/'desktop/hud.js').read_text()
assert len(p.actions)>=25,p.actions
missing=[x for x in set(p.actions) if not re.search(r'\b(?:async\s+)?'+re.escape(x)+r'\s*\(',js)]
assert not missing,missing
for f in (ROOT/'desktop').glob('*.js'):
 subprocess.run(['node','--check',str(f)],check=True,capture_output=True)
assert 'app.include_router(nebula_router)' in (ROOT/'backend/main.py').read_text()
assert '/nebula.css' in html and '/nebula-ui.js' in html
print('NEBULA structural UI checks passed:',len(set(p.actions)),'unique controls, navigation and JS syntax.')
