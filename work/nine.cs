using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
public class Plot {
    [ThreadStatic] static Random rng;
    int[] cells=new int[512], order;
    int[][] neighbors=new int[512][];
    int[] directions={1,-1,32,-32,31,-31,33,-33};
    int[] occupied=new int[512],used=new int[512],options=new int[8];
    int stamp;
    public Plot(string layout) {
        int start=34;
        foreach(var row in layout.Split('/')){
            for(int j=0;j<row.Length;j++) cells[start+j]=".WOH".IndexOf(row[j]);
            start+=32;
        }
        order=Enumerable.Range(0,512).Where(i=>cells[i]>0).ToArray();
        foreach(int i in order){
            neighbors[i]=directions.Select(d=>i+d).Where(j=>cells[j]>0 && (cells[i]==1)!=(cells[j]==1)).ToArray();
            if(!directions.Any(d=>cells[i+d]==0)||neighbors[i].Length==0) throw new Exception(layout);
        }
    }

 int Day(int m,double p){
 stamp++;int hits=0,tr=0;
 for(int t=order.Length;t>0;t--){
 int k=rng.Next(t),i=order[k];order[k]=order[t-1];order[t-1]=i;
 if(used[i]==stamp)continue;
 int n=0;
 foreach(int j in neighbors[i])if(used[j]!=stamp)options[n++]=j;
 if(n==0)continue;
 int mate=-1,checks=0;
 while(n>0){
 int b=rng.Next(n),j=options[b];options[b]=options[--n];
 if(cells[i]==3||cells[j]==3)checks++;
 else if(rng.NextDouble()<p){mate=j;break;}
 if(m==0)break;
 }
 if(mate<0&&checks==0)continue;
 int c=0;
 for(int a=0;a<8;a++){
 if(a==4&&c>0)break;int j=i+directions[a];
 if(cells[j]==0&&occupied[j]!=stamp)options[c++]=j;
 }
 if(c==0)continue;tr+=checks;
 if(mate<0)continue;
 occupied[options[rng.Next(c)]]=stamp;used[i]=used[mate]=stamp;hits++;
 }
 return hits+100*tr;
 }
 public static void Run(int seed){
 string[] grids={"W.W.W.W/WOWOWO./WOWOW.W/W.W.W..",".W.W.W.W/..OWOWOW/.WWWWW.W/..OO..../.WWWW...","..W.W.W.W../WOWOWOWOWOW/WWW.W.W.WWW","....W.W../..WOWOWO./..WOW.WWW/.OW.WOWO./WWW.W.W.W/.OWOWOWOW/..W.W.WOW","..W..WOW./.O.WOWWW./WWWW..O../.O.O.WWW./WWWWW.O../WO.O.WWW./OWW.WOWO./W.....W.W","OOOOOOO/OW.W.W./OOOOOOO","..W.WOWO./.OWOW..WW/WWW.W..WO/.HW.OWOWW/.WWW.W.WO/..O.OW..W/OWW.W.WOW/W.OO.OWOW/.WWWW.W..","....W../.WWOWO./..OWW.W/.W.....","O.OOO/OWOWO/O.O.O",".OWOWOWOWOWOWOW./WOWOWOWOWOWOWOWO/..W.............","W.W.W.W/WOWOWOW/WWWWWWW"};
 int[] targets={3,3,4,6,5,3,7,2,1,11,1};
 int N=200;var lines=new string[2*N];
 System.Threading.Tasks.Parallel.For(0,2*N,new System.Threading.Tasks.ParallelOptions{MaxDegreeOfParallelism=8},u=>{
 rng=new Random(111224+u+seed*400);int m=u/N;double p=(u%N+.5)/N;
 var v=new List<double>{m,p};
 for(int b=0;b<grids.Length;b++){
 var g=new Plot(grids[b]);int[] a=new int[15];int reps= p>(m==0?.46:.28)&&b!=7?500:(b==9?60000:9500);
 for(int t=0;t<reps;t++){int x=g.Day(m,p);if(x%100==targets[b])a[x/100]++;}
 for(int j=0;j<(b==6?15:1);j++)v.Add((double)a[j]/reps);
 }
 lines[u]=string.Join(" ",v);
 });
 File.WriteAllLines("work/nine"+seed,lines);
 }}
