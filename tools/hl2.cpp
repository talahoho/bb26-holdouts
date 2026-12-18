// hl2.cpp - two-sided UNBOUNDED hashlife for k-symbol Turing machines, with an adaptive root level and copying GC of the node table.
//   usage: hl2 CODE secs [maxn_log2=25] [dump=0] [trace=0]
//   prints: RES status=.. steps=.. log=.. level=.. nodes=.. gcs=.. ...   status: 1 HALT (exact; the line then ends with haltq= halts= = state and symbol of the halting transition), 0 timeout, 8 level cap, 9 memory (GC could not free enough),
//     NON-HALTING with certificates for tools/cycler_check.py (see its docstring):
//       5 RUNAWAY    the head left the root over blank tape and reading blanks keeps it moving that way for ever
//       6 INPLACE    exact repeat of (left node, right node, half, state) inside one node call (hash-consed, so equal ids = equal tapes):
//                    t1 = steps of the first occurrence (an upper bound of the preperiod), period = steps between the two
//       7 TRANSLATED Lin recurrence on a window of the root (linwin.h) at a root exit: the engine's step count t is the time of the
//                    window configuration; the window closure is re-checked from the certificate, the step count rests on this engine
//     optional args 8, 9: lin_window cells (default 1024, 0 = off) and lin_window steps (default 200000)
// Model: the tape is one hash-consed binary tree.  The root is a pair (A,B) of nodes of level l (each 2^l cells); the head starts at the
// left edge of B.  hlrun(level,node,entry side,state) = memoised "run until the head leaves this node", returning the new node, exit side,
// state and the exact step count (u128).  When the head leaves the root on the outside, the root grows by one level (the old pair becomes
// one half of a new pair, the other half is blank).  No phase, no block size, no level to choose: the engine adapts.
// When the node table is nearly full, the live root is copied into fresh tables (compacting GC) and the memo is cleared.
// Step convention: transitions executed, the halting transition is not counted (same as fast.c / acck).
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <cstdint>
#include <cmath>
#include <time.h>
#include <vector>
#include "linwin.h"
using namespace std;
typedef unsigned long long u64; typedef unsigned __int128 u128;
static int Q,K,W[8][8],D[8][8],NX[8][8];
static double now(){timespec t;clock_gettime(CLOCK_MONOTONIC,&t);return t.tv_sec+t.tv_nsec*1e-9;}
static void p128(u128 x,char*b){if(!x){strcpy(b,"0");return;}char t[48];int n=0;while(x){t[n++]='0'+(int)(x%10);x/=10;}for(int i=0;i<n;i++)b[i]=t[n-1-i];b[n]=0;}
static double lg(u128 x){return x?(double)log10l((long double)x):0.0;}
static bool parse(const char*c){const char*e=strchr(c,'_');int len=e?(int)(e-c):(int)strlen(c);if(len%3)return false;K=len/3;Q=0;const char*p=c;
  while(*p&&Q<8){for(int a=0;a<K;a++){W[Q][a]=p[0]=='-'?0:p[0]-'0';D[Q][a]=p[1]=='L'?-1:1;NX[Q][a]=p[2]=='-'?-1:p[2]-'A';p+=3;}Q++;if(*p=='_')p++;}
  return K>=2&&K<=8;}
struct Ent{u128 steps;uint32_t nblk;int8_t nq,ex,status;};
static uint32_t MAXN;static uint32_t *NL,*NR,*NHT;static size_t NHS;static uint32_t NN;static bool OOM=false,ABORT=false;
struct MemoE{u128 steps;uint32_t node,nblk;int8_t e,q,nq,ex,status,used;};
static int HQ=-1,HSYM=-1; // halting cell (state,symbol) of the halting transition, set when status=1
static MemoE*HM;static size_t HMS;static double DLN;static u64 hlcalls=0,memohit=0;static u128 ACC=0; // steps completed inside frames that were unwound by a timeout: a valid lower bound on the step index reached
static uint32_t BL[130];
static u128 CYCP=0;static int CYCQ=0; // set when a node call finds an exact repeat (status 6)
static inline u64 hh(u64 a,u64 b){u64 h=(a*0x9E3779B97F4A7C15ull)^(b*0xC2B2AE3D27D4EB4Full);h^=h>>29;h*=0xBF58476D1CE4E5B9ull;h^=h>>32;return h;}
static uint32_t mk(uint32_t l,uint32_t r){
  size_t i=hh(l,r)&(NHS-1);
  while(NHT[i]){uint32_t id=NHT[i]-1;if(NL[id]==l&&NR[id]==r)return id;i=(i+1)&(NHS-1);}
  if(NN>=MAXN){OOM=true;return 0;}
  uint32_t id=NN++;NL[id]=l;NR[id]=r;NHT[i]=id+1;return id;}
