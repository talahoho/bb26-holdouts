/* acc3.c (part 1) - direct, compiled, windowed, cascade, sweep engines. All from scratch. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <time.h>
#include <math.h>
#include <unistd.h>
typedef unsigned __int128 u128; typedef __int128 i128; typedef uint64_t u64; typedef uint32_t u32;
#define MAXQ 8
static int NQ, W[MAXQ][2], D[MAXQ][2], NX[MAXQ][2]; static char CODE[160];
static double now(){struct timespec ts;clock_gettime(CLOCK_MONOTONIC,&ts);return ts.tv_sec+ts.tv_nsec*1e-9;}
static void parse(const char*c){NQ=0;const char*p=c;while(*p&&NQ<MAXQ){for(int a=0;a<2;a++){W[NQ][a]=p[0]=='-'?0:p[0]-'0';D[NQ][a]=p[1]=='L'?-1:1;NX[NQ][a]=p[2]=='-'?-1:(p[2]=='Z'?-2:p[2]-'A');p+=3;}NQ++;if(*p=='_')p++;}}
static void p128(u128 x,char*b){if(!x){strcpy(b,"0");return;}char t[48];int n=0;while(x){t[n++]='0'+(int)(x%10);x/=10;}for(int i=0;i<n;i++)b[i]=t[n-1-i];b[n]=0;}
static double lg(u128 x){return x?(double)log10l((long double)x):0.0;}
/* status: 0 timeout,1 halt,2 non-halt proven,3 tape limit,4 unsupported,5 saturated 1e29,6 extrap failed,7 unverified-extrap verdict,8 block too complex,9 memory */
typedef struct{int status;u128 steps;u128 ext;char note[200];}Res;
#define TS (1u<<26)
#define MARG (1u<<22)
static u64 sm(u64 x){x+=0x9e3779b97f4a7c15ull;x=(x^(x>>30))*0xbf58476d1ce4e5b9ull;x=(x^(x>>27))*0x94d049bb133111ebull;return x^(x>>31);}
/* ===== D1 plain byte ===== */
static Res e_plain(double dl){Res r;memset(&r,0,sizeof r);unsigned char*t=calloc(TS,1),*p=t+TS/2;int q=0;u64 n=0;
 for(;;){for(int i=0;i<(1<<20);i++){int a=*p,nx=NX[q][a];if(nx<0){if(nx==-2){*p=W[q][a];n++;}r.status=1;goto done;}*p=W[q][a];p+=D[q][a];q=nx;n++;}
  if(now()>dl)break;if(p<t+MARG||p>t+TS-MARG){r.status=3;break;}}
 done:r.steps=n;free(t);return r;}
/* ===== D2 computed-goto threaded ===== */
static Res e_thread(double dl){Res r;memset(&r,0,sizeof r);if(NQ>6){r.status=4;return r;}
 unsigned char*t=calloc(TS,1),*p=t+TS/2;u64 n=0;int st=0;static void*tab[6]={&&L0,&&L1,&&L2,&&L3,&&L4,&&L5};
#define S(i) L##i:{int a=*p,nx=NX[i][a];if(__builtin_expect(nx<0,0)){if(nx==-2){*p=W[i][a];n++;}r.status=1;goto fin;}*p=W[i][a];p+=D[i][a];if(__builtin_expect(!(++n&0xFFFFF),0)){st=nx;goto chk;}goto *tab[nx];}
 goto *tab[0];S(0)S(1)S(2)S(3)S(4)S(5)
 chk:if(now()>dl)goto fin;if(p<t+MARG||p>t+TS-MARG){r.status=3;goto fin;}goto *tab[st];
 fin:r.steps=n;free(t);return r;}
/* ===== D3 bit-packed tape ===== */
static Res e_bits(double dl){Res r;memset(&r,0,sizeof r);u64*bt=calloc(TS/64,8);long pos=TS/2;int q=0;u64 n=0;
 for(;;){for(int i=0;i<(1<<20);i++){int a=(bt[pos>>6]>>(pos&63))&1,nx=NX[q][a];
   if(nx<0){if(nx==-2){if(W[q][a]!=a)bt[pos>>6]^=1ull<<(pos&63);n++;}r.status=1;goto done;}
   if(W[q][a]!=a)bt[pos>>6]^=1ull<<(pos&63);pos+=D[q][a];q=nx;n++;}
  if(now()>dl)break;if(pos<(long)MARG||pos>(long)(TS-MARG)){r.status=3;break;}}
 done:r.steps=n;free(bt);return r;}
/* ===== D4 register-cached word: the 64-bit word under the head lives in a register ===== */
static Res e_regc(double dl){Res r;memset(&r,0,sizeof r);u64*bt=calloc(TS/64+4,8);long wi=TS/128;int b=0,q=0;u64 w=bt[wi],n=0;
 for(;;){for(int i=0;i<(1<<20);i++){int a=(w>>b)&1,nx=NX[q][a];
   if(nx<0){if(nx==-2){w^=(u64)(W[q][a]^a)<<b;n++;}r.status=1;goto done;}
   w^=(u64)(W[q][a]^a)<<b;b+=D[q][a];q=nx;n++;
   if(b>63){bt[wi]=w;wi++;w=bt[wi];b=0;}else if(b<0){bt[wi]=w;wi--;w=bt[wi];b=63;}}
  if(now()>dl)break;if(wi<(long)(MARG/64)||wi>(long)((TS-MARG)/64)){r.status=3;break;}}
 done:r.steps=n;free(bt);return r;}
/* ===== D5 branch-free packed table, 8x unrolled, trap state for halting ===== */
static Res e_packed(double dl){Res r;memset(&r,0,sizeof r);unsigned char*t=calloc(TS,1),*p=t+TS/2;int TR=NQ;u32 T[(MAXQ+1)*2];
 for(int q=0;q<NQ;q++)for(int a=0;a<2;a++){int nx=NX[q][a];u32 e;if(nx==-1)e=(u32)TR|((u32)a<<8)|(1u<<9)|(0u<<11);else if(nx==-2)e=(u32)TR|((u32)W[q][a]<<8)|((u32)(D[q][a]+1)<<9)|(1u<<11);else e=(u32)nx|((u32)W[q][a]<<8)|((u32)(D[q][a]+1)<<9)|(1u<<11);T[q*2+a]=e;}
 for(int a=0;a<2;a++)T[TR*2+a]=(u32)TR|((u32)a<<8)|(1u<<9);
 u32 q=0;u64 n=0;int c=*p;
#define STEP {u32 e=T[(q<<1)|c];*p=(e>>8)&1;p+=(int)((e>>9)&3)-1;n+=(e>>11)&1;q=e&0xff;c=*p;}
 for(;;){for(int i=0;i<(1<<17);i++){STEP STEP STEP STEP STEP STEP STEP STEP if(q>=(u32)TR){r.status=1;goto done;}}
  if(now()>dl)break;if(p<t+MARG||p>t+TS-MARG){r.status=3;break;}}
 done:r.steps=n;free(t);return r;}
