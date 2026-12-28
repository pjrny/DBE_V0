import pathlib,json,hashlib
root=pathlib.Path(__file__).resolve().parent
exclude={'timings','median_total_cpu','median_total_wall','inner_cpu','process_cpu_before_serialization','wall_before_serialization','peak_rss_kib'}
def sem(x):
    if isinstance(x,dict):return {k:sem(v) for k,v in x.items() if k not in exclude}
    if isinstance(x,list):return [sem(v) for v in x]
    return x
for rel in ['A','B','precision36/A']:
    a=json.loads((root/(rel+'.json')).read_text()); b=json.loads((root/(rel+'.replay.json')).read_text());assert sem(a)==sem(b),rel
    print('semantic replay matched',rel)
if (root/'manifest.json').exists():
    m=json.loads((root/'manifest.json').read_text());
    for rel,v in m['artifact_hashes'].items():
        p=root/rel; assert p.stat().st_size==v['bytes'] and hashlib.sha256(p.read_bytes()).hexdigest()==v['sha256'],rel
    print('manifest artifact hashes verified',len(m['artifact_hashes']))
