import glob,json,os,time
tot=set();line=[]
for s in ('S1','S2','S3','S4','S5','S5b','S3b'):
    n=pr=0;sec=0.0
    for f in glob.glob('nrun/%s/out_*.tsv'%s):
        for l in open(f):
            p=l.rstrip('\n').split('\t');n+=1;sec+=float(p[3])
            if p[2]=='PROVED_NONHALT': tot.add(p[1]);pr+=1
    mp='nrun/%s/meta.json'%s
    if s in ('S5','S5b','S3b') and os.path.exists(mp):
        m=json.load(open(mp));line.append('%s %d/%d proved %d (%.1f%%) %.2fs/m ETA %.1fh'%(s,n,m['machines'],pr,100.0*pr/max(n,1),sec/max(n,1),(m['machines']-n)*sec/max(n,1)/7200))
print(' | '.join(line)); print('total proved non-halting (unique, all stages): %d ; undecided %d'%(len(tot),389503-313-len(tot)))
