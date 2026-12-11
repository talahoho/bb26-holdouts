// bmm.cpp - batch block-macro machine with run-length chain steps, for 2-state 6-symbol machines.
// Halting search only.  A reported halt is an exact step count (no extrapolation); anything else says nothing.
//   bmm run  b phase maxmacro CODE        one machine
//   bmm batch b phase maxmacro            stdin: "id code" lines; stdout: id status steps log10 macro blocks
// The tape is two stacks of (block id, count) runs; a block is b cells.  One macro step = one block entry; if the head leaves
// on the far side in the state it came in with, the whole run is crossed at once.  The head starts at cell `phase` of a block.
// status: 0 macro budget used up, 1 HALT, 2 block table full, 3 run stack full, 4 more than 2e6 steps inside one block,
//         5 runs away over blank tape (would be a non-halting claim; there is no checker for it).
// Step convention: transitions executed, the halting '---' is not counted (same as tools/fast.c).
// Counts cannot overflow: a chain step only moves a count, so every run count is at most the number of macro steps.
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <cstdint>
#include <cmath>
typedef uint64_t u64; typedef uint32_t u32; typedef unsigned __int128 u128;
static const int NS=6,NQ=2;
static int W[NQ][NS],D[NQ][NS],NX[NQ][NS];
static bool parse(const char*p){
  if(strlen(p)!=37||p[18]!='_')return false;
  for(int q=0;q<NQ;q++){
    for(int a=0;a<NS;a++,p+=3){
      if(p[0]=='-'){NX[q][a]=-1;W[q][a]=0;D[q][a]=1;}
      else{W[q][a]=p[0]-'0';D[q][a]=p[1]=='L'?-1:1;NX[q][a]=p[2]-'A';}
    }
    p++;
  }
  return true;
}
struct T{u32 x;u32 steps;};           // x = newblock<<4 | kind<<2 | newstate<<1 | exitdir ; kind 0 empty,1 move,2 halt,3 fail
static const u32 MAXB=1u<<15;         // distinct blocks per run
static const u32 HBITS=17,HB=1u<<HBITS;
static const u64 CAP=2000000;         // steps inside one block
static const int MAXRUN=1<<20;
static u64 BV[MAXB];static T TR[MAXB*4];static u32 HK[HB],HG[HB];static u32 gen=0,NB=0;
struct Run{u64 cnt;u32 id;};
static Run SL[MAXRUN+4],SR[MAXRUN+4];
static int B;static int failwhy;
static u32 intern(u64 v){
  u32 i=(u32)((v*0x9E3779B97F4A7C15ull)>>(64-HBITS));
  while(HG[i]==gen){if(BV[HK[i]]==v)return HK[i];i=(i+1)&(HB-1);}
  if(NB>=MAXB)return ~0u;
  HG[i]=gen;HK[i]=NB;BV[NB]=v;memset(&TR[NB*4],0,4*sizeof(T));return NB++;
}
// run inside one block from cell pos until the head leaves: returns state*2+exitdir, -1 halt, -2 too long
static int inblock(int*c,int pos,int q,u64&st){
  st=0;
  for(;;){
    int a=c[pos],nx=NX[q][a];
    if(nx<0)return -1;
    c[pos]=W[q][a];pos+=D[q][a];q=nx;st++;
    if(pos<0)return q*2;
    if(pos>=B)return q*2+1;
    if(st>CAP)return -2;
  }
}
static u64 pack(const int*c){u64 y=0;for(int i=B-1;i>=0;i--)y=y*NS+c[i];return y;}
static void fill(u32 id,u32 qe){
  int q=qe>>1,enter=qe&1;int c[32];u64 x=BV[id];
  for(int i=0;i<B;i++){c[i]=x%NS;x/=NS;}
  u64 st;int r=inblock(c,enter?B-1:0,q,st);
  T&t=TR[id*4+qe];t.steps=(u32)st;
  if(r==-1){t.x=2<<2;return;}
  if(r==-2){t.x=3<<2;failwhy=4;return;}
  u32 n=intern(pack(c));
  if(n==~0u){t.x=3<<2;failwhy=2;return;}
  t.x=(n<<4)|(1<<2)|(u32)r;
}
struct Res{int status;u128 steps;u64 macro;u32 blocks;};
static Res run(int b,int ph,u64 maxmacro){
  B=b;gen++;NB=0;failwhy=2;
  Res R={0,0,0,0};
  u32 blank=intern(0);
  int c[32]={0};u64 st;int r=inblock(c,ph,0,st);
  if(r==-1){R.status=1;R.steps=st;return R;}
  if(r==-2){R.status=4;return R;}
  u32 first=intern(pack(c));
  Run*S[2]={SL,SR};int top[2]={0,0};     // entry 0 is a sentinel for the infinite blank
  SL[0]={0,blank};SR[0]={0,blank};
  u128 steps=st;u32 q=r>>1,dir=r&1;       // dir 1 = moving right
  S[dir^1][1]={1,first};top[dir^1]=1;     // the first block is behind the head
  u64 it=0;
  for(;it<maxmacro;it++){
    int tp=top[dir];Run*f=S[dir]+tp;
    u32 qe=q*2+(dir^1);                   // moving right means entering the next block at its left end
    T*t=&TR[f->id*4+qe];
    u32 x=t->x;
    if(__builtin_expect(!x,0)){fill(f->id,qe);x=t->x;}
    if(__builtin_expect((x&12)!=4,0)){
      if((x&12)==8){R.status=1;steps+=t->steps;}else R.status=failwhy;
      break;
    }
    u32 ex=x&1,nq=(x>>1)&1,nid=x>>4;
    u64 n=1;
    if(ex==dir&&nq==q){
      if(__builtin_expect(tp==0,0)){R.status=5;break;}
      n=f->cnt;top[dir]=tp-1;steps+=(u128)t->steps*n;
    }else{
      steps+=t->steps;
      if(tp&&!--f->cnt)top[dir]=tp-1;
    }
    q=nq;
    u32 o=ex^1;                            // the written block goes behind the head
    int to=top[o];Run*g=S[o]+to;
    if(g->id==nid){
      if(to)g->cnt+=n;
      else if(nid!=blank){g[1]={n,nid};top[o]=1;}
    }else{
      if(__builtin_expect(to>=MAXRUN,0)){R.status=3;break;}
      g[1]={n,nid};top[o]=to+1;
    }
    dir=ex;
  }
  R.steps=steps;R.macro=it;R.blocks=NB;return R;
}
static void p128(u128 x,char*s){
  if(!x){strcpy(s,"0");return;}
  char t[48];int n=0;while(x){t[n++]='0'+(int)(x%10);x/=10;}
  for(int i=0;i<n;i++)s[i]=t[n-1-i];
  s[n]=0;
}
int main(int argc,char**argv){
  if(argc>=5){
    int b=atoi(argv[2]),ph=atoi(argv[3]);u64 mm=strtoull(argv[4],0,10);
    if(b<1||b>24||ph<0||ph>=b){fprintf(stderr,"need 1<=b<=24, 0<=phase<b\n");return 2;}
    char code[64];long id=0;bool one=!strcmp(argv[1],"run")&&argc>=6;
    for(;;){
      if(one){snprintf(code,sizeof code,"%s",argv[5]);}
      else if(scanf("%ld %63s",&id,code)!=2)break;
      if(!parse(code)){fprintf(stderr,"bad machine %s\n",code);return 2;}
      Res R=run(b,ph,mm);char s[48];p128(R.steps,s);
      printf("%ld\t%d\t%s\t%.3f\t%llu\t%u\n",id,R.status,s,R.steps?log10((double)R.steps):0.0,(unsigned long long)R.macro,R.blocks);
      if(one)break;
    }
    return 0;
  }
  fprintf(stderr,"usage: bmm run b phase maxmacro CODE | bmm batch b phase maxmacro < 'id code' lines\n");return 2;
}
