#!/usr/bin/env python3
"""ns_report.py [RUN] : intermediate / final report on the non-halting decider sweep. Writes RUN/report.txt and RUN/proved_all.tsv"""
import os,sys,json,glob,collections,gzip
RUN=sys.argv[1] if len(sys.argv)>1 else os.path.join(os.path.dirname(os.path.abspath(__file__)),'nrun')
stages=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'stages.json')))
out=[];proved={}
out.append('Non-halting decider sweep: intermediate report (generated from %s)\n'%RUN)
for s in stages:
    d=os.path.join(RUN,s); mp=os.path.join(d,'meta.json')
    if not os.path.exists(mp) or s=='T': continue
    m=json.load(open(mp)); spec=m['spec']; c=collections.Counter(); secs=0.0; n=0; dec=collections.Counter(); sec_r=collections.defaultdict(float)
    ver={}
    vp=os.path.join(d,'verified.tsv')
    if os.path.exists(vp):
        for l in open(vp): p=l.rstrip('\n').split('\t'); ver[p[0]]=p[2]
    for f in sorted(glob.glob(os.path.join(d,'out_*.tsv'))):
        for l in open(f):
            p=l.rstrip('\n').split('\t'); c[p[2]]+=1; secs+=float(p[3]); n+=1; sec_r[p[2]]+=float(p[3])
            if p[2]=='PROVED_NONHALT':
                proved.setdefault(int(p[0]),(p[1],s,ver.get(p[0],'unchecked'))); dec[(int(p[0])-1)*10//389503]+=1
    pr=c['PROVED_NONHALT']
    out.append('Stage %s: far d=%d shared=%s det=%s conflicts=%d ; input %s ; %d/%d machines done in %d/%d chunks'%(s,spec['d'],spec.get('shared',False),spec.get('det',False),spec['conflicts'],spec.get('input','all'),n,m['machines'],len(glob.glob(os.path.join(d,'out_*.tsv'))),m['chunks']))
    out.append('   proved %d (%.3f%%); LIMIT %d; NO_AUTOMATON %d; core-seconds %.0f (%.4f s/machine; proofs %.4f s each, LIMIT %.4f s each)'%(pr,100.0*pr/max(n,1),c['LIMIT'],c['NO_AUTOMATON'],secs,secs/max(n,1),sec_r['PROVED_NONHALT']/max(pr,1),sec_r['LIMIT']/max(c['LIMIT'],1)))
    out.append('   independent checker: %s'%dict(collections.Counter(ver.values())))
    out.append('   proofs by list decile (position in holdout list): '+' '.join('%d'%dec[i] for i in range(10)))
tot=len(proved)
out.append('\nTotal machines proved non-halting (unique): %d ; checker-accepted: %d'%(tot,sum(1 for v in proved.values() if v[2]=='OK')))
open(os.path.join(RUN,'proved_all.tsv'),'w').write('machine_id\tmachine_code\tstage\tchecker\n'+''.join('%d\t%s\t%s\t%s\n'%(i,v[0],v[1],v[2]) for i,v in sorted(proved.items())))
open(os.path.join(RUN,'report.txt'),'w').write('\n'.join(out)+'\n'); print('\n'.join(out))
