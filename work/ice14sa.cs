using System;
using System.Linq;
using System.IO;
using System.Collections.Generic;
public class Anneal {
    Random random;
    const int capacity=96; int count,white,minor;
    int[] pos=new int[capacity],grid=new int[512],steps={-1,1,16,-16,15,-15,17,-17};
    int[] degree=new int[capacity], gaps=new int[capacity], normal=new int[capacity];
    int[,] links=new int[capacity,8], sites=new int[capacity,8];
    int[] marked=new int[512],locked=new int[capacity];
    double[] prob=Enumerable.Range(0,9).Select(n=>1-Math.Pow(.914,n)).ToArray();int tick; double[,] u=new double[trials,98]; int Type(int i)=>i<white?0:i<white+25?1:i<white+27?2:3;
    int width,height;
    const int trials=4096;
    int[,] actions=new int[trials,98];
    int[,] landing=new int[trials,98]; int[,] draws=new int[trials,98];

    public Anneal(int seed,int rows,int cols,int whites,int rare){
        random=new Random(seed);
        width=cols;white=whites;minor=rare;count=white+minor;
        height=rows;
        Array.Fill(grid,-1);
        int[] places=Enumerable.Range(0,width*height).Select(i=>16*(2+i/width)+2+i%width).ToArray();
        random.Shuffle(places);
        for(int i=0;i<count;i++){
            pos[i]=places[i];
            grid[pos[i]]=i;
        }
        for(int k=0;k<trials;k++){
            int n=0;
            for(int i=0;i<count;i++)if((u[k,i]=random.NextDouble())<(k%3==0?.1853:prob[8])){
                int swap=random.Next(n+1);
                actions[k,n]=actions[k,swap];
                actions[k,swap]=i;
                landing[k,n]=random.Next();draws[k,n++]=random.Next();
            }
            actions[k,n]=-1;
        }
    }
    int Build(){ int invalid=0;
        for(int i=0;i<count;i++){
            int n=0,g=0;
            for(int k=0;k<8;k++){
                if(k==4)normal[i]=g;
                int s=pos[i]+steps[k],j=grid[s];
                if(j<0)sites[i,g++]=s;
                else if((i<white)!=(j<white))links[i,n++]=j;
            }
            if(g==0||n==0)invalid++;
            degree[i]=n;gaps[i]=g;
        }
        return invalid;
    }
    double Evaluate(int start,int times){
        double total=0;
        for(int t=0;t<times;t++){
            int k=(start+t)%trials;
            tick++;
            for(int j=0;actions[k,j]>=0;j++){
                int i=actions[k,j];
                if(locked[i]==tick)continue;
                int draw=draws[k,j],partner=-1,site=-1,n=0;
                for(int a=0;a<degree[i];a++){
                    int candidate=links[i,a];
                    if(locked[candidate]!=tick&&(draw%(++n))==0)partner=candidate; if(locked[candidate]!=tick)draw/=n;
                }
                if(partner<0)continue;int type=Type(Math.Max(i,partner)); if(k%3!=0&&u[k,i]>prob[n])continue;
                n=0;draw=landing[k,j];
                for(int a=0;a<gaps[i];a++){
                    if(a==normal[i]&&site>=0)break;
                    int s=sites[i,a];
                    if(marked[s]!=tick&&(draw%(++n))==0)site=s; if(marked[s]!=tick)draw/=n;
                }
                if(site<0)continue;
                marked[site]=locked[i]=locked[partner]=tick;
                total+=type==1?1:type==2?2.8:.26;
            }
        }
        return (double)total/times;
    }
    void Swap(int a,int b){
        int x=grid[a],y=grid[b];
        grid[a]=y;grid[b]=x;
        if(x>=0)pos[x]=b;
        if(y>=0)pos[y]=a;
    }
    string Layout(){
        return string.Join("/",Enumerable.Range(0,height).Select(r=>new string(Enumerable.Range(0,width).Select(c=>grid[(r+2)*16+c+2]<0?'.':"WOHR"[Type(grid[(r+2)*16+c+2])]).ToArray())));
    }

    public string Optimize(){
        int defects=Build();
        string best="";
        double peak=-1;
        const int iterations=7100;
        for(int t=0;t<iterations;t++){
            int a=pos[random.Next(count)],b=a+steps[random.Next(8)];
            if(random.Next(4)==0)b=16*(random.Next(height)+2)+random.Next(width)+2;
            if(b%16<2||b%16>=width+2||b/16<2||b/16>=height+2)continue;
            if(grid[b]>=0 && Type(grid[b])==Type(grid[a]))continue;
            Swap(a,b);
            int after=Build();
            if(after>0 && defects==0 && t>900){Swap(a,b);continue;}
            double progress=t/(double)iterations;
            int start=random.Next(trials),n=48+(int)(progress*progress*progress*500);
            double value=Evaluate(start,n);
            Swap(a,b);Build();
            double delta=value-Evaluate(start,n)+.24*(defects-after);
            double temp=.075*Math.Pow(.006,progress);
            if(delta>=0||random.NextDouble()<Math.Exp(delta/temp)){
                Swap(a,b);
                defects=after;
                if(after==0 && (t%12==0||t>iterations-350||peak<0)){
                    Build();
                    double score=Evaluate(0,trials);
                    if(score>peak){peak=score;best=Layout();}
                }
            }
        }
        if(best=="")throw new Exception("No valid layout");
        return best;
    }



public static void Run(){
var res=new string[30];
System.Threading.Tasks.Parallel.For(0,res.Length,new System.Threading.Tasks.ParallelOptions{MaxDegreeOfParallelism=8},i=>{
int r=i%10,w=49-(r<6?r:0),n=r==6?25:r==7?30:r==8?34:r==9?42:27;
if(r==6)w=41;
var a=new Anneal(54962+i,11,11,w,n);
res[i]=a.Optimize();});
File.WriteAllLines("work/ice14.sa",res);
}}
