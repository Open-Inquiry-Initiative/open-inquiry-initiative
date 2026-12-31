const fs=require('node:fs'),os=require('node:os'),assert=require('node:assert/strict'),crypto=require('node:crypto')
const read=f=>fs.readFileSync(f,'utf8'), hash=f=>crypto.createHash('sha256').update(fs.readFileSync(f)).digest('hex')
const save=(f,x)=>fs.writeFileSync(__dirname+'/'+f,x+'\n')
let free=1
function guard(){free=Math.min(free,os.freemem()/os.totalmem());assert(free>.30,'RAM guard')}
guard()
const check=(c,n)=>c.solution_module==='Results.All' && c.challenge_module==='Challenge' && [...c.permitted_axioms].sort().join()==='Classical.choice,Quot.sound,propext' && new Set(n).size===n.length && JSON.stringify(c.theorem_names)===JSON.stringify(n)
let toy={challenge_module:'Challenge',solution_module:'Results.All',permitted_axioms:['Classical.choice','propext','Quot.sound'],theorem_names:['Results.a']}
assert(check(toy,['Results.a']))
assert(!check(toy,['Results.b']))
assert(!check({...toy,permitted_axioms:[...toy.permitted_axioms,'sorryAx']},['Results.a']))
assert(!check({...toy,theorem_names:['x','x']},['x','x']))
// F2 matrices. A 2x2 invertible input can have singular leading 1x1 block.
let counts=[0,0,0]
for(let i=0;i<16;i++){
 const [a,b,c,d]=[1,2,4,8].map(m=>Number(Boolean(i&m)))
 if((a*d+b*c)%2===0)continue
 counts[0]++;counts[1]+=Number(a===0)
 for(let x of [0,1])for(let y of [0,1]){
 // determinant by three-column expansion, bottom row x,y,1
 assert.equal((a*(d*1+0*y)+b*(c*1+0*x))%2,1);counts[2]++
 }}
assert.deepEqual(counts,[6,2,24])
let times=[],names,lines
for(let i=0;i<10;i++){
 guard();let start=performance.now()
 for(let f of ['challenge_Challenge.lean','git_Challenge.lean','later.lean'])assert.equal(hash(f),'7192667d9446d5714487fb3907e57df3184e74b949f0810ab0477fc7f0b54e1d')
 for(let f of ['challenge_comparator.json','git_comparator.json'])assert.equal(hash(f),'ed38cb3f4b485b1110c11b77529d609d00f75b31283bc1e75ced2452e8e7b18e')
 names=read('challenge_names-Results.txt').trim().split(/\r?\n/)
 assert.equal(names.length,3891);assert.equal(hash('challenge_names-Results.txt'),'ab1e2bb875232cebd893b59fd4dc881fc671071b53e173cfebdc9ead792f9122');names=names.slice(0,3858)
 assert(check(JSON.parse(read('challenge_comparator.json')),names))
 lines=read('challenge_Challenge.lean').split('\n')
 assert.equal(names.length,3858)
 assert(lines[37636].includes('RiemannHypothesis'))
 assert(read('git_Results_Main.lean').split('\n')[136].includes('GaussianFoundations.Main.riemann'))
 assert(read('git_GaussianModel_Foundations_RiemannHypothesisAndCodes.lean').split('\n')[8].includes('_root_.RiemannHypothesis'))
 times.push(+(performance.now()-start).toFixed(2))
}
let heads=names.filter(n=>n.startsWith('Results.'))
assert.equal(heads.length,29)
save('targets.tsv',['kind\tname',...names.map(n=>(heads.includes(n)?'headline':/_proof_\d+$/.test(n)?'generated':'auxiliary')+'\t'+n)].join('\n'))
save('references.tsv',['headline\tline\tqualified tokens (lexical only)',...heads.map(n=>{
 let i=lines.findIndex((l,j)=>j>=37620&&l.startsWith('theorem '+n.slice(8)+' '))
 assert(i>=0,n)
 let s=lines.slice(i).join('\n').split(':= sorry')[0]
 return [n,i+1,[...new Set(s.match(/[\p{L}_][\p{L}\p{N}_₀-₉']*(?:\.[\p{L}_][\p{L}\p{N}_₀-₉']*)+/gu))].join(' ') || '-'].join('\t')
})].join('\n'))
guard()
let result={utc:new Date(),cpu:os.cpus()[0].model,node:process.version,totalBytes:os.totalmem(),minSampleFree:free,peakProcessKiB:process.resourceUsage().maxRSS,ms:times,controls:'1 positive, 3 negative',F2:counts,coverage:names.filter(n=>/AbcConjecture|ZilberPink/i.test(n)),sourceOccurrences:lines.filter(l=>/AbcConjecture|ZilberPink/i.test(l)).length}
console.log(result);save('run.json',JSON.stringify(result,null,2))
