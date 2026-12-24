// bmmc.cpp - bmm2 plus a symbolic excursion memo (Cascade over block stacks) and a deterministic prune rule.
// bmm.cpp - batch block-macro machine with run-length chain steps, for 2-state 6-symbol machines.
// Halting search only.  A reported halt is an exact step count (no extrapolation); anything else says nothing.
//   bmm run  b phase maxmacro CODE        one machine
//   bmm batch b phase maxmacro            stdin: "id code" lines; stdout: id status steps log10 macro blocks
// The tape is two stacks of (block id, count) runs; a block is b cells.  One macro step = one block entry; if the head leaves
// on the far side in the state it came in with, the whole run is crossed at once.  The head starts at cell `phase` of a block.
// status: 0 macro budget used up, 1 HALT, 2 block table full, 3 run stack full, 4 more than 2e6 steps inside one block,
//         Non-halting detections, each with a certificate (7th output column) that tools/cycler_check.py re-checks by replay:
//         5 runs away over blank tape (the head is about to enter blank tape and reading blanks keeps it moving that way for ever),
//         6 in-place cycle (exact repeat of state, direction and both run stacks; t1 = first occurrence, period),
//         7 translated cycle (Lin recurrence on a window of the tape behind the head, linwin.h, tried at the 1st, 2nd, 4th, ... blank
//           frontier per direction; window BMM_LINW cells (default 512, 0 = off), BMM_LINSTEPS steps (default 50000)).
//         In 5 and 7 the certificate gives the exact step count t of the configuration; 7 is a window certificate (closure re-checkable
//         without replay, reachability by replay of t steps).
// Step convention: transitions executed, the halting '---' is not counted (same as tools/fast.c).
// Counts cannot overflow: a chain step only moves a count, so every run count is at most the number of macro steps.
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <cstdint>
#include <cmath>
#include <vector>
#include <algorithm>
#include "../../../tools/linwin.h"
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
// ---- non-halting detectors (statuses 5, 6, 7), certificates for tools/cycler_check.py ----
static char CERT[4600];                  // certificate JSON of the last run ("" if none)
static int LINW=512;static u64 LINS=50000;  // lin_window size (cells) and step budget; env BMM_LINW=0 turns the window test off
static int LTAB[8*8*3];static int CHAINOK[2][NQ];   // CHAINOK[dir][q]: reading blanks from q keeps moving in dir for ever
static void setup_tables(){
  for(int q=0;q<NQ;q++)for(int a=0;a<NS;a++){int*e=LTAB+(q*8+a)*3;e[0]=W[q][a];e[1]=D[q][a];e[2]=NX[q][a];}
  for(int d=0;d<2;d++)for(int q0=0;q0<NQ;q0++){int s=q0,seen=0,ok=1;
    for(;;){if(seen>>s&1)break;seen|=1<<s;if(NX[s][0]<0||D[s][0]!=(d?1:-1)){ok=0;break;}s=NX[s][0];}
    CHAINOK[d][q0]=ok;}
}
typedef unsigned char u8;
static void p128(u128 x,char*s);
static const u64 HM1=0x100000001B3ull;
static inline u64 hmix(u32 id,u64 cnt){u64 h=(id+1)*0x9E3779B97F4A7C15ull^(cnt*0xC2B2AE3D27D4EB4Full);h^=h>>29;h*=0xBF58476D1CE4E5B9ull;return h^(h>>32);}
static Run SAVE[2][1<<15];

