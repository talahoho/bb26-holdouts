// acck.cpp - k-symbol (BB(n,k)) block-macro decider with phase alignment, exact proofs and longitudinal extrapolation.
// Port/re-derivation of the "block macro" (mac/phase) and "longitudinal" (lgedge/lgroll) ideas for
// any number of symbols (K<=8) and states (Q<=8).  the earlier 2-symbol C accelerator hard-codes 2 symbols; this file does not.
//   usage: acck CODE b phase secs [fit=1] [dump=0]     CODE like 1RB4RA4RB4RB3LA2LA_2LB3LA5LA0RA2LB---
//   prints one line: RES status=.. steps=.. log=.. sim=.. note=..
// status: 0 timeout, 1 HALT (exact), 2 NON-HALT PROVED (cycle / runaway / inner block loop), 7 halt after extrapolation (unverified),
//         8 block transition too long, 9 memory cap
// Step convention: number of transitions executed (the halting '---' is not counted), same as tools/fast.c.
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <cstdint>
#include <cmath>
#include <vector>
#include <deque>
#include <time.h>
using namespace std;
typedef unsigned long long u64; typedef unsigned __int128 u128; typedef __int128 i128;
static int Q,K; static int W[8][8],D[8][8],NX[8][8]; // NX -1 = halt
static double now(){timespec t;clock_gettime(CLOCK_MONOTONIC,&t);return t.tv_sec+t.tv_nsec*1e-9;}
static void p128(u128 x,char*b){if(!x){strcpy(b,"0");return;}char t[48];int n=0;while(x){t[n++]='0'+(int)(x%10);x/=10;}for(int i=0;i<n;i++)b[i]=t[n-1-i];b[n]=0;}
static double lg(u128 x){return x?(double)log10l((long double)x):0.0;}
static bool parse(const char*c){ // K from first row length
  const char*e=strchr(c,'_');int len=e?(int)(e-c):(int)strlen(c);if(len%3)return false;K=len/3;Q=0;const char*p=c;
  while(*p&&Q<8){for(int a=0;a<K;a++){W[Q][a]=p[0]=='-'?0:p[0]-'0';D[Q][a]=p[1]=='L'?-1:1;NX[Q][a]=p[2]=='-'?-1:p[2]-'A';p+=3;}Q++;if(*p=='_')p++;}
  return K>=2&&K<=8;}
// ---- block machinery ----
static int B,PH; static u64 PW[40];
struct Ent{u64 nblk;u64 steps;int8_t nq,ex,status;};   // status 0 ok, 1 halt, 2 inner loop (exact), 3 too long
struct Slot{u64 blk;uint32_t qs;bool used;Ent e;};
static Slot*HT;static size_t HS,HN;
static u64 loopbound; // exact bound Q*B*K^B if small else 0
static Ent simblk(int q,int pos,u64 blk,u64 cap){
  int c[40];u64 x=blk;for(int i=0;i<B;i++){c[i]=x%K;x/=K;}
  u64 st=0;Ent r;memset(&r,0,sizeof r);
  for(;;){int a=c[pos],nx=NX[q][a];
    if(nx<0){r.status=1;r.steps=st;break;}
    c[pos]=W[q][a];pos+=D[q][a];q=nx;st++;
    if(pos<0){r.ex=0;break;}if(pos>=B){r.ex=1;break;}
    if(st>cap){r.status=(loopbound&&cap>=loopbound)?2:3;r.steps=st;break;}}
  if(r.status==0||r.status==1){u64 y=0;for(int i=B-1;i>=0;i--)y=y*K+c[i];r.nblk=y;r.nq=q;r.steps=st;}
  return r;}
static bool HL=false;static int LV=0;static Ent hlrun(int,uint32_t,int,int);
static u64 CAP=40000000ull;
static Ent look(int q,int enter,u64 blk){
  if(HL)return hlrun(LV,(uint32_t)blk,enter,q);
  uint32_t qs=q*2+enter;u64 h=(blk*0x9E3779B97F4A7C15ull)^(qs*0xC2B2AE3D27D4EB4Full);h^=h>>29;h*=0xBF58476D1CE4E5B9ull;h^=h>>32;
  size_t i=h&(HS-1);
  while(HT[i].used){if(HT[i].blk==blk&&HT[i].qs==qs)return HT[i].e;i=(i+1)&(HS-1);}
  Ent e=simblk(q,enter?B-1:0,blk,CAP);
  if(HN*10>HS*7){e.status=3;e.steps=0;return e;}
  HT[i].used=true;HT[i].blk=blk;HT[i].qs=qs;HT[i].e=e;HN++;return e;}

