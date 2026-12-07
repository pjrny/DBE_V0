"""Build corpus index: id, title guess, year, arXiv id, DOI, venue class, domain cluster (keyword scoring)."""
import os, re, json, csv, collections
TXT='txt'; PDF='../research_papers'
CL = {
 'plasma_confinement_transport': ['confinement','transport','turbulen','pedestal','h-mode','gyrokinetic','energy confinement time','scaling law','tokamak','stellarator','ITG','zonal flow'],
 'exhaust_divertor': ['divertor','detachment','scrape-off','SOL','heat flux','psep','P_sep','exhaust','plasma-facing','tungsten wall','radiative'],
 'magnets_HTS': ['HTS','REBCO','superconduct','magnet','quench','toroidal field coil','tesla','critical current'],
 'burn_control_ML': ['reinforcement learning','neural network','machine learning','control','disruption predict','burn control','feedback','model predictive'],
 'alpha_ash_impurities': ['alpha particle','helium ash','ash','impurit','fast ion','energetic particle','dilution','bremsstrahlung','alfv'],
 'pB11_aneutronic': ['p-11B','p11B','proton-boron','boron','aneutronic','pB11','D-3He','helium-3'],
 'direct_conversion': ['direct conversion','direct energy conversion','venetian','traveling wave','thermoelectric','energy conversion efficiency'],
 'QEC_quantum': ['qubit','quantum error','surface code','stabilizer','decoder','logical error','magic state','fault-tolerant','qLDPC','color code'],
 'topology_braids': ['braid','knot','topolog','anyon','helicity','linking number','Majorana'],
 'ICF_laser_driver': ['inertial','laser','hohlraum','implosion','NIF','ignition','target gain','capsule'],
}
rows=[]
for f in sorted(os.listdir(TXT)):
    t=open(os.path.join(TXT,f),errors='ignore').read()
    words=len(t.split()); head=t[:6000]
    lines=[l.strip() for l in head.splitlines() if len(l.strip())>15][:8]
    title=' | '.join(lines[:2])[:200]
    arx=re.search(r'arXiv:\s*(\d{4}\.\d{4,5})(v\d)?',t[:20000]) or re.match(r'(\d{4}\.\d{4,5})',f)
    arxid=arx.group(1) if arx else ''
    doi=re.search(r'(10\.\d{4,9}/[^\s"<>,;]+)',t[:20000]); doi=doi.group(1).rstrip('.)') if doi else ''
    yrs=[int(y) for y in re.findall(r'\b(19[5-9]\d|20[0-2]\d)\b',head)]
    year=max(collections.Counter(yrs).most_common(3))[0] if yrs else ''
    low=t.lower()
    sc={k:sum(low.count(w.lower()) for w in v) for k,v in CL.items()}
    norm={k:v/ max(1,words/1000) for k,v in sc.items()}
    top=sorted(norm.items(),key=lambda x:-x[1])
    cluster=top[0][0] if top[0][1]>2 else 'other'
    second=top[1][0] if top[1][1]>2 else ''
    journal_hint = bool(doi) and not doi.startswith('10.48550')
    venue = 'journal/proceedings (DOI)' if journal_hint else ('bare arXiv' if arxid else 'report/unknown')
    rows.append(dict(id=f[:-4],words=words,title_guess=title,year=year,arxiv=arxid,doi=doi,venue=venue,cluster=cluster,cluster2=second,
                     **{'kw_'+k:round(v,1) for k,v in norm.items()}))
with open('corpus_index.csv','w',newline='') as fh:
    w=csv.DictWriter(fh,fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
c=collections.Counter(r['cluster'] for r in rows); print(c); print(collections.Counter(r['venue'] for r in rows))
