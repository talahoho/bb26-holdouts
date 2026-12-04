// hcasc.cpp - batch / resumable port of the project's casc.cpp ("Cascade": head-centred window memo, kL..kR cells, byte-array keys).
//   batch : hcasc B CHUNKFILE kL kR secs hashbits        one machine code per line (text after a space ignored); TSV result per machine
//   single: hcasc S CODE kL kR secs hashbits SNAPFILE EVERY_SEC   long run with snapshot (tape+head+state+steps, cold memo) and automatic resume
//   TSV: code status steps log10 windows hit_ratio entries width  (status 1 HALT exact, 0 timeout, 8 window sim too long, 9 tape bound, 5 table full-stop)
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <cstdint>
#include <cmath>
#include <time.h>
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
struct Slot{unsigned char in[64],out[64];u64 steps;int8_t nq,ex,st,q;uint8_t used;};
static inline u64 hbytes(int q,const unsigned char*c,int n){u64 h=0xcbf29ce484222325ull^(u64)q;for(int i=0;i<n;i++){h^=c[i];h*=0x100000001b3ull;}h^=h>>29;h*=0xBF58476D1CE4E5B9ull;h^=h>>32;return h;}
static Slot*H=0;static size_t HS=0;static uint8_t GENC=0;static unsigned char*T=0;static long long SZ=0;
struct Res{int status;u128 steps;u64 wins;double hit;size_t entries;long long width;};
// snap: optional file.  Snapshot layout: "CSN1\n" code\n kL kR q steps_hi steps_lo mn mx pos (all text, one line) then raw tape bytes mn-Wd-1..mx+Wd+1
static Res run(const char*code,int kL,int kR,double secs,const char*snap,double every){
  int Wd=kL+kR+1;double dl=now()+secs;
  if(++GENC==0){memset(H,0,HS*sizeof(Slot));GENC=1;}size_t HN=0;
  long long pos=SZ,mn=SZ,mx=SZ;int q=0;u128 steps=0;int status=0;u64 wins=0,hits=0,direct=0;const u64 CAPW=(SZ<(1LL<<25))?(1ull<<21):(1ull<<26);  // batch mode (small tape): cap a single window run at 2M steps so ms budgets hold; single/deep mode keeps 64M
  long long lo0=0,hi0=0;bool resumed=false;
  if(snap){FILE*f=fopen(snap,"r");if(f){char c2[200];long long a,b,c,d;unsigned long long sh,sl;int qq,kl2,kr2;
      if(fscanf(f,"CSN1\n%199s\n%d %d %d %llu %llu %lld %lld %lld\n",c2,&kl2,&kr2,&qq,&sh,&sl,&a,&b,&c)==9&&!strcmp(c2,code)&&kl2==kL&&kr2==kR){
        mn=a;mx=b;pos=c;q=qq;steps=((u128)sh<<64)|sl;long long l=mn-Wd-1,h=mx+Wd+1;if(fread(T+l,1,h-l+1,f)==(size_t)(h-l+1)){resumed=true;lo0=l;hi0=h;}else{q=0;steps=0;pos=mn=mx=SZ;}}
      fclose(f);}}
  double lastsnap=now();
  while(status==0){
    if(!(++wins&0x3FF)){double t=now();if(t>dl)break;
      if(snap&&t-lastsnap>every){FILE*f=fopen((string(snap)+".tmp").c_str(),"w");if(f){fprintf(f,"CSN1\n%s\n%d %d %d %llu %llu %lld %lld %lld\n",code,kL,kR,q,(u64)(steps>>64),(u64)steps,mn,mx,pos);long long l=mn-Wd-1,h=mx+Wd+1;fwrite(T+l,1,h-l+1,f);fflush(f);fclose(f);rename((string(snap)+".tmp").c_str(),snap);}lastsnap=now();}}
    if(pos-kL<8||pos+kR>=2*SZ-8){status=9;break;}
    unsigned char c[64];memcpy(c,T+pos-kL,Wd);
    size_t i=hbytes(q,c,Wd)&(HS-1);Slot*s=nullptr;
    while(H[i].used==GENC){if(H[i].q==q&&memcmp(H[i].in,c,Wd)==0){s=&H[i];break;}i=(i+1)&(HS-1);}
    int nq,ex,st;u64 stp;
    if(s){hits++;nq=s->nq;ex=s->ex;st=s->st;stp=s->steps;if(st==1){steps+=stp;status=1;break;}memcpy(T+pos-kL,s->out,Wd);}
    else{
      direct++;int idx=kL,qq=q;u64 n=0;st=0;ex=0;unsigned char w[64];memcpy(w,c,Wd);
      for(;;){int a=w[idx],nx=NX[qq][a];if(nx<0){st=1;break;}if(n>=CAPW){status=8;break;}w[idx]=W[qq][a];idx+=D[qq][a];qq=nx;n++;if(idx<0){ex=0;break;}if(idx>=Wd){ex=1;break;}}
      if(status==8)break;
      stp=n;nq=qq;
      if(HN*10<HS*7){Slot&e=H[i];e.used=GENC;e.q=q;memcpy(e.in,c,Wd);memcpy(e.out,w,Wd);e.steps=n;e.nq=qq;e.ex=ex;e.st=st;HN++;}
      if(st==1){steps+=stp;status=1;break;}
      memcpy(T+pos-kL,w,Wd);}
    steps+=stp;q=nq;pos+=(ex==0)?-(long long)kL-1:(long long)kR+1;if(pos<mn)mn=pos;if(pos>mx)mx=pos;
  }
  Res r{status,steps,wins,(hits+direct)?(double)hits/(double)(hits+direct):0.0,HN,mx-mn+1};
  // clear touched tape
  long long l=mn-Wd-2,h=mx+Wd+2;if(l<0)l=0;if(h>=2*SZ)h=2*SZ-1;memset(T+l,0,h-l+1);if(resumed){long long l2=lo0<0?0:lo0;memset(T+l2,0,hi0-l2+1);}
  return r;}
