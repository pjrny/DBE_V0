import json,hashlib,sys,zipfile
from pathlib import Path
from fractions import Fraction as F
p=Path(__file__).resolve().parent

def sem(x):
    if isinstance(x,dict):return {k:sem(v) for k,v in x.items() if 'cpu' not in k and k not in ('wall_seconds','peak_rss_kib')}
    if isinstance(x,list):return [sem(v) for v in x]
    return x
for m in 'AB':
    a=json.loads((p/f'{m}.json').read_text());b=json.loads((p/f'{m}.replay.json').read_text());assert sem(a)==sem(b)
    for c in a['cases']:
        if 'results' not in c:continue
        assert all(c['adversarial_rejected'])
        if m=='A':
            ds=[[x['decision'] for x in r['receipt']['outputs']] for k,r in c['results'].items() if k!='native'];assert all(d==ds[0] for d in ds)
        else:
            rs=c['results'];g=rs['primal4']['receipt']['outputs'];d=rs['dual4']['receipt']['outputs'];assert all(F(y['hi'])-F(y['lo'])<F(x['hi'])-F(x['lo']) for x,y in zip(g,d))
manifest=p/'manifest.json'
if manifest.exists():
    j=json.loads(manifest.read_text())
    for name,rec in j['artifact_hashes'].items():
        data=(p/name).read_bytes();assert hashlib.sha256(data).hexdigest()==rec['sha256'] and len(data)==rec['bytes'],name
print('PASS: deterministic semantic replay, decision parity, width comparison and available artifact hashes')
