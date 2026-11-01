# macro event map F on words (strings over 0,1,2); E(w) = A-state, head on edge cell 4, w to the right, blank beyond.
# returns ('E',w') | ('LEXT',...) | ('HALT',)
def F(w):
    d1=w[0]; w1='1'+w[1:]
    M=0
    while M<len(w1) and w1[M]=='1': M+=1
    t = w1[M] if M<len(w1) else '0'
    assert t in '02'
    a = 0 if t=='0' else 1
    alt=[(a ^ ((M-i)&1)) for i in range(1,M+1)]  # p_1..p_M
    tt='2' if t=='0' else '1'
    p1=alt[0]
    if d1=='1' and p1!=0: return ('HALT',)
    if d1=='2' and p1!=1: return ('LEXT',M,t)
    new=[2 if d1=='1' else 1]+alt[1:]
    s=''.join(map(str,new))+tt+(w1[M+1:] if M<len(w1) else '')
    if M>=len(w1): s=s  # terminator was blank beyond word: word grows by one cell (right extension)
    return ('E',s)
if __name__=='__main__':
    ev=[l.split() for l in open('/home/claude/bb26/machines/500020/events.txt')]
    ok=bad=lext=0
    for i in range(len(ev)-1):
        a,b=ev[i][1],ev[i+1][1]
        r=F(a)
        if r[0]=='E':
            if r[1]==b: ok+=1
            else:
                bad+=1
                if bad<6: print('MISMATCH',a,b,r)
        else: lext+=1;
    print('ok',ok,'bad',bad,'non-E',lext)
