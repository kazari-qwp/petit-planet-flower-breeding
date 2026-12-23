const assert=require('node:assert/strict');
const vm=require('node:vm');
const js=require('node:fs').readFileSync('editor/flower-research-record.html','utf8').split('<script>')[1].split('</script>')[0];
async function check(mode){
 const doc={date:'2026-12-23',source:'ext-example',notes:mode==='long'?'长'.repeat(1000):''};
 let dest,closed=false;
 const popup={location:{replace:url=>dest=new URL(url)},close:()=>closed=true};
 const el={json:{value:JSON.stringify(doc),select(){},closest:()=>({})},feedback:{replaceChildren(t){this.textContent=t}},sampling:{value:'已事先选定'},collection:{value:'访问其他星球记录'},send:{},backup:{}};
 const ctx={URL,URLSearchParams,AbortSignal,clearTimeout,FormData:Map,location:{protocol:'https:'},window:{open:()=>popup},
 document:{createElement:()=>({})},photos:[],submitting:false,byId:id=>el[id],updateExport(){},
 fetch:async url=>{
   assert.ok(url.endsWith('/client'));
   if(mode==='offline')throw Error();
   return {ok:mode==='invalid',json:async()=>({})};
 }};
 vm.runInNewContext(js.slice(js.indexOf("const service=")),ctx);
 await el.send.onclick();
 assert.equal(closed,false);
 assert.equal(dest.origin,'https://github.com');
 assert.equal(dest.searchParams.get('sampling'),el.sampling.value);
 assert.equal(dest.searchParams.get('result'),mode==='long'?null:el.json.value);
 assert.match(el.feedback.textContent,/尚未提交/);
 assert.equal(ctx.submitting,false);
}
(async()=>{for(const mode of ['403','offline','invalid','long'])await check(mode)})().catch(e=>{console.error(e);process.exitCode=1});
