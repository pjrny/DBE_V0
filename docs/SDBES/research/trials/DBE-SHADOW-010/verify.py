import json, pathlib, hashlib, zipfile
P=pathlib.Path(__file__).resolve().parent

def semantic(x):
 if isinstance(x,dict):return {k:semantic(v) for k,v in x.items() if k not in {'compile_cpu','numpy_compile_cpu','cpu','process_cpu_excluding_imports_and_final_write','peak_rss_kib'}}
 if isinstance(x,list):return [semantic(v) for v in x]
 return x

def main():
 a=json.loads((P/'A.json').read_text()); b=json.loads((P/'A.replay.json').read_text()); assert semantic(a)==semantic(b)
 assert hashlib.sha256((P/'inputs.json').read_bytes()).hexdigest()==a['input_sha256']
 rows=[]
 for f in a['families']:
  for q in f['queries']:
   o=q['results']['oracle']
   for method,r in q['results'].items():
    assert (r['optimum'],r['winners'])==(o['optimum'],o['winners'])
    assert r.get('feasible_count',o['feasible_count'])==o['feasible_count']
  rows.append({'family':f['id'],'queries':len(f['queries']),'optimal_portfolios':sum(len(q['results']['oracle']['winners']) for q in f['queries']),'structural_assignments':f['structural_assignments'],'local_width':f['diagrams']['local']['width'],'split_width':f['diagrams']['split']['width'],'local_nodes':f['diagrams']['local']['nodes'],'split_nodes':f['diagrams']['split']['nodes'],'local_serialized_bytes':f['diagrams']['local']['serialized_bytes'],'split_serialized_bytes':f['diagrams']['split']['serialized_bytes'],'numpy_table_bytes':f['numpy_table_bytes'],'dp_states_local':sum(q['results']['local']['dp_states'] for q in f['queries']),'dp_states_split':sum(q['results']['split']['dp_states'] for q in f['queries']),'native_calls':sum(q['results']['native']['calls'] for q in f['queries'])})
 d={'semantic_replay_passed':True,'oracle_agreement':True,'families':rows,'timing_resolution_caveat':'process CPU clock yielded zeros for short sections; do not infer stable speedup'}
 (P/'verification.json').write_text(json.dumps(d,indent=2)+'\n')
 if (P/'manifest.json').exists():
  m=json.loads((P/'manifest.json').read_text())
  for name,r in m['artifact_hashes'].items():assert hashlib.sha256((P/name).read_bytes()).hexdigest()==r['sha256'],name
 print(json.dumps(d,indent=2))
if __name__=='__main__':main()
