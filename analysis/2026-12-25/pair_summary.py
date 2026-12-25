"""Reproduce the README's pair-first comparison from the frozen simulation grids."""
from pathlib import Path
from math import exp, log, comb
import csv

here = Path(__file__).resolve().parent
fields = [line.split() for line in (here/'comparison.in').read_text().splitlines()]
own = [i for i,(key,*_) in enumerate(fields)
       if 'ext-' not in key and not key.startswith(('group','D17'))]
# The D17 identifiers denote external screenshot numbers, not account numbers.
assert len(own)==51 and sum(int(fields[i][1]) for i in own)==277

def fit(indices):
    evidence, means = [], []
    for mode, step in [(0,.005),(1,.01)]:
        grid = []
        for lines in zip(*[(here/f'comparison{s}.txt').read_text().splitlines() for s in (25121,25122)], strict=True):
            a,b = [list(map(int,line.split())) for line in lines]
            assert a[:2]==b[:2]
            if a[0]!=mode:
                continue
            p = (a[1] % (200 if mode==0 else 100) + .5)*step
            ll = sum(log(max(.001,a[i+3]+b[i+3])/((a[2]+b[2])*(4 if int(fields[i][1])>=10 else 1))) for i in indices)
            grid.append((p,exp(ll)*step))
        mass=sum(w for _,w in grid)
        evidence.append(mass)
        means.append(sum(p*w for p,w in grid)/mass)
        if mode==1:
            for q in (.025,.975):
                t=q*mass
                for p,w in grid:
                    t-=w
                    if t<=0:
                        print('quantile',q,p)
                        break
    print('per-neighbor / pair-first',means,'weights',[v/sum(evidence) for v in evidence])
    return means[1]

def beta_quantile(k,n,q):
    lo,hi=0.,1.
    for _ in range(50):
        x=(lo+hi)/2
        if sum(comb(n+1,i)*x**i*(1-x)**(n+1-i) for i in range(k+1))>1-q:
            lo=x
        else:
            hi=x
    return (lo+hi)/2

if __name__=='__main__':
    with (here.parents[1]/'data/observations.csv').open(encoding='utf-8-sig') as f:
        rows=[r for r in csv.DictReader(f) if r['date']<='2026-12-25']
    capped={(r['date'],r['source']) for r in rows if r['reached_cap']=='1'}
    for title,indices in [('combined',range(len(fields))),('own',own)]:
        print(title)
        p=fit(indices)
        group=[r for r in rows if r['water']=='4' and (r['date'],r['source']) not in capped
               and (r['source'] in ('1','2') or (title=='combined' and r['sampling'] in ('事前选定','历史预选组')))]
        k=sum(int(r['new_color']) for r in group)
        n=sum(int(r['children']) for r in group)
        q=(k+1)/(n+2)
        print(k,n,q,[beta_quantile(k,n,z) for z in (.025,.975)])
        print('new / copy / none',p*q,p*(1-q),1-p)
        for pairs in (10,20,30,40,46,47,48,49,50,60):
            r=p*q
            below=[comb(pairs,k)*r**k*(1-r)**(pairs-k) for k in range(6)]
            print(pairs,pairs*r,6-sum((6-k)*v for k,v in enumerate(below)),1-sum(below))
    print('own without assumed watering')
    fit([i for i in own if not fields[i][0].startswith(('D18','D19','D20'))])
