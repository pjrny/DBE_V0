import json, hashlib, zipfile, sys
from pathlib import Path
root=Path(__file__).resolve().parent
sha=lambda b:hashlib.sha256(b).hexdigest()
a,b=(json.loads((root/p).read_text()) for p in ('A.json','A.replay.json'))
def semantic(d):
    return {'input_sha256':d['input_sha256'],'records':[{k:v for k,v in r.items() if k!='times'} for r in d['records']]}
assert semantic(a)==semantic(b)
assert a['input_sha256']==sha((root/'inputs.json').read_bytes())
prior=[]
for i in range(2,9):
    rid=f'DBE-SHADOW-{i:03d}'; archive=root.parent/(rid+'.zip'); folder=root.parent/rid
    record={'trial_id':rid,'available':archive.exists()}
    if archive.exists():
        with zipfile.ZipFile(archive) as z:
            names=z.namelist(); m=next(n for n in names if n.endswith('/manifest.json') or n=='manifest.json'); prefix=m[:-len('manifest.json')]; raw=z.read(m); manifest=json.loads(raw); checks={}
            for path,expected in manifest.get('artifact_hashes',{}).items():
                expected=expected['sha256'] if isinstance(expected,dict) else expected
                try: checks[path]=sha(z.read(prefix+path))==expected
                except KeyError: checks[path]=False
            record.update(manifest_sha256=sha(raw),manifest_copy_matches=(folder/'manifest.json').exists() and sha((folder/'manifest.json').read_bytes())==sha(raw),artifact_checks=checks,passed=sum(checks.values()),total=len(checks),archive_sha256=sha(archive.read_bytes()))
    prior.append(record)
report={'semantic_replay_passed':True,'prior':prior,'passed':sum(x.get('passed',0) for x in prior),'total':sum(x.get('total',0) for x in prior)}
if len(sys.argv)>1 and sys.argv[1]=='--write': (root/'continuity.json').write_text(json.dumps(report,indent=2)+'\n')
else: print(json.dumps({'semantic_replay_passed':True,'prior':[{k:v for k,v in r.items() if k!='artifact_checks'} for r in prior],'passed':report['passed'],'total':report['total']},indent=2))
if (root/'manifest.json').exists():
    manifest=json.loads((root/'manifest.json').read_text()); assert all(sha((root/p).read_bytes())==h['sha256'] for p,h in manifest['artifact_hashes'].items()); print('current artifact hashes passed')
