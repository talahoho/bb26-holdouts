import json,collections
from lib import kv
E=[json.loads(l) for l in open('evals.jsonl') if '"nb"' in l]
cov=set(); left=list(E); top=[]
for k in range(90):
    best=max(left,key=lambda r:len(set(r['h'])-cov)/(r['s']+.4)); g=len(set(best['h'])-cov)
    if not g: break
    cov|=set(best['h']); left.remove(best); top.append(best['r'])
open('g100.txt','w').write('\n'.join(top)+'\n'); print(len(top),len(cov))
for k in ('st','b','ph','fo','fk','S','mir','wn','wr'):
    print(k,collections.Counter(kv(r).get(k,'0') for r in top).most_common())
