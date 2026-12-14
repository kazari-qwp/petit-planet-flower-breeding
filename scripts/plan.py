"""Portable monthly baseline using separate stars. Run from the skill root."""
import argparse, json, random, statistics, math
from collections import Counter
from pathlib import Path
from day import prepare, RECIPES

def modules(sp,stock,ratio):
    # For x and y, each group is an isolated 1 to k star.
    s=Counter(stock)
    def group(x,y,n,m):
        s[x]-=n;s[y]-=m
        if min(n,m)<=0:return
        if n>m:x,y,n,m=y,x,m,n
        m=min(m,7*n)
        for i in range(n):yield (x,y,m//n+int(i<m%n))
    top,mid,extra=ratio
    if sp=='ice':
        for target,weight in [('B',top),('H',mid),('R',extra),('O',7)]:
            if s[target]:
                w=min(s['W'],round(weight*s[target]))
                yield from group(target,'W',s[target],w)
    elif sp=='ma':
        y=min(s['Y'],s['T']*top)
        yield from group('T','Y',min(s['T'],2*y),y)
        for _ in range(s['T']//2):yield ('T','T',1)
        yield from group('E','W',s['E'],min(s['W'],s['E']*mid))
        if s['Y'] and extra:
            yield from group('Y','P',s['Y'],min(s['P']//2,round(s['Y']*extra)))
        yield from group('P','W',s['P'],s['W'])
    else:raise ValueError("Use ice or ma")
def grids(groups):
    blocks=[]
    for x,y,n in groups:
        t=['.']*9;t[4]=x
        for i in (1,3,5,7,0,2,6)[:n]:t[i]=y
        blocks.append([''.join(t[i:i+3]) for i in (0,3,6)])
    return blocks
def estimate(spec,days,runs,seed):
    sp=spec['species']; rec=RECIPES[sp]
    plants,links,gaps,report=prepare(spec)
    if report['no_space']:raise ValueError(report)
    rng=random.Random(seed); scores=[]
    model=spec.get('model',{})
    for _ in range(runs):
        plant=rng.random()<model.get('plant_weight',.3214)
        p=model.get('plant_p',.1853) if plant else model.get('neighbor_p',.086)
        q=model.get('q',14/52)
        if not all(0<=t<=1 for t in (p,q,model.get('plant_weight',.3214))):raise ValueError('Bad probability')
        s=Counter(spec['stock']);score=0
        for left in range(days-1,0,-1):
            events=[]
            if left==days-1:
                order=list(plants);rng.shuffle(order);locked=set();used=set()
                for i in order:
                    if i in locked:continue
                    mates=[z for z in links[i] if z[0] not in locked]
                    if not mates or rng.random()>=(p if plant else 1-(1-p)**len(mates)):continue
                    j,(d,c)=rng.choice(mates)
                    for locations in gaps[i]:
                        free=[x for x in locations if x not in used]
                        if free:break
                    if not free:continue
                    used.add(rng.choice(free));locked.update([i,j])
                    events.append((plants[i],plants[j],d,c))
            else:
                for x,y,n in modules(sp,s,(7 if left==1 else 4,7 if left<=2 else 3,0 if left<4 else .2)):
                    if rng.random()<1-(1-p)**(n+1 if plant else 2*n):
                        d,c=rec.get(x+y,rec.get(y+x))
                        events.append((x,y,d,c))
                rng.shuffle(events)
            cap=[0,10,8,6]
            for x,y,d,c in events:
                if cap[d] and rng.random()<q:
                    cap[d]-=1
                    if d==3:score+=min(5,left)
                    else:s[c]+=1
                else:s[rng.choice([x,y])]+=1
        scores.append(score)
    return statistics.mean(scores),1.96*statistics.stdev(scores)/math.sqrt(runs)
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('file',type=Path)
    ap.add_argument('--days',type=int,required=True,help='deadline minus planting date in calendar days')
    ap.add_argument('--trials',type=int,default=300)
    ap.add_argument('--out',type=Path,required=True)
    args=ap.parse_args()
    if args.days<1 or args.trials<2:ap.error('days >= 1, trials >= 2')
    base=json.loads(args.file.read_text(encoding='utf-8-sig'))
    if base['species'] not in ('ice','ma'):ap.error('Use ice or ma')
    prepare(dict(base,blocks=[]))
    layouts={}
    if base.get('blocks'):layouts['input']=base
    for a in (2,5):
        for b in (2,4,7):
            for c in (0,.2,.5):
                g=grids(modules(base['species'],base['stock'],(a,b,c)))
                if g and all(g!=x['blocks'] for x in layouts.values()):
                    layouts[f'{a}-{b}-{c}']=dict(base,blocks=g)
    if not layouts:ap.error('No currently breedable pair')
    ranked=sorted(layouts,key=lambda k:estimate(layouts[k],args.days,args.trials,114)[0],reverse=True)[:3]
    if 'input' in layouts and 'input' not in ranked:ranked.append('input')
    scores={}
    for i,k in enumerate(ranked):
        scores[k],err=estimate(layouts[k],args.days,args.trials*4,42012+i)
        print(k,'harvest',round(scores[k],2),'MC95_halfwidth',round(err,2))
    win=max(scores,key=scores.get)
    print('selected',win,'blocks',len(layouts[win]['blocks']))
    with args.out.open('x',encoding='utf8') as f:json.dump(layouts[win],f,indent=2)
