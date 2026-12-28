import json,hashlib,pathlib
p=pathlib.Path(__file__).parent
m=json.loads((p/'manifest.json').read_text())
for name,v in m['artifact_hashes'].items():
 b=(p/name).read_bytes();assert len(b)==v['bytes'] and hashlib.sha256(b).hexdigest()==v['sha256'],name
def semantic(x):
 if isinstance(x,dict):return {k:semantic(v) for k,v in x.items() if not any(s in k for s in ('cpu','wall','rss'))}
 if isinstance(x,list):return list(map(semantic,x))
 return x
assert semantic(json.loads((p/'A.json').read_text()))==semantic(json.loads((p/'A.replay.json').read_text()))
print('Artifact hashes and stored semantic replay verified')
