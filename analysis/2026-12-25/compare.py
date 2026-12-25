"""Count likelihood only. Model order: per-neighbor, pair-first uniform, pair-first axial."""
from pathlib import Path
from math import exp,log
from collections import defaultdict
root=Path(__file__).resolve().parent
counts=[int(l.split()[1]) for l in (root/'comparison.in').read_text().splitlines()]

def compare(seeds,skip=0,isolated=False,end=None):
    raw=defaultdict(list)
    for seed in seeds:
        for line in (root/f'comparison{seed}.txt').read_text().splitlines():
            j,z,N,*h=map(int,line.split())
            assert len(h)==len(counts) and all(0<=c<=N*(4 if n>=10 else 1) for c,n in zip(h,counts))
            raw[j,z].append([N]+h)
    assert len(raw)==400 and all(len(v)==len(seeds) for v in raw.values())
    loglik=[[] for _ in range(3)]
    for (j,z),rows in sorted(raw.items()):
        N,*h=map(sum,zip(*rows))
        step=.005 if j==0 else .01
        p=(z%(200 if j==0 else 100)+.5)*step
        prior=2*(1-p) if isolated and j==0 else 1
        l=sum(log(max(.001,c)/(N*(4 if n>=10 else 1))) for c,n in zip(h[skip:end],counts[skip:end]))
        loglik[j].append((p,l+log(step*prior),min(h[skip:])))
    top=max(v for group in loglik for _,v,_ in group)
    ev=[]
    for j,group in enumerate(loglik):
        w=[exp(v-top) for _,v,_ in group]
        ev.append(sum(w))
        assert all(m>0 for (_,v,m) in group if v>max(r[1] for r in group)-8)
        def quant(q):
            for (p,_,_),a in zip(group,w):
                q-=a/sum(w)
                if q<=0:return p
        print(j,'mean',sum(p*a for (p,_,_),a in zip(group,w))/sum(w),'interval',quant(.025),quant(.975))
    print('relative weights',*[v/sum(ev) for v in ev], 'BF vs new',*[ev[0]/v for v in ev[1:]])
    return ev
if __name__=='__main__':
    import sys
    seeds=sys.argv[1:] or ['25121','25122']
    full=compare(seeds)
    compare(seeds,isolated=True)
    compare(seeds,skip=35)
    train=compare(seeds,end=86)
    print('predictive ratios vs baseline',*[full[j]/full[0]*train[0]/train[j] for j in (1,2)])