// ---- hashlife blocks: block = hash-consed binary tree node of level LV (2^LV cells); transition = memoised "run until the head leaves the node" ----
static double DLN=0;static bool ABORT=false,OOM=false;static u64 hlcalls=0;
static const uint32_t MAXN=1u<<23;
static uint32_t*NL,*NR;static uint32_t*NHT;static size_t NHS;static uint32_t NN;
struct MemoE{uint32_t node;int8_t e,q,used;Ent r;};static MemoE*HM;static size_t HMS;
static uint32_t mk(uint32_t l,uint32_t r){
  u64 h=((u64)l*0x9E3779B97F4A7C15ull)^((u64)r*0xC2B2AE3D27D4EB4Full);h^=h>>29;h*=0xBF58476D1CE4E5B9ull;h^=h>>32;size_t i=h&(NHS-1);
  while(NHT[i]){uint32_t id=NHT[i]-1;if(NL[id]==l&&NR[id]==r)return id;i=(i+1)&(NHS-1);}
  if(NN>=MAXN){OOM=true;return 0;}
  uint32_t id=NN++;NL[id]=l;NR[id]=r;NHT[i]=id+1;return id;}
static const int BOUNCE=1<<26;
static Ent hlrun(int lev,uint32_t node,int e,int q){
  Ent r;memset(&r,0,sizeof r);
  if(lev==0){int nx=NX[q][node];if(nx<0){r.status=1;return r;}r.nblk=W[q][node];r.ex=D[q][node]>0;r.nq=nx;r.steps=1;return r;}
  if(ABORT||OOM){r.status=3;return r;}
  if(!(++hlcalls&0x3FFF)&&now()>DLN){ABORT=true;r.status=3;return r;}
  u64 h=((u64)node*0x9E3779B97F4A7C15ull)^((u64)(q*2+e+1)*0xC2B2AE3D27D4EB4Full);h^=h>>29;h*=0xBF58476D1CE4E5B9ull;h^=h>>32;MemoE&m=HM[h&(HMS-1)];
  if(m.used&&m.node==node&&m.e==e&&m.q==q)return m.r;
  uint32_t A=NL[node],Bn=NR[node];int half=e,ent=e,qq=q;u64 s=0;int it=0;
  for(;it<BOUNCE;it++){
    Ent t=hlrun(lev-1,half==0?A:Bn,ent,qq);
    if(t.status==1){r.status=1;r.steps=s+t.steps;if(!ABORT&&!OOM){m.used=1;m.node=node;m.e=e;m.q=q;m.r=r;}return r;}
    if(t.status){r.status=t.status;return r;}
    s+=t.steps;qq=t.nq;if(half==0)A=(uint32_t)t.nblk;else Bn=(uint32_t)t.nblk;
    if(half==0&&t.ex==0){r.ex=0;break;}if(half==1&&t.ex==1){r.ex=1;break;}
    if(half==0){half=1;ent=0;}else{half=0;ent=1;}}
  if(it>=BOUNCE){r.status=3;return r;}
  r.nblk=mk(A,Bn);if(OOM){r.status=3;return r;}r.nq=qq;r.steps=s;
  m.used=1;m.node=node;m.e=e;m.q=q;m.r=r;return r;}
