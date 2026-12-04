// hl3.cpp - generalised two-sided UNBOUNDED hashlife for k-symbol Turing machines.
//   usage: hl3 CODE secs [maxn_log2=24] [B=1] [r=2] [s=0] [wlog=16] [phase=21845] [slot=0]
//   prints: RES status=.. steps=.. log=.. level=.. width=.. nodes=.. gcs=.. ...
//   status: 1 HALT (exact), 0 timeout (steps = valid lower bound), 7 provably loops forever inside a leaf, 8 cap, 9 memory
// Generalisation of hl2 (binary tree, 1-cell leaves, 2^l widths) to a tree with free shape parameters:
//   B  cells in a leaf (1..21).  Leaves are memoised macro-blocks (run until the head leaves the block).
//   r  branching factor (2..8): a node is r children of the previous level.
//   s  separator cells between consecutive children (raw cells stored in the node): s=1,r=2 gives widths 2^n(B+1)-1,
//      i.e. one away from a power of two.  Node width: w_0=B, w_{l+1}=r*w_l+(r-1)*s, so w_l = r^l (B+s) - s.
//   wlog, phase: initial root width ~2^wlog, head starts at phase/65536 of the root.
//   slot: 0 = grow the root with the old root at the edge opposite the exit; 1 = old root near the middle.
// Step convention as hl2/fast.c: transitions executed, the halting transition is not counted.
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <cstdint>
#include <cmath>
#include <time.h>
using namespace std;
typedef unsigned long long u64; typedef unsigned __int128 u128;
static int Q,K,W[8][8],D[8][8],NX[8][8];
static double now(){timespec t;clock_gettime(CLOCK_MONOTONIC,&t);return t.tv_sec+t.tv_nsec*1e-9;}
static void p128(u128 x,char*b){if(!x){strcpy(b,"0");return;}char t[48];int n=0;while(x){t[n++]='0'+(int)(x%10);x/=10;}for(int i=0;i<n;i++)b[i]=t[n-1-i];b[n]=0;}
static double lg(u128 x){return x?(double)log10l((long double)x):0.0;}
static bool parse(const char*c){const char*e=strchr(c,'_');int len=e?(int)(e-c):(int)strlen(c);if(len%3)return false;K=len/3;Q=0;const char*p=c;
  while(*p&&Q<8){for(int a=0;a<K;a++){W[Q][a]=p[0]=='-'?0:p[0]-'0';D[Q][a]=p[1]=='L'?-1:1;NX[Q][a]=p[2]=='-'?-1:p[2]-'A';p+=3;}Q++;if(*p=='_')p++;}
  return K>=2&&K<=8;}
#define RMAX 8
struct Frame{uint32_t ch[RMAX];u64 bits;};
struct Ent{u128 steps;uint32_t nblk;int8_t nq,ex,status;};
static int B=1,R=2,S=0,NSEG; static int SEGK[40]; static u128 WID[140]; static int LCAP;
static uint32_t MAXN;static uint8_t*NLEV;static uint32_t*NCH;static u64*NBITS;static uint32_t*NHT;static size_t NHS;static uint32_t NN;static bool OOM=false,ABORT=false,LOOPPROOF=false;
struct MemoE{u128 steps;uint32_t node,nblk;int8_t e,q,nq,ex,status,used;};
static MemoE*HM;static size_t HMS;static double DLN;static u64 hlcalls=0,memohit=0;static u128 ACC=0;
static uint32_t BL[140];static bool LEAFMEMO=true;static u64 LEAFCAP;
static inline u64 mix(u64 h){h^=h>>29;h*=0xBF58476D1CE4E5B9ull;h^=h>>32;h*=0x94D049BB133111EBull;h^=h>>29;return h;}
static inline u64 hnode(int lev,const Frame&f){u64 h=mix(f.bits*0x9E3779B97F4A7C15ull+lev+1);for(int i=0;i<R;i++)h=mix(h^(f.ch[i]*0xC2B2AE3D27D4EB4Full+i));return h;}
static uint32_t mk(int lev,const Frame&f){
  size_t i=hnode(lev,f)&(NHS-1);
  while(NHT[i]){uint32_t id=NHT[i]-1;
    if(NLEV[id]==lev&&NBITS[id]==f.bits){const uint32_t*c=NCH+(size_t)id*R;int ok=1;for(int j=0;j<R;j++)if(c[j]!=f.ch[j]){ok=0;break;}if(ok)return id;}
    i=(i+1)&(NHS-1);}
  if(NN>=MAXN){OOM=true;return 0;}
  uint32_t id=NN++;NLEV[id]=lev;NBITS[id]=f.bits;uint32_t*c=NCH+(size_t)id*R;for(int j=0;j<R;j++)c[j]=f.ch[j];NHT[i]=id+1;return id;}
