import json,gzip,random,subprocess
rungs=open('/tmp/p/cand').read().split()
S='/home/claude/bb26-holdouts/sweeps/bdfa_sweep'
L=[l for l in gzip.open(S+'/../../data/undecided_current.txt.gz','rt').read().split('\n') if l]
random.seed(100); train=set(random.sample(L,4000)); random.seed(999); val=random.sample([l for l in L if l not in train],7000)
for i in (0,1): open('/tmp/p/vin%d'%i,'w').write('\n'.join(val[i::2])+'\n')
ps=[subprocess.Popen([S+'/bdfa','/tmp/p/cand','--all'],stdin=open('/tmp/p/vin%d'%i),stdout=open('/tmp/p/val%d'%i,'w')) for i in (0,1)]
for p in ps: p.wait()
print('VALDONE',len(rungs))
