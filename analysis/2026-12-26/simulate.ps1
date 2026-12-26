$src=Get-Content "$PSScriptRoot/../2026-12-25/PairTest.cs" -Raw
$extra=@"
 public static void Study(string dir){
 var lines=File.ReadAllLines(dir+"/sample.in");
 var result=new string[lines.Length*2];
 System.Threading.Tasks.Parallel.For(0,result.Length,new System.Threading.Tasks.ParallelOptions{MaxDegreeOfParallelism=8},z=>{
 int mode=z%2;
 double p=mode==0?.07423270172:.52724746321;
 var r=new Random(301211+z*7919);
 var t=lines[z/2].Split(' ');var field=new PairTest(t[3],t[2],p);
 var h=new int[1+field.order.Length/2];
 for(int i=0;i<240000;i++)h[field.Run(r,mode,p,10000)]++;
 result[z]=string.Join(" ",h);
 });
 File.WriteAllLines(dir+"/hist.txt",result);
 }
}
"@
Add-Type -TypeDefinition ($src.Substring(0,$src.IndexOf(' public static void Fit'))+$extra) -CompilerOptions /optimize
[PairTest]::Study($PSScriptRoot)
