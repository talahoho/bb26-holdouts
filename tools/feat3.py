#!/usr/bin/env python3
"""feat3.py OUT.jsonl IDS.txt SECS: run hl2 (l0=12, phase 40000) for SECS on each id and keep all telemetry fields (steps, level, nodes, gcs, calls, memohit). Resumable."""
import sys,json,subprocess,re,os,math
BIN=os.environ.get('BIN','/home/claude/bb')
L=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','list','holdouts_500000_500500.txt')).read().split('\n')
out,idsf,S=sys.argv[1],sys.argv[2],sys.argv[3]
done=set()
if os.path.exists(out):done={json.loads(l)['id'] for l in open(out)}
with open(out,'a') as f:
    for i in [int(x) for x in open(idsf).read().split()]:
        if i in done:continue
        o=subprocess.run([BIN+'/hl2',L[i-500000],S,'25','0','0','40000','12'],capture_output=True,text=True).stdout
        d={k:v for k,v in re.findall(r'(\w+)=(\S*)',o.split('\n')[0])}
        d['id']=i;f.write(json.dumps(d)+'\n');f.flush()