static inline Frame load(uint32_t id){Frame f;const uint32_t*c=NCH+(size_t)id*R;for(int j=0;j<R;j++)f.ch[j]=c[j];for(int j=R;j<RMAX;j++)f.ch[j]=0;f.bits=NBITS[id];return f;}
static void mkblanks(){Frame f;memset(&f,0,sizeof f);BL[0]=mk(0,f);for(int l=1;l<=LCAP+1&&l<139;l++){Frame g;memset(&g,0,sizeof g);for(int j=0;j<R;j++)g.ch[j]=BL[l-1];BL[l]=mk(l,g);}}
static const long BOUNCE=1L<<60;
static Ent hlrun(int lev,uint32_t node,int e,int q);
// run a leaf from cell position p in the block
static Ent leafRun(uint32_t node,int p,int q){
  Ent r;memset(&r,0,sizeof r);u64 bits=NBITS[node];unsigned char c[24];for(int i=0;i<B;i++)c[i]=(bits>>(3*i))&7;u64 s=0;
  for(;;){int sym=c[p];int nx=NX[q][sym];if(nx<0){r.status=1;r.steps=s;return r;}
    c[p]=W[q][sym];p+=D[q][sym];q=nx;s++;
    if(p<0){r.ex=0;break;}if(p>=B){r.ex=1;break;}
    if(s>=LEAFCAP){ if(LEAFCAP<(1ull<<40))LOOPPROOF=true; r.status=3;return r;}}
  Frame f;memset(&f,0,sizeof f);for(int i=0;i<B;i++)f.bits|=(u64)c[i]<<(3*i);
  r.nblk=mk(0,f);if(OOM){r.status=3;return r;}r.nq=q;r.steps=s;return r;}
// process segment idx of a node frame: child -> recursive run; separator cell -> one raw transition.  returns 0 ok, else status
static inline int segRun(int lev,Frame&f,int idx,int ent,int&q,u128&s,int&ex){
  int k=SEGK[idx];
  if(k>=0){Ent t=hlrun(lev-1,f.ch[k],ent,q);
    if(t.status){if(t.status==1){s+=t.steps;return 1;}return t.status;}
    u128 ns=s+t.steps;if(ns<s)return 8;s=ns;f.ch[k]=t.nblk;q=t.nq;ex=t.ex;return 0;}
  int j=-1-k;int sym=(f.bits>>(3*j))&7;int nx=NX[q][sym];if(nx<0)return 1;
  f.bits=(f.bits&~(7ull<<(3*j)))|((u64)W[q][sym]<<(3*j));ex=D[q][sym]>0;q=nx;s+=1;return 0;}
static Ent drive(int lev,Frame f,int idx,int ent,int q,u128 s,int ex,bool processed){
  Ent r;memset(&r,0,sizeof r);int st;
  if(!processed){st=segRun(lev,f,idx,ent,q,s,ex);if(st){r.status=st;r.steps=s;if(st!=1&&ABORT)ACC+=s;return r;}}
  long it=0;
  for(;it<BOUNCE;it++){int ni=ex?idx+1:idx-1;if(ni<0||ni>=NSEG)break;idx=ni;ent=ex?0:1;
    st=segRun(lev,f,idx,ent,q,s,ex);if(st){r.status=st;r.steps=s;if(st!=1&&ABORT)ACC+=s;return r;}}
  if(it>=BOUNCE){r.status=3;return r;}
  r.nblk=mk(lev,f);if(OOM){r.status=3;return r;}r.nq=q;r.steps=s;r.ex=ex;return r;}
