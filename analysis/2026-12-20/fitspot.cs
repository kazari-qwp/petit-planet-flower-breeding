using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
public class Plot {
    [ThreadStatic] static Random rng=new Random(121226);
    int[] cells=new int[1024], order;
    int[][] neighbors=new int[1024][];
    int[] directions={1,-1,32,-32,31,-31,33,-33};
    int[] occupied=new int[1024],used=new int[1024],options=new int[8];
    int stamp;
    public Plot(string layout,bool self=false,bool gold=false) {
        int start=66;
        foreach(var row in layout.Split('/')){
            for(int j=0;j<row.Length;j++) cells[start+j]=row[j]=='x'?0:".WOHCY".IndexOf(row[j]);
            for(int j=0;j<row.Length;j++)if(row[j]=='x')targets.Add(start+j);
            start+=32;
        }
        order=Enumerable.Range(0,1024).Where(i=>cells[i]>0).ToArray();
        foreach(int i in order){
            neighbors[i]=directions.Select(d=>i+d).Where(j=>cells[j]>0 && (self || (gold && cells[i]==2 && cells[j]==2) || (Math.Min(cells[i],cells[j])==1 && Math.Max(cells[i],cells[j]) is 2 or 3) || (cells[i]+cells[j]==7 && Math.Min(cells[i],cells[j])==2))).ToArray();

        }
    }

List<int> targets=new List<int>();
struct Edge{ public int i,j,ort,diag,eo,ed; }
Edge[][] edges;
void Build(bool union){
 edges=new Edge[1024][];
 foreach(int i in order)edges[i]=neighbors[i].Select(j=>{
 var e=new Edge{i=i,j=j};
 foreach(int x in directions.SelectMany(d=>union?new[]{i+d,j+d}:new[]{i+d}).Distinct().Where(x=>cells[x]==0)){
 bool orth=directions.Take(4).Any(d=>i+d==x||union&&j+d==x);
 int t=targets.IndexOf(x);
 if(t<0){if(orth)e.eo++;else e.ed++;}
 else if(orth)e.ort|=1<<t;else e.diag|=1<<t;
 }
 return e;
 }).ToArray();
}
double[] fail=new double[1024],time=new double[40],weights=new double[1024],q=new double[9];
int[] perm=new int[40],ii=new int[1024],jj=new int[1024];
double Trial(int mode){
 stamp++;int n=targets.Count;double w=1,last=0;int free=(1<<n)-1;
 foreach(int i in order)fail[i]=1;
 for(int t=0;t<n;t++){int a=rng.Next(t+1);perm[t]=perm[a];perm[a]=1<<t;time[t]=rng.NextDouble();}
 Array.Sort(time,0,n);
 for(int t=0;t<=n;t++){
 int bit=t==n?0:perm[t];double end=t==n?1:time[t],dt=end-last;last=end;
 double sum=0;int z=0;
 foreach(int i in order)if(used[i]!=stamp){
 int count=0;
 foreach(int j in neighbors[i])if(used[j]!=stamp)count++;
 if(count==0)continue;
 double rate=q[count];int valid=0;
 foreach(var e in edges[i]){
 if(used[e.j]==stamp)continue;
 int o=e.ort&free,d=e.diag&free;
 if((o|d|e.eo|e.ed)==0)continue;
 valid++;
 if(((o|d)&bit)==0)continue;
 int a=e.eo+System.Numerics.BitOperations.PopCount((uint)o),b=e.ed+System.Numerics.BitOperations.PopCount((uint)d);
 double v=mode==0?(a>0?((o&bit)!=0?1.0/a:0):1.0/b):1.0/(a+b);
 if(v<=0)continue;
 sum+=rate*v;weights[z]=sum;ii[z]=i;jj[z++]=e.j;
 }
 fail[i]-=dt*rate*valid;
 }
 if(t==n)break;
 if(z==0)return 0;
 double pick=rng.NextDouble()*sum;int r=0;while(weights[r]<pick)r++;
 w*=sum*fail[jj[r]];used[ii[r]]=used[jj[r]]=stamp;free^=bit;
 }
 foreach(int i in order)if(used[i]!=stamp)w*=fail[i];
 return w;
}
public static void Run(int seed,int N){
 var data=File.ReadAllLines("analysis/2026-12-20/spot.in");int L=data.Length;
 var res=new string[L*4*13];
 System.Threading.Tasks.Parallel.For(0,res.Length,new System.Threading.Tasks.ParallelOptions{MaxDegreeOfParallelism=12},z=>{
 int m=z/L%2,u=z/L/2%2,v=z/L/4;
 var s=data[z%L].Split(' ');var x=new Plot(s[1],s[1].Contains('C'),s[0].EndsWith("ma-gold"));x.Build(u>0);
 rng=new Random(seed+z*1999);
 for(int j=1;j<=8;j++)x.q[j]=(m==0?.114+.012*v:1-Math.Pow(1-(.048+.006*v),j))/j;
 int k=x.targets.Count;int n=k<=1?1500:k<=4?5000:k<=8?N/4:N;
 double sum=0,sq=0;
 for(int j=0;j<n;j++){double a=x.Trial(0);sum+=a;sq+=a*a;}
 res[z]=$"{s[0]} {m} {u} {v} {k} {sum/n:R} {Math.Sqrt(Math.Max(0,sq/sum/sum-1.0/n))}";
 });
 File.WriteAllLines("analysis/2026-12-20/fitspot"+seed+".txt",res);
}
}
