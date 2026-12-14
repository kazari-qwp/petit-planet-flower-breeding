from pathlib import Path
from math import prod,comb
import os
os.chdir(Path(__file__).resolve().parents[1])
import sys
files=[Path('work/nine'+str(int(i))) for i in (sys.argv[1:] or [1,2,3,4])]
sets=[[[float(x) for x in l.split()] for l in f.read_text().splitlines()] for f in files]
rows=[[sum(col)/len(col) for col in zip(*lines)] for lines in zip(*sets)]
N=len(rows)//2
def mean(x):return sum(x)/len(x)
def info(w):
 s=sum(w);t=0;v=[]
 for i,x in enumerate(w):
  for q in [.025,.975]:
   if t<s*q<=t+x:v.append((i+(s*q-t)/x)/len(w)*100)
  t+=x
 return '%.2f%%（%.2f–%.2f%%）'%(sum((i+.5)*x for i,x in enumerate(w))/len(w)/s*100,*v)
def qpart(x,n):
 return 1/((n+1)*comb(n,x)),info([((i+.5)/10000)**x*(1-(i+.5)/10000)**(n-x) for i in range(10000)])
out=[]
for ext in [0,1,2,3]:
 def emit(s):out.append(s);print(s)
 emit(['仅账号1、2满浇','账号1、2加图8','账号1、2加图9','满浇合计（账号1、2加图8、9）'][ext])
 E=[]
 for m in (0,1):
  data=rows[N*m:N*(m+1)]
  def single(p):return 1-(1-p)**(14 if m else 8)
  a=[prod(l[2:8])*(l[24]*(1-single(l[1])) if ext&1 else 1)*(l[25] if ext&2 else 1) for l in data]
  b=[l[23]*single(l[1])*(single(l[1])**2*(1-single(l[1]))**2 if ext&1 else 1)*(l[26] if ext&2 else 1) for l in data]
  c=[single(l[1]) if ext&1 else 1 for l in data]
  mix=[[x*sum(u*(1-l[1])**j for j,u in enumerate(r[8:23]))*y for l,y in zip(data,b)] for r,x in zip(data,a)]
  w1=list(map(mean,mix));w2=list(map(mean,zip(*mix)));wp=[mix[i][i]*c[i] for i in range(N)]
  E.extend([mean(w1)*mean(c),mean(wp)])
  emit(('逐株' if not m else '逐邻')+' 分层 p1、p2、p3 和共享 p 依次为 '+'，'.join([info(w1),info(w2),info(c) if ext&1 else '无数据',info(wp)]))
 E=[e/sum(E) for e in E]
 emit('逐株分层、逐株共享、逐邻分层、逐邻共享 '+' / '.join('%.2f%%'%(100*e) for e in E))
 pairs=[[(8,31),(1,3)],[(8,32),(1,5),(1,1)],[(11,42),(1,4)],[(11,43),(1,6),(1,1)]][ext]
 s,h=qpart(*map(sum,zip(*pairs)));d=prod(qpart(*t)[0] for t in pairs)
 emit('分层 q '+'，'.join(qpart(*t)[1] for t in pairs)+'。共享 q '+h)
 ps=E[1]+E[3];qs=s/(s+d)
 emit('逐株 %.2f%%，p共享 %.2f%%，q共享 %.2f%%'%((E[0]+E[1])*100,ps*100,qs*100))
 emit('p分q分、p同q分、p分q同、p同q同 '+' / '.join('%.2f%%'%(100*t) for t in [(1-ps)*(1-qs),ps*(1-qs),(1-ps)*qs,ps*qs]))
 emit('八项支持度（逐株分层、逐株共享、逐邻分层、逐邻共享，每组先q分再q同） '+' / '.join('%.2f%%'%(100*e*q) for e in E for q in (1-qs,qs)))
 out.append('')
(Path('replay.txt')).write_text('\n'.join(out),encoding='utf8')
