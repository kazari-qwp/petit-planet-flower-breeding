from pathlib import Path
here=Path(__file__).resolve().parent
old=here.parent/'2026-12-20'
rows=[]
for folder in ('15','16','17','18','.'):
 for line in (old/folder/'lock.in').read_text(encoding='utf-8-sig').splitlines():
  label,n,m,_,_,grid=line.split()
  pairs='WO,WH,OY,CC'+(',OO' if label.endswith('ma-gold') else '')
  rows.append(f'{label} {int(n)+int(m)} {pairs} {grid}')
for day in ('23','24','25'):
 rows.extend((here.parent/('2026-12-'+day)/'input.txt').read_text(encoding='utf8').splitlines())
assert len(rows)==111 and sum(int(r.split()[1]) for r in rows)==511
(here/'comparison.in').write_text('\n'.join(rows)+'\n','utf8')