// ======== excursion memo: window of the top WIN runs of each stack, runs with count >= BIGMIN are symbolic parameters ========
// An entry is the result of simulating macro steps on a virtual copy of the window until a step would read or push below it.
// Counts are affine forms c + sum a_j*n_j in the BIG counts n_j (all >= BIGMIN; an excursion never decrements a form below c = -32,
// so every "count == 1" test has the same outcome for every admissible n_j).  Steps are alpha + sum beta_j*n_j.  Exact by construction.
typedef __int128 i128; typedef int64_t i64; typedef uint16_t u16;
static int WIN=4,EMAX=2048;static u64 MEMO_FROM=1ull<<20,PRUNE_AT=0,PRUNE_CNT=0;static int MIN_AVG=8;
static const int MAXP=4;static const u64 BIGMIN=64;
struct VI{u32 id;i64 c;int8_t a[MAXP];};
struct Entry{u32 koff;u16 klen;int m;u32 q,dir;int exitk;i128 alpha;u128 beta[MAXP];int nit[2];u32 ioff[2];bool dead;u32 cf[2];};
static std::vector<u32> KPOOL;static std::vector<VI> IPOOL;static std::vector<Entry> ENT;static std::vector<u32> HT;static u32 HTBITS=21;
static u32 memo_gen=~0u;
static VI VS[2][16600];static int vn[2];static bool vrb[2];
static u64 st_lookups=0,st_builds=0,st_hits=0,st_bwork=0,BUILD_CAP=400000000ull;static u64 EXR[8];static u64 EXRM[8];
static inline u64 hkey(const u32*K,int n){u64 h=1469598103934665603ull;for(int i=0;i<n;i++){h^=K[i];h*=1099511628211ull;}h^=h>>31;h*=0x9E3779B97F4A7C15ull;return h^(h>>29);}
static void memo_reset(){
  if(HT.size()!=((size_t)1<<HTBITS))HT.assign((size_t)1<<HTBITS,0);else std::fill(HT.begin(),HT.end(),0);
  KPOOL.clear();IPOOL.clear();ENT.clear();
}
// key: q|dir<<1, then per stack: w | (whole stack in window)<<8, then items top->bottom as id<<7|class (class = count, or 127 for BIG)
static int buildkey(u32*K,u32 q,u32 dir,Run**S,const int*top,int*wc,int*nb){
  int k=0,np=0;K[k++]=q|(dir<<1);
  for(int s=0;s<2;s++){
    int tp=top[s];int w=tp<WIN?tp:WIN;wc[s]=w;
    K[k++]=(u32)w|(tp<=WIN?0x100u:0u);
    for(int i=0;i<w;i++){const Run&r=S[s][tp-i];u32 cl=r.cnt>=BIGMIN?127u:(u32)r.cnt;if(cl==127u&&++np>MAXP)return -1;K[k++]=(r.id<<7)|cl;}
  }
  *nb=np;return k;
}
static void build_entry(Entry&E,u32 q,u32 dir,Run**S,const int*top,u64 left,u32 blankid){
  int np=0;
  for(int s=0;s<2;s++){
    int tp=top[s];int w=tp<WIN?tp:WIN;vn[s]=w;vrb[s]=(tp<=WIN);
    for(int i=w-1;i>=0;i--){const Run&r=S[s][tp-i];VI&v=VS[s][w-1-i];v.id=r.id;for(int j=0;j<MAXP;j++)v.a[j]=0;
      if(r.cnt>=BIGMIN){v.c=0;v.a[np++]=1;}else v.c=(i64)r.cnt;}
  }
  // the loop above assigns params from the top of each stack down (i from w-1 down means deeper first); redo in key order
  np=0;
  for(int s=0;s<2;s++){int tp=top[s];int w=vn[s];
    for(int i=0;i<w;i++){const Run&r=S[s][tp-i];VI&v=VS[s][w-1-i];for(int j=0;j<MAXP;j++)v.a[j]=0;
      if(r.cnt>=BIGMIN){v.c=0;v.a[np++]=1;}else v.c=(i64)r.cnt;}
  }
  i128 al=0;u128 be[MAXP]={0,0,0,0};int m=0,exitk=0;u32 qq=q,dd=dir;u32 cf[2]={0,0};
  VI blk;blk.id=blankid;blk.c=0;for(int j=0;j<MAXP;j++)blk.a[j]=0;
  while(m<EMAX&&(u64)m<left){
    int fn=vn[dd];bool sent=false;VI*fp;
    if(fn==0){if(!vrb[dd]){EXR[0]++;EXRM[0]+=m;break;}sent=true;if(CHAINOK[dd][qq]){EXR[4]++;EXRM[4]+=m;break;}fp=&blk;}
    else fp=&VS[dd][fn-1];
    VI&f=*fp;
    u32 qe=qq*2+(dd^1);T*t=&TR[f.id*4+qe];u32 x=t->x;if(!x){fill(f.id,qe);x=t->x;}
    u32 kind=x&12;
    if(kind==8){al+=(i128)t->steps;exitk=1;break;}
    if(kind!=4){EXR[1]++;EXRM[1]+=m;break;}
    u32 ex=x&1,nq=(x>>1)&1,nid=x>>4;int o=ex^1;
    bool chain=(ex==dd&&nq==qq);
    if(sent&&chain){EXR[5]++;EXRM[5]+=m;break;}
    bool sym=false;for(int j=0;j<MAXP;j++)if(f.a[j])sym=true;
    if(!chain&&sym&&f.c-1<-32){EXR[2]++;EXRM[2]+=m;break;}
    {bool popf=chain||(!sent&&!sym&&f.c==1);int on=vn[o]-((o==(int)dd&&popf)?1:0);if(on==0&&!vrb[o]){EXR[3]++;EXRM[3]+=m;break;}}
    VI mv;mv.id=nid;
    if(chain){
      al+=(i128)t->steps*(i128)f.c;for(int j=0;j<MAXP;j++)be[j]+=(u128)t->steps*(u128)(int)f.a[j];
      mv.c=f.c;for(int j=0;j<MAXP;j++)mv.a[j]=f.a[j];vn[dd]--;
    }else{
      al+=(i128)t->steps;mv.c=1;for(int j=0;j<MAXP;j++)mv.a[j]=0;
      if(sent){}else if(sym)f.c--;else if(f.c==1)vn[dd]--;else f.c--;
    }
    if(vn[o]>0&&VS[o][vn[o]-1].id==nid){
      VI&g=VS[o][vn[o]-1];bool ovf=false;g.c+=mv.c;for(int j=0;j<MAXP;j++){int v=(int)g.a[j]+(int)mv.a[j];if(v>100)ovf=true;g.a[j]=(int8_t)v;}
      if(ovf){ // cannot represent: undo is not needed because we stop here with the step already applied -> mark as unusable
        E.dead=true;E.m=0;E.klen=0;return;}
    }else if(vn[o]==0){ if(nid!=blankid){VS[o][0]=mv;vn[o]=1;} }
    else{VS[o][vn[o]]=mv;vn[o]++;}
    if(sent)cf[dd]++;
    qq=nq;dd=ex;m++;
  }
  E.cf[0]=cf[0];E.cf[1]=cf[1];E.m=m;E.q=qq;E.dir=dd;E.exitk=exitk;E.alpha=al;for(int j=0;j<MAXP;j++)E.beta[j]=be[j];E.dead=(m==0&&exitk==0);
  for(int s=0;s<2;s++){E.nit[s]=vn[s];E.ioff[s]=(u32)IPOOL.size();for(int i=0;i<vn[s];i++)IPOOL.push_back(VS[s][i]);}
}
static Res run(int b,int ph,u64 maxmacro){
  B=b;gen++;NB=0;failwhy=2;CERT[0]=0;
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
  // Brent on the exact macro configuration (in-place cycle): saved copy of both stacks
  bool bv=false;u32 bq=0,bdir=0;int bt0=0,bt1=0;u128 bsteps=0;u64 bpw=1;
  u64 fev[2]={0,0},fpw[2]={1,1};
  bool pruned_chk=(PRUNE_AT==0);u64 memo_off_until=0;u64 matt=0,msum=0;bool memo_dead=false;
  st_bwork=0;
  const bool memo_on0=(WIN>0);
  if(memo_on0&&memo_gen!=gen){memo_reset();memo_gen=gen;}
  while(it<maxmacro){
    int tp=top[dir];Run*f=S[dir]+tp;
    if(__builtin_expect(!pruned_chk&&it>=PRUNE_AT,0)){pruned_chk=true;u64 mx=0;for(int d2=0;d2<2;d2++)for(int i2=1;i2<=top[d2];i2++)if(S[d2][i2].cnt>mx)mx=S[d2][i2].cnt;if(mx<PRUNE_CNT){R.status=8;break;}}
    if(__builtin_expect(tp==0,0)){        // the head is about to enter blank tape: run-away and window tests
      if(CHAINOK[dir][q]){
        R.status=5;char sb[48];p128(steps,sb);snprintf(CERT,sizeof CERT,"{\"kind\":\"runaway\",\"t\":%s,\"dir\":%d,\"state\":%u}",sb,dir?1:-1,q);break;
      }
      if(LINW>0&&++fev[dir]==fpw[dir]){
        fpw[dir]<<=1;int Wd=LINW;u8*win=(u8*)calloc(Wd,1);int k=1;int sd=dir?1:-1;
        for(int ri=top[dir^1];ri>=1&&k<Wd;ri--){
          u64 x0=BV[S[dir^1][ri].id];int cc[32];for(int i2=0;i2<B;i2++){cc[i2]=x0%NS;x0/=NS;}
          for(u64 rep=0;rep<S[dir^1][ri].cnt&&k<Wd;rep++)for(int i2=0;i2<B&&k<Wd;i2++)win[k++]=(u8)cc[dir?B-1-i2:i2];
        }
        LinOut lo;int kd=lin_window(win,Wd,(int)q,sd,LTAB,LINS,&lo);
        if(kd){
          char sb[48],pb[48],tb[48];p128(steps,sb);p128(steps+lo.t_detect,tb);p128((u128)lo.period,pb);
          if(kd==5){R.status=5;snprintf(CERT,sizeof CERT,"{\"kind\":\"runaway\",\"t\":%s,\"dir\":%d,\"state\":%d}",tb,sd,lo.q);}
          else{R.status=7;int n=snprintf(CERT,sizeof CERT,"{\"kind\":\"translated_window\",\"t\":%s,\"dir\":%d,\"state\":%u,\"pre\":%llu,\"period\":%s,\"offset\":%lld,\"window\":\"",sb,sd,q,(unsigned long long)lo.pre,pb,lo.offset);
            for(int i2=0;i2<Wd&&n<(int)sizeof CERT-8;i2++)CERT[n++]='0'+win[i2];CERT[n++]='"';CERT[n++]='}';CERT[n]=0;}
          free(win);break;
        }
        free(win);
      }
    }
    // in-place cycle: exact repeat of (state, direction, both stacks); cheap pre-tests, then exact comparison
    if(__builtin_expect(bv,0)&&q==bq&&dir==bdir&&top[0]==bt0&&top[1]==bt1){
      bool eq=true;
      if(top[0]&&(S[0][top[0]].cnt!=SAVE[0][top[0]-1].cnt||S[0][top[0]].id!=SAVE[0][top[0]-1].id))eq=false;
      else if(top[1]&&(S[1][top[1]].cnt!=SAVE[1][top[1]-1].cnt||S[1][top[1]].id!=SAVE[1][top[1]-1].id))eq=false;
      for(int sd2=0;sd2<2&&eq;sd2++)for(int i2=1;i2<=top[sd2];i2++)if(S[sd2][i2].cnt!=SAVE[sd2][i2-1].cnt||S[sd2][i2].id!=SAVE[sd2][i2-1].id){eq=false;break;}
      if(eq){R.status=6;char sb[48],pb[48];p128(bsteps,sb);p128(steps-bsteps,pb);snprintf(CERT,sizeof CERT,"{\"kind\":\"inplace\",\"t1\":%s,\"period\":%s}",sb,pb);break;}
    }
    if(__builtin_expect(it>=bpw,0)){while(bpw<=it)bpw<<=1;if(top[0]<=(1<<15)&&top[1]<=(1<<15)){
      bv=true;bq=q;bdir=dir;bt0=top[0];bt1=top[1];bsteps=steps;
      for(int sd2=0;sd2<2;sd2++)for(int i2=1;i2<=top[sd2];i2++)SAVE[sd2][i2-1]=S[sd2][i2];
    }else bv=false;}
    if(memo_on0&&!memo_dead&&it>=MEMO_FROM&&it>=memo_off_until&&tp>0){
      u32 K[24];int wc[2],nb;int kl=buildkey(K,q,dir,S,top,wc,&nb);
      if(kl>0){
        st_lookups++;
        u64 h=hkey(K,kl);u32 mask=(1u<<HTBITS)-1;u32 i=(u32)h&mask;Entry*E=nullptr;
        for(;;){u32 e1=HT[i];if(!e1)break;Entry&c2=ENT[e1-1];if(c2.klen==kl&&!memcmp(&KPOOL[c2.koff],K,kl*4)){E=&c2;break;}i=(i+1)&mask;}
        if(!E){
          if(ENT.size()>=(1u<<20)){memo_dead=true;}
          else{
            Entry n0;n0.koff=(u32)KPOOL.size();n0.klen=(u16)kl;n0.dead=false;n0.m=0;n0.exitk=0;
            build_entry(n0,q,dir,S,top,maxmacro-it,blank);st_builds++;st_bwork+=(u64)n0.m+8;if(st_bwork>BUILD_CAP)memo_dead=true;
            if(n0.klen==0){n0.klen=(u16)kl;n0.dead=true;n0.m=0;}
            for(int j=0;j<kl;j++)KPOOL.push_back(K[j]);
            ENT.push_back(n0);HT[i]=(u32)ENT.size();E=&ENT.back();
            // an entry built with a short budget (end of run) must not be reused as if complete: only reuse when not truncated by 'left'
            if(maxmacro-it<(u64)EMAX&&n0.m>=(int)(maxmacro-it)){E->dead=true;}
          }
        }
        if(E&&!E->dead&&E->m>0&&(u64)E->m<=maxmacro-it){
          u64 nj[MAXP];int np=0;
          for(int s2=0;s2<2;s2++)for(int i2=0;i2<wc[s2];i2++){const Run&r=S[s2][top[s2]-i2];if(r.cnt>=BIGMIN)nj[np++]=r.cnt;}
          i128 ds=E->alpha;for(int j=0;j<np;j++)ds+=(i128)(E->beta[j]*(u128)nj[j]);
          bool okp=true;
          if(LINW>0&&(fev[0]+E->cf[0]>=fpw[0]||fev[1]+E->cf[1]>=fpw[1]))okp=false;
          for(int s2=0;s2<2;s2++)if(top[s2]-wc[s2]+E->nit[s2]>MAXRUN-8)okp=false;
          if(okp){
            st_hits++;matt++;msum+=E->m;fev[0]+=E->cf[0];fev[1]+=E->cf[1];
            steps+=(u128)ds;
            for(int s2=0;s2<2;s2++){
              int base=top[s2]-wc[s2];
              for(int i2=0;i2<E->nit[s2];i2++){const VI&v=IPOOL[E->ioff[s2]+i2];Run&r=S[s2][base+1+i2];i128 cn=v.c;for(int j=0;j<np;j++)cn+=(i128)v.a[j]*(i128)nj[j];r.id=v.id;r.cnt=(u64)cn;}
              top[s2]=base+E->nit[s2];
            }
            it+=E->m;
            if(E->exitk==1){R.status=1;break;}
            q=E->q;dir=E->dir;
            if(matt>=4096){if(msum<(u64)MIN_AVG*matt){memo_off_until=it+(1ull<<18);}matt=0;msum=0;}
            continue;
          }
        }
      }
    }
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
      if(__builtin_expect(tp==0,0)){R.status=5;CERT[0]=0;break;}   // not reachable: CHAINOK already fired (kept as a guard; no certificate)
      n=f->cnt;top[dir]=tp-1;steps+=(u128)t->steps*n;
    }else{
      steps+=t->steps;
      if(tp){if(!--f->cnt)top[dir]=tp-1;}
    }
    q=nq;
    u32 o=ex^1;                            // the written block goes behind the head
    int to=top[o];Run*g=S[o]+to;
    if(g->id==nid){
      if(to){g->cnt+=n;}
      else if(nid!=blank){g[1]={n,nid};top[o]=1;}
    }else{
      if(__builtin_expect(to>=MAXRUN,0)){R.status=3;break;}
      g[1]={n,nid};top[o]=to+1;
    }
    dir=ex;it++;
  }
  if(getenv("BMC_HASH")){u64 h=1469598103934665603ull;auto mx=[&](u64 v){h^=v;h*=1099511628211ull;h^=h>>29;};mx(q);mx(dir);mx(top[0]);mx(top[1]);for(int d2=0;d2<2;d2++)for(int i2=1;i2<=top[d2];i2++){mx(BV[S[d2][i2].id]);mx(S[d2][i2].cnt);}fprintf(stderr,"HASH %016llx\n",(unsigned long long)h);}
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
    if(getenv("BMM_LINW"))LINW=atoi(getenv("BMM_LINW"));if(getenv("BMC_W"))WIN=atoi(getenv("BMC_W"));if(getenv("BMC_EMAX"))EMAX=std::min(16000,atoi(getenv("BMC_EMAX")));if(getenv("BMC_FROM"))MEMO_FROM=strtoull(getenv("BMC_FROM"),0,10);if(getenv("BMC_PRUNE_AT"))PRUNE_AT=strtoull(getenv("BMC_PRUNE_AT"),0,10);if(getenv("BMC_PRUNE_CNT"))PRUNE_CNT=strtoull(getenv("BMC_PRUNE_CNT"),0,10);if(getenv("BMC_MINAVG"))MIN_AVG=atoi(getenv("BMC_MINAVG"));if(getenv("BMC_BUILDCAP"))BUILD_CAP=strtoull(getenv("BMC_BUILDCAP"),0,10);if(getenv("BMC_HTBITS"))HTBITS=atoi(getenv("BMC_HTBITS"));if(getenv("BMM_LINSTEPS"))LINS=(u64)atof(getenv("BMM_LINSTEPS"));
    char code[64];long id=0;bool one=!strcmp(argv[1],"run")&&argc>=6;
    for(;;){
      if(one){snprintf(code,sizeof code,"%s",argv[5]);}
      else if(scanf("%ld %63s",&id,code)!=2)break;
      if(!parse(code)){fprintf(stderr,"bad machine %s\n",code);return 2;}
      setup_tables();
      Res R=run(b,ph,mm);char s[48];p128(R.steps,s);if(getenv("BMC_STATS"))for(int i=0;i<6;i++)fprintf(stderr,"exit%d: %llu builds, avg m %.1f\n",i,(unsigned long long)EXR[i],EXR[i]?(double)EXRM[i]/EXR[i]:0.0);fprintf(stderr,"lookups=%llu builds=%llu hits=%llu entries=%zu\n",(unsigned long long)st_lookups,(unsigned long long)st_builds,(unsigned long long)st_hits,ENT.size());
      printf("%ld\t%d\t%s\t%.3f\t%llu\t%u\t%s\n",id,R.status,s,R.steps?log10((double)R.steps):0.0,(unsigned long long)R.macro,R.blocks,CERT[0]?CERT:"-");
      if(one)break;
    }
    return 0;
  }
  fprintf(stderr,"usage: bmm run b phase maxmacro CODE | bmm batch b phase maxmacro < 'id code' lines\n");return 2;
}
