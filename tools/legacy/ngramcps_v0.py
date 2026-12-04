#!/usr/bin/env python3
"""n-gram Closed Position Set decider (no history), BB(2,6).  usage: ngramcps.py m.txt n [maxcfgs]
Over-approximates the reachable configurations: abstract config = (state, head symbol, left (n-1)-prefix, right (n-1)-prefix),
with global sets SL / SR of n-grams allowed in the left / right half-tapes (read outward from the head).
If no abstract config is a halting (state,symbol) pair when the fixed point is reached, the machine NEVER HALTS (sound proof).
Prints PROVED_NONHALT, HALT_REACHABLE_IN_ABSTRACTION (inconclusive) or LIMIT."""
import sys
def parse(s):
    T={}
    for q,row in enumerate(s.split('_')):
        for v in range(6):
            c=row[3*v:3*v+3]; T[(q,v)]=None if c=='---' else (int(c[0]),1 if c[1]=='R' else -1,ord(c[2])-65)
    return T
def run(T,n,maxc=2_000_000):
    z=(0,)*(n-1)
    SL={(0,)*n}; SR={(0,)*n}
    # index n-grams by their (n-1)-prefix for continuation lookup
    cL={}; cR={}
    def addL(g):
        if g not in SL: SL.add(g); return True
        return False
    for g in list(SL): cL.setdefault(g[:-1],set()).add(g[-1]); cR.setdefault(g[:-1],set()).add(g[-1])
    start=(0,0,z,z)
    seen={start}; work=[start]; halt=None
    def addg(S,c,g):
        if g in S: return False
        S.add(g); c.setdefault(g[:-1],set()).add(g[-1]); return True
    changed=True
    # iterate to fixed point (n-gram sets grow, so re-expand all configs until stable)
    while changed:
        changed=False
        for cfg in list(seen):
            q,h,Lp,Rp=cfg
            tr=T[(q,h)]
            if tr is None: halt=cfg; return 'HALT_REACHABLE_IN_ABSTRACTION',len(seen),halt
            w,d,q2=tr
            if d==1:
                g=(w,)+Lp                     # new left sequence starts with w, l1..l_{n-1}  (n-gram)
                if addg(SL,cL,g): changed=True
                nL=g[:n-1]
                if n==1: nh=None
                nh=Rp[0] if n>1 else None
                for x in list(cR.get(Rp,())):  # right prefix continuation
                    nR=Rp[1:]+(x,)
                    c2=(q2,nh,nL,nR)
                    if c2 not in seen: seen.add(c2); changed=True
            else:
                g=(w,)+Rp
                if addg(SR,cR,g): changed=True
                nR=g[:n-1]
                nh=Lp[0]
                for x in list(cL.get(Lp,())):
                    nL=Lp[1:]+(x,)
                    c2=(q2,nh,nL,nR)
                    if c2 not in seen: seen.add(c2); changed=True
            if len(seen)>maxc: return 'LIMIT',len(seen),None
    return 'PROVED_NONHALT',len(seen),(len(SL),len(SR))
if __name__=='__main__':
    s=open(sys.argv[1]).readline().strip(); n=int(sys.argv[2]); T=parse(s)
    r=run(T,n,int(float(sys.argv[3])) if len(sys.argv)>3 else 2_000_000)
    print(sys.argv[2],r)