int main(int argc,char**argv){
  if(argc<7){fprintf(stderr,"usage: hcasc B CHUNK kL kR secs hashbits | hcasc S CODE kL kR secs hashbits SNAP EVERY\n");return 2;}
  bool batch=argv[1][0]=='B';int kL=atoi(argv[3]),kR=atoi(argv[4]);double secs=atof(argv[5]);int hb=atoi(argv[6]);
  if(kL<0||kR<0||kL+kR+1>63){puts("bad window");return 2;}
  HS=(size_t)1<<hb;H=(Slot*)calloc(HS,sizeof(Slot));SZ=batch?(1LL<<20):(1LL<<28);T=(unsigned char*)calloc(2*SZ,1);
  if(!H||!T){puts("alloc");return 2;}
  if(batch){FILE*f=fopen(argv[2],"r");char line[256];if(!f)return 2;
    while(fgets(line,sizeof line,f)){char*sp=strpbrk(line," \t\r\n");if(sp)*sp=0;if(!*line)continue;if(!parse(line))continue;
      Res r=run(line,kL,kR,secs,0,0);char a[48];p128(r.steps,a);printf("%s\t%d\t%s\t%.3f\t%llu\t%.4f\t%zu\t%lld\n",line,r.status,a,lg(r.steps),r.wins,r.hit,r.entries,r.width);}
    return 0;}
  if(argc<9||!parse(argv[2])){puts("parse/args");return 2;}
  Res r=run(argv[2],kL,kR,secs,argv[7],atof(argv[8]));char a[48];p128(r.steps,a);printf("%s\t%d\t%s\t%.3f\t%llu\t%.4f\t%zu\t%lld\n",argv[2],r.status,a,lg(r.steps),r.wins,r.hit,r.entries,r.width);return 0;}
