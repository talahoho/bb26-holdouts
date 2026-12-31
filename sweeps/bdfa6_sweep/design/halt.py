from lib import *
import sys,random,gzip
H=[' '.join(l.split()[:2]) for l in open('/home/claude/bb26-holdouts/data/halters.txt').read().splitlines()[1:]]
rungs=load(sys.argv[1]); random.seed(int(sys.argv[2])); H=random.sample(H,int(sys.argv[3]))
h,s=evaluate(rungs,H,'halt')
print('halters',len(H),'rungs',len(rungs),'hits',sum(map(len,h)),'secs',sum(s))
