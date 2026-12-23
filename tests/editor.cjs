const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const {execFileSync} = require('node:child_process');
const html=fs.readFileSync('editor/flower-research-record.html','utf8');
const js=html.split('<script>')[1].split('</script>')[0];
new vm.Script(js);
const functions=['landingCounts','selectedDepths','landingNotes','normalizeSource','buildPlot','buildDay','importDay'];
const src=js.slice(0,js.indexOf('let state=fresh()'))+functions.map(name=>{
  const i=js.indexOf('function '+name+'(');
  assert.ok(i>=0);
  return js.slice(i,js.indexOf('\n}',i)+2);
}).join('\n');
const ctx=vm.createContext({Blob});
vm.runInContext(src,ctx);
const {normalizeSource,buildDay,importDay}=ctx;
for(const id of ['1','2','3','4','ext8','ext9','123456789','ext-12345678','ext-uid99'])assert.equal(normalizeSource(id),'');
assert.equal(normalizeSource('Mint72'),'ext-mint72');
const read=file=>JSON.parse(fs.readFileSync(file,'utf8'));
const clone=obj=>JSON.parse(JSON.stringify(obj));
const round=d=>clone(buildDay(importDay(d),d.date,d.source,d.uid));
const sample=read('examples/observation.json');
assert.deepEqual(round(sample),sample);
const posted=read('data/records/2026-12-21/ext-ouyang.json');
const mixed={...posted,plots:[...posted.plots,...sample.plots]};
const results=round(mixed);
const coords=note=>[...note.matchAll(/(新色|复制) ([A-Z])([(),0-9]+)/g)].flatMap(([,kind,col,s])=>s.match(/\(\d+,\d+\)/g).map(pos=>kind+col+pos)).sort();
for(const r of posted.plots[0].results){
  const out=results.plots[0].results.find(x=>x.depth===r.depth);
  assert.equal(coords(r.notes).length,r.children);
  assert.deepEqual(coords(out.notes),coords(r.notes));
  out.notes=r.notes;
}
assert.deepEqual(results,mixed);
const bad=clone(mixed);
bad.plots[1].results=[{depth:1,children:8,new_color:8}];
assert.throws(()=>round(bad),/上限/);
bad.plots[1].id=bad.plots[0].id;
assert.throws(()=>round(bad),/重复/);
const only=clone(sample);delete only.plots[0].blocks;
assert.deepEqual(round(only),only);
const withUid={...sample,uid:'001234567'};
assert.deepEqual(round(withUid),withUid);
assert.equal(normalizeSource('',withUid.uid),'ext-uid-001234567');
assert.throws(()=>round({...withUid,uid:123456789}));
const cases=[round(mixed),only,round(withUid),round({...withUid,source:'ext-uid-001234567'})];
for(const src of ['ext-ccino','ext-ouyang']){
  const incoming=read('data/records/2026-12-22/'+src+'.json');
  const out=round(incoming);
  assert.deepEqual(out.plots[0].blocks,incoming.plots[0].blocks);
  for(const [i,r] of incoming.plots[0].results.entries()){
    assert.equal(coords(r.notes).length,r.children);
    assert.deepEqual(coords(out.plots[0].results[i].notes),coords(r.notes));
  }
  cases.push(out);
}
for(const [family,info] of Object.entries(vm.runInContext('families',ctx))){
 for(const [a,b,c,depth] of info.recipes){
  const d=vm.runInContext('fresh()',ctx);
  d.family=family;d.selected=[info.recipes.findIndex(r=>r[2]===c)];
  d.water='4';d.cells[0]=a;d.cells[1]=b;
  d.results[depth]={children:'1',newColor:'1',notes:''};
  d.landings[2]={depth,kind:'new',color:c};
  d.boundaryMode='walled';
  const doc=clone(buildDay([d],sample.date,sample.source));
  assert.deepEqual(round(doc),doc);cases.push(doc);
 }
}
execFileSync(process.env.PYTHON||'python',['-X','utf8','-c',
 "import sys,json;sys.path.insert(0,'scripts');from validate import validate;[validate(d) for d in json.load(sys.stdin)]"],{input:JSON.stringify(cases)});
console.log(cases.length+' editor exports validated');
require('./submission.cjs');
