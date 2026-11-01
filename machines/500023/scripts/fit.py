import math, statistics as st
ev=[l.split() for l in open('ext.log')]
L=R=0;pts=[]
for s,c,t in ev:
    c=int(c);t=int(t)
    if s=='L':L=-c
    else:R=c
    pts.append((math.log2(t),L+R+1))
xs=[p[0] for p in pts if p[0]>10];ys=[p[1] for p in pts if p[0]>10]
mx,my=st.mean(xs),st.mean(ys)
a=sum((x-mx)*(y-my) for x,y in zip(xs,ys))/sum((x-mx)**2 for x in xs);b=my-a*mx
print('w ~ %.2f*log2(t) + %.1f'%(a,b),'max resid',max(abs(y-(a*x+b)) for x,y in zip(xs,ys)))
