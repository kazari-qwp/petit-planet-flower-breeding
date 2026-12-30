using System;
using System.IO;
using System.Linq;
using System.Collections.Generic;
using System.Threading.Tasks;
public static class Field {
 public static void Run(string file,int seed){
 var lines=File.ReadAllLines(file+".txt");var result=new string[lines.Length];
 Parallel.For(0,lines.Length,new ParallelOptions{MaxDegreeOfParallelism=10},k=>{
 var t=lines[k].Split(' ');var a=t[1].Split('/');
 int h=a.Length*int.Parse(t[2]),w=a[0].Length*int.Parse(t[3]),n=int.Parse(t[4]),mode=int.Parse(t[5]);
 bool torus=mode==1;int pad=mode==0||mode==3?1:0,W=w+2*pad,H=h+2*pad,S=W*H;
 var g=Enumerable.Repeat('#',S).ToArray();var rng=new Random(seed+7919*k);
 for(int y=0;y<h;y++)for(int x=0;x<w;x++)g[(y+pad)*W+x+pad]=a[y%a.Length][x%a[0].Length];
 int[] dx={1,-1,0,0,1,-1,1,-1},dy={0,0,1,-1,1,1,-1,-1};
 var edges=new List<(int,int)>();int[] orth=new int[S],lockd=new int[S],filled=new int[S],opts=new int[8];
 var free=new List<int>[S];
 for(int i=0;i<S;i++)if(g[i]!='#'){
 free[i]=new List<int>();
 for(int d=0;d<8;d++){
 int x=i%W+dx[d],y=i/W+dy[d];
 if(!torus&&(x<0||x>=W||y<0||y>=H))continue;
 int j=(y+H)%H*W+(x+W)%W;
 if(g[j]=='#'){free[i].Add(j);if(d<4)orth[i]++;}
 else if(j>i)edges.Add((i,j));
 }
 }
 var es=edges.ToArray();double p=t.Length>6?double.Parse(t[6]):.44;
 double sum=0,ss=0,gold=0,hit=0,lost=0,one=0;
 for(int r=1;r<=n;r++){
 int num=0,ng=0,na=0,nb=0;
 for(int j=es.Length;j>0;){
 int z=rng.Next(j);var e=es[z];es[z]=es[--j];es[j]=e;
 int i=e.Item1,b=e.Item2;if(lockd[i]==r||lockd[b]==r)continue;
 if(rng.Next(2)==0)(i,b)=(b,i);
 lockd[i]=r;
 if(g[i]==g[b]||rng.NextDouble()>=p)continue;
 lockd[b]=r;
 int grade=0;
 if(mode==3){
 double u=rng.NextDouble();grade=u<.280876?3:u<.640438?1:2;
 if((grade==3&&ng==6)||(grade==1&&na==10)||(grade==2&&nb==8))continue;
 }
 int m=0;
 for(int l=0;l<free[i].Count;l++){
 if(l==orth[i]&&m>0)break;
 int f=free[i][l];if(filled[f]!=r)opts[m++]=f;
 }
 if(m==0){lost++;continue;}
 filled[opts[rng.Next(m)]]=r;num++;if(grade==3)ng++;if(grade==1)na++;if(grade==2)nb++;
 }
 sum+=num;ss+=num*num;
 // Only mode 3 simulates the shared quality caps during settlement.
 // For other modes only use children, not gold or hit.
 if(mode!=3)for(int j=0;j<num&&ng<6;j++)if(rng.NextDouble()<.280876)ng++;
 gold+=ng;if(ng==6)hit++;if(ng>0)one++;
 }
 int A=g.Count(x=>x=='A'),B=g.Count(x=>x=='B');
 result[k]=$"{t[0]},{t[1]},{w},{h},{A},{B},{n},{sum/n:F7},{100*sum/n/S:F6},{sum/n/(A+B):F7},{sum/n/B:F7},{lost/n:F6},{Math.Sqrt(Math.Max(0,ss/n-sum/n*sum/n)/n):F7},{gold/n:F6},{hit/n:F6},{one/n:F6}";
 });
 File.WriteAllLines(file+".csv",new[]{"id,grid,w,h,A,B,n,children,per100,perplant,perB,lost,se,gold,hit,one"}.Concat(result));
 }
}
