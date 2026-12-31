import asyncio, sqlite3, json, time, hashlib
async def run():
 db=sqlite3.connect(':memory:'); db.execute('create table events(id integer primary key, worker text, state text, payload text)')
 def emit(w,s,p=''):
  db.execute('insert into events(worker,state,payload) values(?,?,?)',(w,s,p)); db.commit()
 async def worker(w,allowed=True,fail=False):
  if not allowed: emit(w,'denied'); return
  emit(w,'running'); await asyncio.sleep(.01)
  if fail: emit(w,'hold'); return
  emit(w,'complete',hashlib.sha256(w.encode()).hexdigest())
 async def dialogue():
  for i in range(10): emit('dialogue','turn',str(i)); await asyncio.sleep(.002)
 t=time.perf_counter(); await asyncio.gather(dialogue(),worker('research'),worker('verify'),worker('storage',fail=True),worker('unauthorized',False))
 rows=db.execute('select worker,state,payload from events order by id').fetchall()
 checks={'CON-001':sum(r[0]=='dialogue' for r in rows)==10 and any(r[0]=='dialogue' for r in rows[2:]),'CON-002':len(rows)==17,'CON-003':any(r[:2]==('research','complete') for r in rows),'CON-004':False,'CON-005':('unauthorized','denied','') in rows,'CON-006':False,'CON-007':('storage','hold','') in rows and any(r[:2]==('verify','complete') for r in rows),'CON-008':False,'CON-009':False,'CON-010':False,'CON-011':False,'CON-012':False}
 print(json.dumps({'checks':{k:('PASS_SYNTHETIC' if v else 'HOLD_UNQUALIFIED') for k,v in checks.items()},'events':rows,'elapsed_seconds':time.perf_counter()-t},indent=2))
asyncio.run(run())
