import sys; sys.path.insert(0,'/home/claude/bb26/machines/500020')
from F import F
def Mt(w):
    w1='1'+w[1:]; M=0
    while M<len(w1) and w1[M]=='1': M+=1
    return M,(w1[M] if M<len(w1) else '0')
def H(X):
    # half-step tail: F(11X)=21 H(X)
    r=F('11'+X); assert r[0]=='E' and r[1][:2]=='21'; return r[1][2:]
def orbit(w):
    seq=[w]; cost=0
    while True:
        r=F(seq[-1])
        if r[0]!='E': return seq,r
        seq.append(r[1])
J=int(sys.argv[1]) if len(sys.argv)>1 else 7
prev=None
for j in range(0,J+1):
    w0='22'+'10'*j+'2'; seq,end=orbit(w0)
    n=len(w0); assert all(len(x)==n for x in seq)
    N=len(seq)
    assert N==4**(j+1)-1, (j,N)
    assert seq[-1]=='2'+'1'*(2*j+2) and end[0]=='LEXT' and end[1]==2*j+3 and end[2]=='0'
    # P_j: F(P_j)=w0
    P='10'*(j+1)+'2'; assert F(P)==('E',w0)
    # block lemma on tails X = P_j, orbit words (all but last), then truncated last block
    tails=[P]+seq
    cost=sum(2*Mt(x)[0]+4 for x in seq)
    if j<=2: print('j',j,'events',N,'round cost (events only)',cost)
    if j>=1:
        # predicted structure of round j from round j-1
        pass
    # check block structure for round j+1 using orbit(j) as tails
    w0n='22'+'10'*(j+1)+'2'; seqn,endn=orbit(w0n)
    k=0
    for b,X in enumerate(tails[:-1]):   # X = F^b(P_j), b=0..N ; last X=seq[-1] handled below
        fx=F(X); assert fx[0]=='E'; FX=fx[1]
        blk=[ '22'+X, '11'+X, '21'+H(X), '10'+FX ]
        assert seqn[k:k+4]==blk, (j,b,X)
        k+=4
    X=seq[-1]
    blk=['22'+X,'11'+X,'21'+H(X)]
    assert seqn[k:k+3]==blk and k+3==len(seqn), (j,k,len(seqn))
    print('j',j,'-> j+1 block structure OK; events',len(seqn))
