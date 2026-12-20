using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
public class Locks {
    [ThreadStatic] static Random rng=new Random(121226);
    int[] cells=new int[2048], order;
    int[][] neighbors=new int[2048][];
    int[] directions={1,-1,32,-32,31,-31,33,-33};
    int[] occupied=new int[2048],used=new int[2048],options=new int[8];
    int stamp;
    public Locks(string layout,bool self=false,bool gold=false) {
        int start=66;
        foreach(var row in layout.Split('/')){
            for(int j=0;j<row.Length;j++) cells[start+j]=".WOHCY".IndexOf(row[j]);
            start+=32;
        }
        order=Enumerable.Range(0,2048).Where(i=>cells[i]>0).ToArray();
        foreach(int i in order){
            neighbors[i]=directions.Select(d=>i+d).Where(j=>cells[j]>0 && (self || (gold && cells[i]==2 && cells[j]==2) || (Math.Min(cells[i],cells[j])==1 && Math.Max(cells[i],cells[j]) is 2 or 3) || (cells[i]+cells[j]==7 && Math.Min(cells[i],cells[j])==2))).ToArray();

        }
    }

 int[] seq=new int[2],yes=new int[2];double[] prob=new double[9];
 bool Sim(int rule,int lo,int hi,int a,int b){
 stamp++;seq[0]=lo;seq[1]=hi;yes[0]=a;yes[1]=b;
 for(int t=order.Length;t>0;t--){
 int k=rng.Next(t),i=order[k];order[k]=order[t-1];order[t-1]=i;
 if(used[i]==stamp)continue;
 int n=0;foreach(int j in neighbors[i])if(used[j]!=stamp)options[n++]=j;
 if(n==0||rng.NextDouble()>=prob[n])continue;
 int mate=options[rng.Next(n)],cnt=0;
 for(int z=0;z<8;z++){
 if(z==4&&cnt>0)break;
 int x=i+directions[z];if(cells[x]==0&&occupied[x]!=stamp)options[cnt++]=x;
 }
 if(cnt==0)continue;
 int h=0;
 if(seq[h]==0)return false;
 occupied[options[rng.Next(cnt)]]=stamp;
 bool locked=rule<2;
 if(!locked && rng.Next(seq[h])<yes[h]){locked=true;yes[h]--;}
 seq[h]--;
 if(locked){used[i]=stamp;if(rule%2==1)used[mate]=stamp;}
 }
 return seq[0]+seq[1]==0;
 }
 public static void Run(int seed,int reps){
 var lines=File.ReadAllLines("analysis/2026-12-20/lock.in");
 int N=lines.Length;
 string[] res=new string[N*8*36];
 System.Threading.Tasks.Parallel.For(0,res.Length,new System.Threading.Tasks.ParallelOptions{MaxDegreeOfParallelism=14},z=>{
 int r=z/N%4,m=z/N/4%2,g=z/N/8;
 double p=(g+.5)*(m==0?.01:.005);
 var t=lines[z%N].Split(' ');int l=int.Parse(t[1]),h=int.Parse(t[2]),a=int.Parse(t[3]),b=int.Parse(t[4]);
 rng=new Random(seed+z*7919);
 var o=new Locks(t[5],t[5].Contains("C"),t[0].EndsWith("ma-gold"));
 for(int j=1;j<=8;j++)o.prob[j]=m==0?p:1-Math.Pow(1-p,j);
 int n=(p<(m==0?.065:.027)||p>(m==0?.265:.128))?1000:reps;
 if(t[0].EndsWith("-main"))n*=4;
 int hits=0;
 for(int u=0;u<n;u++){
 int q=a;
 if(q<0 && r>=2){q=0;for(int j=0;j<l;j++)if(rng.NextDouble()<(42.0+q)/(128+j))q++;}
 if(o.Sim(r,l,h,q,b))hits++;
 }
 res[z]=$"{t[0]} {r} {m} {p} {hits} {n}";
 });
 File.WriteAllLines("analysis/2026-12-20/lock"+seed+".txt",res);
 }
}
