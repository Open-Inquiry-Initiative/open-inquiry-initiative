function run(){
const rows=[];
for(const domain of ["rf","imaging","mechanical"]){
for(let i=1;i<=20;i++){
const truth=i*3-17, bias=2+(i%5), valid=i%4!==0;
const observed=truth+bias;
const baseline=observed;
const assisted=valid?observed-bias:observed;
rows.push({domain,valid,truth,baseline,assisted});
}}
const summarize=rs=>({n:rs.length,baselineMAE:rs.reduce((s,r)=>s+Math.abs(r.baseline-r.truth),0)/rs.length,assistedMAE:rs.reduce((s,r)=>s+Math.abs(r.assisted-r.truth),0)/rs.length});
return {all:summarize(rows),applicable:summarize(rows.filter(r=>r.valid)),inapplicable:summarize(rows.filter(r=>!r.valid))};
}
console.log(JSON.stringify(run(),null,2));
