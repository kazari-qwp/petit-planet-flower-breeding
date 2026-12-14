using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
public class Plot {
    [ThreadStatic] static Random rng;
    int[] cells=new int[1024], order;
    int[][] neighbors=new int[1024][];
    int[] directions={1,-1,16,-16,15,-15,17,-17};
    int[] occupied=new int[1024],used=new int[1024],options=new int[8];
    int stamp;
    public Plot(string layout,bool same=false) {
        int start=18;
        foreach(var row in layout.Split('/')){
            for(int j=0;j<row.Length;j++) cells[start+j]=".WORYH".IndexOf(row[j]);
            start+=16;
        }
        order=Enumerable.Range(0,512).Where(i=>cells[i]>0).ToArray();
        foreach(int i in order){
            neighbors[i]=directions.Select(d=>i+d).Where(j=>cells[j]>0 && (same || (cells[i]==1)!=(cells[j]==1) && cells[i]+cells[j]!=5 || cells[i]+cells[j]==6 && cells[i]!=cells[j])).ToArray();
            if(!directions.Any(d=>cells[i+d]==0)||neighbors[i].Length==0) throw new Exception(layout);
        }
    }
    public int Day(int m) {
        stamp++;
        int ycount=0,orange=0,red=0;
        for(int t=order.Length;t>0;t--){
            int k=rng.Next(t),i=order[k]; order[k]=order[t-1];order[t-1]=i;
            if(used[i]==stamp)continue;
            int n=0;
            foreach(int j in neighbors[i])if(used[j]!=stamp)options[n++]=j;
            if(n==0||rng.NextDouble()>prob[m,n])continue;
            int mate=options[rng.Next(n)];
            int count=0;
            for(int a=0;a<8;a++){
                if(a==4&&count>0)break;
                int s=i+directions[a];
                if(cells[s]==0&&occupied[s]!=stamp)options[count++]=s;
            }
            if(count==0)continue;
            occupied[options[rng.Next(count)]]=stamp;
            used[i]=used[mate]=stamp;
            if(cells[i]+cells[mate]==6)ycount++;else if(cells[i]+cells[mate]==3)orange++;else red++;
        }
        return 10000*ycount+orange*100+red;
    }
    static double[,] prob=new double[3,9];
    static byte[,,,] sample=new byte[3,3,15,4096];
    static byte[,] sameSample=new byte[7,4096];
    static void Init(){
        rng=new Random(9081);
        for(int i=1;i<=8;i++){
            prob[0,i]=.1853;
            prob[1,i]=.1853;
            prob[2,i]=1-Math.Pow(1-.086,i);
        }
        string[] one={"","OW","WOW","WWW/.O.","WWW/WO.","WWW/WOW","WWW/WOW/.W.","WWW/WOW/W.W"};
        string[] two={"","","WO/OW","WOW/OW.","WOW/OWW","WWW/O.O/W.W","WWW/O.O/WWW","WWWW/O.O./WWW.","WWWW/O.O./WWWW","WWWWW/.O.O./WWWW.","WWWWW/.O.O./WWWWW","WWWWW/WO.O./WWWWW","WWWWW/WO.OW/WWWWW","WWW..WWW/WOW..WOW/W.W..W.W","WWW..WWW/WOW..WOW/W.W..W.W"};
        two[13]="WWW..WWW/WOW..WOW/W.W...W.";
        for(int g=1;g<=2;g++){
            var list=g==1?one:two;
            for(int w=g;w<list.Length;w++){
                var plot=new Plot(list[w]);
                if(list[w].Count(v=>v=='W')!=w)throw new Exception(list[w]);
                for(int m=0;m<3;m++)for(int k=0;k<4096;k++)sample[m,g,w,k]=(byte)(plot.Day(m)/100);
            }
        }
        for(int g=2;g<=6;g++){
            var p=new Plot(new[]{"","","WW","WW/W","WW/WW","WW/WW/W","WW/WW/WW"}[g],true);
            for(int k=0;k<4096;k++)sameSample[g,k]=(byte)p.Day(0);
        }
    }
    static int Breed(int x,int y,int m){
        int a=Math.Min(x,y),b=Math.Max(x,y);
        if(a==0)return 0;
        b=Math.Min(b,7*a);
        int total=0;
        while(a>0){
            int g=a==1?1:2;
            int n=(b*g+a/2)/a;
            total+=sample[m,g,n,rng.Next(4096)];
            b-=n;a-=g;
        }
        return total;
    }
    const double q=14.0/52;
    static int Resolve(int n,int cap,ref int first,ref int second){
        int made=0;
        for(int j=0;j<n;j++){
            double v=rng.NextDouble();
            if(v<q && made<cap)made++;
            else if(v<(made>=cap?.5:(1+q)/2))first++;
            else second++;
        }
        return made;
    }
    static int Take(int available,int baseCount,double ratio){
        return Math.Min(available,(int)(baseCount*ratio+.5));
    }
    static int Sim(bool ma,int low,int upper,int side,int m,double[] policy){
        int w=ma?30:49,l=ma?12:25,h=ma?3:2,b=0,y=ma?8:15,score=0;
        for(int left=16;left>0;left--){
            int cross=0,self=0;
            if(left<16){
                int phase=left>=11?0:left>=6?4:8;
                double top=left==1?7:policy[phase];
                double mid=left<=2?7:policy[phase+1];
                double flex=policy[phase+2];
                int frees=w;
                if(ma){
                    int u=Take(y,b,top);
                    int partners=Take(b,u,policy[phase+3]);
                    cross=Breed(u,partners,0);
                    for(int rest=b-partners;rest>=2;){
                        int group=Math.Min(6,rest);
                        self+=sameSample[group,rng.Next(4096)];
                        rest-=group;
                    }
                    int z=Take(frees,h,mid);
                    upper=left>=2?Breed(z,h,m):0;
                    int spare=left>=3?Take(l,y-u,flex):0;
                    side=Breed(spare,y-u,0);
                    low=left>=3?Breed(frees-z,l-spare,0):0;
                } else {
                    int z=Take(frees,b,top);
                    cross=Breed(z,b,m);
                    frees-=z;
                    int hwhite=Take(frees,h,mid);
                    upper=left>=2?Breed(hwhite,h,m):0;
                    frees-=hwhite;
                    int spare=left>=4?Take(frees,y,flex):0;
                    side=Breed(spare,y,m);
                    low=left>=3?Breed(frees-spare,l,m):0;
                }
            }
            int gold=ma?Resolve(cross,6,ref y,ref b):Resolve(cross,6,ref w,ref b);
            gold+=Resolve(self,6-gold,ref b,ref b);
            score+=Math.Min(5,left)*gold;
            b+=Resolve(upper,8,ref w,ref h);
            int add=Resolve(low,10,ref w,ref l);
            h+=add;
            if(ma)Resolve(side,10-add,ref y,ref l);
            else Resolve(side,10-add,ref w,ref y);
        }
        return score;
    }
    static double[] Old(bool ma){
        return Enumerable.Range(0,3).SelectMany(i=>ma?new double[]{7,3,0,2}:new double[]{2,2,0,0}).ToArray();
    }
    static double[] Tune(bool ma){
        double[] center=Old(ma);
        double[] deviations={2,2,.55,1.3,2,2,.55,1.3,2,2,.55,1.3};
        var generator=new Random(ma?333:345);
        for(int round=0;round<8;round++){
            double[][] pop=new double[72][];
            double[] scores=new double[pop.Length];
            for(int i=0;i<pop.Length;i++){
                pop[i]=(double[])center.Clone();
                for(int j=0;j<12&&i>0;j++){
                    double delta=Math.Sqrt(-2*Math.Log(1-generator.NextDouble()))*Math.Cos(6.2831853*generator.NextDouble());
                    double max=j%4==2?1.5:j%4==3?5:7;
                    pop[i][j]=Math.Clamp(center[j]+deviations[j]*delta,j%4==2?0:.2,max);
                }
            }
            System.Threading.Tasks.Parallel.For(0,pop.Length,new System.Threading.Tasks.ParallelOptions{MaxDegreeOfParallelism=8},i=>{
                rng=new Random(1234+round*100+i);
                for(int t=0;t<800;t++){
                    int m=t%3==0?1:2;
                    int a=ma?5+rng.Next(2):13;
                    int high=ma?(m==1?3:rng.Next(1,4)):1;
                    scores[i]+=Sim(ma,a,high,ma?1:2,m,pop[i]);
                }
            });
            var elite=Enumerable.Range(0,pop.Length).OrderByDescending(i=>scores[i]).Take(12).ToArray();
            for(int j=0;j<12;j++){
                center[j]=elite.Average(i=>pop[i][j]);
                deviations[j]=Math.Max(j%4==2?.035:.12,Math.Sqrt(elite.Average(i=>Math.Pow(pop[i][j]-center[j],2)))*.96);
            }
        }
        return center;
    }
    public static void Train(){
        Init();
        foreach(bool ma in new[]{false}){
            var p=Tune(ma);
            Console.WriteLine(String.Join(" ",p.Select(v=>v.ToString("F2"))));
            File.WriteAllLines(ma?"work/maFix.policy":"work/ice14.policy",p.Select(v=>v.ToString()));
        }
    }
}


