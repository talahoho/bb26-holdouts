#!/usr/bin/env python3
"""parstudy3.py OUT.jsonl SECS ID...: parameter sweep for the Cascade-vs-hashlife study. Per machine: Cascade symmetric k in {3,5,7,9,11}, asymmetric (kL,kR) in {(2,10),(10,2),(4,8),(8,4)},
hl2 initial level in {8,12,16} x start offset in {1000,21845,40000,60001,65000}. Rows: {id,eng,cfg,status,steps,log}. Resumable per (id,eng,cfg)."""
import sys,json,subprocess,re,os,math
BIN=os.environ.get('BIN','/home/claude/bb')
L=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','list','holdouts_500000_500500.txt')).read().split('\n')
out,S=sys.argv[1],sys.argv[2];ids=[int(x) for x in sys.argv[3:]]
done=set()
if os.path.exists(out):
    for l in open(out):
        r=json.loads(l);done.add((r['id'],r['eng'],r['cfg']))
def run(a):
    o=subprocess.run(a,capture_output=True,text=True,timeout=float(S)+40).stdout
    m=re.search(r'RES status=(\d+) steps=(\d+)',o);return (int(m.group(1)),int(m.group(2))) if m else (4,0)
with open(out,'a') as f:
    for i in ids:
        M=L[i-500000]
        plan=[('casc',f'k{k},{k}',[BIN+'/casc',M,str(k),str(k),S]) for k in (3,5,7,9,11)]
        plan+=[('casc',f'k{a},{b}',[BIN+'/casc',M,str(a),str(b),S]) for a,b in ((2,10),(10,2),(4,8),(8,4))]
        plan+=[('hl2',f'l{l}/p{p}',[BIN+'/hl2',M,S,'25','0','0',str(p),str(l)]) for l in (8,12,16) for p in (1000,21845,40000,60001,65000)]
        for eng,cfg,a in plan:
            if (i,eng,cfg) in done:continue
            st,steps=run(a);f.write(json.dumps(dict(id=i,eng=eng,cfg=cfg,status=st,steps=steps,log=round(math.log10(steps),3) if steps else 0))+'\n');f.flush()