/* ===== D6 bitscan: register word + ctz/clz run skipping for self-loop transitions ===== */
static Res e_bitscan(double dl){Res r;memset(&r,0,sizeof r);u64*bt=calloc(TS/64+4,8);long wi=TS/128;int b=0,q=0;u128 n=0;u64 w=bt[wi];u64 skips=0;
 for(;;){for(int i=0;i<(1<<18);i++){int a=(w>>b)&1,nx=NX[q][a];
   if(nx<0){if(nx==-2){w^=(u64)(W[q][a]^a)<<b;n++;}r.status=1;goto done;}
   int d=D[q][a],wr=W[q][a];
   if(nx==q){int len;if(d>0){u64 x=w>>b;if(!a)x=~x;x&=(b?(~0ull>>b):~0ull);len=x?__builtin_ctzll(~(a?w>>b:~(w>>b))|0):0;
      /* count consecutive cells equal a starting at b going up */
      u64 y=a?~(w>>b):(w>>b);int run=y?__builtin_ctzll(y):(64-b);if(run>64-b)run=64-b;if(run<1)run=1;len=run;
      u64 m=(len==64?~0ull:((1ull<<len)-1))<<b;w=(w&~m)|(wr?m:0);b+=len;n+=len;skips++;}
    else{u64 y=a?~(w<<(63-b)):(w<<(63-b));int run=y?__builtin_clzll(y):(b+1);if(run>b+1)run=b+1;if(run<1)run=1;len=run;
      u64 m=(len==64?~0ull:((1ull<<len)-1))<<(b-len+1);w=(w&~m)|(wr?m:0);b-=len;n+=len;skips++;}
    if(b>63){bt[wi]=w;wi++;w=bt[wi];b=0;}else if(b<0){bt[wi]=w;wi--;w=bt[wi];b=63;}continue;}
   w^=(u64)(wr^a)<<b;b+=d;q=nx;n++;
   if(b>63){bt[wi]=w;wi++;w=bt[wi];b=0;}else if(b<0){bt[wi]=w;wi--;w=bt[wi];b=63;}}
  if(now()>dl)break;if(wi<(long)(MARG/64)||wi>(long)((TS-MARG)/64)){r.status=3;break;}}
 done:r.steps=n;sprintf(r.note,"skips=%llu",(unsigned long long)skips);free(bt);return r;}
/* ===== C1 JIT / C2 JIT with self-loop scan skipping ===== */
static Res e_jit_gen(double dl,int scan){double budget=dl-now();Res r;memset(&r,0,sizeof r);char src[64],bin[64],cmd[300];int pid=getpid();sprintf(src,"/tmp/jit_%d.c",pid);sprintf(bin,"/tmp/jit_%d",pid);
 FILE*f=fopen(src,"w");fprintf(f,"#include <stdio.h>\n#include <stdlib.h>\n#include <time.h>\ntypedef unsigned long long u64;static double now(){struct timespec ts;clock_gettime(CLOCK_MONOTONIC,&ts);return ts.tv_sec+ts.tv_nsec*1e-9;}\nint main(int c,char**v){double dl=now()+atof(v[1]);unsigned char*t=calloc(1u<<26,1),*p=t+(1u<<25),*lo=t+(1<<22),*hi=t+(1<<26)-(1<<22);u64 n=0;goto S_0_0;\n");
 for(int q=0;q<NQ;q++)for(int a=0;a<2;a++){fprintf(f,"S_%d_%d:",q,a);int nx=NX[q][a];
  if(nx<0){fprintf(f,"%s printf(\"H %%llu\\n\",n);return 0;\n",nx==-2?"n++;":"");continue;}
  if(scan&&nx==q){ /* self loop: run of symbol a rewritten to w, head sweeps in direction d */
   fprintf(f,"{unsigned char*s=p;while(*p==%d&&p>lo&&p<hi){*p=%d;p%s;}n+=(p>s?p-s:s-p);if(now()>dl||p<=lo||p>=hi){printf(\"T %%llu\\n\",n);return 0;}}\n",a,W[q][a],D[q][a]>0?"++":"--");
   fprintf(f,"if(*p)goto S_%d_1;goto S_%d_0;\n",nx,nx);continue;}
  fprintf(f,"*p=%d;p+=%d;if(__builtin_expect(!(++n&0xFFFFF),0)){if(now()>dl||p<lo||p>hi){printf(\"T %%llu\\n\",n);return 0;}}if(*p)goto S_%d_1;goto S_%d_0;\n",W[q][a],D[q][a],nx,nx);}
 fprintf(f,"}\n");fclose(f);double t0=now();sprintf(cmd,"gcc -O2 -o %s %s 2>/dev/null",bin,src);if(system(cmd)){r.status=4;return r;}double ct=now()-t0;
 sprintf(cmd,"%s %.3f",bin,budget);FILE*p=popen(cmd,"r");char ln[100]={0};char tag;unsigned long long n=0;if(fgets(ln,100,p))sscanf(ln,"%c %llu",&tag,&n);pclose(p);
 r.steps=n;r.status=(ln[0]=='H')?1:0;sprintf(r.note,"compile %.2fs (extra to the slice)",ct);unlink(src);unlink(bin);return r;}
static Res e_jit(double dl){return e_jit_gen(dl,0);}
static Res e_jitscan(double dl){return e_jit_gen(dl,1);}
/* ===== C3 centred window lookahead, radius R (R<=10) ===== */
typedef struct{uint32_t nv;int8_t off,nq,st,known;uint32_t steps;}WT;
static Res e_window(int R,double dl){Res r;memset(&r,0,sizeof r);int WN=2*R+1;u64*bt=calloc(TS/64+2,8);long pos=TS/2;int q=0;u128 n=0;
 WT*tab=calloc((size_t)NQ<<WN,sizeof(WT));u64 mask=(1ull<<WN)-1;u64 loops=0;
 for(;;){
  if(!(++loops&0x3FFF)){if(now()>dl)break;if(pos<(long)MARG||pos>(long)(TS-MARG)){r.status=3;break;}}
  long idx=pos-R;u64 w0=bt[idx>>6];int s=idx&63;u64 v=w0>>s;if(s>64-WN)v|=bt[(idx>>6)+1]<<(64-s);v&=mask;
  WT*m=&tab[((size_t)q<<WN)|v];
  if(!m->known){int cells[32];for(int i=0;i<WN;i++)cells[i]=(v>>i)&1;int pp=R,qq=q;u64 cap=(u64)NQ*WN*(1u<<WN),st=0;m->known=1;
   for(;;){int a=cells[pp],nx=NX[qq][a];if(nx<0){if(nx==-2){cells[pp]=W[qq][a];st++;}m->st=1;break;}
    cells[pp]=W[qq][a];st++;pp+=D[qq][a];qq=nx;if(pp<0||pp>=WN){m->off=pp-R;m->nq=qq;break;}if(st>cap){m->st=2;break;}}
   u64 nv=0;for(int i=0;i<WN;i++)nv|=(u64)cells[i]<<i;m->nv=nv;m->steps=st;}
  if(m->st==2){r.status=2;strcpy(r.note,"inner window loop forever");break;}
  n+=m->steps;u64 nv=m->nv;bt[idx>>6]=(bt[idx>>6]&~(mask<<s))|(nv<<s);if(s>64-WN){int sh=64-s;bt[(idx>>6)+1]=(bt[(idx>>6)+1]&~(mask>>sh))|(nv>>sh);}
  if(m->st==1){r.status=1;break;}
  pos+=m->off;q=m->nq;}
 r.steps=n;free(bt);free(tab);return r;}
/* ===== C4 CASCADE (my interpretation): tower of window radii {5,9,15,24,31} over a direct bit tape; lazily filled
   direct-mapped memo of "window -> exit state/content/steps"; largest cached level wins; levels with poor hit rates are skipped. ===== */
