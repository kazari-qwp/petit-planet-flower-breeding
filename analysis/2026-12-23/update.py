"""Replay the Dec 20 neighbor / both-locked posterior with the extra count observations."""
from pathlib import Path
import math, json, csv
here=Path(__file__).resolve().parent
cutoff=globals().get('cutoff',here.name)
old=here.parent/'2026-12-20'
def lines(p):return [x.split() for x in p.read_text('utf-8-sig').splitlines()]
def quant(w,q):
 for i,v in enumerate(w):
  if v>=q:return (i+q/v)*.005
  q-=v
def summary(ll):
 w=[math.exp(v-max(ll)) for v in ll]
 w=[v/sum(w) for v in w]
 return sum((i+.5)*.005*v for i,v in enumerate(w)),[quant(w,x) for x in (.025,.975)]
ll=[0.]*36
for folder in ('15','16','17','18','.'):
 path=old/folder
 n=len(lines(path/'lock.in'))
 for i,rows in enumerate(zip(*(lines(p) for p in sorted(path.glob('lock*.txt'))))):
  if rows[0][1:3]!=['1','1']:continue
  ll[i//(8*n)]+=math.log(max(.001,sum(int(r[4]) for r in rows))/sum(int(r[5]) for r in rows))
print('p before',summary(ll))
def beta(k,n,q):
 a,b=0.,1.
 for _ in range(55):
  x=(a+b)/2
  if sum(math.comb(n+1,i)*x**i*(1-x)**(n+1-i) for i in range(k+1))>1-q:a=x
  else:b=x
 return (a+b)/2
data=here.parents[1]/'data'
pre={(r['date'],r['source']) for r in csv.DictReader((data/'preselected.csv').open(encoding='utf8'))}
if cutoff < '2026-12-25':
 # Late submissions first included in the Dec 25 quantity and color fits.
 pre.difference_update({('2026-12-24','ext-yuyu'),('2026-12-24','ext-ouyang')})
from collections import Counter
totals=Counter()
for row in csv.DictReader((data/'observations.csv').open(encoding='utf-8-sig')):
 totals[row['date'],row['source'],row['depth']]+=int(row['new_color'])
capped={(day,src) for (day,src,depth),v in totals.items() if v>={1:10,2:8,3:6}[int(depth)]}
n=k=0
for row in csv.DictReader((data/'observations.csv').open(encoding='utf-8-sig')):
 if (row['date'],row['source']) not in capped and row['date']<=cutoff and row['water']=='4' and (row['source'] in ('1','2','3','4') or (row['date'],row['source']) in pre):
  n+=int(row['children']);k+=int(row['new_color'])
q=(k+1)/(n+2)
print('q',k,n,q,[beta(k,n,z) for z in (.025,.975)])
for folder in sorted(f for f in here.parent.iterdir() if here.name <= f.name <= cutoff and (f/'hits.txt').exists()):
 for line in lines(folder/'hits.txt'):
  g,N,*counts=map(int,line)
  ll[g]+=sum(math.log(max(.001,c)/N) for c in counts)
p,ci=summary(ll)
print('p',p,ci,'new copy miss',p*q,p*(1-q),1-p)


