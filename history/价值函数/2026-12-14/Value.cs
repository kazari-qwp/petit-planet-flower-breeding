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
            for(int j=0;j<row.Length;j++) cells[start+j]=".WORY".IndexOf(row[j]);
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
    static byte[,,] sameSample=new byte[3,7,4096];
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
            for(int m=1;m<=2;m++)for(int k=0;k<4096;k++)sameSample[m,g,k]=(byte)p.Day(m);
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

    static readonly System.Threading.Tasks.ParallelOptions opts=new System.Threading.Tasks.ParallelOptions{MaxDegreeOfParallelism=8};
    // w white, l orange/purple, y red/yellow, h cream/blush, b light blue/peach
    static int Step(bool ma,int[] s,int m,int action=-1){
        int w=s[0],l=s[1],y=s[2],h=s[3],b=s[4];
        int spare=0,low=0,mid=0,side=0,top=0,self=0;
        double r=action<0?2.8:new double[]{1,2.8,5,2.8,2.8}[action];
        double f=action<0||action<3?(ma?.5:.2):action==3?0:(ma?1:.65);
        if(ma){
            int u=Math.Min(y,4*b),k=Math.Min(b,2*u);
            top=Breed(u,k,m);
            for(int j=b-k;j>1;){int n=Math.Min(j,6);self+=sameSample[m,n,rng.Next(4096)];j-=n;}
            int a=Take(w,h,r);mid=Breed(a,h,m);
            spare=Math.Min(l/2,Take(l,y-u,f));side=Breed(spare,y-u,m);
            low=Breed(w-a,l-spare,m);
        }else{
            int z=Math.Min(w,3*b);
            if(b>0)z=Math.Min(z,Math.Max(b,(int)Math.Round(w*(double)b/(b+h*.7+l*.25))));
            top=Breed(z,b,m);int free=w-z;
            int a=Take(free,h,r);mid=Breed(a,h,m);free-=a;
            spare=Math.Min(free/3,Take(free,y,f));side=Breed(spare,y,m);
            low=Breed(free-spare,l,m);
        }
        int gold=Resolve(top,6,ref s[ma?2:0],ref s[4]);
        gold+=Resolve(self,6-gold,ref s[4],ref s[4]);
        s[4]+=Resolve(mid,8,ref s[0],ref s[3]);
        int made=Resolve(low,10,ref s[0],ref s[1]);s[3]+=made;
        Resolve(side,10-made,ref s[ma?2:0],ref s[ma?1:2]);
        return 5*(6-gold);
    }
    static int Loss(bool ma,int[] init,int m,int goal=1,int action=-1){
        var s=(int[])init.Clone();int loss=0;
        for(int i=0;i<500;i++){
            if(ma?s[4]>=240*goal:Math.Min(s[0],s[4])>=150*goal)return loss;
            loss+=Step(ma,s,m,i==0?action:-1);
        }
        throw new Exception("not converged");
    }
    static int[] State(Random r,bool tail=false){
        int Next(int max)=> (int)(max*Math.Pow(r.NextDouble(),2));
        return new[]{10+Next(tail?151:81),3+Next(tail?61:36),Next(41),Next(tail?56:24),Next(tail?85:20)};
    }
    static double Roll(bool ma,int[] s,int reps,int action=-1,int goal=1){
        double a=0,b=0;
        for(int i=0;i<reps;i++){a+=Loss(ma,s,1,goal,action);b+=Loss(ma,s,2,goal,action);}
        return (.3214*a+.6786*b)/reps;
    }
    public static void Data(int n,int reps){
        Init();
        var lines=new string[2*n];
        System.Threading.Tasks.Parallel.For(0,lines.Length,opts,i=>{
            rng=new Random(233562+i);bool ma=i>=n;
            int[] s=State(rng,i%5==0);
            double v=0,u=0;for(int t=0;t<reps;t++){v+=Loss(ma,s,1);u+=Loss(ma,s,2);}
            lines[i]=(ma?"ma":"ice")+" "+string.Join(" ",s)+" "+v/reps+" "+u/reps;
        });
        File.WriteAllLines("sample.txt",lines);
    }

