import subprocess,os
from concurrent.futures import ThreadPoolExecutor
L=[l for l in open('/tmp/p/sel').read().split('\n') if l]
os.makedirs('/tmp/p/selout',exist_ok=True)
def one(i):
    out='/tmp/p/selout/%03d'%i
    if os.path.exists(out): return
    with open(out+'.tmp','w') as f:
        subprocess.run(['/tmp/p/bdfa4','/tmp/p/cand','--all'],input='\n'.join(L[i*250:i*250+250])+'\n',text=True,stdout=f,check=True)
    os.rename(out+'.tmp',out); print(i,flush=True)
with ThreadPoolExecutor(2) as ex: list(ex.map(one,range(len(L)//250)))
print('SELDONE')
