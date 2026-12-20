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
    public bool orthOnly;public int weight; public int ok,bad;public double p1,p2;public int Day(int m) { orthOnly=true;
        stamp++;ok=bad=0;
        int orange=0,red=0;
        for(int t=order.Length;t>0;t--){
            int k=rng.Next(t),i=order[k]; order[k]=order[t-1];order[t-1]=i;
            if(used[i]==stamp)continue;
            int n=0;
            foreach(int j in neighbors[i])if(used[j]!=stamp)options[n++]=j;

            int mate=-1;
            for(int u=n;u>0;u--){
              int k2=rng.Next(u),j=options[k2];options[k2]=options[u-1];
              bool high=cells[i]==3||cells[j]==3;
              if(rng.NextDouble()<(high?p2:p1)){if(high)ok++;mate=j;break;}
              if(high)bad++;
              if(m==0)break;
            }
            if(mate<0)continue;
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
            if(cells[i]==3||cells[mate]==3)red++;else orange++;
        }
        return orange+red*100;
    }
    double[,] prob=new double[2,9];



public static void Run(){
var lines=File.ReadAllLines("outputs/1215/boards.txt").Where(l=>l.Split(' ')[1]=="0").ToArray();
int[] goals={7,208,215};var res=new string[600];
System.Threading.Tasks.Parallel.For(0,600,new System.Threading.Tasks.ParallelOptions{MaxDegreeOfParallelism=12},i=>{
 int m=i/300,j=i/100%3;var b=new Plot(lines[j].Split(' ')[3]);rng=new Random(85291+i);
 b.p1=(i%100+.5)/100;b.p2=m==0?.19:.085;b.weight=1000000;
 int n=b.p1>(m==0?.38:.2)?100:36000;
 var hist=new Dictionary<int,int>();
 for(int t=0;t<n;t++){if(b.Day(m)==goals[j]){int k=1000*b.ok+b.bad;hist[k]=hist.GetValueOrDefault(k)+1;}}
 var vals=new double[100];
 for(int z=0;z<100;z++){double p=(z+.5)/100;
 foreach(var item in hist)vals[z]+=item.Value*Math.Pow(p/b.p2,item.Key/1000)*Math.Pow((1-p)/(1-b.p2),item.Key%1000)/n;}
 res[i]=string.Join(" ",vals);
});File.WriteAllLines("outputs/1215/mix.txt",res);
}}
