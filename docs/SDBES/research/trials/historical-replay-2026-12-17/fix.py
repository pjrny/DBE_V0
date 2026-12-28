import pathlib,subprocess,os,shutil,json,hashlib,concurrent.futures,time,psutil
R=pathlib.Path(__file__).parent; O=R/'original'; W=R/'replay'; sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest(); env=dict(os.environ,OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1');
def trial(i):
 rid=f'DBE-SHADOW-{i:03}'; src=O/rid; dst=W/rid; shutil.copytree(src,dst,dirs_exist_ok=True); (dst/'manifest.json').unlink(missing_ok=True); m=json.loads((src/'manifest.json').read_text()); rec={'trial':rid,'replay_id':rid+'-REPLAY-20261217','original_zip_sha256':sha(pathlib.Path('/mnt/data')/(rid+'.zip')),'original_manifest_sha256':sha(src/'manifest.json'),'original_hashes_verified':len(m['artifact_hashes']),'steps':[],'comparisons':{}}; budget={}
 def run(args,c='A',cwd=dst):
  rem=60-budget.get(c,0); start=time.monotonic(); output=cwd/'run-tmp.log'; cpu=0; killed=False
  with output.open('w') as f:
   p=subprocess.Popen(['bash','-c','ulimit -t 60; exec "$@"','replay', '/usr/bin/time','-f','CPU %U %S']+args,cwd=cwd,env=env,stdout=f,stderr=subprocess.STDOUT)
   while p.poll() is None:
    try:
     children=psutil.Process(p.pid).children(recursive=True); cpu=sum(sum((t.user,t.system)) for x in children if (t:=x.cpu_times()))
    except (psutil.NoSuchProcess,psutil.AccessDenied):pass
    if cpu>=rem-0.2 or time.monotonic()-start>90:
     for x in children:
      try:x.kill()
      except psutil.NoSuchProcess:pass
     p.kill();killed=True
    time.sleep(.05)
   p.wait()
  log=output.read_text();output.unlink(); import re
  match=re.search(r'^CPU ([0-9.]+) ([0-9.]+)$',log,re.M);cpu=sum(map(float,match.groups())) if match else cpu;budget[c]=budget.get(c,0)+cpu;rec['steps'].append({'command':args,'candidate':c,'cpu_s':cpu,'wall_s':round(time.monotonic()-start,3),'exit':p.returncode,'killed':killed,'log':log[-2000:]});return p.returncode==0
 if i in (9,10):
  run(['python','freeze.py']);rec['frozen_input_matches']=sha(dst/'inputs.json')==sha(src/'inputs.json')
 parts='AB' if i in (4,6,7) else 'A'
 def sem(x):
  if isinstance(x,list):return [sem(v) for v in x]
  if not isinstance(x,dict):return x
  def keep(k):
   if i==4:return not any(s in k.lower() for s in ('cpu','wall','rss','timing','seconds'))
   if i==5:return not any(s in k for s in ('cpu','wall','rss'))
   if i==6:return 'cpu' not in k and k not in ('wall_seconds','peak_rss_kib')
   if i==7:return k not in {'timings','median_total_cpu','median_total_wall','inner_cpu','process_cpu_before_serialization','wall_before_serialization','peak_rss_kib'}
   if i==8:return not(k.endswith('_cpu_ns') or k in ['cpu_s','peak_rss_kib'])
   if i==9:return k!='times'
   return k not in {'compile_cpu','numpy_compile_cpu','cpu','process_cpu_excluding_imports_and_final_write','peak_rss_kib'}
  return {k:sem(v) for k,v in x.items() if keep(k) and k!='platform'}
 def norm(p):
  d=json.loads(p.read_text());return sem({'input_sha256':d['input_sha256'],'records':d['records']}) if i==9 else sem(d)
 for c in parts:
  out=dst/(c+'.replay.json');out.unlink(missing_ok=True); ok=run(['python',f'shadow{i:03}.py']+([c] if i in (4,6,7) else [])+[out.name],c)
  rec['comparisons'][c]={'executed':ok,'original_vs_new_equal':ok and out.exists() and norm(src/(c+'.json'))==norm(out),'fresh_sha256':sha(out) if out.exists() else None}
 if i==4:run(['python','check_opb.py','A.replay.json','opb_audit.json'])
 if i==7:
  out=dst/'precision36/A.replay.json';out.unlink(missing_ok=True);ok=run(['python','shadow007.py','A',out.name],'A',out.parent);rec['comparisons']['precision36/A']={'executed':ok,'original_vs_new_equal':ok and out.exists() and norm(src/'precision36/A.json')==norm(out)}
 if i in (6,7,9,10) and all(x['executed'] for x in rec['comparisons'].values()):run(['python','verify.py'])
 if i==8:rec['review_note']='review.py requires missing 002/003; archived review preserved; semantic comparison performed'
 if i==10:run(['python','continuity_check.py'])
 rec['cpu_by_candidate']=budget;rec['all_commands_pass']=all(s['exit']==0 for s in rec['steps']);(dst/'replay_receipt.json').write_text(json.dumps(rec,indent=2)+'\n');return rec
with concurrent.futures.ThreadPoolExecutor(max_workers=7) as ex:
 a=list(ex.map(trial,range(4,11)))
(R/'batch_receipts.json').write_text(json.dumps(a,indent=2)+'\n')
for r in a:print(r['trial'],r['comparisons'],r['cpu_by_candidate'],[(s['command'],s['log'][-300:]) for s in r['steps'] if s['exit']])
