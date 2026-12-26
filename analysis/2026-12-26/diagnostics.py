from pathlib import Path
from scipy.stats import norm,binom,betabinom
import numpy as np
from functools import reduce
here=Path(__file__).resolve().parent
y=np.array([int(l.split()[1]) for l in (here/'sample.in').read_text().splitlines()])
hist=[np.fromstring(l,sep=' ')/240000 for l in (here/'hist.txt').read_text().splitlines()]
hist[2*123+1]=binom.pmf(np.arange(109),108,.52724746321)
def test(ids,scale=100):
 for j in (1,0):
  d=np.array([1.]);t=0
  for i in ids:
   p=hist[2*i+j]
   x=np.arange(len(p));delta=(x-p@x)**2
   cost=np.rint(scale*delta/(p@delta)).astype(int);t+=cost[y[i]]
   nxt=np.zeros(len(d)+cost[p>0].max())
   for k,w in zip(cost,p):
    if w:nxt[k:k+len(d)]+=d*w
   d=nxt
  assert abs(d.sum()-1)<1e-8
  x=np.arange(len(d));m=x@d;z=(t-m)/np.sqrt((x-m)**2@d)
  tail=d[t:].sum()
  print(j,len(ids),'Pearson, z of statistic, upper tail, equivalent two-sided sigma',round(t/scale,4),round(z,4),tail,norm.isf(tail/2))
for label,ids in [('all',np.arange(131)),('main',np.r_[0:111,112:131]),('uncapped',np.r_[0:111,121,122,124]),('new',np.arange(121,131)),('no16',np.r_[0:123,124:131]),('own26',np.arange(124,131)),('new without16',np.r_[121,122,124:131])]:
 print(label);test(ids)
# Perfectly matched #16 ice. N=60 gold,48 purple. Same q and p, no interference in the two-row strips.
p=.52724746321;q=141/502
print('16 reroll lower tail',binom.cdf(28,108,p))
def kept(n,cap):
 a=np.zeros(n+1)
 for k in range(n+1):
  j=np.arange(k+1)
  np.add.at(a,k-np.maximum(j-cap,0),binom.pmf(k,n,p)*binom.pmf(j,k,q))
 return a
a=np.convolve(kept(60,6),kept(48,8));x=np.arange(len(a))
print('16 discard',x@a,np.sqrt((x-x@a)**2@a),a[:29].sum())
print('16 purple<=13, gold<=15',binom.cdf(13,48,p),binom.cdf(15,60,p))
print('16 predictive lower tail incl p uncertainty, beta proxy',betabinom.cdf(28,108,p*1036,(1-p)*1036))
# Selected inspection of near-cap ratios for W, B, H is exploratory.
print('2 gold zone')
b=reduce(np.convolve,[hist[2*i+1] for i in [125,126,127]])
print(np.arange(len(b))@b,binom.sf(5,18,q))