typedef struct{u64 val,nv;uint32_t steps;int8_t q,lvl,off,nq,st,used;}CE;
static Res e_cascade(double dl){Res r;memset(&r,0,sizeof r);static const int RS[5]={5,9,15,24,31};u64*bt=calloc(TS/64+4,8);long pos=TS/2;int q=0;u128 n=0;
 size_t HS=1u<<21;CE*h=calloc(HS,sizeof(CE));u64 tries[5]={0},hits[5]={0},skipuntil[5]={0};u64 it=0;u64 hitsum=0,steps_by[5]={0};
 for(;;){
  if(!(++it&0x3FFF)){if(now()>dl)break;if(pos<(long)MARG||pos>(long)(TS-MARG)){r.status=3;break;}}
  int done=0;
  for(int L=4;L>=0&&!done;L--){
   if(it<skipuntil[L])continue;int R=RS[L],WN=2*R+1;long idx=pos-R;int s=idx&63;u64 mask=WN==64?~0ull:((1ull<<WN)-1);
   u64 v=bt[idx>>6]>>s;if(s>64-WN)v|=bt[(idx>>6)+1]<<(64-s);v&=mask;
   u64 key=sm(v*131+q*17+L);CE*e=&h[key&(HS-1)];tries[L]++;
   if(!(e->used&&e->val==v&&e->q==q&&e->lvl==L)){
    /* miss: compute excursion by direct simulation inside the window (cap) and cache it if it is long enough */
    int cells[64];for(int i=0;i<WN;i++)cells[i]=(v>>i)&1;int pp=R,qq=q;u64 st=0,cap=20000;int ex=0,hs=0;
    for(;;){int a=cells[pp],nx=NX[qq][a];if(nx<0){if(nx==-2){cells[pp]=W[qq][a];st++;}hs=1;break;}cells[pp]=W[qq][a];st++;pp+=D[qq][a];qq=nx;if(pp<0||pp>=WN){ex=1;break;}if(st>cap)break;}
    if(!(ex||hs)||st<(u64)(L==0?4:R)){ if(tries[L]>=256&&hits[L]*50<tries[L]){skipuntil[L]=it+4096;tries[L]=hits[L]=0;} continue;}
    u64 nv=0;for(int i=0;i<WN;i++)nv|=(u64)cells[i]<<i;
    e->used=1;e->val=v;e->q=q;e->lvl=L;e->nv=nv;e->steps=st;e->st=hs?1:0;e->off=ex?pp-R:0;e->nq=qq;
   } else hits[L]++;
   if(tries[L]>=1024){if(hits[L]*50<tries[L])skipuntil[L]=it+8192;tries[L]=hits[L]=0;}
   n+=e->steps;steps_by[L]+=e->steps;u64 nv=e->nv;bt[idx>>6]=(bt[idx>>6]&~(mask<<s))|(nv<<s);if(s>64-WN){int sh=64-s;bt[(idx>>6)+1]=(bt[(idx>>6)+1]&~(mask>>sh))|(nv>>sh);}
   if(e->st==1){r.status=1;goto fin;}
   pos+=e->off;q=e->nq;done=1;hitsum++;}
  if(!done){long ix=pos;int a=(bt[ix>>6]>>(ix&63))&1,nx=NX[q][a];
   if(nx<0){if(nx==-2){if(W[q][a]!=a)bt[ix>>6]^=1ull<<(ix&63);n++;}r.status=1;goto fin;}
   if(W[q][a]!=a)bt[ix>>6]^=1ull<<(ix&63);pos+=D[q][a];q=nx;n++;}}
 fin:r.steps=n;sprintf(r.note,"memo hits=%llu steps by level %.1e/%.1e/%.1e/%.1e/%.1e",(unsigned long long)hitsum,(double)steps_by[0],(double)steps_by[1],(double)steps_by[2],(double)steps_by[3],(double)steps_by[4]);free(bt);free(h);return r;}
/* ===== S1/S2 periodic sweep skipper (byte tape) ===== */
static int sweep_try(unsigned char**pp,int*qq,u128*nn,int d,unsigned char*lo,unsigned char*hi,int*runaway,int maxper){
 unsigned char*p0=*pp;int q0=*qq;long maxm=d>0?(hi-p0):(p0-lo);
 for(int per=1;per<=maxper;per++){unsigned char rd[256],wr[256];int q=q0,ok=1;
  for(int j=0;j<per;j++){int a=p0[d*j];if(NX[q][a]<0||D[q][a]!=d){ok=0;break;}rd[j]=a;wr[j]=W[q][a];q=NX[q][a];}
  if(!ok||q!=q0)continue;long m=0;while(m<maxm&&p0[d*m]==rd[m%per])m++;long K=m/per;if(K<2)continue;
  if(m>=maxm){int z=1;for(int j=0;j<per;j++)if(rd[j])z=0;if(z){*runaway=1;return 1;}}
  for(long k=0;k<K;k++)for(int j=0;j<per;j++)p0[d*(k*per+j)]=wr[j];
  *pp=p0+d*K*per;*nn+=(u128)K*per;return 1;}
 return 0;}
static Res e_sweep(int maxper,int first,int every,double dl){Res r;memset(&r,0,sizeof r);unsigned char*t=calloc(TS,1),*p=t+TS/2;int q=0;u128 n=0;int lastd=0;u64 streak=0,next=first;long jumps=0;
 for(;;){for(int i=0;i<(1<<18);i++){int a=*p,nx=NX[q][a];if(nx<0){if(nx==-2){*p=W[q][a];n++;}r.status=1;goto done;}
   int d=D[q][a];*p=W[q][a];p+=d;q=nx;n++;
   if(d==lastd){if(++streak==next){int ru=0;if(sweep_try(&p,&q,&n,d,t+MARG,t+TS-MARG,&ru,maxper)){jumps++;if(ru){r.status=2;strcpy(r.note,"sweeps blank tape forever");goto done;}}next=every?next+every:next*2;}}
   else{lastd=d;streak=1;next=first;}}
  if(now()>dl)break;if(p<t+MARG||p>t+TS-MARG){r.status=3;break;}}
 done:r.steps=n;sprintf(r.note+strlen(r.note)," jumps=%ld",jumps);free(t);return r;}
/* ===== record recorder for time-series fits (python) ===== */
static Res e_rec(double dl){Res r;memset(&r,0,sizeof r);unsigned char*t=calloc(TS,1);long pos=TS/2,lo=pos,hi=pos;int q=0;u64 n=0;
 static u64 rt[2][4000];int rc[2]={0,0};
 for(;;){for(int i=0;i<(1<<20);i++){int a=t[pos],nx=NX[q][a];if(nx<0){if(nx==-2)n++;r.status=1;goto done;}
   t[pos]=W[q][a];pos+=D[q][a];q=nx;n++;int s=-1;if(pos<lo){lo=pos;s=0;}else if(pos>hi){hi=pos;s=1;}if(s>=0&&rc[s]<4000)rt[s][rc[s]++]=n;}
  if(now()>dl)break;if(pos<(long)MARG||pos>(long)(TS-MARG)){r.status=3;break;}}
 done:r.steps=n;printf("L:");for(int i=0;i<rc[0];i++)printf("%llu,",(unsigned long long)rt[0][i]);printf("\nR:");for(int i=0;i<rc[1];i++)printf("%llu,",(unsigned long long)rt[1][i]);printf("\n");free(t);return r;}
/* ===== part 2a: hashlife tree (hash-consed tape tree + memoised "run until head exits node") ===== */
typedef struct{u32 node;int8_t entry,q,dir,nq,flag,used;u32 nnode;u128 steps;}HM;
typedef struct{u32*l,*r;uint8_t*lev;u32 n,cap;u32*tab;u32 tmask;u32 blank[40];int j0;HM*memo;u32 mmask;u64 calls;double dl;int abort,mem;}HL;
typedef struct{u32 node;int8_t dir,q,flag;u128 steps;}HR;
static HL*hl_new(int j0,u32 cap){HL*h=calloc(1,sizeof(HL));h->cap=cap;h->l=calloc(cap,4);h->r=calloc(cap,4);h->lev=calloc(cap,1);h->tmask=(1u<<22)-1;h->tab=calloc(h->tmask+1,4);
 h->mmask=(1u<<20)-1;h->memo=calloc(h->mmask+1,sizeof(HM));h->n=3;h->lev[1]=h->lev[2]=0;h->j0=j0;h->dl=1e18;return h;}
