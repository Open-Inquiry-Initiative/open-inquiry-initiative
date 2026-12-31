const fs=require('fs'),os=require('os'),z=require('zlib'),assert=require('assert/strict'),crypto=require('crypto'),{createInterface}=require('readline')
function guard(){assert(os.freemem()>os.totalmem()*.30,'memory gate')}
let hash=crypto.createHash('sha256'),tar=fs.openSync('graph.tar','r'),index={},b=Buffer.alloc(512)
for(let pos=0;fs.readSync(tar,b,0,512,pos)===512;){
 let name=b.toString('utf8',0,100).split('\0')[0],size=parseInt(b.toString('ascii',124,136),8)
 if(!name)break
 assert(Number.isSafeInteger(size)&&size>=0)
 index[name.split('/').pop()]=[pos+512,pos+511+size]
 pos+=512+Math.ceil(size/512)*512
}
function stream(k){let [start,end]=index[k+'.zst'];return fs.createReadStream('graph.tar',{start,end}).pipe(z.createZstdDecompress())}
async function lines(k,fn){let i=0;for await(let l of createInterface({input:stream(k)})){if(!(i%50000))guard();fn(l,i++)}return i}
let save=(n,x)=>fs.writeFileSync(n,x+'\n'),sort=s=>[...s].sort(),diff=(a,b)=>sort(a).filter(x=>!b.has(x)),inter=(a,b)=>sort(a).filter(x=>b.has(x))
function sets(a,b){return {left:a.size,right:b.size,intersection:inter(a,b),union:sort(new Set([...a,...b])),leftOnly:diff(a,b),rightOnly:diff(b,a),symmetricDifference:[...diff(a,b),...diff(b,a)].sort()}}
async function run(){
guard();for await(let c of fs.createReadStream('graph.tar'))hash.update(c)
assert.equal(hash.digest('hex'),'564bc1dae8526eff15cf2af63336f0d175245f4923b937a9504a7ca6af735431')
assert.equal(crypto.createHash('sha256').update(fs.readFileSync('rh_slice_stats.json.data')).digest('hex'),'18282d9ad33b8d22874b79ca677ce76fce65773a871d0fb3e40db04b6100eca4')
let stats=JSON.parse(fs.readFileSync('rh_slice_stats.json.data'))
let root=-1,N=await lines('dn.tsv',(l,i)=>{if(l.split('\t').slice(1).includes('GaussianFoundations.Main.riemann'))root=i})
assert(root>=0);assert.equal(N,2314919)
let off=Buffer.alloc(8*(N+1)),p=0
for await(let c of stream('off.bin')){c.copy(off,p);p+=c.length}assert.equal(p,off.length)
let o=i=>Number(off.readBigUInt64LE(i*8)),edge=Buffer.allocUnsafe((assert.equal(o(N),179314745),o(N)*4))
p=0;for await(let c of stream('edges.bin')){guard();c.copy(edge,p);p+=c.length}assert.equal(p,edge.length)
let q=[root],seen=new Uint8Array(N);seen[root]=1
for(let i=0;i<q.length;i++){if(!(i%4096))guard();for(let j=o(q[i]),end=o(q[i]+1);j<end;j++){let v=edge.readUInt32LE(j*4);assert(v<N);if(!seen[v]){seen[v]=1;q.push(v)}}}
edge=null;global.gc?.()
let rows=[],want=new Map()
await lines('dn.tsv',(l,i)=>{if(!seen[i])return
let [kind,n,...aliases]=l.split('\t'),m=n.match(/^_private\.(.*?)\.0\./)
rows.push({i,kind,n,aliases,m:m?.[1]})
if(!m)for(let a=n;a;a=a.includes('.')?a.slice(0,a.lastIndexOf('.')):'')want.set(a,'')})
await lines('sources.tsv',l=>{let [n,f]=l.split('\t');if(want.has(n))want.set(n,f)})
let top=new Set('AbcConjecture AbelianVarieties AlgebraicGeometry AnabelianGeometry ArtinConjecture AutomorphicForms ForMathlib Functoriality GaussianModel Motives PCurvature PadicHodgeTheory Reciprocity Results ZilberPink'.split(' '))
let project=[],names=new Set(),modules=new Set(),primary=new Set(),counts={}
for(let r of rows){
 let f=r.m?r.m.replaceAll('.','/')+'.lean':''
 for(let a=r.n;!f&&a;a=a.includes('.')?a.slice(0,a.lastIndexOf('.')):'')f=want.get(a)
 if(!f||!top.has(f.split('/')[0]))continue
 let mod=f.replace(/\.lean$/,'').replaceAll('/','.')
 modules.add(mod);primary.add(r.n);[r.n,...r.aliases].forEach(n=>names.add(n))
 counts[mod]=(counts[mod]||0)+1+r.aliases.length
 project.push([r.i,r.kind,f,r.n,...r.aliases].join('\t'))
}
let sample=new Map()
function visit(v){if(!v||typeof v!=='object')return;if(v.name&&v.module&&stats.all_kernel_referenced_gln_modules.includes(v.module))sample.set(v.name,v.module);for(let x of Object.values(v))visit(x)}visit(stats)
let right=new Set(stats.all_kernel_referenced_gln_modules),s=new Set(sample.keys())
let all=new Set(rows.flatMap(r=>[r.n,...r.aliases])),allPrimary=new Set(rows.map(r=>r.n))
let moduleMap=new Map(project.flatMap(l=>{let [,k,f,...ns]=l.split('\t');return ns.map(n=>[n,f.slice(0,-5).replaceAll('/','.')])}))
let normalized=n=>n.replace(/^_root_\./,'')
let norm=new Set(sort(names).map(normalized)),normSample=new Set(sort(s).map(normalized))
let sampleDelta=sets(norm,normSample)
save('sample-delta.json',JSON.stringify(sampleDelta))
let byKind={}
for(let l of project){let [,k,f,n,...others]=l.split('\t'),v=byKind[k]??={groups:0,aliases:0};v.groups++;v.aliases+=others.length}
let sampleClasses=sort(s).map(n=>[n,sample.get(n),moduleMap.get(n)||'-',primary.has(n)?'primary':names.has(n)?'alias':allPrimary.has(n)?'unassigned primary':all.has(n)?'unassigned alias':'unseen'].join('\t'))
save('classification.tsv',sampleClasses.join('\n'))
let result={allExpanded:all.size,byKind,sampleInAll:inter(s,all).length,sampleUnseen:diff(s,all),mismatchedAssigned:sort(s).filter(n=>moduleMap.has(n)&&moduleMap.get(n)!==sample.get(n)),root,reachableGroups:q.length,projectGroups:project.length,expanded:names.size,modules:sets(modules,right),sampleOnly:{published:s.size,primaryMatches:inter(s,primary).length,expandedMatches:inter(s,names).length,missing:diff(s,names)},fullDeclarationComparison:null}
save('groups.tsv',project.join('\n'));save('names.txt',sort(norm).join('\n'));save('sample.tsv',sort(sample.keys()).map(n=>n+'\t'+sample.get(n)).join('\n'));save('delta.json',JSON.stringify(result,null,2));save('counts.json',JSON.stringify(counts))
console.log(q.length,project.length,names.size,modules.size,right.size,result.modules.symmetricDifference,result.sampleOnly.published,result.sampleOnly.expandedMatches)
}
run().catch(e=>{console.error(e);process.exitCode=1})
