#!/usr/bin/env python3
"""verify_certs.py STAGE_DIR... : re-check every FAR certificate with the project's independent checker far_check.py. Output: verified.tsv (id, code, ok, msg)."""
import sys,os,glob,gzip,json,time
import os as _os
_R=_os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
sys.path.insert(0,_os.environ.get('FAR_DIR',_os.path.join(_R,'tools','deciders')));sys.path.insert(0,_os.path.join(_R,'tools'))
import far_check
for d in sys.argv[1:]:
    out=os.path.join(d,'verified.tsv'); done=set()
    if os.path.exists(out): done={l.split('\t')[0] for l in open(out)}
    f=open(out,'a');n=bad=0
    for cp in sorted(glob.glob(os.path.join(d,'certs_*.jsonl.gz'))):
        for l in gzip.open(cp,'rt'):
            if not l.strip(): continue
            x=json.loads(l)
            if str(x['id']) in done: continue
            ok,msg,_=far_check.check(x['code'],x['cert']); n+=1; bad+=(not ok)
            f.write('%d\t%s\t%s\t%s\n'%(x['id'],x['code'],'OK' if ok else 'REJECTED',msg)); f.flush()
    print(d,'checked',n,'rejected',bad)
