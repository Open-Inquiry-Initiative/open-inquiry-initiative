const methods=[
  {
    "id": "rf",
    "domain": "rf",
    "tags": [
      "inverse",
      "noise"
    ],
    "source": "synthetic:rf",
    "limits": "linear model"
  },
  {
    "id": "imaging",
    "domain": "imaging",
    "tags": [
      "inverse",
      "noise"
    ],
    "source": "synthetic:imaging",
    "limits": "linear model"
  },
  {
    "id": "software",
    "domain": "software",
    "tags": [
      "regression",
      "version"
    ],
    "source": "synthetic:software",
    "limits": "deterministic tests"
  },
  {
    "id": "materials",
    "domain": "materials",
    "tags": [
      "regression",
      "version"
    ],
    "source": "synthetic:materials",
    "limits": "deterministic tests"
  }
];
const queries=[
  {
    "domain": "rf",
    "tags": [
      "inverse",
      "noise"
    ],
    "target": "imaging"
  },
  {
    "domain": "imaging",
    "tags": [
      "inverse",
      "noise"
    ],
    "target": "rf"
  },
  {
    "domain": "software",
    "tags": [
      "regression",
      "version"
    ],
    "target": "materials"
  },
  {
    "domain": "materials",
    "tags": [
      "regression",
      "version"
    ],
    "target": "software"
  }
];
function retrieve(q,cross){return methods.filter(m=>cross?m.domain!==q.domain:m.domain===q.domain).map(m=>({m,score:m.tags.filter(t=>q.tags.includes(t)).length})).sort((a,b)=>b.score-a.score||a.m.id.localeCompare(b.m.id))[0]?.m}
const results=queries.map(q=>({target:q.target,baseline:retrieve(q,false).id,cross:retrieve(q,true).id}));
console.log(JSON.stringify(results,null,2));
