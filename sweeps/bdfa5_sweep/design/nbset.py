exec(open('nb.py').read().split("U=random")[0])
import random
S=[]
for i,m in und:
    if any(x in pr for x in neigh(int(i))): S.append(i+' '+m)
random.Random(9).shuffle(S); print(len(S)); open('N','w').write('\n'.join(S)+'\n')