static const long BOUNCE=1L<<28;static u64 PADEV=256;static int PADMAX=40;
static Ent hlrun(int lev,uint32_t node,int e,int q){
  Ent r;memset(&r,0,sizeof r);
  if(lev==0){int nx=NX[q][node];if(nx<0){r.status=1;HQ=q;HSYM=node;return r;}r.nblk=W[q][node];r.ex=D[q][node]>0;r.nq=nx;r.steps=1;return r;}
  if(ABORT||OOM){r.status=3;return r;}
  if(!(++hlcalls&0x3FFF)&&now()>DLN){ABORT=true;r.status=3;return r;}
  MemoE&m=HM[hh(node,(u64)(q*2+e+1))&(HMS-1)];
  if(m.used&&m.node==node&&m.e==e&&m.q==q){memohit++;r.steps=m.steps;r.nblk=m.nblk;r.nq=m.nq;r.ex=m.ex;r.status=m.status;return r;}
  uint32_t A=NL[node],Bn=NR[node];int half=e,ent=e,qq=q;u128 s=0;long it=0;
  uint32_t bA=0,bB=0;int bh=-1,bq=0;u128 bs=0;long bpw=1;   // Brent: exact repeat of the node-level configuration
  for(;it<BOUNCE;it++){
    Ent t=hlrun(lev-1,half==0?A:Bn,ent,qq);
    if(t.status==1){r.status=1;r.steps=s+t.steps;if(!ABORT&&!OOM){m.used=1;m.node=node;m.e=e;m.q=q;m.steps=r.steps;m.status=1;}return r;}
    if(t.status==6){r.status=6;r.steps=s+t.steps;return r;}
    if(t.status){r.status=t.status;if(ABORT)ACC+=s;return r;}
    s+=t.steps;qq=t.nq;if(half==0)A=t.nblk;else Bn=t.nblk;
    if(half==0&&t.ex==0){r.ex=0;break;} if(half==1&&t.ex==1){r.ex=1;break;}
    if(bh==half&&bq==qq&&bA==A&&bB==Bn){CYCP=s-bs;CYCQ=qq;r.status=6;r.steps=bs;return r;}
    if(it+1==bpw){bA=A;bB=Bn;bh=half;bq=qq;bs=s;bpw<<=1;}
    if(half==0){half=1;ent=0;}else{half=0;ent=1;}}
  if(it>=BOUNCE){r.status=3;return r;}
  r.nblk=mk(A,Bn);if(OOM){r.status=3;return r;}r.nq=qq;r.steps=s;
  m.used=1;m.node=node;m.e=e;m.q=q;m.steps=s;m.nblk=r.nblk;m.nq=qq;m.ex=r.ex;m.status=0;return r;}
