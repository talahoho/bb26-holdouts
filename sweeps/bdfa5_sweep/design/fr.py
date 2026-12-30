# held-out pool F: run the whole candidate ladder on every machine (--all)
import subprocess,sys
from concurrent.futures import ThreadPoolExecutor
L=open('F').read().split('\n'); L=[l for l in L if l]
def run(i):
    with open('F.in%d'%i,'w') as f: f.write('\n'.join(L[i::20])+'\n')
    p=subprocess.run(['./bdfa5f','ladder_full.txt','--all'],stdin=open('F.in%d'%i),capture_output=True,text=True)
    open('F.out%02d'%i,'w').write(p.stdout)
with ThreadPoolExecutor(2) as ex: list(ex.map(run,range(20)))
