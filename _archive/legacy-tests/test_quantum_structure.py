"""Fast HTML/JS integration contract checks (no GUI or backend required)."""
from html.parser import HTMLParser
import pathlib,re,subprocess,shutil
ROOT=pathlib.Path(__file__).resolve().parents[1]
class Inspector(HTMLParser):
 def __init__(self):super().__init__();self.ids=[];self.actions=[];self.views=[];self.nav=[];self.scripts=[]
 def handle_starttag(self,tag,atts):
  d=dict(atts)
  if 'id'in d:self.ids.append(d['id'])
  if 'data-view'in d:self.views.append(d['data-view'])
  if 'data-view-link'in d:self.nav.append(d['data-view-link'])
  if 'data-q-action'in d:self.actions.append(d['data-q-action'])
  if tag=='script' and 'src'in d:self.scripts.append(d['src'])
p=Inspector();p.feed((ROOT/'desktop'/'index.html').read_text(encoding='utf8'))
assert len(p.ids)==len(set(p.ids)),'Duplicate DOM IDs'
for name in ('quantum','quantum-lab','quantum-guard'):
 assert name in p.views and name in p.nav,name
assert len(p.actions)>=35,len(p.actions)
script=(ROOT/'desktop'/'quantum-ui.js').read_text()
methods=set(re.findall(r'\basync\s+(\w+)\s*\(',script))|set(re.findall(r'\n\s*(\w+)\s*\([^\)]*\)\s*\{',script))
missing=set(p.actions)-methods
assert not missing,'Unwired Quantum buttons: '+str(missing)
assert '/quantum-ui.js' in p.scripts
for name in ('main.js','preload.cjs','quantum-ui.js','annotation.js','hud.js'):
 if shutil.which('node'):
  result=subprocess.run(['node','--check',str(ROOT/'desktop'/name)],capture_output=True,text=True)
  assert result.returncode==0,(name,result.stderr)
print('QUANTUM UI STRUCTURE AND JS SYNTAX CHECKS PASSED')
