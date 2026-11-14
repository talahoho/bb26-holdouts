#!/usr/bin/env python3
"""jitk.py CODE maxsteps -> generates a machine-specific plain C simulator (goto per (state,symbol)), compiles, runs. Prints HALT n state sym pos span. Independent of acck."""
import sys,os,subprocess,tempfile
code=sys.argv[1]; N=int(float(sys.argv[2])); rows=code.split('_'); K=len(rows[0])//3
L=['#include <stdio.h>\n#include <stdlib.h>\n#include <string.h>\ntypedef unsigned long long u64;\nint main(){u64 SZ=1ull<<28;unsigned char*t=calloc(2*SZ,1);unsigned char*p=t+SZ,*lo=p,*hi=p;u64 n=0,N=%dULL;'%N]
L.append('goto S0_;')
for q,row in enumerate(rows):
    L.append('S%d_:switch(*p){'%q)
    for a in range(K):
        c=row[3*a:3*a+3]
        if c=='---': L.append('case %d:printf("HALT %%llu state %c sym %d head %%ld span %%ld %%ld\\n",n,(long)(p-t-SZ),(long)(lo-t-SZ),(long)(hi-t-SZ));return 0;'%(a,'AB'[q] if q<2 else chr(65+q),a))
        else:
            w=c[0];d='+' if c[1]=='R' else '-';nx=ord(c[2])-65
            L.append('case %d:*p=%s;p%s%s;n++;if(p<lo)lo=p;if(p>hi)hi=p;if(__builtin_expect(n>=N,0))goto done;goto S%d_;'%(a,w,d,d,nx))
    L.append('}')
L.append('done:printf("NOHALT %llu head %ld\\n",n,(long)(p-t-SZ));return 0;}')
d=tempfile.mkdtemp(); f=os.path.join(d,'s.c'); open(f,'w').write('\n'.join(L).replace('%s','%s'))
subprocess.run(['gcc','-O2','-o',f+'.bin',f],check=True); os.execv(f+'.bin',[f+'.bin'])