static u32 hl_cons(HL*h,u32 l,u32 r){u64 x=sm(((u64)l<<32)|r);u32 i=x&h->tmask;
 for(;;){u32 id=h->tab[i];if(!id)break;if(h->l[id]==l&&h->r[id]==r)return id;i=(i+1)&h->tmask;}
 if(h->n>=h->cap){h->mem=1;h->abort=1;return l;}
 u32 id=h->n++;h->l[id]=l;h->r[id]=r;h->lev[id]=h->lev[l]+1;h->tab[i]=id;return id;}
static void hl_init_blank(HL*h){h->blank[0]=1;for(int j=1;j<=h->j0;j++)h->blank[j]=hl_cons(h,h->blank[j-1],h->blank[j-1]);}
static HR hl_ev(HL*h,u32 node,int entry,int q0){HR R;memset(&R,0,sizeof R);int lev=h->lev[node];
 if(lev==0){int a=(node==2);int nx=NX[q0][a];R.q=q0;R.node=node;if(nx<0){R.flag=1;if(nx==-2){R.node=W[q0][a]?2:1;R.steps=1;}return R;}
  R.node=W[q0][a]?2:1;R.dir=D[q0][a];R.q=nx;R.steps=1;return R;}
 u64 mk=sm(((u64)node<<8)|(entry<<5)|q0);HM*m=&h->memo[mk&h->mmask];
 if(m->used&&m->node==node&&m->entry==entry&&m->q==q0){R.node=m->nnode;R.dir=m->dir;R.q=m->nq;R.steps=m->steps;return R;}
 if(!(++h->calls&4095)&&now()>h->dl)h->abort=1;if(h->abort){R.flag=4;return R;}
 u32 A=h->l[node],B=h->r[node];int c=entry,e=entry,q=q0;u128 steps=0;u64 it=0;u32 sA=0,sB=0;int sc=-1,sq=-1;
 for(;;){HR r=hl_ev(h,c?B:A,e,q);if(r.flag==4){R.flag=4;return R;}
  if(c)B=r.node;else A=r.node;steps+=r.steps;q=r.q;
  if(r.flag){R.flag=r.flag;R.node=hl_cons(h,A,B);R.q=q;R.steps=steps;if(h->abort)R.flag=4;return R;}
  int d=r.dir;
  if(c==0&&d>0){c=1;e=0;}else if(c==1&&d<0){c=0;e=1;}
  else{R.node=hl_cons(h,A,B);R.dir=d;R.q=q;R.steps=steps;if(h->abort){R.flag=4;return R;}
   m=&h->memo[mk&h->mmask];m->used=1;m->node=node;m->entry=entry;m->q=q0;m->nnode=R.node;m->dir=d;m->nq=q;m->steps=steps;return R;}
  it++;if(A==sA&&B==sB&&c==sc&&q==sq){R.flag=2;R.node=node;R.steps=steps;return R;}
  if((it&(it-1))==0){sA=A;sB=B;sc=c;sq=q;}}}
/* ===== part 2b: generalised block-macro engine (RE) ===== */
typedef struct{u64 v;u128 c;}Run;typedef struct{Run*a;int n,cap;}Stk;
static void spush(Stk*s,u64 v,u128 c){if(!c)return;if(v==0&&s->n==0)return;if(s->n&&s->a[s->n-1].v==v){s->a[s->n-1].c+=c;return;}
 if(s->n==s->cap){s->cap=s->cap?s->cap*2:64;s->a=realloc(s->a,sizeof(Run)*s->cap);}s->a[s->n].v=v;s->a[s->n].c=c;s->n++;}
static u64 spop(Stk*s){if(!s->n)return 0;Run*r=&s->a[s->n-1];u64 v=r->v;if(--r->c==0)s->n--;return v;}
static void scopy(Stk*d,Stk*s){free(d->a);d->a=malloc(sizeof(Run)*(s->n+1));d->n=s->n;d->cap=s->n+1;memcpy(d->a,s->a,sizeof(Run)*s->n);}
typedef struct{int8_t st,dir,nms,known;u64 nv;u128 cost;}MT; /* st: 0 ok,1 halt,2 loop,3 too complex,4 aborted */
typedef struct{u64 v;int ms,used;MT m;}HE;
#define EVR 14
#define NH 8
#define EVN 1024
typedef struct{int used,ms;u64 cur;int nl,nr,n;u64 sym[EVR];int nrec;u128 c[NH][EVR];u128 t[NH];int ser,pend,ban,dc,dt;i128 cb[EVR][5];i128 tb[5];u64 J;}Ev;
typedef struct RE{int k,mode,small,phase,first;MT*tab;size_t NVs;HE*h;size_t hmask;HL*hl;
 Stk L,R;int ms;u64 cur;u128 steps,exact;u64 macro;int jumped,failed;u128 vsteps;long njumps,nver,nroll;
 int trig,dmax,roll;Ev*ev;int spms;u64 spcur;int sp_chosen;u64 vis_key[512];int vis_cnt[512];
 int ssq;u64 scur;Stk sL,sR;int hasss;
 Stk rl,rr;int rms;u64 rcur;u128 rsteps;int hasrb;MT pm;}RE;
static RE*re_new(int k,int mode,int phase,int trig,int dmax,int roll){RE*e=calloc(1,sizeof(RE));e->k=k;e->mode=mode;e->phase=phase;e->first=phase>0;e->trig=trig;e->dmax=dmax;e->roll=roll;
 if(mode==0&&k<=14){e->small=1;e->NVs=(size_t)1<<k;e->tab=calloc((size_t)2*NQ*e->NVs,sizeof(MT));}
 else{e->hmask=(1u<<19)-1;e->h=calloc(e->hmask+1,sizeof(HE));}
 if(mode==1){e->hl=hl_new(k,1u<<21);hl_init_blank(e->hl);}
 if(trig)e->ev=calloc(EVN,sizeof(Ev));return e;}
static void re_free(RE*e){free(e->tab);free(e->h);free(e->L.a);free(e->R.a);free(e->sL.a);free(e->sR.a);free(e->rl.a);free(e->rr.a);free(e->ev);
 if(e->hl){free(e->hl->l);free(e->hl->r);free(e->hl->lev);free(e->hl->tab);free(e->hl->memo);free(e->hl);}free(e);}
static void blk_sim(RE*e,int ms,u64 v,int pos0,MT*m){int k=e->k,q=ms>>1,pos=pos0;u64 val=v;u128 s=0;u64 cap=k<=14?(u64)NQ*k*(1ull<<k)+8:2000000;m->known=1;
 for(;;){int a=(val>>pos)&1,nx=NX[q][a];u64 bit=1ull<<pos;
  if(nx<0){if(nx==-2){val=(val&~bit)|((u64)W[q][a]<<pos);s++;}m->st=1;m->nv=val;m->cost=s;return;}
  val=(val&~bit)|((u64)W[q][a]<<pos);s++;pos+=D[q][a];q=nx;
  if(pos<0){m->dir=-1;m->nms=q*2+1;m->nv=val;m->cost=s;return;}
  if(pos>=k){m->dir=1;m->nms=q*2;m->nv=val;m->cost=s;return;}
  if(s>cap){m->st=(k<=14)?2:3;return;}}}
static void hl_trans(RE*e,int ms,u64 v,MT*m){HL*h=e->hl;u32 node=v?(u32)v:h->blank[h->j0];HR r=hl_ev(h,node,ms&1,ms>>1);m->known=1;
 if(r.flag==4){m->st=4;return;}
 u64 nv=(r.node==h->blank[h->j0])?0:r.node;m->nv=nv;m->cost=r.steps;
 if(r.flag==1){m->st=1;return;}if(r.flag==2){m->st=2;return;}
 m->dir=r.dir;m->nms=r.q*2+(r.dir>0?0:1);}
