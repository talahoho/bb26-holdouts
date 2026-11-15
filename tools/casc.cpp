// casc.cpp - "Cascade" as described in the forum post (see docs/CASCADE.md), generalised to k symbols and asymmetric windows.
//   usage: casc CODE kL kR secs [stopat=0] [dump=0] [hashbits=24]
//   Method: take the tape window [head-kL .. head+kR]; simulate it directly until the head leaves the window (or the machine halts);
//   store (state, window) -> (new window, exit side, new state, steps) in a hash map; re-centre the window on the head and repeat; a window
//   seen before is replaced in one lookup.  No tape compression, windows are fixed in size (any size, not 2^k), nothing dynamic.
//   Keys are byte arrays (state + 2k+1 cells), so any window up to 63 cells works (kL+kR<=62); the table stores 2*W bytes per entry.
//   prints RES status=.. steps=.. ; status 1 HALT exact, 0 timeout, 8 window sim too long, 9 tape bound, 4 bad parameters.
//   stopat=N: stop at exactly N steps (the last window is simulated directly), so the DUMP can be compared with plain.c.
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
struct Slot{unsigned char in[64],out[64];u64 steps;int8_t nq,ex,st,q;uint8_t used;};
static inline u64 hbytes(int q,const unsigned char*c,int n){u64 h=0xcbf29ce484222325ull^(u64)q;for(int i=0;i<n;i++){h^=c[i];h*=0x100000001b3ull;}h^=h>>29;h*=0xBF58476D1CE4E5B9ull;h^=h>>32;return h;}
int main(int argc,char**argv){
  if(argc<5){fprintf(stderr,"usage: casc CODE kL kR secs [stopat] [dump] [hashbits]\n");return 2;}
  if(!parse(argv[1])){puts("RES status=4 note=parse");return 2;}
  int kL=atoi(argv[2]),kR=atoi(argv[3]);double dl=now()+atof(argv[4]);u64 stopat=argc>5?(u64)atof(argv[5]):0;int dump=argc>6?atoi(argv[6]):0;int hb=argc>7?atoi(argv[7]):22;
  int Wd=kL+kR+1;if(kL<0||kR<0||Wd>63){puts("RES status=4 note=window too large (kL+kR<=62)");return 2;}
  size_t HS=(size_t)1<<hb;Slot*H=(Slot*)calloc(HS,sizeof(Slot));size_t HN=0;if(!H){puts("RES status=9 note=alloc");return 2;}
  long long SZ=1LL<<28;unsigned char*t=(unsigned char*)calloc(2*SZ,1);if(!t){puts("RES status=9 note=alloc");return 2;}
  long long pos=SZ,mn=SZ,mx=SZ;int q=0;u128 steps=0;int status=0;u64 wins=0,hits=0,direct=0;
  const u64 CAPW=1ull<<26;
  while(status==0){
    if(!(++wins&0x3FFF)&&now()>dl)break;
    if(pos-kL<8||pos+kR>=2*SZ-8){status=9;break;}
    unsigned char c[64];memcpy(c,t+pos-kL,Wd);
    size_t i=hbytes(q,c,Wd)&(HS-1);Slot*s=nullptr;
    while(H[i].used){if(H[i].q==q&&memcmp(H[i].in,c,Wd)==0){s=&H[i];break;}i=(i+1)&(HS-1);}
    int nq,ex,st;u64 stp;
    if(s&&!(stopat&&steps+s->steps>stopat)){hits++;nq=s->nq;ex=s->ex;st=s->st;stp=s->steps;
      if(st==1){steps+=stp;status=1;break;}
      memcpy(t+pos-kL,s->out,Wd);
    } else {
      direct++;int idx=kL,qq=q;u64 n=0;st=0;ex=0;u64 lim2=stopat?stopat-(u64)steps:CAPW;if(lim2>CAPW)lim2=CAPW;bool stopped=false;
      unsigned char w[64];memcpy(w,c,Wd);
      for(;;){int a=w[idx],nx=NX[qq][a];if(nx<0){st=1;break;}if(n>=lim2){stopped=true;break;}w[idx]=W[qq][a];idx+=D[qq][a];qq=nx;n++;if(idx<0){ex=0;break;}if(idx>=Wd){ex=1;break;}}
      if(stopped){ if(stopat&&n>=stopat-(u64)steps){memcpy(t+pos-kL,w,Wd);steps+=n;pos+=idx-kL;if(pos<mn)mn=pos;if(pos>mx)mx=pos;q=qq;status=0;goto done_stop;} status=8;break;}
      stp=n;nq=qq;
      if(!s&&HN*10<HS*7){Slot&e=H[i];e.used=1;e.q=q;memcpy(e.in,c,Wd);memcpy(e.out,w,Wd);e.steps=n;e.nq=qq;e.ex=ex;e.st=st;HN++;}
      if(st==1){steps+=stp;status=1;break;}
      memcpy(t+pos-kL,w,Wd);
    }
    steps+=stp;q=nq;pos+=(ex==0)?-(long long)kL-1:(long long)kR+1;
    if(pos<mn)mn=pos;if(pos>mx)mx=pos;
    if(stopat&&steps>=stopat){break;}
  }
  done_stop:;
  char a[48];p128(steps,a);
  printf("RES status=%d steps=%s log=%.3f kL=%d kR=%d windows=%llu hit=%.4f entries=%zu width=%lld\n",status,a,lg(steps),kL,kR,wins,wins?(double)hits/(double)(hits+direct):0.0,HN,mx-mn+1);
  if(dump&&status==0){long long f=-1,l=-1;for(long long j=mn-Wd-1;j<=mx+Wd+1;j++)if(t[j]){if(f<0)f=j;l=j;}
    printf("DUMP state=%c head_rel=%lld tape=",'A'+q,f<0?0:pos-f);for(long long j=f;f>=0&&j<=l;j++)putchar('0'+t[j]);putchar('\n');}
  return 0;}
