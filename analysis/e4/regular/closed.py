from itertools import combinations
from functools import lru_cache
def exact(g,p=.44):
 a=g.split('/')
 spots=[(i,j) for i in range(2) for j in range(5)]
 flowers={k:a[k//5][k%5] for k in range(10) if a[k//5][k%5]!='#'}
 def near(i,j):return max(abs(i//5-j//5),abs(i%5-j%5))==1
 edges=[(i,j) for i in flowers for j in flowers if near(i,j)]
 @lru_cache(None)
 def go(active,empty):
  t=n=0
  for i,j in edges:
   if i not in active or j not in active:continue
   n+=1
   q=p if flowers[i]!=flowers[j] else 0
   t+=(1-q)*go(active-{i},empty)
   if q:
    rest=active-{i,j}
    cells=[e for e in empty if near(i,e)]
    cells=[e for e in cells if i//5==e//5 or i%5==e%5] or cells
    t+=q*(1+sum(go(rest,empty-{e}) for e in cells)/len(cells) if cells else go(rest,empty))
  return t/n if n else 0
 return go(frozenset(flowers),frozenset(set(range(10))-set(flowers)))
if __name__=='__main__':
 import csv
 res=[]
 for A in combinations(range(10),4):
  for B in combinations(sorted(set(range(10))-set(A)),2):
   s=''.join('A' if i in A else 'B' if i in B else '#' for i in range(10))
   g=s[:5]+'/'+s[5:]
   res.append((exact(g),g))
 res.sort(reverse=True)
 with open('closed.csv','w',newline='') as f:csv.writer(f).writerows(res)
 print(len(res),res[:8],exact('#ABA#/#ABA#'))
