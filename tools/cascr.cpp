// cascr.cpp - Cascade (head-centred window memo) with a chain rule and an adaptive window radius; exact halting search for k-symbol machines.
//   usage: cascr CODE secs [kmin=6] [kmax=24] [hashbits=21] [fixed_k=0] [rule=1] [slice_windows=262144] [stopat=0] [dumpfile]
//   stopat=T>0: stop after exactly T steps (status 2) and, with dumpfile, write 'state head_offset_from_start min max' + the tape cells min..max as digits.
//   prints one line:  RES status=.. steps=.. log=.. k=.. windows=.. chains=.. chained_windows=.. width=..
//   status: 1 HALT (exact, transitions executed, the halting '---' not counted: same as tools/fast.c), 0 time limit, 9 tape bound.
// Base method = tools/casc.cpp: take the window [head-k .. head+k]; simulate it directly until the head leaves it (or the machine halts);
// memoise (state, window) -> (new window, exit side, new state, steps); re-centre on the head and repeat.  Additions:
//  1. Window radius is not fixed.  Windows of different radii use separate memo tables (allocated on first use) and the engine
//     time-slices among the radii in [kmin,kmax] (candidates 6,8,10,12,14,16,18,20,22,24): every slice measures steps gained per second,
//     the best radius gets most slices, a different one is tried every 6th slice.  (The tape is one array, so changing the radius
//     between windows is free.)  A window that never lets the head out (radius larger than the tape width) is simply advanced as a
//     plain simulation chunk of up to 2^26 steps instead of failing.
//  2. Chain rule (the "limited rule prover").  A memo entry is a FIXED POINT when its exit state equals its entry state and the new window
//     after re-centring would equal the old one except for the s = k+1 cells that come in from the tape (right exit: out[s..] == in[..W-s];
//     left exit: out[..W-s] == in[s..]).  That is decided once, when the entry is created, from the entry alone.  When the entry is applied
//     and the tape ahead continues with m further blocks of s cells that equal the cells the window would bring in, then the next m windows
//     are the same window again, so the engine applies the entry m more times in one go: steps += m*steps_of_entry, the m*s new cells are
//     written as the tail (right) or head (left) of the entry's output repeated m times, and the head moves m*s.  Nothing is guessed: the
//     m windows are exactly those a plain run would meet, with the exact step count.  Entries that are not fixed points, and fixed points
//     with m = 0, never trigger the rule, so no rule is stored, proved or retried (nothing to tune away).  It turns a sweep over periodic
//     tape (e.g. (113)^n) from one memo lookup per window into a block compare and fill.
// Counts are unsigned 128-bit.  A reported HALT is an exact step count; anything else says nothing.
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <cstdint>
#include <cmath>
#include <vector>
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
static const int MW=56;                      // max window 2*24+1 = 49
struct Slot{unsigned char in[MW],out[MW];u64 steps;int8_t nq,ex,st,q;uint8_t used,fix;};
static inline u64 hbytes(int q,const unsigned char*c,int n){u64 h=0x9E3779B97F4A7C15ull^(u64)(q+1)*0xC2B2AE3D27D4EB4Full;int i=0;
  for(;i+8<=n;i+=8){u64 x;memcpy(&x,c+i,8);h^=x;h*=0x100000001b3ull;h^=h>>32;}for(;i<n;i++){h^=c[i];h*=0x100000001b3ull;}h^=h>>29;h*=0xBF58476D1CE4E5B9ull;h^=h>>32;return h;}