static MT*getmt(RE*e,int ms,u64 v){
 if(e->small){MT*m=&e->tab[(size_t)ms*e->NVs+v];if(!m->known)blk_sim(e,ms,v,(ms&1)?e->k-1:0,m);return m;}
 size_t i=sm(v*64+ms)&e->hmask;HE*h=&e->h[i];if(h->used&&h->v==v&&h->ms==ms)return &h->m;
 memset(h,0,sizeof(HE));h->used=1;h->v=v;h->ms=ms;
 if(e->mode==0)blk_sim(e,ms,v,(ms&1)?e->k-1:0,&h->m);else hl_trans(e,ms,v,&h->m);
 if(h->m.st==4)h->used=0;return &h->m;}
/* ---- longitudinal analysis: polynomial series in the event index, backward differences, rollback ---- */
static const u128 CAPV=(u128)1000000000000ULL*1000000000000ULL*100000ULL; /* 1e29 */
static i128 Cj(i128 J,int j){i128 r=1;for(int m=0;m<j;m++)r=r*(J+m)/(m+1);return r;}
static long double Cl(long double J,int j){long double r=1;for(int m=0;m<j;m++)r=r*(J+m)/(m+1);return r;}
static void shiftarr(const i128*a,int d,i128 J,i128*out){for(int i=0;i<5;i++){i128 s=0;if(i<=d)for(int j=0;i+j<=d;j++)s+=Cj(J,j)*a[i+j];out[i]=s;}}
static int magok(const i128*a,int d,i128 J){for(int i=0;i<=d;i++){long double s=0;for(int j=0;i+j<=d;j++){long double v=(long double)a[i+j];if(v<0)v=-v;s+=Cl((long double)J,j)*v;}if(s>1e33L)return 0;}return 1;}
static int fitdeg(const i128*x,int n,int dmax,i128*back){i128 tab[NH][NH];for(int j=0;j<n;j++)tab[0][j]=x[j];for(int i=1;i<n;i++)for(int j=0;j<n-i;j++)tab[i][j]=tab[i-1][j+1]-tab[i-1][j];
 for(int d=0;d<=dmax;d++){if(n-d-1<2)break;int ok=1;for(int j=0;j<n-d-1;j++)if(tab[d+1][j]!=0)ok=0;
  if(ok){for(int i=0;i<5;i++)back[i]=(i<=d&&i<n)?tab[i][n-1-i]:0;return d;}}return -1;}
static void re_snapshot(RE*e){scopy(&e->rl,&e->L);scopy(&e->rr,&e->R);e->rms=e->ms;e->rcur=e->cur;e->rsteps=e->steps;e->hasrb=1;}
static void re_rollback(RE*e){scopy(&e->L,&e->rl);scopy(&e->R,&e->rr);e->ms=e->rms;e->cur=e->rcur;e->steps=e->rsteps;}
static void event(RE*e){int nl=e->L.n,nr=e->R.n,n=nl+nr;if(n>EVR||n==0)return;u64 sym[EVR];u128 cnt[EVR];
 for(int i=0;i<nl;i++){sym[i]=e->L.a[nl-1-i].v;cnt[i]=e->L.a[nl-1-i].c;}for(int i=0;i<nr;i++){sym[nl+i]=e->R.a[nr-1-i].v;cnt[nl+i]=e->R.a[nr-1-i].c;}
 u64 h=sm(e->ms*131+e->cur*7+nl*17+nr);for(int i=0;i<n;i++)h=sm(h^sym[i]);Ev*E=&e->ev[h%EVN];
 int same=E->used&&E->ms==e->ms&&E->cur==e->cur&&E->nl==nl&&E->nr==nr&&!memcmp(E->sym,sym,n*8);
 if(!same){memset(E,0,sizeof(Ev));E->used=1;E->ms=e->ms;E->cur=e->cur;E->nl=nl;E->nr=nr;E->n=n;memcpy(E->sym,sym,n*8);}
 if(E->ban)return;
 if(E->ser&&E->pend){i128 nb[5],ntb[5];int ok=1;for(int i=0;i<n;i++){shiftarr(E->cb[i],E->dc,1,nb);if((i128)cnt[i]!=nb[0])ok=0;}
  shiftarr(E->tb,E->dt,1,ntb);if((i128)e->steps!=ntb[0])ok=0;
  if(ok){for(int i=0;i<n;i++){shiftarr(E->cb[i],E->dc,1,nb);memcpy(E->cb[i],nb,sizeof nb);}memcpy(E->tb,ntb,sizeof ntb);E->pend=0;e->nver++;e->vsteps=e->steps;}
  else if(e->roll&&e->hasrb){re_rollback(e);E->ban=1;E->ser=0;E->pend=0;e->nroll++;return;}
  else{e->failed=1;return;}}
 if(!E->ser){int m=E->nrec;if(m==NH){for(int j=0;j<NH-1;j++){memcpy(E->c[j],E->c[j+1],sizeof(E->c[0]));E->t[j]=E->t[j+1];}m=NH-1;}
  memcpy(E->c[m],cnt,n*sizeof(u128));E->t[m]=e->steps;E->nrec=m+1;
  if(E->nrec>=4){int nn=E->nrec;i128 x[NH],back[5];int dc=0,ok=1;i128 cbk[EVR][5];
   for(int i=0;i<n&&ok;i++){for(int j=0;j<nn;j++)x[j]=(i128)E->c[j][i];int d=fitdeg(x,nn,e->dmax,back);if(d<0){ok=0;break;}if(d>dc)dc=d;memcpy(cbk[i],back,sizeof back);}
   if(ok&&dc>=1){for(int j=0;j<nn;j++)x[j]=(i128)E->t[j];int dt=fitdeg(x,nn,e->dmax+1>4?4:e->dmax+1,back);
    if(dt>=0&&dt>=1){E->ser=1;E->pend=0;E->dc=dc;E->dt=dt;memcpy(E->cb,cbk,sizeof(cbk));memcpy(E->tb,back,sizeof back);E->J=4;}}}}
 if(E->ser&&!E->pend){u64 J=E->J;if(J>(1u<<28))J=1u<<28;i128 nb[5],ntb[5];
  for(;J>=2;J/=2){int ok=magok(E->tb,E->dt,(i128)J);for(int i=0;i<n&&ok;i++)ok=magok(E->cb[i],E->dc,(i128)J);
   if(ok){int pts[4]={(int)(J/4),(int)(J/2),(int)(3*J/4),(int)J};for(int pi=0;pi<4&&ok;pi++){i128 s=pts[pi];if(s<1)continue;
     for(int i=0;i<n;i++){shiftarr(E->cb[i],E->dc,s,nb);i128 thr=E->cb[i][1]<0?16:1;if(nb[0]<thr||(u128)nb[0]>CAPV){ok=0;break;}}
     shiftarr(E->tb,E->dt,s,ntb);if(ntb[0]<=(i128)e->steps||(u128)ntb[0]>CAPV)ok=0;}}
   if(ok)break;}
  if(J<2){E->ser=0;E->nrec=0;E->ban=1;return;}
  if(e->roll)re_snapshot(e);
  for(int i=0;i<n;i++){shiftarr(E->cb[i],E->dc,(i128)J,nb);memcpy(E->cb[i],nb,sizeof nb);u128 v=(u128)nb[0];if(i<nl)e->L.a[nl-1-i].c=v;else e->R.a[nr-1-(i-nl)].c=v;}
  shiftarr(E->tb,E->dt,(i128)J,ntb);memcpy(E->tb,ntb,sizeof ntb);
  if(!e->jumped){e->exact=e->steps;e->jumped=1;}e->steps=(u128)ntb[0];e->njumps++;E->pend=1;E->J=J*2;
  for(int j=0;j<EVN;j++)if(&e->ev[j]!=E)e->ev[j].used=0;}}
