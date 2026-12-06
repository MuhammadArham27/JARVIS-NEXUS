from html.parser import HTMLParser
from pathlib import Path
import re,subprocess
root=Path(__file__).resolve().parents[1];html=(root/'desktop/index.html').read_text(encoding='utf8');js=(root/'desktop/infinity-core-ui.js').read_text();hud=(root/'desktop/hud.js').read_text()
class H(HTMLParser):
 def __init__(self):super().__init__();self.ids=[];self.views=[];self.links=[];self.actions=[]
 def handle_starttag(self,tag,attrs):
  obj=dict(attrs)
  for key,dst in (('id',self.ids),('data-view',self.views),('data-view-link',self.links),('data-ic-action',self.actions)):
   if obj.get(key):dst.append(obj[key])
h=H();h.feed(html)
assert len(h.ids)==len(set(h.ids)),'Duplicate element ID'
views=['infinity-core','infinity-missions','infinity-workspace','infinity-devices','infinity-guardian']
assert all(x in h.views and x in h.links and x in hud for x in views)
missing=[x for x in set(h.actions) if not re.search(r'\b(?:async\s+)?'+re.escape(x)+r'\s*\(',js)]
assert not missing,missing
assert 'infinity-core.css' in html and 'infinity-core-ui.js' in html
assert 'infinity_core_router' in (root/'backend/main.py').read_text()
for file in (root/'desktop').glob('*.js'):
 p=subprocess.run(['node','--check',str(file)],capture_output=True,text=True)
 assert p.returncode==0,(file.name,p.stderr)
print('INFINITY CORE UI structure and all Javascript syntax PASSED:',len(set(h.actions)),'actions',len(views),'views')