struct Table{int k,Wd;Slot*H;size_t HS,HN;double rate;};
int main(int argc,char**argv){
  if(argc<3){fprintf(stderr,"usage: cascr CODE secs [kmin=6] [kmax=24] [hashbits=21] [fixed_k=0] [rule=1] [slice=262144]\n");return 2;}
  if(!parse(argv[1])){puts("RES status=4 note=parse");return 2;}
  double dl=now()+atof(argv[2]);int kmin=argc>3?atoi(argv[3]):6,kmax=argc>4?atoi(argv[4]):24,hb=argc>5?atoi(argv[5]):21,fixk=argc>6?atoi(argv[6]):0,rule=argc>7?atoi(argv[7]):1;
  u64 slice=argc>8?(u64)atof(argv[8]):262144;u64 stopat=argc>9?strtoull(argv[9],0,10):0;const char*dumpf=argc>10?argv[10]:nullptr;const u128 LIM=stopat?(u128)stopat:~(u128)0;
  vector<int> ks;if(fixk)ks.push_back(fixk);else for(int k=6;k<=24;k+=(k<14?2:(k<20?2:2)))if(k>=kmin&&k<=kmax)ks.push_back(k);
  if(ks.empty()||kmax>24||kmin<1){puts("RES status=4 note=bad radius range");return 2;}
  vector<Table> T(ks.size());for(size_t i=0;i<ks.size();i++){T[i].k=ks[i];T[i].Wd=2*ks[i]+1;T[i].H=nullptr;T[i].HS=(size_t)1<<hb;T[i].HN=0;T[i].rate=1e30;}
  long long SZ=1LL<<28;unsigned char*t=(unsigned char*)calloc(2*SZ,1);if(!t){puts("RES status=9 note=alloc");return 2;}
  long long pos=SZ,mn=SZ,mx=SZ;int q=0;u128 steps=0;int status=0;u64 wins=0,hits=0,chains=0,chained=0;const u64 CAPW=1ull<<26;
  size_t cur=0,best=0;u64 sl=0;
  while(status==0){
    // choose the radius for this slice
    if(ks.size()>1){ if(sl%6==5){cur=(best+1+(sl/6)%(ks.size()-1))%ks.size();} else cur=best; } else cur=0;
    Table&TB=T[cur];if(!TB.H){TB.H=(Slot*)calloc(TB.HS,sizeof(Slot));if(!TB.H){puts("RES status=9 note=alloc table");return 2;}}
    const int k=TB.k,Wd=TB.Wd,s=k+1;u128 st0=steps;double t0=now();
    for(u64 w=0;w<slice&&status==0;w++){
      wins++;
      if((w&255)==255&&now()>dl)break;
      if(pos-k-s<8||pos+k+s>=2*SZ-8){status=9;break;}
      unsigned char c[MW];memcpy(c,t+pos-k,Wd);
      size_t i=hbytes(q,c,Wd)&(TB.HS-1);Slot*e=nullptr;
      while(TB.H[i].used){if(TB.H[i].q==q&&memcmp(TB.H[i].in,c,Wd)==0){e=&TB.H[i];break;}i=(i+1)&(TB.HS-1);}
      if(e&&steps+e->steps>LIM)e=nullptr;
      unsigned char wout[MW];const unsigned char*out;int nq,ex,st;u64 stp;
      if(e){hits++;nq=e->nq;ex=e->ex;st=e->st;stp=e->steps;out=e->out;}
      else{
        int idx=k,qq=q;u64 n=0;st=0;ex=0;bool stopped=false;memcpy(wout,c,Wd);
        for(;;){int a=wout[idx],nx=NX[qq][a];if(nx<0){st=1;break;}if(n>=CAPW||steps+n>=LIM){stopped=true;break;}wout[idx]=W[qq][a];idx+=D[qq][a];qq=nx;n++;if(idx<0){ex=0;break;}if(idx>=Wd){ex=1;break;}}
        if(stopped){ // the head never left the window: advance as plain simulation
          memcpy(t+pos-k,wout,Wd);steps+=n;pos+=idx-k;if(pos<mn)mn=pos;if(pos>mx)mx=pos;q=qq;if(steps>=LIM)status=2;continue;}
        stp=n;nq=qq;out=wout;
        if(TB.HN*10<TB.HS*7){Slot&E=TB.H[i];E.used=1;E.q=q;memcpy(E.in,c,Wd);memcpy(E.out,wout,Wd);E.steps=n;E.nq=qq;E.ex=ex;E.st=st;TB.HN++;
          E.fix=0;if(!st&&nq==q){ if(ex==1)E.fix=(memcmp(wout+s,c,Wd-s)==0);else E.fix=(memcmp(wout,c+s,Wd-s)==0);}
          e=&E;}
      }
      if(st==1){steps+=stp;status=1;break;}
      memcpy(t+pos-k,out,Wd);steps+=stp;q=nq;
      long long p0=pos;pos+=(ex==0)?-(long long)s:(long long)s;
      if(pos<mn)mn=pos;if(pos>mx)mx=pos;
      if(rule&&e&&e->fix&&nq==q){
        // count how many further blocks of s cells of the tape ahead equal what the window would bring in
        u64 m=0;
        if(ex==1){const unsigned char*B=e->in+(Wd-s);long long a=p0+k+1;
          while(a+s<2*SZ-64&&memcmp(t+a,B,s)==0&&steps+(u128)(m+1)*stp<=LIM){a+=s;m++;}
          if(m){for(u64 j=1;j<m;j++)memcpy(t+p0+(long long)j*s-k,out,s);memcpy(t+p0+(long long)m*s-k,out,Wd);pos=p0+(long long)(m+1)*s;}}
        else{const unsigned char*B=e->in;long long a=p0-k-s;
          while(a>64&&memcmp(t+a,B,s)==0&&steps+(u128)(m+1)*stp<=LIM){a-=s;m++;}
          if(m){for(u64 j=1;j<m;j++)memcpy(t+p0-(long long)j*s-k+(Wd-s),out+(Wd-s),s);memcpy(t+p0-(long long)m*s-k,out,Wd);pos=p0-(long long)(m+1)*s;}}
        if(m){steps+=(u128)m*stp;chains++;chained+=m;if(pos<mn)mn=pos;if(pos>mx)mx=pos;}
      }
    }
    double dt=now()-t0;double gain=(double)(steps-st0);TB.rate=dt>0?gain/dt:0;
    if(TB.HN*10>=TB.HS*7)TB.rate*=0.01;                 // table full: slow
    for(size_t j=0;j<T.size();j++)if(T[j].rate>T[best].rate)best=j;
    if(TB.rate>=T[best].rate)best=cur;
    sl++;if(now()>dl)break;
  }
  if(dumpf&&status==2){FILE*f=fopen(dumpf,"w");fprintf(f,"%d %lld %lld %lld\n",q,pos-SZ,mn-SZ-64,mx-SZ+64);for(long long i=mn-64;i<=mx+64;i++)fputc('0'+t[i],f);fputc('\n',f);fclose(f);}
  char a[48];p128(steps,a);
  printf("RES status=%d steps=%s log=%.3f k=%d windows=%llu hit=%.4f chains=%llu chained_windows=%llu width=%lld\n",status,a,lg(steps),T[best].k,wins,wins?(double)hits/(double)wins:0.0,chains,chained,mx-mn+1);
  return 0;}