// run from an arbitrary head position inside a node (no memo for the descent itself; positions that are node edges use the memo)
static Ent runAt(int lev,uint32_t node,u64 pos,int q){
  Ent r;memset(&r,0,sizeof r);
  if(lev==0)return hlrun(0,node,0,q);
  if(pos==0)return hlrun(lev,node,0,q);
  if(pos==((1ull<<lev)-1))return hlrun(lev,node,1,q);
  if(ABORT||OOM){r.status=3;return r;}
  u64 hf=1ull<<(lev-1);int half=pos>=hf;uint32_t A=NL[node],Bn=NR[node];int qq=q;u128 s=0;
  Ent t=runAt(lev-1,half?Bn:A,pos-(half?hf:0),qq);
  uint32_t bA=0,bB=0;int bh=-1,bq=0;u128 bs=0;long bpw=1;
  for(long it=0;it<BOUNCE;it++){
    if(t.status==1||t.status==6){r.status=t.status;r.steps=s+t.steps;return r;}
    if(t.status){r.status=t.status;if(ABORT)ACC+=s;return r;}
    s+=t.steps;qq=t.nq;if(half==0)A=t.nblk;else Bn=t.nblk;
    if(half==0&&t.ex==0){r.ex=0;break;} if(half==1&&t.ex==1){r.ex=1;break;}
    if(bh==half&&bq==qq&&bA==A&&bB==Bn){CYCP=s-bs;CYCQ=qq;r.status=6;r.steps=bs;return r;}
    if(it+1==bpw){bA=A;bB=Bn;bh=half;bq=qq;bs=s;bpw<<=1;}
    int ent;if(half==0){half=1;ent=0;}else{half=0;ent=1;}
    t=hlrun(lev-1,half==0?A:Bn,ent,qq);}
  r.nblk=mk(A,Bn);if(OOM){r.status=3;return r;}r.nq=qq;r.steps=s;return r;}
// ---- copying GC ----
static uint32_t *OL,*OR_,*REM;
static uint32_t cp(uint32_t o,int lev){if(lev==0)return o;if(REM[o])return REM[o]-1;uint32_t l=cp(OL[o],lev-1),r=cp(OR_[o],lev-1);uint32_t id=mk(l,r);REM[o]=id+1;return id;}
static u64 gcs=0;
static void gc(uint32_t&A,int lev){
  OL=NL;OR_=NR;uint32_t*oh=NHT;uint32_t oldN=NN;
  NL=(uint32_t*)calloc(MAXN,4);NR=(uint32_t*)calloc(MAXN,4);NHT=(uint32_t*)calloc(NHS,4);REM=(uint32_t*)calloc(oldN+1,4);NN=K;OOM=false;
  A=cp(A,lev);BL[0]=0;for(int i=1;i<128;i++)BL[i]=mk(BL[i-1],BL[i-1]);
  free(OL);free(OR_);free(oh);free(REM);memset(HM,0,HMS*sizeof(MemoE));gcs++;}