/* ---- run loop; returns 0 timeout,1 halt,2 nonhalt,5 saturated,6 extrapolation failed,8 too complex,9 memory ---- */
static int re_run(RE*e,double dl,char*note){if(e->hl)e->hl->dl=dl;
 for(;;){for(int it=0;it<(1<<12);it++){
   MT*m;int first=0;MT tmp;
   if(e->first){e->first=0;memset(&tmp,0,sizeof tmp);blk_sim(e,0,0,e->phase,&tmp);m=&tmp;first=1;}else m=getmt(e,e->ms,e->cur);
   if(m->st==4){if(e->hl&&e->hl->mem)return 9;return 0;}
   if(m->st==3)return 8;
   if(m->st==1){e->steps+=m->cost;return 1;}
   if(m->st==2){strcpy(note,"inner block loop forever");return 2;}
   int d=m->dir;Stk*fwd=d>0?&e->R:&e->L,*back=d>0?&e->L:&e->R;
   if(!first&&m->nms==e->ms){
    if(fwd->n&&fwd->a[fwd->n-1].v==e->cur){Run top=fwd->a[fwd->n-1];if(m->cost&&top.c+1>CAPV/m->cost)return 5;fwd->n--;e->steps+=(top.c+1)*m->cost;spush(back,m->nv,top.c+1);e->cur=spop(fwd);goto post;}
    if(!fwd->n&&e->cur==0){strcpy(note,"runs over blank forever");return 2;}}
   e->steps+=m->cost;spush(back,m->nv,1);e->cur=spop(fwd);e->ms=m->nms;
   post:e->macro++;
   if(e->steps>CAPV)return 5;
   if((e->macro&(e->macro-1))==0){e->hasss=1;scopy(&e->sL,&e->L);scopy(&e->sR,&e->R);e->ssq=e->ms;e->scur=e->cur;}
   else if(e->hasss&&e->ms==e->ssq&&e->cur==e->scur&&e->L.n==e->sL.n&&e->R.n==e->sR.n&&!memcmp(e->L.a,e->sL.a,sizeof(Run)*e->L.n)&&!memcmp(e->R.a,e->sR.a,sizeof(Run)*e->R.n)){strcpy(note,"exact cycle of run-length configuration");return 2;}
   if(e->trig==1){if(!fwd->n&&e->cur==0){event(e);if(e->failed)return 6;}}
   else if(e->trig==2){int tot=e->L.n+e->R.n;
    if(!e->sp_chosen){if(tot<=EVR){u64 key=(u64)e->ms*1000003u+e->cur;size_t i=sm(key)&511;if(e->vis_cnt[i]&&e->vis_key[i]!=key)e->vis_cnt[i]=0;e->vis_key[i]=key;e->vis_cnt[i]++;}
     if(e->macro==3000){int bi=0;for(int i=1;i<512;i++)if(e->vis_cnt[i]>e->vis_cnt[bi])bi=i;u64 key=e->vis_key[bi];e->spms=(int)(key/1000003u);e->spcur=key%1000003u;e->sp_chosen=1;
       /* decode: cur may exceed 1000003 for big blocks; fall back to ms only matching */ if(e->vis_cnt[bi]==0)e->sp_chosen=-1;}}
    else if(e->sp_chosen==1&&e->ms==e->spms&&(e->cur%1000003u)==e->spcur&&tot<=EVR){event(e);if(e->failed)return 6;}}
  }
  if(now()>dl)return 0;}}
static Res re_res(RE*e,int st,char*note){Res r;memset(&r,0,sizeof r);r.status=st;strncpy(r.note,note,150);
 if(e->jumped){r.steps=e->exact;r.ext=e->failed?e->vsteps:e->steps;sprintf(r.note+strlen(r.note)," jumps=%ld verified=%ld rollbacks=%ld%s",e->njumps,e->nver,e->nroll,e->failed?" FAILED":"");
  if(st==1||st==2){r.status=7;strcat(r.note," UNVERIFIED extrapolated verdict");}}
 else r.steps=e->steps;if(st==6)r.status=0;return r;}
/* ===== part 3: exact re-blocking, controllers (select / multi / ensemble / variable / smart / phase) ===== */
typedef struct{u64 pat;int len;u128 cnt;}Seg;typedef struct{Seg*a;int s,e,cap;}Str;
static u64 mask(int n){return n>=64?~0ull:((1ull<<n)-1);}
static void str_init(Str*t){t->cap=256;t->a=malloc(sizeof(Seg)*t->cap);t->s=t->e=128;}
static int prim(u64 p,int len){for(int d=1;d<=len;d++){if(len%d)continue;u64 q=p&mask(d),rep=0;for(int i=0;i<len;i+=d)rep|=q<<i;if(rep==(p&mask(len)))return d;}return len;}
static void str_push(Str*t,u64 pat,int len,u128 cnt){if(!cnt||len<=0)return;int d=prim(pat,len);pat&=mask(d);cnt*=(u128)(len/d);len=d;
 if(t->e>t->s){Seg*b=&t->a[t->e-1];if(b->pat==pat&&b->len==len){b->cnt+=cnt;return;}}
 if(t->e==t->cap){t->cap*=2;t->a=realloc(t->a,sizeof(Seg)*t->cap);}t->a[t->e++]=(Seg){pat,len,cnt};}
static void str_pushfront(Str*t,u64 pat,int len,u128 cnt){if(t->s==0){int n=t->e;Seg*na=malloc(sizeof(Seg)*(t->cap+128));memcpy(na+128,t->a,sizeof(Seg)*n);free(t->a);t->a=na;t->cap+=128;t->s=128;t->e=128+n;}t->a[--t->s]=(Seg){pat,len,cnt};}
static void str_trim(Str*t){while(t->e>t->s&&(t->a[t->e-1].pat&mask(t->a[t->e-1].len))==0)t->e--;}
static u64 str_take(Str*t,int m){u64 out=0;int ol=0;
 while(ol<m){if(t->s==t->e){ol=m;break;}Seg g=t->a[t->s];int l=g.len,need=m-ol;
  if((u128)need>=(u128)l*g.cnt){for(u128 r=0;r<g.cnt;r++){out|=(g.pat&mask(l))<<ol;ol+=l;}t->s++;}
  else{int k=need/l,r=need%l;for(int i=0;i<k;i++){out|=(g.pat&mask(l))<<ol;ol+=l;}
   if(r){out|=(g.pat&mask(r))<<ol;ol+=r;u128 rest=g.cnt-k-1;t->s++;if(rest>0)str_pushfront(t,g.pat,l,rest);str_pushfront(t,g.pat>>r,l-r,1);}
   else t->a[t->s].cnt=g.cnt-k;}}
 return out;}
static int conv_side(Str*st,int m,u128 cap,Run**outp,int*np){Run*out=NULL;int n=0,oc=0;u128 nb=0;
#define ADD(blk,cnt) {u128 cc=(cnt);if(cc){if(n&&out[n-1].v==(u64)(blk))out[n-1].c+=cc;else{if(n==oc){oc=oc?oc*2:16;out=realloc(out,sizeof(Run)*oc);}out[n].v=(blk);out[n].c=cc;n++;}}}
 while(st->s<st->e){Seg*g=&st->a[st->s];int l=g->len;u128 c=g->cnt;
  if(m%l==0&&c>=(u128)(m/l)){int k=m/l;u128 q=c/k,r=c%k;u64 blk=0;for(int i=0;i<k;i++)blk|=(g->pat&mask(l))<<(i*l);ADD(blk,q);
   if(r){g->cnt=r;u64 b2=str_take(st,m);ADD(b2,1);}else st->s++;continue;}
  if(c*l/m+1>cap){free(out);return -1;}u64 b=str_take(st,m);ADD(b,1);nb++;if(nb>cap){free(out);return -1;}}
 while(n&&out[n-1].v==0)n--;*outp=out;*np=n;return 0;}
