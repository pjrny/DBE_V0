"""grep with PDF page numbers (pdftotext emits \f between pages). usage: pgrep.py REGEX file_stem [file_stem...] [-c N]"""
import sys,re,glob
args=sys.argv[1:]; ctx=0
if '-c' in args: i=args.index('-c'); ctx=int(args[i+1]); del args[i:i+2]
pat=re.compile(args[0],re.I)
for stem in args[1:]:
    for f in glob.glob('txt/'+stem+'*.txt'):
        pages=open(f,errors='ignore').read().split('\f')
        for pi,p in enumerate(pages,1):
            L=p.splitlines()
            for li,l in enumerate(L):
                if pat.search(l):
                    seg=' / '.join(x.strip() for x in L[max(0,li-ctx):li+ctx+1])
                    print(f"{f[4:40]} p{pi}: {re.sub(r'\s+',' ',seg)[:300]}")
