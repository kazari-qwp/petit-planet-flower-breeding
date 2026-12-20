using System;
using System.IO;
using System.Linq;
using System.Collections.Generic;
public class Empty {
 struct Pair {public int a,b,size;}
 class Site { public Pair[] pairs;public bool hit;}
 static string RunOne(string line,int model,int seed,int reps){
 var input=line.Split(' ');var grid=input[1].Split('/');
 var cells=new int[1024];var targets=new HashSet<int>();
 for(int r=0;r<grid.Length;r++)for(int c=0;c<grid[r].Length;c++){
 int i=66+32*r+c;char ch=grid[r][c];if(ch=='x')targets.Add(i);else cells[i]=".WOHCY".IndexOf(ch);}
 var parents=Enumerable.Range(0,cells.Length).Where(i=>cells[i]>0).ToArray();
 bool gold=input[0].EndsWith("ma-gold")&&!input[0].StartsWith("D16");
 bool ok(int a,int b){int x=Math.Min(cells[a],cells[b]),y=Math.Max(cells[a],cells[b]);return x==1&&(y==2||y==3)||x==2&&y==5||x==4&&y==4||gold&&x==2&&y==2;}
 int dist(int x,int y)=>Math.Max(Math.Abs(x%32-y%32),Math.Abs(x/32-y/32));
 bool orth(int x,int y)=>Math.Abs(x-y)==1||Math.Abs(x-y)==32;
 var sites=new List<Site>();int bad=0;
 var D=new[]{1,-1,32,-32,31,-31,33,-33};
 foreach(int s in parents.SelectMany(x=>D.Select(d=>x+d)).Distinct().Where(s=>cells[s]==0)){
 var pairs=new List<Pair>();
 foreach(int a in parents)if(dist(a,s)==1 && (model!=3||orth(s,a)) && (model<4||orth(s,a)||!D.Take(4).Any(d=>cells[a+d]==0)))
 foreach(int b in parents)if(a!=b&&ok(a,b)&&(model==1||dist(a,b)==1)&&(model>=2||dist(b,s)==1))pairs.Add(new Pair{a=a,b=b,size=Math.Max(1,D.Take(4).Count(d=>cells[a+d]==0)>0?D.Take(4).Count(d=>cells[a+d]==0):D.Count(d=>cells[a+d]==0))});
 if(pairs.Count==0){if(targets.Contains(s))bad++;continue;}
 sites.Add(new Site{pairs=pairs.ToArray(),hit=targets.Contains(s)});}
 string prefix=$"{input[0]} {model} {targets.Count} {sites.Count} {bad}";
 if(bad>0)return prefix;
 var arr=sites.ToArray();var rng=new Random(seed);int[] used=new int[1024];var choice=new Pair[100];
 int N=targets.Count==0?1:targets.Count<=3?reps/5:reps;
 double[] sum=new double[3*80];double[] rates=new double[40];double[,] logs=new double[80,100];
 for(int j=0;j<80;j++)for(int h=1;h<100;h++)logs[j,h]=Math.Log(1-Math.Pow(1-(j+.5)*.005,h));
 int[] hits=new int[40],nh=new int[40];
 for(int it=1;it<=N;it++){
 double lost=0;int miss=0,mp=0,ma=0,k=0;bool good=true;
 for(int t=arr.Length;t>0;t--){
 int r=rng.Next(t);var site=arr[r];arr[r]=arr[t-1];arr[t-1]=site;
 double rate=0;int n=0,m=0,last=-1;
 foreach(var e in site.pairs)if(used[e.a]!=it&&used[e.b]!=it){
 if(model==5)rate+=1.0/e.size;if(e.a!=last){last=e.a;m++;}if(site.hit)choice[n]=e;n++;}
 if(!site.hit){lost+=rate;if(n>0){miss++;mp+=n;ma+=m;}continue;}
 if(n==0){good=false;break;}
 var p=choice[rng.Next(n)];if(model==5){double u=rng.NextDouble()*rate;for(int a=0;a<n;a++){u-=1.0/choice[a].size;if(u<=0){p=choice[a];break;}}rates[k]=rate;}used[p.a]=used[p.b]=it;hits[k]=n;nh[k++]=m;
 }
 if(!good)continue;
 for(int j=0;j<80;j++){
 double log=Math.Log(1-(j+.5)*.005),x=mp*log,y=ma*log;
 if(model==5){double v=lost*log;for(int a=0;a<k;a++)v+=Math.Log(1-Math.Exp(rates[a]*log));sum[j]+=Math.Exp(v);continue;}
 for(int i=0;i<k;i++){x+=logs[j,hits[i]];y+=logs[j,nh[i]];}
 sum[j]+=Math.Exp(miss*log+k*logs[j,1]);sum[80+j]+=Math.Exp(x);sum[160+j]+=Math.Exp(y);
 }}
 return prefix+" "+string.Join(" ",sum.Select(x=>(x/N).ToString("R")));
 }
 public static void Run(int seed,int n){
 var data=new[]{"15","16","17","18","."}.SelectMany(d=>File.ReadAllLines(Path.Combine("..",d,"spot.in"))).ToArray();var result=new string[data.Length*6];
 System.Threading.Tasks.Parallel.For(0,result.Length,new System.Threading.Tasks.ParallelOptions{MaxDegreeOfParallelism=12},i=>result[i]=RunOne(data[i%data.Length],i/data.Length,seed+177*i,n));
 File.WriteAllLines("site"+seed,result);
 }}
