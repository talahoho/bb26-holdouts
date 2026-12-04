import json,glob,csv,collections
SP='.'
L=[l.split() for l in open('hashlife halters 313.txt').read().splitlines()[1:]]
H={c:(int(i),int(s)) for i,c,s in L}
# halt cells
cell={};hsteps={}
for f in glob.glob('xl/o_*.tsv'):
    for l in open(f):
        p=l.rstrip('\n').split('\t')
        if p[2]=='1':
            cell.setdefault(p[0],set()).add(p[-1]); hsteps.setdefault(p[0],set()).add(int(p[3]))
bad=[c for c in H if len(cell[c])!=1 or hsteps[c]!={H[c][1]}]
print('inconsistent',bad)
# halting cell check
def undef(code):
    rows=code.split('_'); out=[]
    for si,r in enumerate(rows):
        for sy in range(len(r)//3):
            if r[3*sy:3*sy+3]=='---': out.append(chr(65+si)+str(sy))
    return out
for c in H:
    assert list(cell[c])[0] in undef(c),(c,cell[c])
# config attribution S2c,S3,S4,S5
cfgs=collections.defaultdict(lambda:collections.defaultdict(list))
for st,pat in [('S2c','s3/run/S2c/out_*.tsv'),('S3','s3/run/S3/out*.tsv'),('S4','s3/run/S4/out*.tsv'),('S5','s3/run5/S5/out_*.tsv')]:
    for f in sorted(glob.glob(pat)):
        for l in open(f):
            p=l.rstrip('\n').split('\t')
            if len(p)>3 and p[2]=='1' and p[0] in H: cfgs[p[0]][st].append(p[1])
json.dump({c:dict(v) for c,v in cfgs.items()},open('xl/cfgs.json','w'))
print(len(cfgs), collections.Counter(len(v) for v in cfgs.values()))
