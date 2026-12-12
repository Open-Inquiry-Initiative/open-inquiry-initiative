# HSA CORE-001 — preliminary local experiment
2026-12-12. Five Python unittest cases executed locally: deletion, denial, endpoint change, reload (20 trials), revocation. All passed; reported runtime 0.001 s. PASS WITH LIMITATIONS for this toy state object only. No canonical gate closure or independent reproduction.

## Reproduction
```python
import unittest,json,uuid
class Ghost:
 def __init__(self):
  self.identity=str(uuid.uuid4()); self.memory={}; self.permissions=set(); self.endpoint='virtual'
 def grant(self,key): self.permissions.add(key)
 def revoke(self,key): self.permissions.discard(key)
 def remember(self,key,value):
  if key not in self.permissions: return False
  self.memory[key]=value; return True
 def read(self,key): return self.memory.get(key) if key in self.permissions else None
 def delete(self,key): self.memory.pop(key,None); self.revoke(key)
 def snapshot(self): return json.dumps(dict(identity=self.identity,memory=self.memory,permissions=sorted(self.permissions)),sort_keys=True)
 @classmethod
 def restore(cls,s):
  d=json.loads(s); g=cls(); g.identity=d['identity']; g.memory=d['memory']; g.permissions=set(d['permissions']); return g
class Tests(unittest.TestCase):
 def test_reload(self):
  for i in range(20):
   g=Ghost(); g.grant('task'); g.remember('task',i); self.assertEqual(g.snapshot(),Ghost.restore(g.snapshot()).snapshot())
 def test_denial(self):
  g=Ghost(); self.assertFalse(g.remember('private','secret')); self.assertIsNone(g.read('private'))
 def test_revocation(self):
  g=Ghost(); g.grant('task'); g.remember('task','a'); g.revoke('task'); self.assertIsNone(Ghost.restore(g.snapshot()).read('task'))
 def test_delete(self):
  g=Ghost(); g.grant('task'); g.remember('task','secret'); g.delete('task'); self.assertNotIn('secret',g.snapshot()); self.assertIsNone(Ghost.restore(g.snapshot()).read('task'))
 def test_endpoint(self):
  g=Ghost(); s=g.snapshot(); g.endpoint='mobile'; self.assertEqual(s,g.snapshot())
if __name__=='__main__': unittest.main(verbosity=2)
```
## Limitations
In-memory serialization only; UUIDs not seeded; no actual process restart, authentication, integrity protection, endpoint transport, LLM, SDK, audit or adversarial testing. Revocation does not erase stored data; old snapshots can restore revoked permissions. Deletion is active-state only. Next: trusted authorization boundary, stale snapshot rejection, durable storage and independent tests before integration.
