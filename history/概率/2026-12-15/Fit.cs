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
    public Plot(string layout,bool self=false) {
        int start=66;
        foreach(var row in layout.Split('/')){
            for(int j=0;j<row.Length;j++) cells[start+j]=".WOHCY".IndexOf(row[j]);
            start+=32;
        }
        order=Enumerable.Range(0,1024).Where(i=>cells[i]>0).ToArray();
        foreach(int i in order){
            neighbors[i]=directions.Select(d=>i+d).Where(j=>cells[j]>0 && (self || (Math.Min(cells[i],cells[j])==1 && Math.Max(cells[i],cells[j]) is 2 or 3) || (cells[i]+cells[j]==7 && Math.Min(cells[i],cells[j])==2))).ToArray();

        }
    }
    public bool orthOnly;public int weight; public int Day(int m) { orthOnly=true;
        stamp++;
        int orange=0,red=0;
        for(int t=order.Length;t>0;t--){
            int k=rng.Next(t),i=order[k]; order[k]=order[t-1];order[t-1]=i;
            if(used[i]==stamp)continue;
            int n=0;
            foreach(int j in neighbors[i])if(used[j]!=stamp)options[n++]=j;
            if(n==0||rng.NextDouble()>prob[m,n])continue;
            int mate=options[rng.Next(n)];
            int count=0,orth=0;
            for(int a=0;a<8;a++){
                if(a==4)orth=count;
                int s=i+directions[a];
                if(cells[s]==0&&occupied[s]!=stamp)options[count++]=s;
            }
            if(count==0)continue;
            int r=rng.Next(count+(weight-1)*orth);int spot=options[r<weight*orth?r/weight:r-(weight-1)*orth];
            occupied[spot]=stamp;
            if(cells[spot-1]+cells[spot+1]+cells[spot-32]+cells[spot+32]==0)orthOnly=false;
            used[i]=used[mate]=stamp;
            if(cells[i]+cells[mate]==3)orange++;else red++;
        }
        return orange+red;
    }
    double[,] prob=new double[2,9];


public static void Run(){
var lines=File.ReadAllLines("outputs/1215/boards.txt");var result=new string[lines.Length*2*100];
System.Threading.Tasks.Parallel.For(0,result.Length,new System.Threading.Tasks.ParallelOptions{MaxDegreeOfParallelism=12},i=>{
rng=new Random(3991+i);
var a=lines[i/200].Split(' ');int m=i/100%2,goal=int.Parse(a[2]);var b=new Plot(a[3],a[3].Contains("C"));
double p=(i%100+.5)/100;
b.weight=1000000;
for(int j=1;j<=8;j++)b.prob[m,j]=m==0?p:1-Math.Pow(1-p,j);
int n=0;
int reps=p>(m==0?.41:.23)?(a[1]=="3"?4500:500):12000;
if(a[0].StartsWith("b"))reps=1;
for(int t=0;t<reps;t++){if(b.Day(m)!=goal)continue;n++;}
double pr=(double)n/reps;
if(a[0].StartsWith("b")){pr=Math.Pow(1-p,(a[3].EndsWith("W..")?(m==0?7:12):(m==0?8:14)));if(goal==1)pr=1-pr;}
result[i]=$"{a[0]} {a[1]} {m} {p} {pr}";
});
File.WriteAllLines("outputs/1215/grid.txt",result);
}}