static Ent hlrun(int lev,uint32_t node,int e,int q){
  Ent r;memset(&r,0,sizeof r);
  if(ABORT||OOM){r.status=3;return r;}
  if(!(++hlcalls&0x3FFF)&&now()>DLN){ABORT=true;r.status=3;return r;}
  MemoE*mp=0;
  if(lev>0||LEAFMEMO){mp=&HM[mix((u64)node*0x9E3779B97F4A7C15ull+(u64)(q*2+e+1))&(HMS-1)];MemoE&m=*mp;
    if(m.used&&m.node==node&&m.e==e&&m.q==q){memohit++;r.steps=m.steps;r.nblk=m.nblk;r.nq=m.nq;r.ex=m.ex;r.status=m.status;return r;}}
  Ent t;
  if(lev==0)t=leafRun(node,e==0?0:B-1,q);
  else{Frame f=load(node);int idx=e==0?0:NSEG-1;t=drive(lev,f,idx,e,q,0,0,false);}
  if(mp&&!ABORT&&!OOM&&(t.status==0||t.status==1)){MemoE&m=*mp;m.used=1;m.node=node;m.e=e;m.q=q;m.steps=t.steps;m.nblk=t.nblk;m.nq=t.nq;m.ex=t.ex;m.status=t.status;}
  return t;}
// run from an arbitrary head position inside a node
static Ent runAt(int lev,uint32_t node,u128 pos,int q){
  Ent r;memset(&r,0,sizeof r);
  if(pos==0)return hlrun(lev,node,0,q);
  if(pos==WID[lev]-1)return hlrun(lev,node,1,q);
  if(lev==0){Ent t=leafRun(node,(int)pos,q);if(t.status==3&&ABORT){}return t;}
  if(ABORT||OOM){r.status=3;return r;}
  Frame f=load(node);u128 off=0;int idx=0;
  for(;idx<NSEG;idx++){u128 w=SEGK[idx]>=0?WID[lev-1]:1;if(pos<off+w)break;off+=w;}
  u128 s=0;int q2=q;int ex=0;int k=SEGK[idx];
  if(k>=0){Ent t=runAt(lev-1,f.ch[k],pos-off,q);
    if(t.status){r.status=t.status;if(t.status==1)r.steps=t.steps;return r;}
    s=t.steps;f.ch[k]=t.nblk;q2=t.nq;ex=t.ex;}
  else{int st=segRun(lev,f,idx,0,q2,s,ex);if(st){r.status=st;r.steps=s;return r;}}
  return drive(lev,f,idx,0,q2,s,ex,true);}
// ---- copying GC ----
static uint8_t*OLEV;static uint32_t*OCH;static u64*OBITS;static uint32_t*REM;
static uint32_t cp(uint32_t o){if(REM[o])return REM[o]-1;Frame f;const uint32_t*c=OCH+(size_t)o*R;int lev=OLEV[o];
  for(int j=0;j<R;j++)f.ch[j]=0;f.bits=OBITS[o];if(lev>0)for(int j=0;j<R;j++)f.ch[j]=cp(c[j]);
  uint32_t id=mk(lev,f);REM[o]=id+1;return id;}
static u64 gcs=0;
static void gc(uint32_t&A){
  OLEV=NLEV;OCH=NCH;OBITS=NBITS;uint32_t*oh=NHT;uint32_t oldN=NN;
  NLEV=(uint8_t*)calloc(MAXN,1);NCH=(uint32_t*)calloc((size_t)MAXN*R,4);NBITS=(u64*)calloc(MAXN,8);NHT=(uint32_t*)calloc(NHS,4);REM=(uint32_t*)calloc(oldN+1,4);NN=0;OOM=false;
  A=cp(A);mkblanks();
  free(OLEV);free(OCH);free(OBITS);free(oh);free(REM);memset(HM,0,HMS*sizeof(MemoE));gcs++;}