static uint32_t buildnode(const vector<int>&c,int lo,int lev){if(lev==0)return c[lo];int h=1<<(lev-1);uint32_t a=buildnode(c,lo,lev-1),b=buildnode(c,lo+h,lev-1);return mk(a,b);}
static void expandnode(uint32_t n,int lev,vector<int>&out){if(lev==0){out.push_back(n);return;}expandnode(NL[n],lev-1,out);expandnode(NR[n],lev-1,out);}
// ---- tape as run-length stacks ----
struct Run{u64 blk;u128 cnt;};
static vector<Run> S[2];   // S[0] = left of head (top = nearest head), S[1] = right of head
static void push(vector<Run>&v,u64 b,u128 n){if(!v.empty()&&v.back().blk==b)v.back().cnt+=n;else v.push_back({b,n});}
// ---- events / longitudinal ----
struct Ev{u64 shape;vector<u128> cnt;u128 steps;int q;};
static deque<Ev> EV[2];
static const int MAXRUNS=80,M=8,MAXDEG=4,MAXP=4;
static u64 shapehash(int q,const vector<Run>&v){u64 h=1469598103934665603ull^(u64)q;for(auto&r:v){h^=r.blk+0x9e3779b97f4a7c15ull;h*=1099511628211ull;h^=h>>31;}return h;}
struct Poly{bool on;int e,p,deg;vector<vector<i128>> nab;vector<u64> blks;int q;long long o;u128 baseSteps;};
static Poly PY;
static bool fitseries(int e,int p,Poly&out){
  deque<Ev>&d=EV[e];int n=d.size();if(n<(M-1)*p+1)return false;
  const Ev&last=d[n-1];int nr=last.cnt.size();
  vector<const Ev*>s;for(int j=0;j<M;j++){const Ev&x=d[n-1-(M-1-j)*p];if(x.shape!=last.shape||x.q!=last.q||(int)x.cnt.size()!=nr)return false;s.push_back(&x);}
  int nq=nr+1;out.nab.assign(nq,{});int deg=-1;
  for(int qi=0;qi<nq;qi++){
    vector<i128> v(M);for(int j=0;j<M;j++)v[j]=qi==0?(i128)s[j]->steps:(i128)s[j]->cnt[qi-1];
    vector<vector<i128>> dd(1,v);int k=0;vector<i128> nb;nb.push_back(v[M-1]);
    for(k=1;k<=MAXDEG+1;k++){vector<i128>nx;for(size_t j=0;j+1<dd[k-1].size();j++)nx.push_back(dd[k-1][j+1]-dd[k-1][j]);dd.push_back(nx);nb.push_back(nx.back());}
    int dg=-1;for(k=0;k<=MAXDEG;k++){bool z=true;for(auto x:dd[k+1])if(x!=0){z=false;break;}if(z){dg=k;break;}}
    if(dg<0)return false;if(dg>deg)deg=dg;out.nab[qi]=nb;}
  out.deg=deg;out.e=e;out.p=p;out.q=last.q;out.o=0;out.on=true;out.blks.clear();return true;}
static bool predict(const Poly&P,long long T,vector<u128>&res){ // value at super-offset T from the base
  int nq=P.nab.size();res.assign(nq,0);long double mag=0;
  for(int qi=0;qi<nq;qi++){i128 sum=0;i128 coef=1;
    for(int k=0;k<=P.deg;k++){ if(k>0){ // coef=C(T+k-1,k)
        long double est=1;for(int j=1;j<=k;j++)est*=((long double)(T+j-1)/j);if(est>1e36L)return false;
        coef=coef*(T+k-1)/k;}
      long double t=fabsl((long double)P.nab[qi][k])*fabsl((long double)coef);if(t>1e36L)return false;sum+=coef*P.nab[qi][k];}
    if(sum<0||(long double)sum>1e30L)return false;res[qi]=(u128)sum;(void)mag;}
  return true;}
