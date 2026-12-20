"""Portable one-day evaluator. Python 3.10+ stdlib. See references/methods.md."""
import argparse, json, random
from collections import Counter
from pathlib import Path
RECIPES={
 'ice':{'WO':(1,'H'),'WR':(1,'T'),'WH':(2,'B'),'WB':(3,'G')},
 'ma':{'WP':(1,'E'),'YP':(1,'A'),'WE':(2,'T'),'YT':(3,'G'),'TT':(3,'F')},
 'bell':{'WW':(1,'P'),'CY':(1,'B'),'YP':(2,'F'),'BF':(3,'G')},
 'rose':{'CC':(2,'K')}}
D=[(1,0),(-1,0),(0,1),(0,-1),(1,1),(1,-1),(-1,1),(-1,-1)]
def prepare(spec):
    recipe=RECIPES[spec['species']]
    valid=set(''.join(recipe))|{v for d,v in recipe.values()}
    stock=spec['stock']
    if any(k not in valid or type(v)!=int or v<0 for k,v in stock.items()):
        raise ValueError('Invalid inventory')
    plant={}; occupied=set()
    for a,rows in enumerate(spec['blocks']):
        if not rows or not rows[0] or len(set(map(len,rows)))!=1:raise ValueError('Nonrectangular block')
        for y,row in enumerate(rows):
            for x,ch in enumerate(row):
                pos=(a,x,y)
                if ch in valid:plant[pos]=ch
                elif ch not in '.#':raise ValueError('Unknown cell '+ch)
                if ch!='.':occupied.add(pos)
    missing=Counter(plant.values())-Counter(stock)
    if missing:raise ValueError('Over inventory '+str(missing))
    mates={}; gaps={}; no_space=[]; isolated=[]
    for i,ci in plant.items():
        a,x,y=i
        near=[(a,x+dx,y+dy) for dx,dy in D]
        gaps[i]=[[p for p in seq if p not in occupied] for seq in [near[:4],near[4:]]]
        mates[i]=[]
        for j in near:
            cj=plant.get(j,'')
            rule=recipe.get(ci+cj,recipe.get(cj+ci))
            if rule:mates[i].append((j,rule))
        if not any(gaps[i]):no_space.append((a+1,y+1,x+1))
        if not mates[i]:isolated.append((a+1,y+1,x+1))
    return plant,mates,gaps,{'planted':dict(Counter(plant.values())),'spare':dict(Counter(stock)-Counter(plant.values())),
      'pairs':sum(map(len,mates.values()))//2,'no_space':no_space,'no_mate':isolated}
def run(spec,n,seed):
    plant,mates,gaps,report=prepare(spec)
    model=spec.get('model',{})
    q=model.get('q',14/52)
    w=model.get('plant_weight',.3214)
    p1=model.get('plant_p',.1853); p2=model.get('neighbor_p',.086)
    if not all(0<=v<=1 for v in [q,w,p1,p2]) or n<1:raise ValueError('Invalid model or trial count')
    for idx,(name,p) in enumerate([('plant',p1),('neighbor',p2)]):
        rng=random.Random(seed+idx)
        order=list(plant)
        total=Counter()
        for _ in range(n):
            rng.shuffle(order);locked=set();used=set();cap=[0,10,8,6]
            for i in order:
                if i in locked:continue
                pool=[pair for pair in mates[i] if pair[0] not in locked]
                if not pool or rng.random() >= (1-(1-p)**len(pool) if idx else p):continue
                j,(d,color)=rng.choice(pool)
                for group in gaps[i]:
                    free=[s for s in group if s not in used]
                    if free:break
                if not free:continue
                used.add(rng.choice(free));locked.update((i,j))
                total['children']+=1
                if cap[d] and rng.random()<q:
                    cap[d]-=1;total['new_'+color]+=1
                else:total['copy_'+rng.choice([plant[i],plant[j]])]+=1
        report[name]={k:v/n for k,v in total.items()}
    report['weighted']={k:w*report['plant'].get(k,0)+(1-w)*report['neighbor'].get(k,0)
        for k in sorted(set(report['plant'])|set(report['neighbor']))}
    return report
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('layouts',nargs='+',type=Path)
    ap.add_argument('--trials',type=int,default=5000)
    ap.add_argument('--seed',type=int,default=1214)
    args=ap.parse_args()
    for path in args.layouts:
        print(json.dumps({'layout':path.name,**run(json.loads(path.read_text(encoding='utf-8-sig')),args.trials,args.seed)},indent=2))