int main(int argc,char**argv){
  if(argc<3){fprintf(stderr,"usage: hl3 CODE secs [maxn_log2=24] [B=1] [r=2] [s=0] [wlog=16] [phase=21845] [slot=0]\n");return 2;}
  if(!parse(argv[1])){puts("RES status=4 note=parse");return 2;}
  DLN=now()+atof(argv[2]);int mb=argc>3?atoi(argv[3]):24;B=argc>4?atoi(argv[4]):1;R=argc>5?atoi(argv[5]):2;S=argc>6?atoi(argv[6]):0;int wlog=argc>7?atoi(argv[7]):16;u64 phase=argc>8?atoll(argv[8]):21845;int slot=argc>9?atoi(argv[9]):0;int trace=argc>10?atoi(argv[10]):0;
  if(B<1||B>21||R<2||R>RMAX||S<0||(R-1)*S>21||wlog<1||wlog>90||phase>=65536||mb<12||mb>28){puts("RES status=4 note=badparam");return 2;}
  NSEG=R+(R-1)*S;{int i=0;for(int c=0;c<R;c++){SEGK[i++]=c;if(c<R-1)for(int j=0;j<S;j++)SEGK[i++]=-1-(c*S+j);}}
  WID[0]=B;LCAP=0;for(int l=1;l<139;l++){WID[l]=WID[l-1]*R+(u128)(R-1)*S;if(WID[l]>((u128)1<<100)){break;}LCAP=l;}
  { double bound=(double)Q*B*pow((double)K,B);LEAFCAP=bound<(double)(1ull<<34)?(u64)bound+2:(1ull<<34); }
  LEAFMEMO=B>=3;
  MAXN=1u<<mb;NHS=(size_t)MAXN*2;NLEV=(uint8_t*)calloc(MAXN,1);NCH=(uint32_t*)calloc((size_t)MAXN*R,4);NBITS=(u64*)calloc(MAXN,8);NHT=(uint32_t*)calloc(NHS,4);HMS=1u<<23;HM=(MemoE*)calloc(HMS,sizeof(MemoE));NN=0;
  mkblanks();
  int l=0;while(l<LCAP&&WID[l]<((u128)1<<wlog))l++;
  uint32_t Rt=BL[l];u128 pos=(WID[l]*phase)>>16;__int128 origin=-(__int128)pos;int q=0;u128 steps=0;int status=0;u64 grows=0;char why[80]="";
  while(status==0){
    if(now()>DLN)break;
    if(NN>MAXN-MAXN/4)gc(Rt);
    Ent t=runAt(l,Rt,pos,q);
    if(t.status==1){steps+=t.steps;status=1;break;}
    if(t.status){if(ABORT)break;
      if(LOOPPROOF){status=7;strcpy(why,"head cycles inside one leaf forever");break;}
      if(OOM){gc(Rt);if(NN>MAXN/2){status=9;strcpy(why,"node table too small after gc");break;}continue;}
      status=8;strcpy(why,"cap");break;}
    steps+=t.steps;q=t.nq;Rt=t.nblk;grows++;
    if(trace){__int128 x=(t.ex==0)?origin-1:origin+(__int128)WID[l];int neg=x<0;u128 ax=neg?(u128)(-x):(u128)x;char xb[48];p128(ax,xb);char sb[48];p128(steps,sb);printf("EXIT %c%s %s\n",neg?'-':'+',xb,sb);}
    if(l>=LCAP){status=8;strcpy(why,"level cap");break;}
    int c;u128 wl=WID[l];
    if(t.ex==0){c=slot?R/2:R-1;}else{c=slot?(R-1)/2:0;}
    Frame f;memset(&f,0,sizeof f);for(int j=0;j<R;j++)f.ch[j]=(j==c)?Rt:BL[l];f.bits=0;
    Rt=mk(l+1,f);
    u128 st0=(u128)c*(wl+S);origin-=(__int128)st0;
    pos=(t.ex==0)?st0-1:st0+wl;
    l++;
  }
  if(status==0&&ABORT)steps+=ACC;
  char a[48];p128(steps,a);char wd[48];p128(WID[l],wd);
  printf("RES status=%d steps=%s log=%.3f level=%d width=%s grows=%llu nodes=%u gcs=%llu calls=%llu memohit=%llu cfg=B%d.r%d.s%d.w%d.p%llu.sl%d why=%s\n",status,a,lg(steps),l,wd,grows,NN,gcs,hlcalls,memohit,B,R,S,wlog,phase,slot,why);
  return 0;}
