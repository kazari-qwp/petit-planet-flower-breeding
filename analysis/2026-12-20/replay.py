"""Replay fixed 2026-12-20 likelihood grids with Python 3.10+, no dependencies."""
import csv
from pathlib import Path
from math import log, exp, lgamma, comb
from collections import defaultdict

root = Path(__file__).resolve().parent

def lines(file):
    return [r.split() for r in file.read_text(encoding='utf-8-sig').splitlines() if r.strip()]

def csvrows(file):
    with file.open(encoding='utf-8-sig') as f:
        return list(csv.reader(f))[1:]

def lse(xs):
    xs = list(xs)
    a = max(xs)
    return a + log(sum(exp(x-a) for x in xs))

def weights(xs):
    z = lse(xs)
    return [exp(x-z) for x in xs]

def quantile(w, step, q):
    for i,v in enumerate(w):
        if q <= v:
            return (i+q/v)*step
        q -= v

def beta_quantile(k,n,q):
    a,b = 0.,1.
    for _ in range(55):
        p = (a+b)/2
        if sum(comb(n+1,i)*p**i*(1-p)**(n+1-i) for i in range(k+1)) > 1-q:
            a = p
        else:
            b = p
    return (a+b)/2

def beta_log(k,n):
    return lgamma(k+1)+lgamma(n-k+1)-lgamma(n+2)

def replay(last):
    lock,spot = defaultdict(float),defaultdict(float)
    nlock=nspot=child=located=0
    depth=[int(x[1]) for x in lines(root/'15/boards.txt')[:31]]+[2,1,2,2]
    r16 = [r for r in csvrows(root/'16/plots.csv') if r[2]!='12']
    later = [r for r in csvrows(root/'plots.csv') if int(r[0])<=last]
    extra = [(int(r[3]),len(r[5]),int(r[4])) for r in r16+later]
    depth.extend(d for d,k,n in extra)
    for batch in ['15','16','17','18']+(['.'] if last==20 else []):
        folder = root/batch
        obs = lines(folder/'lock.in')
        pos = lines(folder/'spot.in')
        child += sum(int(x[1])+int(x[2]) for x in obs)
        located += sum(x[1].count('x') for x in pos)
        grids = [lines(f) for f in sorted(folder.glob('lock*.txt'))]
        assert all(len(g)==len(obs)*288 for g in grids)
        for i,rows in enumerate(zip(*grids)):
            name,r,m,p,*_ = rows[0]
            assert name==obs[i%len(obs)][0] and all(row[:4]==rows[0][:4] for row in rows)
            v=log(max(.001,sum(int(row[4]) for row in rows))/sum(int(row[5]) for row in rows))
            lock[int(r),int(m),i//(len(obs)*8),depth[nlock+i%len(obs)]] += v
        grids = [lines(f) for f in sorted(folder.glob('fitspot*.txt'))]
        assert all(len(g)==len(pos)*52 for g in grids)
        for i,rows in enumerate(zip(*grids)):
            name,m,u,v,*_ = rows[0]
            assert name==pos[i%len(pos)][0] and all(row[:5]==rows[0][:5] for row in rows)
            spot[int(u),int(m),int(v)] += log(sum(float(row[5]) for row in rows)/len(rows))
        nlock+=len(obs)
        nspot+=len(pos)
    assert len(depth)==nlock
    print(last,'lock plots/children',nlock,child,'spot plots/children',nspot,located)
    def curve(r,m,ds=range(4)):
        return [sum(lock[r,m,i,d] for d in ds) for i in range(36)]
    def ev(r,m,ds=range(4)):
        return lse(curve(r,m,ds))+log([.01,.005][m])
    print('lock',weights([lse(ev(r,m) for m in range(2)) for r in range(4)]))
    print('plant vs neighbor | both',weights([ev(1,m) for m in range(2)]))
    for m,step in enumerate([.01,.005]):
        w=weights(curve(1,m))
        p=sum((i+.5)*step*v for i,v in enumerate(w))
        print('p',m,p,[quantile(w,step,q) for q in [.025,.975]])
    print('initiator vs union',weights([lse(spot[u,m,i]+log([.012,.006][m]) for i in range(13) for m in range(2)) for u in range(2)]))
    k,n=41+sum(x[1] for x in extra),126+sum(x[2] for x in extra)
    q=(k+1)/(n+2)
    print('q',k,n,q,[beta_quantile(k,n,z) for z in [.025,.975]])
    print('new copy none',p*q,p*(1-q),1-p)
    print('q=.30 vs 1/3',weights([k*log(x)+(n-k)*log(1-x) for x in [.3,1/3]]))
    ds=range(1,4)
    shared=weights([lse(ev(1,m,ds) for m in range(2)),lse(sum(ev(1,m,[d]) for d in ds) for m in range(2))])[0]
    pairs=[]
    for d,(a,b) in enumerate([(19,60),(10,27),(0,5)],1):
        a+=sum(k for j,k,n in extra if j==d)
        b+=sum(n for j,k,n in extra if j==d)
        pairs.append((a,b))
        print('depth',d,a,b,sum((i+.5)*.005*v for i,v in enumerate(weights(curve(1,1,[d])))),(a+1)/(b+2))
    sq=weights([beta_log(*map(sum,zip(*pairs))),sum(beta_log(*pair) for pair in pairs)])[0]
    print('shared p/q',shared,sq,'joint',[shared*sq,shared*(1-sq),(1-shared)*sq,(1-shared)*(1-sq)])

for last in [18,20]:
    replay(last)
