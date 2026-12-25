using System;
using System.Linq;
using System.Collections.Generic;
using System.IO;
public class PairTest {
 int[] order, stamps,used,opts=new int[8];
 int[][] adj,empty; int[] orth; int seq; int[] direct; double[] chance=new double[9]; char[] color;
 public PairTest(string layout,string pairs,double p){
 string[] rows=layout.Split('/');int width=rows.Max(x=>x.Length)+4,size=width*(rows.Length+4);
 direct=new int[size];color=new char[size];stamps=new int[size];used=new int[size];adj=new int[size][];empty=new int[size][];orth=new int[size];
 for(int i=0;i<rows.Length;i++)for(int j=0;j<rows[i].Length;j++)if(rows[i][j]!='.')color[(i+2)*width+j+2]=rows[i][j];
 int[] dirs={1,-1,width,-width,width+1,width-1,1-width,-1-width};
 order=Enumerable.Range(0,size).Where(x=>color[x]>='A').ToArray();
 foreach(var i in order){
 var near=dirs.Select(x=>i+x).ToArray();
 adj[i]=near.Where(j=>color[j]>='A'&&(pairs.Contains(""+color[i]+color[j])||pairs.Contains(""+color[j]+color[i]))).ToArray();
 direct[i]=adj[i].Count(j=>Math.Abs(j-i)==1||Math.Abs(j-i)==width);
 empty[i]=near.Where(j=>color[j]==0).ToArray();orth[i]=near.Take(4).Count(j=>color[j]==0);
 }
 for(int i=1;i<=8;i++)chance[i]=1-Math.Pow(1-p,i);
 }
 public int Run(Random r,int mode,double p,int target){
 seq++;int n=0;
 for(int t=order.Length;t>0;){
 int k=r.Next(t),i=order[k];order[k]=order[--t];order[t]=i;
 if(used[i]==seq)continue;
 int m=0;
 for(int u=0;u<adj[i].Length;u++){
   if(mode==2 && u==direct[i] && m>0)break;
   int j=adj[i][u];if(used[j]!=seq)opts[m++]=j;
 }
 if(m==0||(mode==0 && r.NextDouble()>=chance[m]))continue;
 int mate=opts[r.Next(m)],b=0;
 if(mode!=0){
    // Once paired, neither parent retries, even after failure or without space.
    used[i]=used[mate]=seq;
    if(r.NextDouble()>=p)continue;
 }
 for(int j=0;j<empty[i].Length;j++){
 if(j==orth[i]&&b>0)break;
 int h=empty[i][j];if(stamps[h]!=seq)opts[b++]=h;
 }
 if(b==0)continue;
 stamps[opts[r.Next(b)]]=seq;used[i]=used[mate]=seq;

 if(++n>target)return n;
 }
 return n;
 }

 public static void Fit(string path,int seed){
 var lines=File.ReadAllLines(path+"/comparison.in");
 var result=new string[400];
 System.Threading.Tasks.Parallel.For(0,result.Length,new System.Threading.Tasks.ParallelOptions{MaxDegreeOfParallelism=10},z=>{
 int mode=z<200?0:z/100-1;
 double p=mode==0?(z+.5)/200:(z%100+.5)/100;
 var r=new Random(seed+z*7919);
 int reps=(mode==0?p>.045&&p<.11:p>.16&&p<.65)?16000:700;
 string row=mode+" "+z+" "+reps;
 foreach(string l in lines){
 var t=l.Split(' ');int target=int.Parse(t[1]);var field=new PairTest(t[3],t[2],p);int hits=0;
 int N=reps*(target>=10?4:1);
 for(int i=0;i<N;i++)if(field.Run(r,mode,p,target)==target)hits++;
 row+=" "+hits;
 }
 result[z]=row;
 });File.WriteAllLines(path+"/comparison"+seed+".txt",result);
 }
}
