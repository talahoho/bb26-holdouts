#!/usr/bin/env python3
"""analyze.py : correlate FAR proofs with earlier hashlife behaviour (reach), confined set, halt cell, machine structure.  Writes nrun/analysis.txt"""
import os,sys,json,glob,collections,statistics,math
SP='..'
proved={}
for l in open('nrun/proved_all.tsv').read().splitlines()[1:]:
    i,c,s,v=l.split('\t'); proved[c]=(int(i),s)
# S3 hashlife reach per machine = max log10 over rows
reach=collections.defaultdict(float); ext=collections.defaultdict(int)
import gzip
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')
for l in list(gzip.open(D+'/../data/machine_status_389503.tsv.gz','rt'))[1:]:
    p=l.rstrip('\n').split('\t')
    if len(p)>4 and p[4]: reach[p[1]]=float(p[4])
conf=set(l.split()[0] for l in gzip.open(D+'/halter_sweeps/inputs/S2c_input_confined.txt.gz','rt') if l.strip())
allm=[l.split()[0] for l in gzip.open(D+'/../data/holdouts_389503.txt.gz','rt') if l.strip()]
# attempted set = machines FAR has been run on to completion in the most thorough stage covering them
done=set()
for st in ('S1',):
    for f in glob.glob('nrun/%s/out_*.tsv'%st):
        for l in open(f): done.add(l.split('\t')[1])
def hc(c):
    rows=c.split('_'); out=[]
    for si,r in enumerate(rows):
        for sy in range(6):
            if r[3*sy:3*sy+3]=='---': out.append('%s%d'%(chr(65+si),sy))
    return out[0] if len(out)==1 else ','.join(out)
L=[]
L.append('Reach (log10 steps within the earlier hashlife budget, S3 sweep) of FAR-proved machines vs the rest')
bins=[(0,8),(8,9),(9,10),(10,11),(11,12),(12,14),(14,30)]
tot=collections.Counter(); pr=collections.Counter()
for c in allm:
    r=reach.get(c,None)
    if r is None: continue
    for lo,hi in bins:
        if lo<=r<hi: tot[(lo,hi)]+=1; pr[(lo,hi)]+= c in proved; break
for b in bins: L.append('  reach %2d-%2d : machines %7d  FAR-proved %5d  (%.2f%%)'%(b[0],b[1],tot[b],pr[b],100.0*pr[b]/max(tot[b],1)))
L.append('Confined (bounded-width) set: %d machines, FAR-proved %d (%.2f%%); non-confined: %d proved of %d (%.2f%%)'%(len(conf),sum(1 for c in conf if c in proved),100.0*sum(1 for c in conf if c in proved)/len(conf),sum(1 for c in proved if c not in conf),len(allm)-len(conf),100.0*sum(1 for c in proved if c not in conf)/(len(allm)-len(conf))))
cnt=collections.Counter(); ct=collections.Counter()
for c in allm:
    h=hc(c); ct[h]+=1
    if c in proved: cnt[h]+=1
L.append('Halt cell (state+symbol) of proved vs all machines (single undefined cell only):')
for h in sorted(ct,key=lambda h:-ct[h])[:20]:
    if ',' in h: continue
    L.append('  %s : all %7d proved %5d (%.2f%%)'%(h,ct[h],cnt[h],100.0*cnt[h]/ct[h]))
mu_t=sum(v for k,v in ct.items() if ',' in k); mu_p=sum(v for k,v in cnt.items() if ',' in k)
L.append('Machines with multiple undefined cells: %d, FAR-proved %d (%.2f%%)'%(mu_t,mu_p,100.0*mu_p/max(mu_t,1)))
open('nrun/analysis.txt','w').write('\n'.join(L)+'\n'); print('\n'.join(L))
