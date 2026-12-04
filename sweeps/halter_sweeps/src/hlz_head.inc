// hlb.cpp - batch driver around the project's hl2 unbounded hashlife (engine code copied from claude/tools/hl2.cpp, main replaced).
// usage: hlb listfile start stride secs_per_cfg mb hms_log2 cfgs   (machines start, start+stride, ...)  cfgs = number of (level,phase) configs tried
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <cstdint>
#include <cmath>
#include <time.h>
#include <vector>
#include <string>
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
struct MemoE{u128 steps;uint32_t node,nblk;int8_t e,q,nq,ex,status,used;uint16_t gen;};static uint16_t GEN=1;
static MemoE*HM;static size_t HMS;static double DLN;static u64 hlcalls=0,memohit=0;static u128 ACC=0;
static uint32_t BL[130];static int HQ=-1,HS=-1;static double T0g;
static int CURL=0,LMARK=0,EXTN=0,MAXEXT=0;static double BASE=0;
static bool dlcheck(){double t=now();if(t<=DLN)return false;
  if(EXTN<MAXEXT&&NN<(uint64_t)MAXN*6/10&&CURL>=LMARK+2){EXTN++;LMARK=CURL;DLN+=BASE;return false;}
  ABORT=true;return true;}
static inline u64 hh(u64 a,u64 b){u64 h=(a*0x9E3779B97F4A7C15ull)^(b*0xC2B2AE3D27D4EB4Full);h^=h>>29;h*=0xBF58476D1CE4E5B9ull;h^=h>>32;return h;}
static uint32_t mk(uint32_t l,uint32_t r){
  size_t i=hh(l,r)&(NHS-1);
  while(NHT[i]){uint32_t id=NHT[i]-1;if(NL[id]==l&&NR[id]==r)return id;i=(i+1)&(NHS-1);}
  if(NN>=MAXN){OOM=true;return 0;}
  uint32_t id=NN++;NL[id]=l;NR[id]=r;NHT[i]=id+1;return id;}
static const long BOUNCE=1L<<60;
static Ent hlrun(int lev,uint32_t node,int e,int q){
  Ent r;memset(&r,0,sizeof r);
  if(lev==0){int nx=NX[q][node];if(nx<0){r.status=1;HQ=q;HS=node;return r;}r.nblk=W[q][node];r.ex=D[q][node]>0;r.nq=nx;r.steps=1;return r;}
  if(ABORT||OOM){r.status=3;return r;}
  if(!(++hlcalls&0xFF)&&dlcheck()){r.status=3;return r;}
  MemoE&m=HM[hh(node,(u64)(q*2+e+1))&(HMS-1)];
  if(m.gen==GEN&&m.node==node&&m.e==e&&m.q==q){memohit++;r.steps=m.steps;r.nblk=m.nblk;r.nq=m.nq;r.ex=m.ex;r.status=m.status;return r;}
  uint32_t A=NL[node],Bn=NR[node];int half=e,ent=e,qq=q;u128 s=0;long it=0;
  for(;it<BOUNCE;it++){
    Ent t=hlrun(lev-1,half==0?A:Bn,ent,qq);
    if(t.status==1){r.status=1;r.steps=s+t.steps;if(!ABORT&&!OOM){m.gen=GEN;m.node=node;m.e=e;m.q=q;m.steps=r.steps;m.status=1;}return r;}
    if(t.status){r.status=t.status;if(ABORT)ACC+=s;return r;}
    s+=t.steps;qq=t.nq;if(half==0)A=t.nblk;else Bn=t.nblk;
    if(half==0&&t.ex==0){r.ex=0;break;} if(half==1&&t.ex==1){r.ex=1;break;}
    if(half==0){half=1;ent=0;}else{half=0;ent=1;}}
  if(it>=BOUNCE){r.status=3;return r;}
  r.nblk=mk(A,Bn);if(OOM){r.status=3;return r;}r.nq=qq;r.steps=s;
  m.gen=GEN;m.node=node;m.e=e;m.q=q;m.steps=s;m.nblk=r.nblk;m.nq=qq;m.ex=r.ex;m.status=0;return r;}
static Ent runAt(int lev,uint32_t node,u64 pos,int q){
  Ent r;memset(&r,0,sizeof r);
  if(lev==0)return hlrun(0,node,0,q);
  if(pos==0)return hlrun(lev,node,0,q);
  if(pos==((1ull<<lev)-1))return hlrun(lev,node,1,q);
  if(ABORT||OOM){r.status=3;return r;}
  u64 hf=1ull<<(lev-1);int half=pos>=hf;uint32_t A=NL[node],Bn=NR[node];int qq=q;u128 s=0;
  Ent t=runAt(lev-1,half?Bn:A,pos-(half?hf:0),qq);
  for(long it=0;it<BOUNCE;it++){
    if(t.status==1){r.status=1;r.steps=s+t.steps;return r;}
    if(t.status){r.status=t.status;if(ABORT)ACC+=s;return r;}
    s+=t.steps;qq=t.nq;if(half==0)A=t.nblk;else Bn=t.nblk;
    if(half==0&&t.ex==0){r.ex=0;break;} if(half==1&&t.ex==1){r.ex=1;break;}
    int ent;if(half==0){half=1;ent=0;}else{half=0;ent=1;}
    t=hlrun(lev-1,half==0?A:Bn,ent,qq);}
  r.nblk=mk(A,Bn);if(OOM){r.status=3;return r;}r.nq=qq;r.steps=s;return r;}
static uint32_t *OL,*OR_,*REM;
static uint32_t cp(uint32_t o,int lev){if(lev==0)return o;if(REM[o])return REM[o]-1;uint32_t l=cp(OL[o],lev-1),r=cp(OR_[o],lev-1);uint32_t id=mk(l,r);REM[o]=id+1;return id;}
static u64 gcs=0;
static void gc(uint32_t&A,int lev){
  OL=NL;OR_=NR;uint32_t*oh=NHT;uint32_t oldN=NN;
  NL=(uint32_t*)calloc(MAXN,4);NR=(uint32_t*)calloc(MAXN,4);NHT=(uint32_t*)calloc(NHS,4);REM=(uint32_t*)calloc(oldN+1,4);NN=K;OOM=false;
  A=cp(A,lev);BL[0]=0;for(int i=1;i<128;i++)BL[i]=mk(BL[i-1],BL[i-1]);
  free(OL);free(OR_);free(oh);free(REM);memset(HM,0,HMS*sizeof(MemoE));gcs++;}

