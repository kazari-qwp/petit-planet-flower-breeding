"""Each record represents one plot and target depth, including days without children."""
import csv,sys,math
from pathlib import Path
from collections import Counter
from validate import load
if len(sys.argv)>1:
    with Path(sys.argv[1]).open(encoding='utf-8-sig') as f:
        records=list(csv.DictReader(f))
else:
    records=load()
with (Path(__file__).resolve().parents[1]/'data/preselected.csv').open(encoding='utf-8-sig') as f:
    preselected={(row['date'],row['source']) for row in csv.DictReader(f)}
seen=set(); rows=[]; totals=Counter()
for r in records:
    d,n,k,c,w=map(int,[r['depth'],r['children'],r['new_color'],r['copies'],r['water']])
    key=(r['date'],r['source'],r['plot'],d)
    if key in seen or d not in (1,2,3) or not 0<=w<=4 or min(n,k,c)<0 or n!=k+c:raise ValueError(key)
    seen.add(key);rows.append((d,n,k,w,r['source'],r['date']))
    totals[key[0],key[1],d]+=k
def summarise(group):
    k=sum(v[2] for v in group); n=sum(v[1] for v in group)
    return k,n,math.lgamma(k+1)+math.lgamma(n-k+1)-math.lgamma(n+2)
capped=set()
for key,k in totals.items():
    cap=[0,10,8,6][key[-1]]
    if k>cap: raise ValueError(key)
    if k==cap: capped.add(key[:2])
if capped: print('Capped source-days (raw counts only):',sorted(capped))
with (Path(__file__).resolve().parents[1]/'data/sources.csv').open(encoding='utf-8-sig') as f:
    continuous={(r['date'],r['source']) for r in csv.DictReader(f) if r['sampling']=='连续投稿未明示预选'}
for w in sorted({x[3] for x in rows}):
    group=[r for r in rows if r[3]==w]
    print('water',w,'new / total',summarise(group)[:2])
    if w!=4:continue
    ab=[x for x in group if x[4] in ('1','2','3','4') or (x[5],x[4]) in preselected]
    extra=[x for x in group if (x[5],x[4]) in continuous]
    print('AB + continuous (raw new / total)',summarise(ab+extra)[:2])
    group=[x for x in group if (x[5],x[4]) not in capped]
    for label,sub in [('internal',[x for x in group if x[4] in ('1','2')]),('AB',[x for x in group if x[4] in ('1','2','3','4') or (x[5],x[4]) in preselected]),('all_uncapped',group)]:
        if not sub:continue
        k,n,l=summarise(sub)
        levels=[summarise([x for x in sub if x[0]==d]) for d in (1,2,3)]
        print(label,[(a,b) for a,b,_ in levels],'shared q',round((1+k)/(2+n),6),
              'P(shared q)',round(1/(1+math.exp(min(700,sum(x[2] for x in levels)-l))),6))