static u64 rev(u64 v,int n){u64 r=0;for(int i=0;i<n;i++)if((v>>i)&1)r|=1ull<<(n-1-i);return r;}
static int reblock(RE*s,RE*d){int n=s->k,m=d->k;int off=(s->ms&1)?n-1:0;u64 cur=s->cur;Str R,Lf;str_init(&R);str_init(&Lf);
 if(n-off-1>0)str_push(&R,cur>>(off+1),n-off-1,1);
 for(int i=s->R.n-1;i>=0;i--)str_push(&R,s->R.a[i].v,n,s->R.a[i].c);
 if(off>0)str_push(&Lf,rev(cur&mask(off),off),off,1);
 for(int i=s->L.n-1;i>=0;i--)str_push(&Lf,rev(s->L.a[i].v,n),n,s->L.a[i].c);
 str_trim(&R);str_trim(&Lf);u64 head=((cur>>off)&1)|(m>1?(str_take(&R,m-1)<<1):0);
 Run*ro=NULL,*lo=NULL;int nr=0,nl=0;
 if(conv_side(&R,m,100000,&ro,&nr)<0||conv_side(&Lf,m,100000,&lo,&nl)<0){free(R.a);free(Lf.a);return -1;}
 d->R.n=0;d->L.n=0;for(int i=nr-1;i>=0;i--)spush(&d->R,ro[i].v,ro[i].c);for(int i=nl-1;i>=0;i--)spush(&d->L,rev(lo[i].v,m),lo[i].c);
 d->ms=(s->ms>>1)*2;d->cur=head;d->steps=s->steps;d->macro=s->macro;d->hasss=0;d->first=0;
 free(R.a);free(Lf.a);free(ro);free(lo);return 0;}
/* ---- expand a configuration to cells (for analysis), capped ---- */
static int expand_cells(RE*e,unsigned char**out,long*len,long maxc){if(e->mode)return -1;int k=e->k;u128 tot=(u128)k;for(int i=0;i<e->L.n;i++)tot+=e->L.a[i].c*k;for(int i=0;i<e->R.n;i++)tot+=e->R.a[i].c*k;if(tot>(u128)maxc)return -1;
 unsigned char*c=malloc((size_t)tot+8);long p=0;for(int i=0;i<e->L.n;i++)for(u128 r=0;r<e->L.a[i].c;r++)for(int j=0;j<k;j++)c[p++]=(e->L.a[i].v>>j)&1;
 for(int j=0;j<k;j++)c[p++]=(e->cur>>j)&1;for(int i=e->R.n-1;i>=0;i--)for(u128 r=0;r<e->R.a[i].c;r++)for(int j=0;j<k;j++)c[p++]=(e->R.a[i].v>>j)&1;*out=c;*len=p;return 0;}
static int tape_periods(const unsigned char*c,long n,int*chosen){double cov[49];double best=0;for(int p=1;p<=48;p++){long seg=0,tot=0;for(long i=0;i+p<n;i++){if(c[i]==c[i+p])seg++;else{if(seg>=2*p+12)tot+=seg+p;seg=0;}}if(seg>=2*p+12)tot+=seg+p;cov[p]=(double)tot/(n?n:1);if(cov[p]>best)best=cov[p];}
 int nc=0;for(int p=1;p<=48&&nc<3;p++){if(cov[p]>=0.3&&cov[p]>=0.6*best){int mult=0;for(int i=0;i<nc;i++)if(p%chosen[i]==0)mult=1;if(!mult)chosen[nc++]=p;}}return nc;}
static int gcdi(int a,int b){return b?gcdi(b,a%b):a;}
static int cand_sizes(int*per,int np,int*out){int n=0;int base[5]={1,2,3,4,6};
#define ADDC(x) {int xx=(x);if(xx>=1&&xx<=64){int f=0;for(int i=0;i<n;i++)if(out[i]==xx)f=1;if(!f&&n<24)out[n++]=xx;}}
 for(int i=0;i<5;i++)ADDC(base[i]);for(int i=0;i<np;i++)ADDC(per[i]);for(int i=0;i<np;i++)for(int j=i+1;j<np;j++)ADDC(per[i]/gcdi(per[i],per[j])*per[j]);int n0=n;for(int i=0;i<n0;i++)ADDC(2*out[i]);return n;}
static int analyse(int*cands){unsigned char*t=calloc(1<<20,1);long pos=1<<19,lo=pos,hi=pos;int q=0;int lastd=0;long runlen=0;int states[4096];int ns=0;int sweepc[49]={0};
 for(int i=0;i<150000;i++){int a=t[pos],nx=NX[q][a];if(nx<0)break;t[pos]=W[q][a];int d=D[q][a];pos+=d;if(pos<lo)lo=pos;if(pos>hi)hi=pos;if(pos<4||pos>(1<<20)-4)break;
  if(d==lastd){runlen++;if(ns<4096)states[ns++]=q;}else{if(runlen>=90&&ns>=30){int*st=states+8;int m=ns-8;for(int p=1;p<=48;p++){if(m<3*p)break;int ok=1;for(int j=0;j+p<m;j++)if(st[j]!=st[j+p]){ok=0;break;}if(ok){sweepc[p]++;break;}}}runlen=1;lastd=d;ns=0;states[ns++]=q;}q=nx;}
 int chosen[8];int nc=tape_periods(t+lo,hi-lo+1,chosen);int per[8],np=0;for(int i=0;i<nc;i++)per[np++]=chosen[i];
 for(int r=0;r<3;r++){int b=0;for(int p=1;p<=48;p++)if(sweepc[p]>sweepc[b])b=p;if(b&&sweepc[b]>0&&np<7){per[np++]=b;sweepc[b]=0;}}free(t);return cand_sizes(per,np,cands);}
/* ---- terminal handling ---- */
static int terminal(int st){return st==1||st==2||st==5;}
static Res fin_res(RE*e,int st,char*note,const char*tag){Res r=re_res(e,st,note);char b[40];sprintf(b," %s",tag);strncat(r.note,b,40);return r;}
static Res ctl_select(const int*ks,const int*phs,int nk,int mode,double dl,double frac){RE*es[24];int al[24];int na=nk;double t0=now(),ph=(dl-t0)*frac;char note[200]="";Res r;memset(&r,0,sizeof r);
 for(int i=0;i<nk;i++){es[i]=re_new(ks[i],mode,phs?phs[i]:0,0,1,0);al[i]=1;}
 for(int rd=0;rd<3&&na>1;rd++){double per=ph/3/na;
  for(int i=0;i<nk;i++){if(!al[i])continue;int st=re_run(es[i],now()+per,note);
   if(terminal(st)){char tg[32];sprintf(tg,"k=%d%s",ks[i],phs?"p":"");return fin_res(es[i],st,note,tg);}
   if(st==8||st==9){al[i]=0;na--;}}
  if(na<=1)break;int keep=(na+1)/2;
  while(na>keep){int w=-1;for(int i=0;i<nk;i++)if(al[i]&&(w<0||es[i]->steps<es[w]->steps))w=i;al[w]=0;na--;}}
 int w=-1;for(int i=0;i<nk;i++)if(al[i]&&(w<0||es[i]->steps>es[w]->steps))w=i;
 if(w<0){r.status=8;strcpy(r.note,"all candidate sizes too complex");return r;}
 int st=re_run(es[w],dl,note);char tg[32];sprintf(tg,"k=%d%s",ks[w],phs?"p":"");return fin_res(es[w],st,note,tg);}