static void expand(uint32_t n,int lev,vector<unsigned char>&o){if(lev==0){o.push_back((unsigned char)n);return;}expand(NL[n],lev-1,o);expand(NR[n],lev-1,o);}
int main(int argc,char**argv){
  if(argc<3){fprintf(stderr,"usage: hl2 CODE secs [maxn_log2=25] [dump=0] [trace=0] [phase=21845 (start offset, 1/65536 of the root)] [level0=16]\n");return 2;}
  if(!parse(argv[1])){puts("RES status=4 note=parse");return 2;}
  DLN=now()+atof(argv[2]);int mb=argc>3?atoi(argv[3]):25;int dump=argc>4?atoi(argv[4]):0;int trace=argc>5?atoi(argv[5]):0;u64 phase=argc>6?atoll(argv[6]):21845;int l0=argc>7?atoi(argv[7]):16;int LINW=argc>8?atoi(argv[8]):1024;u64 LINS=argc>9?(u64)atof(argv[9]):200000;
  if(l0<4||l0>60||phase>=65536){puts("RES status=4 note=badparam");return 2;}
  static int LT[8*8*3];for(int a=0;a<Q;a++)for(int b=0;b<K;b++){int*e=LT+(a*8+b)*3;e[0]=W[a][b];e[1]=D[a][b];e[2]=NX[a][b];}
  char cert[4400]="";char kind[16]="";u128 evt=0,evp=0;u64 evpre=0;long long evo=0;int evs=0,evq=0;char *winstr=NULL;
  MAXN=1u<<mb;NHS=(size_t)MAXN*2;NL=(uint32_t*)calloc(MAXN,4);NR=(uint32_t*)calloc(MAXN,4);NHT=(uint32_t*)calloc(NHS,4);HMS=1u<<24;HM=(MemoE*)calloc(HMS,sizeof(MemoE));NN=K;
  BL[0]=0;for(int i=1;i<128;i++)BL[i]=mk(BL[i-1],BL[i-1]);
  int l=l0;uint32_t R=BL[l];u64 pos=(l>=16)?(phase<<(l-16)):(phase>>(16-l));int q=0;u128 steps=0;int status=0;u64 grows=0;double lastt=now(),t0=lastt;char why[80]="";
  while(status==0){
    if(now()>DLN)break;
    if(NN>MAXN-MAXN/4)gc(R,l);
    Ent t=runAt(l,R,pos,q);
    if(t.status==1){steps+=t.steps;status=1;break;}
    if(t.status==6){steps+=t.steps;status=6;strcpy(kind,"INPLACE");evt=steps;evp=CYCP;evq=CYCQ;strcpy(why,"exact repeat");break;}
    if(t.status){if(ABORT)break;
      if(OOM){gc(R,l);if(NN>MAXN/2){status=9;strcpy(why,"node table too small after gc");break;}continue;}
      status=8;strcpy(why,"bounce cap");break;}
    steps+=t.steps;q=t.nq;R=t.nblk;grows++;
    if(LINW>0){                                  // the head has just left the root over blank tape: test the window at the edge
      int sd=t.ex?1:-1;int Wd=(int)(((u64)LINW<=(1ull<<l))?(u64)LINW:(1ull<<l)+1);
      unsigned char*win=(unsigned char*)calloc(Wd,1);
      for(int k=1;k<Wd;k++){u64 idx=sd>0?(1ull<<l)-k:(u64)(k-1);uint32_t nd=R;for(int lv=l;lv>0;lv--){int bit=(idx>>(lv-1))&1;nd=bit?NR[nd]:NL[nd];}win[k]=(unsigned char)nd;}
      LinOut lo;int kd=lin_window(win,Wd,q,sd,LT,LINS,&lo);
      if(kd){status=kd;evt=steps+(kd==5?lo.t_detect:0);evs=sd;evq=kd==5?lo.q:q;evp=lo.period;evpre=lo.pre;evo=lo.offset;
        if(kd==5)strcpy(kind,"RUNAWAY");else strcpy(kind,"TRANSLATED");
        winstr=(char*)malloc(Wd+1);for(int k=0;k<Wd;k++)winstr[k]='0'+win[k];winstr[Wd]=0;strcpy(why,kd==5?"runaway over blank":"lin recurrence on root window");free(win);break;}
      free(win);}
    if(l>=62){status=8;strcpy(why,"level cap");break;}
    if(t.ex==0){R=mk(BL[l],R);pos=(1ull<<l)-1;} else {R=mk(R,BL[l]);pos=1ull<<l;}
    l++;
    if(trace&&now()-lastt>0.5){lastt=now();fprintf(stderr,"TRACE t=%.1f log=%.3f level=%d nodes=%u gcs=%llu\n",lastt-t0,lg(steps),l,NN,gcs);}
  }
  if(status==0&&ABORT)steps+=ACC;
  char a[48];p128(steps,a);
  printf("RES status=%d steps=%s log=%.3f level=%d grows=%llu nodes=%u gcs=%llu calls=%llu memohit=%llu phase=%llu why=%s",status,a,lg(steps),l,grows,NN,gcs,hlcalls,memohit,phase,why);
  if(status==1)printf(" haltq=%d halts=%d",HQ,HSYM);
  printf("\n");
  if(status==5||status==6||status==7){
    char b1[48],b2[48];p128(evt,b1);p128(evp,b2);
    printf("NH kind=%s t=%s period=%s offset=%lld dir=%d state=%c\n",kind,b1,b2,evo,evs,'A'+evq);
    if(status==5)printf("CERT {\"kind\":\"runaway\",\"t\":%s,\"dir\":%d,\"state\":%d}\n",b1,evs,evq);
    else if(status==6)printf("CERT {\"kind\":\"inplace\",\"t1\":%s,\"period\":%s}\n",b1,b2);
    else printf("CERT {\"kind\":\"translated_window\",\"t\":%s,\"dir\":%d,\"state\":%d,\"pre\":%llu,\"period\":%s,\"offset\":%lld,\"window\":\"%s\"}\n",b1,evs,evq,evpre,b2,evo,winstr);
  }
  if(dump&&status==0){ // the run was aborted inside a call: only a root exit leaves a consistent configuration, so dump is available when the run stopped between calls
    puts("DUMP unavailable (run stopped inside a call)");}
  return 0;}
