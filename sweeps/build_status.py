#!/usr/bin/env python3
"""build_status.py : rebuild data/machine_status_389503.tsv.gz from the list + halter list + proved list.
Reach (log10 steps from the earlier hashlife sweep) and deepest_far_stage are carried over from the existing table.
Proofs of the later farx sweep are read from data/nonhalting_proved_farx.tsv (written by farx_sweep/report.py).
Add new halters to data/halters_313.txt (machine_id machine_code steps; keep the header) and new FAR proofs
to data/nonhalting_proved_10281.tsv (machine_id machine_code stage checker), then run this."""
import gzip,os,collections
H=os.path.join(os.path.dirname(os.path.abspath(__file__)),'data')
codes=[l.strip() for l in gzip.open(H+'/holdouts_389503.txt.gz','rt') if l.strip()]
halt={l.split()[1]:l.split()[2] for l in open(H+'/halters_313.txt').read().splitlines()[1:] if l.strip()}
proved={l.split('\t')[1]:l.split('\t')[2] for l in open(H+'/nonhalting_proved_10281.tsv').read().splitlines()[1:] if l.strip()}
for fn in ('nonhalting_proved_farx.tsv','nonhalting_proved_ruleset.tsv','nonhalting_proved_farx2.tsv'):
    F=H+'/'+fn
    if os.path.exists(F):
        proved.update({l.split('\t')[1]:l.split('\t')[2] for l in open(F).read().splitlines()[1:] if l.strip()})
old={}
p=H+'/machine_status_389503.tsv.gz'
if os.path.exists(p):
    for l in list(gzip.open(p,'rt'))[1:]:
        q=l.rstrip('\n').split('\t'); old[q[1]]=(q[4],q[5])
cnt=collections.Counter()
with gzip.open(p+'.tmp','wt') as o:
    o.write('machine_id\tmachine_code\tstatus\tdetail\treach_log10\tdeepest_far_stage\n')
    for i,c in enumerate(codes,1):
        s,d=('HALTS',halt[c]) if c in halt else (('NONHALT_FAR_PROVED',proved[c]) if c in proved else ('UNDECIDED',''))
        cnt[s]+=1; r=old.get(c,('',''))
        o.write(f'{i}\t{c}\t{s}\t{d}\t{r[0]}\t{r[1]}\n')
os.replace(p+'.tmp',p); print(dict(cnt))
