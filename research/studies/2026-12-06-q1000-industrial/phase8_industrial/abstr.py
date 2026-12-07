import sys,re,glob
for stem in sys.argv[1:]:
    for f in glob.glob('txt/'+stem+'*.txt')[:1]:
        t=open(f,errors='ignore').read()
        t1=re.sub(r'[ \t]+',' ',t)
        m=re.search(r'(?i)abstract',t1)
        s=m.start() if m and m.start()<15000 else 0
        print('=====',f[4:60]); print(re.sub(r'\s+',' ',t1[s:s+1800]))