// ---- state ----
static int q_,enter_;static u128 steps_,simd_;static long evcount[2];
static char note[400];
int main(int argc,char**argv){
  if(argc<5){fprintf(stderr,"usage: acck CODE b phase secs [fit] [dump]\n");return 2;}
  if(!parse(argv[1])){puts("RES status=4 note=parse");return 2;}
  int bb=atoi(argv[2]);PH=atoi(argv[3]);if(bb<0){HL=true;LV=-bb;B=1<<LV;}else B=bb;double dl=now()+atof(argv[4]);int fit=argc>5?atoi(argv[5]):1;int dump=argc>6?atoi(argv[6]):0;
  PW[0]=1;for(int i=1;i<40;i++)PW[i]=PW[i-1]*K; DLN=dl;
  if(HL){if(LV<1||LV>14||PH<0||PH>=B){puts("RES status=4 note=badblock");return 2;}loopbound=0;CAP=40000000ull;
    NL=(uint32_t*)calloc(MAXN,4);NR=(uint32_t*)calloc(MAXN,4);NHS=1u<<24;NHT=(uint32_t*)calloc(NHS,4);HMS=1u<<22;HM=(MemoE*)calloc(HMS,sizeof(MemoE));NN=K;
    for(int a=0;a<K;a++){NL[a]=NR[a]=0;} }
  else{ if(B<1||(long double)powl(K,B)>2.9e18L||PH<0||PH>=B){puts("RES status=4 note=badblock");return 2;}
  long double lb=(long double)Q*B*powl(K,B);loopbound=lb<4e7L?(u64)lb+1:0;CAP=loopbound?loopbound:40000000ull;
  HS=1u<<22;HT=(Slot*)calloc(HS,sizeof(Slot)); }
  u64 BLANK=0; if(HL){uint32_t bl=0;for(int l=1;l<=LV;l++)bl=mk(bl,bl);BLANK=bl;}
  q_=0;enter_=0;steps_=0;simd_=0;int status=0;char why[160]="";
  // first block with phase alignment
  { Ent e;
    if(HL){ // expand the blank block, run from offset PH directly, rebuild the node
      vector<int> c(B,0);int pos=PH,q=0;u64 st=0;memset(&e,0,sizeof e);
      for(;;){int a=c[pos],nx=NX[q][a];if(nx<0){e.status=1;e.steps=st;break;}c[pos]=W[q][a];pos+=D[q][a];q=nx;st++;if(pos<0){e.ex=0;break;}if(pos>=B){e.ex=1;break;}if(st>(u64)CAP){e.status=3;break;}}
      if(e.status==0){e.nblk=buildnode(c,0,LV);e.nq=q;e.steps=st;}}
    else e=simblk(0,PH,0,CAP);
    if(e.status==1){steps_=e.steps;status=1;}
    else if(e.status==2){status=2;strcpy(why,"inner loop in first block");}
    else if(e.status==3){status=8;}
    else{steps_=e.steps;q_=e.nq;if(e.ex){push(S[0],e.nblk,1);enter_=0;}else{push(S[1],e.nblk,1);enter_=1;}}}
  long jumps=0,jverif=0,jfail=0,cycles=0;long double maxdeg=-1;int fitsFound=0;int fitp=0,fitdeg=-1;
  u128 jumpedSteps=0,snapJumped=0;bool jumpMade=false;long long J=2;u128 snapSteps=0;vector<Run> snap[2];int snapq=0,snapenter=0;
  long pendingEv=0;vector<u128> expect;bool pend=false;int cool[2]={0,0};long long it=0;u128 stepsAtJump=0;
  while(status==0){
    if(!(++it&0xFFFF)){if(now()>dl)break;if(S[0].size()>3000000||S[1].size()>3000000){status=9;break;}}
    int src=1-enter_;vector<Run>&sv=S[src];bool frontier=sv.empty();
    if(frontier){ // edge event: full stack is S[enter_]
      int e=enter_;evcount[e]++;vector<Run>&F=S[e];
      if(F.size()<=(size_t)MAXRUNS){
        Ev ev;ev.shape=shapehash(q_,F);ev.q=q_;ev.steps=steps_;for(auto&r:F)ev.cnt.push_back(r.cnt);
        // exact cycle: identical config (shape+counts) seen before at this edge, same state
        for(auto&o:EV[e])if(o.shape==ev.shape&&o.q==ev.q&&o.cnt==ev.cnt){status=2;strcpy(why,"exact repeat at edge event (translated cycler)");cycles++;break;}
        if(status)break;
        // pending verification (after a fit, or after a jump): the p-th next edge event must equal poly(o+1)
        if(pend&&e==PY.e){pendingEv--;
          if(pendingEv==0){vector<u128> ex,cur;bool ok=predict(PY,PY.o+1,ex)&&predict(PY,PY.o,cur)&&ev.shape==shapehash(PY.q,F)&&ev.q==PY.q;
            if(ok){ok=(ev.steps-stepsAtJump==ex[0]-cur[0]);for(size_t i=0;ok&&i<ev.cnt.size();i++)ok=(ev.cnt[i]==ex[i+1]);}
            if(ok){jverif++;PY.o+=1;pend=false;if(jumpMade){J*=2;if(J>(1LL<<50))J=1LL<<50;}}
            else{jfail++;pend=false;PY.on=false;cool[0]=cool[1]=64;
              if(jumpMade){steps_=snapSteps;jumpedSteps=snapJumped;S[0]=snap[0];S[1]=snap[1];q_=snapq;enter_=snapenter;J=1;jumpMade=false;EV[0].clear();EV[1].clear();continue;}}
          }}
        EV[e].push_back(ev);if(EV[e].size()>(size_t)(M*MAXP+2))EV[e].pop_front();
        if(fit&&!pend&&cool[e]==0){
          if(!PY.on){for(int p=1;p<=MAXP&&!PY.on;p++){Poly P;if(fitseries(e,p,P)){PY=P;fitsFound++;if(fitdeg<P.deg){fitdeg=P.deg;fitp=P.p;}
              pend=true;pendingEv=P.p;stepsAtJump=steps_;jumpMade=false;}}}
          else if(PY.on&&PY.e==e&&ev.q==PY.q){ // verified state: try to jump from this event
            long long Jt=J;vector<u128> tg,cur;
            while(Jt>=1&&!predict(PY,PY.o+Jt,tg))Jt/=2;
            if(Jt>=2&&predict(PY,PY.o,cur)){
              bool okc=(ev.cnt.size()+1==cur.size());for(size_t i=0;okc&&i<ev.cnt.size();i++)okc=(ev.cnt[i]==cur[i+1]);
              if(okc){
                snap[0]=S[0];snap[1]=S[1];snapSteps=steps_;snapJumped=jumpedSteps;snapq=q_;snapenter=enter_;
                for(size_t i=0;i<F.size();i++)F[i].cnt=tg[i+1];
                u128 add=tg[0]-cur[0];steps_+=add;jumpedSteps+=add;PY.o+=Jt;jumps++;
                pend=true;pendingEv=PY.p;jumpMade=true;EV[e].clear();stepsAtJump=steps_;
              } else PY.on=false;
            } else if(Jt<2&&!predict(PY,PY.o+1,tg)){PY.on=false;}
          }}
        if(cool[e]>0)cool[e]--;
      }
    }
    // blocks
    u64 blk=BLANK;Run*top=nullptr;if(!frontier){top=&sv.back();blk=top->blk;}
    Ent e=look(q_,enter_,blk);
    if(e.status==1){steps_+=e.steps;status=1;break;}
    if(e.status==2){status=2;strcpy(why,"inner block loop (exact bound)");break;}
    if(e.status==3){status=(HL?(ABORT?0:(OOM?9:8)):((HN*10>HS*7)?9:8));if(status==0&&ABORT)strcpy(why,"timeout inside hashlife recursion");break;}
    int dirOK=(enter_==0)?(e.ex==1):(e.ex==0);
    if(frontier&&dirOK&&e.nq==q_){status=2;strcpy(why,"run-away over blank tape");break;}
    u128 n=1;
    if(!frontier&&dirOK&&e.nq==q_&&top->cnt>1)n=top->cnt;
    u128 mul=n; u64 stp=e.steps; steps_+=(u128)stp*mul; simd_+=(u128)stp*mul;
    if(!frontier){if(n==top->cnt)sv.pop_back();else top->cnt-=n;}
    q_=e.nq;
    if(e.ex==1){push(S[0],e.nblk,n);enter_=0;}else{push(S[1],e.nblk,n);enter_=1;}
  }
  if(status==0&&pend){strcpy(why,"timeout with unverified jump pending");}
  char a[48],b2[48],c[48],wbuf[48];{u128 w=0;for(auto&r:S[0])w+=r.cnt;for(auto&r:S[1])w+=r.cnt;p128(w*(u128)B,wbuf);}
p128(steps_,a);p128(simd_,b2);p128(jumpedSteps,c);
  int st=status;if(st==1&&jumps>0&&jumpedSteps>0)st=7;
  printf("RES status=%d steps=%s log=%.3f sim=%s jumped=%s b=%d ph=%d jumps=%ld verified=%ld failed=%ld fits=%d fitdeg=%d fitp=%d ev=%ld/%ld runs=%zu/%zu ents=%zu width=%s hl=%d nodes=%u why=%s\n",
    st,a,lg(steps_),b2,c,B,PH,jumps,jverif,jfail,fitsFound,fitdeg,fitp,evcount[0],evcount[1],S[0].size(),S[1].size(),HN,wbuf,HL?LV:0,HL?NN:0,why);
  if(dump){ // trimmed expanded tape (small tapes only) + head offset relative to first non-blank cell
    u128 tot=0;for(auto&r:S[0])tot+=r.cnt;for(auto&r:S[1])tot+=r.cnt;
    if(tot*B<8000000){vector<int> cells;long long headcell=0;
      for(auto&r:S[0])for(u128 i=0;i<r.cnt;i++){if(HL){expandnode((uint32_t)r.blk,LV,cells);continue;}u64 y=r.blk;for(int j=0;j<B;j++){cells.push_back(y%K);y/=K;}}
      headcell=cells.size();
      for(size_t j=S[1].size();j-->0;)for(u128 i=0;i<S[1][j].cnt;i++){if(HL){expandnode((uint32_t)S[1][j].blk,LV,cells);continue;}u64 y=S[1][j].blk;for(int t=0;t<B;t++){cells.push_back(y%K);y/=K;}}
      long long f=-1,l=-1;for(size_t i=0;i<cells.size();i++)if(cells[i]){if(f<0)f=i;l=i;}
      printf("DUMP state=%c head_rel=%lld tape=",'A'+q_,f<0?0:headcell-(enter_==1?1:0)-f);for(long long i=f;i>=0&&i<=l;i++)putchar('0'+cells[i]);putchar('\n');}
    else puts("DUMP too big");}
  return 0;}
