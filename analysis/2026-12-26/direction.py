from itertools import combinations
import numpy as np
# x increases rightwards, y downwards. New colors first. Approximate grid aligned by the overlapping strip.
a=[(19,-5),(16,-2),(8,3),(12,3),(20,12),
   (10,-2),(4,0),(4,3),(8,5),(20,7),(2,8),(10,8),(11,9),(12,10),(2,13),(10,13)]
b=[(5,0),(4,3),(0,6),(0,11),(8,10),(10,10),
   (3,5),(5,5),(7,5),(14,5),(15,5),(3,8),(12,8),(3,10),(12,10),(17,12),(12,13),(14,13)]
def test(x,k):
 x=np.array(x); assert len(set(map(tuple,x)))==len(x)
 print('means new,copy',x[:k].mean(0),x[k:].mean(0))
 scores=x@np.array([[-1,0,-1],[0,1,1]])
 sums=scores[list(combinations(range(len(x)),k))].sum(1)
 return [(np.bincount(v-v.min())/len(v),v[0]-v.min()) for v in sums.T]
def report(d):
 print('left/down/southwest: Z, P(>=)')
 for p,t in d:
  j=np.arange(len(p));m=p@j
  print(round((t-m)/np.sqrt(p@((j-m)**2)),3),round(p[t:].sum(),6))
def pool(d,e):return [(np.convolve(p,q),x+y) for (p,x),(q,y) in zip(d,e)]
d,e=test(a,5),test(b,6)
report(d);report(e);report(pool(d,e))
# Include the 25th violet gold as a sixth gold landing.
report(pool(test(a[:5]+[(19,-6)]+a[5:],6),e))