static Res ctl_multi(const int*ks,int nk,int dynamic,double dl){RE*es[8];int n=nk;char note[200]="";Res r;memset(&r,0,sizeof r);for(int i=0;i<nk;i++)es[i]=re_new(ks[i],0,0,0,1,0);
 int rounds=0;long migr=0,spawns=0;
 for(;;){rounds++;for(int i=0;i<n;i++){int st=re_run(es[i],now()+0.012,note);if(terminal(st)){char tg[40];sprintf(tg,"k=%d migr=%ld spawn=%ld",es[i]->k,migr,spawns);return fin_res(es[i],st,note,tg);}
   if(st==8||st==9){re_free(es[i]);es[i]=es[--n];i--;if(n==0){r.status=8;return r;}}}
  int ld=0;for(int i=1;i<n;i++)if(es[i]->steps>es[ld]->steps)ld=i;
  for(int i=0;i<n;i++)if(i!=ld&&2*es[ld]->steps>3*es[i]->steps){if(reblock(es[ld],es[i])==0)migr++;}
  if(dynamic&&rounds%4==0){unsigned char*c;long len;if(expand_cells(es[ld],&c,&len,400000)==0&&len>=40){int ch[8];int nc=tape_periods(c,len,ch);free(c);int cand[24];int cn=cand_sizes(ch,nc,cand);
    for(int ci=0;ci<cn;ci++){int p=cand[ci];if(p<5&&p!=ch[0])continue;int have=0;for(int i=0;i<n;i++)if(es[i]->k==p)have=1;if(have)continue;
     if(n>=5){int w=-1;for(int i=0;i<n;i++)if(i!=ld&&(w<0||es[i]->steps<es[w]->steps))w=i;if(w<0)break;re_free(es[w]);es[w]=es[--n];if(ld==n)ld=w;}
     RE*ne=re_new(p,0,0,0,1,0);if(reblock(es[ld],ne)==0){es[n++]=ne;spawns++;}else re_free(ne);break;}}else if(len>0&&0)free(c);}
  if(now()>dl){ld=0;for(int i=1;i<n;i++)if(es[i]->steps>es[ld]->steps)ld=i;char tg[40];sprintf(tg,"k=%d migr=%ld spawn=%ld",es[ld]->k,migr,spawns);return fin_res(es[ld],0,note,tg);}}}
static Res ctl_var(const int*ks,int nk,double dl){RE*es[16];char note[200]="";Res r;memset(&r,0,sizeof r);for(int i=0;i<nk;i++)es[i]=re_new(ks[i],0,0,0,1,0);
 int cur=0;for(int i=0;i<nk;i++)if(ks[i]==6)cur=i;int rnd=0;long sw=0;
 for(;;){rnd++;int st=re_run(es[cur],now()+0.025,note);if(terminal(st)){char tg[40];sprintf(tg,"k=%d switches=%ld",ks[cur],sw);return fin_res(es[cur],st,note,tg);}
  if(st==8||st==9){r.status=8;return r;}
  if(rnd%3==0){int best=-1;u128 bs=0;for(int i=0;i<nk;i++){if(i==cur)continue;if(reblock(es[cur],es[i])<0)continue;int s2=re_run(es[i],now()+0.008,note);
    if(terminal(s2)){char tg[40];sprintf(tg,"k=%d switches=%ld",ks[i],sw+1);return fin_res(es[i],s2,note,tg);}if(s2==8||s2==9)continue;if(es[i]->steps>bs){bs=es[i]->steps;best=i;}}
   if(best>=0&&5*bs>6*es[cur]->steps){if(reblock(es[best],es[cur])==0){/* adopt best's progress into the lineage object of that size */}cur=best;sw++;}}
  if(now()>dl){char tg[40];sprintf(tg,"k=%d switches=%ld",ks[cur],sw);return fin_res(es[cur],0,note,tg);}}}
static Res lone(int k,int mode,int phase,int trig,int dmax,int roll,double dl){char note[200]="";RE*e=re_new(k,mode,phase,trig,dmax,roll);int st=re_run(e,dl,note);Res r=re_res(e,st,note);return r;}
int main(int c,char**v){if(c<4){fprintf(stderr,"usage\n");return 2;}strncpy(CODE,v[2],159);parse(CODE);double dl=now()+atof(v[3]);const char*T=v[1];Res r;memset(&r,0,sizeof r);
 if(!strcmp(T,"plain"))r=e_plain(dl);else if(!strcmp(T,"thread"))r=e_thread(dl);else if(!strcmp(T,"bits"))r=e_bits(dl);else if(!strcmp(T,"regc"))r=e_regc(dl);else if(!strcmp(T,"packed"))r=e_packed(dl);else if(!strcmp(T,"bitscan"))r=e_bitscan(dl);
 else if(!strcmp(T,"jit"))r=e_jit(dl);else if(!strcmp(T,"jitscan"))r=e_jitscan(dl);else if(!strcmp(T,"win6"))r=e_window(6,dl);else if(!strcmp(T,"win10"))r=e_window(10,dl);else if(!strcmp(T,"cascade"))r=e_cascade(dl);
 else if(!strcmp(T,"sweep"))r=e_sweep(40,24,0,dl);else if(!strcmp(T,"sweepx"))r=e_sweep(200,12,64,dl);else if(!strcmp(T,"rec"))r=e_rec(dl);
 else if(!strcmp(T,"mac6"))r=lone(6,0,0,0,1,0,dl);else if(!strncmp(T,"mac",3)&&atoi(T+3)>0)r=lone(atoi(T+3),0,0,0,1,0,dl);
 else if(!strcmp(T,"macopt")){int ks[14];for(int i=0;i<14;i++)ks[i]=i+1;r=ctl_select(ks,NULL,14,0,dl,0.35);}
 else if(!strcmp(T,"macbig")){int ks[8]={15,16,20,24,32,40,48,64};r=ctl_select(ks,NULL,8,0,dl,0.35);}
 else if(!strcmp(T,"phase")){int ks[8],ph[8];for(int i=0;i<8;i++){ks[i]=8;ph[i]=i;}r=ctl_select(ks,ph,8,0,dl,0.35);}
 else if(!strcmp(T,"smart")){int cand[24];int n=analyse(cand);r=ctl_select(cand,NULL,n,0,dl,0.35);}
 else if(!strcmp(T,"multi")){int ks[4]={3,6,12,24};r=ctl_multi(ks,4,0,dl);}
 else if(!strcmp(T,"ens")){int ks[3]={2,3,6};r=ctl_multi(ks,3,1,dl);}
 else if(!strcmp(T,"var")){int ks[8]={2,3,4,6,8,12,16,24};r=ctl_var(ks,8,dl);}
 else if(!strcmp(T,"hl6"))r=lone(6,1,0,0,1,0,dl);else if(!strcmp(T,"hl10"))r=lone(10,1,0,0,1,0,dl);
 else if(!strcmp(T,"hlauto")){int ks[5]={4,6,8,10,12};r=ctl_select(ks,NULL,5,1,dl,0.35);}
 else if(!strcmp(T,"lgedge"))r=lone(6,0,0,1,1,0,dl);else if(!strcmp(T,"lgroll"))r=lone(12,0,0,1,1,1,dl);else if(!strcmp(T,"lgsync"))r=lone(6,0,0,2,1,1,dl);else if(!strcmp(T,"lgquad"))r=lone(6,0,0,1,2,1,dl);
 else{fprintf(stderr,"bad tool\n");return 2;}
 char a[48],b[48];p128(r.steps,a);p128(r.ext,b);printf("RES status=%d steps=%s log=%.3f ext=%s extlog=%.3f note=%s\n",r.status,a,lg(r.steps),b,lg(r.ext),r.note);return 0;}

