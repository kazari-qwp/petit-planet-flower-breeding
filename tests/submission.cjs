const assert=require('node:assert/strict');
const vm=require('node:vm');
const html=require('node:fs').readFileSync('editor/flower-research-record.html','utf8');
assert.doesNotMatch(html,/chatgpt\.site|login\/oauth|callback\.html|id="send"|用 GitHub 登录并提交/);
const js=html.split('<script>')[1].split('</script>')[0];
for(const long of [true,false]){
 const doc={date:'2026-12-23',source:'ext-example',uid:'123456789',notes:long?'长'.repeat(1000):''};
 let dest,selected=false;
 const el={json:{value:JSON.stringify(doc),select(){selected=true},closest:()=>({})},feedback:{replaceChildren(){}},sampling:{value:'已事先选定'},collection:{value:'访问其他星球记录'},backup:{}};
 const ctx={URL,URLSearchParams,window:{open:url=>dest=new URL(url)},document:{createElement:()=>({})},photos:[{}],byId:id=>el[id]};
 vm.runInNewContext(js.slice(js.indexOf("const report=byId('feedback')")),ctx);
 el.backup.onclick();
 assert.equal(dest.origin+dest.pathname,'https://github.com/kazari-qwp/petit-planet-flower-breeding/issues/new');
 for(const [key,value] of Object.entries({template:'observation.yml',sampling:el.sampling.value,collection:el.collection.value,source:doc.source,uid:doc.uid,day:doc.date,result:long?null:el.json.value}))
   assert.equal(dest.searchParams.get(key),value);
 assert.equal(selected,long);
}
