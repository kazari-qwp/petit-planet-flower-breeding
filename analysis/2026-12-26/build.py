from pathlib import Path
import json,sys
here=Path(__file__).resolve().parent
root=here.parents[1]
sys.path.insert(0,str(root/'scripts'))
from recipes import RECIPES
lines=(here.parent/'2026-12-25/comparison.in').read_text().splitlines()
assert len(lines)==111
for day,s in [(22,'ext-ouyang'),(23,'ext-ouyang'),(24,'ext-ouyang'),(25,'2'),(25,'ext-ouyang'),(26,'ext-ouyang'),(26,'1'),(26,'2'),(25,'ext-yuyu')]:
 d=json.loads((root/f'data/records/2026-12-{day}/{s}.json').read_text(encoding='utf8'))
 for p in d['plots']:
  if p['water']!=4 and s!='ext-yuyu':continue
  if day==26 and s=='ext-ouyang' and p['species']=='violet':continue
  assert len(p['blocks'])==1
  n=sum(r['children'] for r in p['results'])
  pairs=','.join(RECIPES[p['species']])
  grid='/'.join(p['blocks'][0])
  lines.append(f"{day}-{s}-{p['id']} {n} {pairs} {grid}")
(here/'sample.in').write_text('\n'.join(lines)+'\n',encoding='utf8')
print([(j,l.split()[0:2]) for j,l in enumerate(lines[111:],111)])
