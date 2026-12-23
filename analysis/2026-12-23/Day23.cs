using System;
using System.Linq;
using System.Collections.Generic;
using System.IO;
public class Day23 {
 int[] order, stamps,used,opts=new int[8];
 int[][] adj,empty; int[] orth; int seq; double[] chance=new double[9]; char[] color;
 public Day23(string layout,string pairs,double p){
 string[] rows=layout.Split('/');int width=rows.Max(x=>x.Length)+4,size=width*(rows.Length+4);
 color=new char[size];stamps=new int[size];used=new int[size];adj=new int[size][];empty=new int[size][];orth=new int[size];
 for(int i=0;i<rows.Length;i++)for(int j=0;j<rows[i].Length;j++)if(rows[i][j]!='.')color[(i+2)*width+j+2]=rows[i][j];
 int[] dirs={1,-1,width,-width,width+1,width-1,1-width,-1-width};
 order=Enumerable.Range(0,size).Where(x=>color[x]>='A').ToArray();
 foreach(var i in order){
 var near=dirs.Select(x=>i+x).ToArray();
 adj[i]=near.Where(j=>color[j]>='A'&&(pairs.Contains(""+color[i]+color[j])||pairs.Contains(""+color[j]+color[i]))).ToArray();
 empty[i]=near.Where(j=>color[j]==0).ToArray();orth[i]=near.Take(4).Count(j=>color[j]==0);
 }
 for(int i=1;i<=8;i++)chance[i]=1-Math.Pow(1-p,i);
 }
 public int Run(Random r,int[] types=null){
 seq++;int n=0;
 for(int t=order.Length;t>0;){
 int k=r.Next(t),i=order[k];order[k]=order[--t];order[t]=i;
 if(used[i]==seq)continue;
 int m=0;foreach(int j in adj[i])if(used[j]!=seq)opts[m++]=j;
 if(m==0||r.NextDouble()>=chance[m])continue;
 int mate=opts[r.Next(m)],b=0;
 for(int j=0;j<empty[i].Length;j++){
 if(j==orth[i]&&b>0)break;
 int h=empty[i][j];if(stamps[h]!=seq)opts[b++]=h;
 }
 if(b==0)continue;
 stamps[opts[r.Next(b)]]=seq;used[i]=used[mate]=seq;
 if(types!=null)types[n]=color[i]*128+color[mate];
 n++;
 }
 return n;
 }
 public static void Fit(string path){
 var lines=File.ReadAllLines(path+"/input.txt");
 var output=new string[36];
 System.Threading.Tasks.Parallel.For(0,36,new System.Threading.Tasks.ParallelOptions{MaxDegreeOfParallelism=8},g=>{
 double p=.005*(g+.5);var r=new Random(231223+g);
 int N=(g>=9&&g<=22)?90000:3000;
 string row=g+" "+N;
 foreach(var l in lines){
 var t=l.Split(' ');int target=int.Parse(t[1]);var field=new Day23(t[3],t[2],p);int hits=0;
 for(int i=0;i<N;i++)if(field.Run(r)==target)hits++;
 row+=" "+hits;
 }
 output[g]=row;
 });File.WriteAllLines(path+"/hits.txt",output);
 }
}
