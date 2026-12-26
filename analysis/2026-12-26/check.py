from pathlib import Path
import numpy as np
import csv,collections
from scipy.stats import norm,binom
from functools import reduce
here=Path(__file__).resolve().parent
lines=(here/'sample.in').read_text().splitlines()
y=np.array([int(l.split()[1]) for l in lines])
hist=[np.fromstring(l,sep=' ')/240000 for l in (here/'hist.txt').read_text().splitlines()]
hist[2*123+1]=binom.pmf(np.arange(109),108,.52724746321)
assert len(hist)==len(y)*2 and all(abs(p.sum()-1)<1e-8 for p in hist)
def moments(p):
 x=np.arange(len(p));m=x@p;return np.array([m,(x-m)**2@p])
mu,var=np.array([moments(p) for p in hist]).reshape(-1,2,2).T
def summary(p,o):
 m,v=moments(p);s=np.sqrt(v);z=(o-m)/s
 tail=p[np.abs(np.arange(len(p))-m)>=abs(o-m)-1e-8].sum()
 return [round(float(x),6) if x>.0001 else float('%.5g'%x) for x in (o,m,s,z,tail,norm.sf(abs(z))*2)]
def total(ids):
 for j in (1,0):
  print('total',j,summary(reduce(np.convolve,[hist[2*i+j] for i in ids]),sum(y[ids])))
for name,ids in [('historical',np.arange(111)),('new',np.arange(121,131)),('combined',np.r_[0:111,112:131]),('incl22',np.arange(131)),('uncapped',np.r_[0:111,121,122,124]),('own',np.arange(124,131)),('account2',np.arange(125,131)),('14',[121,122]),('16',[123]),('1',[124]),('15 at full water',[131])]:
 print(name,len(ids));total(ids)

for i in range(121,132):print(lines[i].split()[0],y[i],mu[:,i],np.sqrt(var[:,i]))
groups=collections.defaultdict(lambda:np.zeros(2,int))
for row in csv.DictReader((here.parents[1]/'data/observations.csv').open(encoding='utf8')):
 if row['date']>'2026-12-26':continue
 groups[row['date'],row['source'],int(row['depth'])]+=[int(row['children']),int(row['new_color'])]
for name,f in [('raw',lambda d,s:True),('new',lambda d,s:d.endswith('26') or (d.endswith('25') and s.startswith('ext-')))]:
 dist=np.ones(1);obs=0
 for (d,s,j),(n,k) in groups.items():
  if not f(d,s):continue
  cap=[0,10,8,6][j]
  p=binom.pmf(np.arange(cap+1),n,141/502);p[-1]=binom.sf(cap-1,n,141/502)
  dist=np.convolve(dist,p);obs+=k
 print('color conditional q, capped',name,summary(dist,obs))
