import hashlib
import json


def fingerprint(artifact):
    return hashlib.sha256(json.dumps(artifact, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()).hexdigest()


def eligible(node, graph, approved, revoked):
    visiting, done = set(), set()
    def visit(n):
        if n in visiting or n in revoked or n not in graph:
            return False
        if n in done:
            return True
        a = graph[n]
        if a.get('id') != n or a.get('class') != 'verified' or a.get('risk') != 'low':
            return False
        parents = a.get('parents')
        if not isinstance(parents, list) or not all(isinstance(p, str) for p in parents):
            return False
        if approved.get(n) != fingerprint(a):
            return False
        visiting.add(n)
        ok = all(visit(p) for p in parents)
        visiting.remove(n)
        if ok:
            done.add(n)
        return ok
    return visit(node)
