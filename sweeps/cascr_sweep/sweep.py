#!/usr/bin/env python3
"""cascr sweep: one setting (fixed radius 8, hashbits 18, 1 s) over every undecided machine.
  sweep.py init | run [--workers N] | status | collect
Chunks of 200 are atomic (results/chunks/NNNNN.tsv written via rename); run skips finished ones."""
import sys,os,gzip,random,subprocess,glob,time
from concurrent.futures import ThreadPoolExecutor
H=os.path.dirname(os.path.abspath(__file__));R=H+'/results';C=R+'/chunks'
SETTING=['1','6','24','18','8','1']   # secs kmin kmax hashbits fixed_k rule
CH=200
def init():
    os.makedirs(C,exist_ok=True)
    L=[l.split('\t') for l in gzip.open(H+'/../../data/undecided_current.txt.gz','rt').read().splitlines()]
    random.Random(20261218).shuffle(L)
    with gzip.open(R+'/input.tsv.gz','wt') as f:
        for a,b in L:f.write(f'{a}\t{b}\n')
    print(len(L),'machines',(len(L)+CH-1)//CH,'chunks')
def load():
    return [l.split('\t') for l in gzip.open(R+'/input.tsv.gz','rt').read().splitlines()]
def one(m):
    p=subprocess.run([H+'/bin/cascr',m[1]]+SETTING,capture_output=True,text=True)
    return m[0]+'\t'+(p.stdout.strip().split('\n')[-1] if p.stdout else 'RES status=err')
def chunk(i,L):
    fn=f'{C}/{i:05d}.tsv'
    if os.path.exists(fn):return
    out=[one(m) for m in L[i*CH:(i+1)*CH]]
    open(fn+'.tmp','w').write('\n'.join(out)+'\n');os.rename(fn+'.tmp',fn)
def run(w):
    L=load();n=(len(L)+CH-1)//CH
    with ThreadPoolExecutor(w) as ex:list(ex.map(lambda i:chunk(i,L),range(n)))
def status():
    L=load();n=(len(L)+CH-1)//CH;d=len(glob.glob(C+'/*.tsv'));print(d,'/',n,'chunks')
def collect():
    rows=[];[rows.extend(open(f).read().splitlines()) for f in sorted(glob.glob(C+'/*.tsv'))]
    with gzip.open(R+'/chunks.tsv.gz','wt') as f:f.write('\n'.join(rows)+'\n')
    with open(R+'/hits.tsv','w') as f:
        for r in rows:
            if 'status=1 ' in r:
                i,res=r.split('\t');d=dict(x.split('=') for x in res.split()[1:])
                f.write(f"{i}\t{d['steps']}\n")
    print(len(rows),'rows',sum('status=1 ' in r for r in rows),'halts')
if __name__=='__main__':
    c=sys.argv[1]
    if c=='init':init()
    elif c=='run':run(int(sys.argv[3]) if len(sys.argv)>3 else 2)
    elif c=='status':status()
    elif c=='collect':collect()
