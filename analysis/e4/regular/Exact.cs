using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
public static class Exact {
 public static void Run(){
 int[] pow=new int[17],v=new int[16],off=new int[16];pow[0]=1;
 for(int i=1;i<=16;i++)pow[i]=pow[i-1]*3;
 var val=new double[pow[16]];
 var best=new Dictionary<(int,int,int),(double,int)>();
 string grid(int k,int w){
 string a="",b="";
 for(int i=0;i<w;i++){a+="#AB"[k%3];k/=3;b+="#AB"[k%3];k/=3;}
 return a+"/"+b;
 }
 for(int k=1,w=1;k<val.Length;k++){
 if(k==pow[2*w])w++;
 int na=0,nb=0,edges=0;double sum=0;
 for(int i=0,t=k;i<2*w;i++,t/=3){
 int c=v[i]=t%3;if(c==0)continue;
 if(c==1)na++;else nb++;
 int m=k-(off[i]=c*pow[i]);
 for(int j=i%2==1?i-3:i-2;j<i;j++){
 if(j<0||v[j]==0)continue;
 edges++;double fail=(val[m]+val[k-off[j]])*.5;
 sum+=v[j]==c?fail:.44*(1+val[m-off[j]])+.56*fail;
 }
 }
 if(edges==0)continue;
 val[k]=sum/edges;
 if(na<nb||nb==0)continue;
 var key=(w,na,nb);
 if(!best.TryGetValue(key,out var b)||val[k]>b.Item1+1e-10)best[key]=(val[k],k);
 }
 using var f=new StreamWriter("exact.csv");
 f.WriteLine("width,A,B,expected,grid");
 foreach(var kv in best){
 var (width,a,b)=kv.Key;var (score,k)=kv.Value;
 f.WriteLine($"{width},{a},{b},{score:F9},{grid(k,width)}");
 }
 }
}
