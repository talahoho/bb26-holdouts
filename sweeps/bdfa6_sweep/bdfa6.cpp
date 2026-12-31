// bdfa6 (from bdfa5): ph/st start configuration, fo/fk state folding.
// bdfa5: bdfa4 (one-sided pushdown closure) with an exact window in the left-side history.  The top wn blocks (wr=0) or runs of equal blocks (wr=1,
// counts capped at wc) next to the head are kept exactly in the automaton state; the bdfa4 history rules see only what has left the window (wi: bit 1
// updates the parity pm at once, bit 2 the bag).  lf=1 takes the saturation queue last-in first-out (same fixed point, different speed).
// All of this only chooses which DFA is tried.  Every proof is re-checked by tools/deciders/blockdfa_pds_check.py.  A failure proves nothing.
// usage: bdfa5 LADDER [--all] [--cert] < "id machine" lines      ladder line: key=value settings (see README.md)
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <cstdint>
#include <string>
#include <vector>
#include <chrono>
#include <algorithm>
using namespace std;
typedef uint64_t u64; typedef uint32_t u32;
static inline u64 mix(u64 x){x^=x>>30;x*=0xbf58476d1ce4e5b9ULL;x^=x>>27;x*=0x94d049bb133111ebULL;return x^(x>>31);}
struct Map{ vector<u64>K; vector<u32>V; vector<u32>used; size_t mask=0;
  // open addressing; init clears only the slots used since the last init, so the table keeps its size between runs
  void init(size_t c){if(K.size()<c||K.size()>(1u<<18)){size_t z=c>(1u<<14)?c:(1u<<14);K.assign(z,~0ULL);V.resize(z);}else for(u32 i:used)K[i]=~0ULL;used.clear();mask=K.size()-1;}
  u32* find(u64 k){size_t i=mix(k)&mask;while(true){if(K[i]==k)return &V[i];if(K[i]==~0ULL)return 0;i=(i+1)&mask;}}
  void put(u64 k,u32 v){if(2*used.size()>=mask){vector<u64>ok;vector<u32>ov,ou;ok.swap(K);ov.swap(V);ou.swap(used);K.assign(ok.size()*2,~0ULL);V.resize(ok.size()*2);mask=K.size()-1;for(u32 j:ou)put(ok[j],ov[j]);}
    size_t i=mix(k)&mask;while(K[i]!=~0ULL&&K[i]!=k)i=(i+1)&mask;if(K[i]!=k){K[i]=k;used.push_back(i);}V[i]=v;}
};
struct St{u32 r[8];u32 e[10];u32 n,en,pm,bag,g;u32 wl=0,w[12]; bool operator==(const St&o)const{return wl==o.wl&&!memcmp(w,o.w,wl*4)&&g==o.g&&n==o.n&&en==o.en&&pm==o.pm&&bag==o.bag&&!memcmp(r,o.r,n*4)&&!memcmp(e,o.e,en*4);}};
static u64 hst(const St&s){u64 h=s.n*31+s.pm+((u64)s.bag<<20)+((u64)s.g<<52);h=mix(h^s.wl);for(u32 i=0;i<s.wl;i++)h=mix(h^(s.w[i]+77ULL*(i+1)));for(u32 i=0;i<s.en;i++)h=mix(h^(s.e[i]+0x123456789ULL*(i+1)));for(u32 i=0;i<s.n;i++)h=mix(h^s.r[i]);return mix(h);}
struct Gen{int mnc,mod,l1,l2;};
struct Rung{int b=1;Gen L{1,1,2,2},R{1,1,2,2};int wv2=0,gf=0,rg2=0,wk=0,br=0,bk=0,bm=0,pm=0,pmw=0,wv=0,wt=0,bag=0,bs=0,ht=0,hk=2,hm=1,hp=0,hx=2,hs=0,gs=0,gm=2,xs=0,xm=2,wd=2,vc=0,vm=3,ev=0,em=0,rm=0,ex=0,keep=0,rg=0,ue=0,um=1;u32 maxS=800,maxT=12000;int mir=0;int wn=0,lf=0,wr=0,wc=4,wi=0,ph=0,st=0,fo=0,fk=0,rs=0;string text;};
struct Mach{int nq,nk;int W[4][6],D[4][6],N[4][6];};
static bool parse(const char*s,Mach&m){ vector<string>rows(1);for(const char*p=s;*p;p++){if(*p=='_')rows.push_back("");else rows.back()+=*p;}
  m.nq=rows.size();m.nk=rows[0].size()/3;if(m.nq!=2||m.nk>6)return false;
  for(int q=0;q<m.nq;q++)for(int a=0;a<m.nk;a++){const char*c=rows[q].c_str()+3*a;if(c[0]=='-'){m.W[q][a]=-1;continue;}m.W[q][a]=c[0]-'0';m.D[q][a]=c[1]=='R'?1:-1;m.N[q][a]=c[2]-'A';}
  return true;}
// tables reused between runs
static vector<St>states; static Map blk,symi,cache,trc,sidx,E,FM[4];
static vector<vector<pair<u32,u32>>>pre; static size_t nst=0;
// post* saturation: NFA over right-hand stacks.  node 0 = accepting blank tail; other nodes are control states or mid states
// set of 64-bit keys, one probe for test-and-insert
struct Set{ vector<u64>K; vector<u32>used; size_t mask=0;
  void init(){if(K.size()<(1u<<12)||K.size()>(1u<<18)){K.assign(1u<<12,~0ULL);}else for(u32 i:used)K[i]=~0ULL;used.clear();mask=K.size()-1;}
  bool add(u64 k){size_t i=mix(k)&mask;while(true){u64 v=K[i];if(v==k)return false;if(v==~0ULL)break;i=(i+1)&mask;}K[i]=k;used.push_back(i);
    if(2*used.size()>mask){vector<u64>ok;vector<u32>ou;ok.swap(K);ou.swap(used);K.assign(ok.size()*2,~0ULL);mask=K.size()-1;for(u32 j:ou)add(ok[j]);}return true;}
};
static Set PT,PE; static Map PC,PM; static vector<vector<pair<u32,u32>>>pout; static vector<vector<u32>>psub; static vector<u64>pctl; static vector<pair<u32,u32>>pq;
struct Pw{u32 qs2,reg,w,n;}; static vector<vector<Pw>>pwait; static size_t npn=0;
struct Run{
  const Mach&M;const Rung&R;int b;
  vector<u64>content; // content codes by content id
  vector<u32>scont; vector<u64>stag; // symbol -> content id, tag
  size_t nA=0;
  Run(const Mach&m,const Rung&r):M(m),R(r),b(r.b){ blk.init(64);symi.init(64);cache.init(64);trc.init(64);sidx.init(512);E.init(64);nst=0;
    cid(0);sym(0,0);if(r.fo)for(int i=0;i<4;i++)FM[i].init(256);St z;z.n=0;z.en=0;z.g=0;z.pm=0;z.bag=0;intern(z);edge(0,0,0);}
  u32 cid(u64 c){if(u32*p=blk.find(c))return *p;u32 i=content.size();content.push_back(c);blk.put(c,i);return i;}
  u32 sym(u32 c,u64 t){u64 h=mix(t)^((u64)c*0x9E3779B97F4A7C15ULL);while(true){if(h==~0ULL)h=0;u32*p=symi.find(h);if(!p){u32 i=scont.size();scont.push_back(c);stag.push_back(t);symi.put(h,i);return i;}
      if(scont[*p]==c&&stag[*p]==t)return *p;h=mix(h+1);}}
  u64 ckey(const St&s,int lv){u64 top=s.n?s.r[0]:0,sec=s.n>1?s.r[1]:0,wtop=s.wl?s.w[s.wl-1]:0,wsec=s.wl>1?s.w[s.wl-2]:0;u64 h;
    switch(lv){case 0:{h=mix(s.pm+((u64)s.bag<<20)+((u64)s.g<<52));h=mix(h^top^(sec<<32));h=mix(h^s.wl);for(u32 i=0;i<s.wl;i++)h=mix(h^(s.w[i]+77ULL*(i+1)));break;}
      case 1:h=mix(mix(s.pm+((u64)s.bag<<20))^(top^(wtop<<32)))^wsec;break;
      case 2:h=mix((top>>12)^(wtop<<20))^s.bag;break;
      default:h=mix(top>>12)^wtop;}
    h=mix(h^(lv+1));return h==~0ULL?0:h;}
  u32 intern(const St&s){u64 h=hst(s);while(true){u32*p=sidx.find(h);if(!p){
        if(R.fo&&nst>=(size_t)R.fo){for(int lv=R.fk&3;lv<4;lv++)if(u32*q=FM[lv].find(ckey(s,lv)))return *q;}
        u32 i=nst++;if(i>=states.size()){states.push_back(s);pre.emplace_back();}else{states[i]=s;pre[i].clear();}sidx.put(h,i);
        if(R.fo)for(int lv=0;lv<4;lv++){u64 k=ckey(s,lv);if(R.fk>3||!FM[lv].find(k))FM[lv].put(k,i);}return i;}if(states[*p]==s)return *p;h=mix(h+1);}}
  void edge(u32 p,u32 c,u32 q){E.put(((u64)p<<24)|c,q);pre[q].push_back({c,p});}
  u32 weight(u32 y){ if(!y) return R.pmw==0?1:0; u64 c=content[scont[y]],t=stag[y]; switch(R.pmw){case 0:return 1;case 1:return c!=0;case 2:{u32 s=0;for(int i=0;i<b;i++){s+=c%M.nk;c/=M.nk;}return s;}
      case 3:return ((t%9)-1)/2==0; case 4:return (t/59049)%64; case 5:{u32 s=0;for(int i=0;i<b;i++){s+=(c%M.nk)&1;c/=M.nk;}return s;} case 6:{u32 s=0;for(int i=0;i<b;i++){s+=(R.wv>>(3*(c%M.nk)))&7;c/=M.nk;}if(R.wt&&((t%9)-1)/2==0)s+=R.wt;return s;} default:return 1;}}
  // extra part of the history state ("bag"): it only shapes which automata are generated, the checker never reads it
  void bagstep(St&s,u32 y){u64 cc=content[scont[y]],t=stag[y];
    switch(R.bag){case 5:s.bag^=1u<<(cc%16);break;
      case 7:s.bag^=1u<<(mix(y)%16);break;
      case 8:{u32 sh=2*(cc%12),o=(s.bag>>sh)&3;s.bag=(s.bag&~(3u<<sh))|(((o+1)%3)<<sh);}break;
      case 9:s.bag^=1u<<((u32)((cc%12)*2+(((t%9)-1)/2))%32);break;
      case 11:s.bag^=1u<<((u32)((cc%6)+6*((t/59049)%4))%32);break;
      case 19:s.bag^=1u<<(cc%8);s.bag^=1u<<(8+(t%9));break;
      case 21:{u32 top=s.n?s.r[0]>>12:0; s.bag^=1u<<(mix((content[scont[top]]%64)*64+(cc%64))%32);}break;
      case 22:{u32 ph=s.bag>>31; if(cc%M.nk) s.bag^=1u<<((u32)((cc%M.nk)+6*ph)%31); s.bag^=0x80000000u;}break;
      case 23:{u32 sh=2*((cc%6)+6*(((t%9)-1)/2==0?1:0)),o=(s.bag>>sh)&3;s.bag=(s.bag&~(3u<<sh))|(((o+1)%3)<<sh);}break;
      case 24:s.bag^=1u<<(mix(cc*16+(t%9))%32);break;
      case 25:{u32 sh=2*(cc%12),o=(s.bag>>sh)&3;s.bag=(s.bag&~(3u<<sh))|(((o+1)%4)<<sh);}break;
      case 26:s.bag^=1u<<(mix(((t/3779136)<<8)+(cc%256))%32);break;
      case 27:{u32 ph=s.bag>>30; if(cc%M.nk) s.bag^=1u<<((u32)((cc%M.nk)-1+5*ph)); s.bag=(s.bag&0x3fffffffu)|(((ph+1)%3)<<30);}break;
      case 28:{u32 ph=s.bag>>31; if(cc%M.nk) {s.bag^=1u<<((cc%M.nk)-1); s.bag^=0x80000000u;} (void)ph;}break;
      case 29:if(cc%M.nk){u32 sh=2*((cc%M.nk)-1),o=(s.bag>>sh)&3;s.bag=(s.bag&~(3u<<sh))|(((o+1)&3)<<sh); s.bag^=1u<<20;}break;}}
  void bagrun(St&s,u32 y){u32 top=s.n?s.r[0]>>12:0; if(!y&&!top)return; u64 cy=content[scont[y]];
    if(R.bag==13){if(top!=y)s.bag^=1u<<(mix(cy*64+content[scont[top]])%24);} else if(cy)s.bag^=1;}
  u32 proj(u32 y){u64 c=content[scont[y]],t=stag[y];u32 h=(u32)(c%4096);
    switch(R.hp){case 0:return h+1;case 1:return h*16+(t%9)+1;case 2:return h*64+(t/59049)%64+1;case 3:return h*2+(((t%9)-1)/2==0)+1;case 4:return (u32)((t/3779136)%65536)*64+h+1;default:return y+1;}}
  void hist2(St&s,u32 y){ if(!R.ht||R.hs==2) return; if(!y&&!s.en) return; u32 p=proj(y); u32 K=R.hk;
    if(R.ht==1||R.ht==4){ // RLE over projected symbols
      if(s.en&&(s.e[0]>>8)==p){u32 m=s.e[0]&255;if(R.ht==1)s.e[0]=(p<<8)|((m+1)<(u32)(R.hx+R.hm)?m+1:R.hx);return;}
      u32 n=s.en<K?s.en+1:K;for(u32 i=n;i-->1;)s.e[i]=s.e[i-1];s.e[0]=(p<<8)|(R.ht==1?1:0);s.en=n;return;}
    if(R.ht==2){ // marker list: only symbols whose content is a marker (bit of gm mask in hx) are kept, with the gap length mod hm
      u64 c=content[scont[y]]; u32 isb=(R.hx>>(c%M.nk))&1;
      if(isb){u32 n=s.en<K?s.en+1:K;for(u32 i=n;i-->1;)s.e[i]=s.e[i-1];s.e[0]=(p<<8);s.en=n;}
      else if(s.en){u32 m=s.e[0]&255;s.e[0]=(s.e[0]&~255u)|((m+1)%R.hm);} return;}
    if(R.ht==3){ // latest appearance record of projected symbols, each with a count modulo hm
      u32 i=0;while(i<s.en&&(s.e[i]>>8)!=p)i++; u32 m=i<s.en?((s.e[i]&255)+1)%R.hm:1%R.hm;
      if(i==s.en){if(s.en<K)s.en++;else i--;} for(;i>0;i--)s.e[i]=s.e[i-1];s.e[0]=(p<<8)|m;return;}
    if(R.ht==5){ // first hk projected symbols seen from the far end (never dropped)
      if(s.en<K){ if(!s.en||(s.e[s.en-1]>>8)!=p) s.e[s.en++]=p<<8; } return;}
  }
  u32 trans(u32 p,u32 y){St s=states[p];
    if(R.gf>=20){ u32 al=R.gs%256, f=ainv(al); if(s.g||y) s.g=f*((s.g+(y?phi(content[scont[y]],stag[y]):0))%R.gm)%R.gm; }
    else if(R.gf&&y) s.g=gadd(s.g,phi(content[scont[y]],stag[y]),false);
    if(R.wi&1){ if(R.pm>1&&(p||y)) s.pm=(s.pm+weight(y))%R.pm; }
    if(R.wi&2) bagpart(s,y);
    if(R.wn){ if(!p&&!y) return 0; u32 out=0;bool have=0;
      if(!R.wr){ if(s.wl<(u32)R.wn){s.w[s.wl++]=y;} else {out=s.w[0];have=1;for(u32 i=0;i+1<s.wl;i++)s.w[i]=s.w[i+1];s.w[s.wl-1]=y;} }
      else{ // window of runs: entry = symbol<<8 | count
        if(s.wl&&(s.w[s.wl-1]>>8)==y){ if((s.w[s.wl-1]&255)<(u32)R.wc) s.w[s.wl-1]++; else absorb(s,y,true); return intern(s);}
        if(s.wl<(u32)R.wn) s.w[s.wl++]=(y<<8)|1;
        else{u32 o=s.w[0];for(u32 i=0;i+1<s.wl;i++)s.w[i]=s.w[i+1];s.w[s.wl-1]=(y<<8)|1;for(u32 k=0;k<(o&255);k++)absorb(s,o>>8,true);} }
      if(have) absorb(s,out,true);
      return intern(s);}
    absorb(s,y,p!=0); return intern(s);}
  void bagpart(St&s,u32 y){
    if(R.bag&&y&&(!R.bs||R.bs==1)){ u32 cm=content[scont[y]]%M.nk;
      if(R.br&&cm==(u32)R.br-1){ if(R.bk==1) s.bag=((s.bag^0x80000000u)&0x80000000u); else if(R.bk==2) s.bag=(s.bag&0xffffu)<<16; else s.bag=0; }
      else if(!R.bm||((R.bm>>cm)&1)) bagstep(s,y); }
  }
  void absorb(St&s,u32 y,bool nonblank){const Gen&g=R.L;
    if(!(R.wi&1)&&R.pm>1&&(nonblank||y!=0)){s.pm=(s.pm+weight(y))%R.pm;}
    if(!(R.wi&2)) bagpart(s,y);
    if(R.bag&&(R.bag==13||R.bag==16)&&(!R.bs||R.bs==1)) bagrun(s,y);
    hist2(s,y);
    u32 cap=g.mnc,md=g.mod;
    if(!s.n){if(y){s.r[0]=(y<<12)|(1<<6)|(1%md);s.n=1;}}
    else{u32 x=s.r[0]>>12,n=(s.r[0]>>6)&63,m=s.r[0]&63;
      if(x==y){s.r[0]=(x<<12)|(min<u32>(n+1,cap)<<6)|((m+1)%md);}
      else{u32 t[10];t[0]=(y<<12)|(1<<6)|(1%md);for(u32 i=0;i<s.n;i++)t[i+1]=s.r[i];u32 len=s.n+1;
        u32 l1=g.l1; while(len>l1+g.l2){ if(R.bag==1){u32 v=t[l1]>>12;s.bag|=1u<<(content[scont[v]]%16);}
          for(u32 i=l1;i+1<len;i++)t[i]=t[i+1];len--;}
        s.n=len;memcpy(s.r,t,len*4);}}
  }
  // block simulation on content only: 0 halt, 1 loop, 2 timeout, else ((cid<<8)|(dir<<4)|qs2)+16
  u32 step(u32 qs,u32 ci,int at=-1){u64 k=((u64)ci<<4)|qs;if(at<0)if(u32*p=cache.find(k))return *p;
    int q=qs>>1;int cells[16];u64 c=content[ci];for(int i=0;i<b;i++){cells[i]=c%M.nk;c/=M.nk;}
    int pos=at<0?((qs&1)?b-1:0):at;auto enc=[&](){u64 v=0;for(int i=b-1;i>=0;i--)v=v*M.nk+cells[i];return v;};
    int sq=q,sp=pos;u64 sc=enc();long lim=1;u32 res=2;
    for(long st=1;st<=200000;st++){int s=cells[pos];if(M.W[q][s]<0){res=0;break;}cells[pos]=M.W[q][s];int d=M.D[q][s];q=M.N[q][s];pos+=d;
      if(pos<0||pos>=b){u32 w=cid(enc());res=((w<<8)|((d==1?1:0)<<4)|(2*q+(d==1?0:1)))+16;break;}
      if(q==sq&&pos==sp&&enc()==sc){res=1;break;}
      if(st==lim){sq=q;sp=pos;sc=enc();lim*=2;}}
    if(at<0)cache.put(k,res);return res;}
  // cross-side invariants: group element phi(block), summed over the tape (register) and over each side (history)
  u32 phi(u64 cont,u64 t){ if(!cont&&!t) return 0; u32 nk=M.nk,c=cont%nk,w=t%9,w1=(t/9)%9,V=(t/59049)%64;
    switch(R.gf){case 1:return c?1u<<(c-1):0; case 2:{u32 v=1;for(u32 i=1;i<c;i++)v*=3;return c?v:0;}
      case 3:return w?1u<<(w-1):0; case 4:return w?1u<<((c&1)*4+w-1):0; case 5:return ((R.wv>>(3*c))&7)%R.gm;
      case 6:return t?1u<<(V%8):0; case 7:return (u32)mix(((u64)R.gs<<40)^((u64)c<<8)^w)&(R.gm-1);
      case 8:return w1?1u<<(w1-1):0; case 9:return (c!=0)%R.gm; case 10:return ((R.wv>>(3*((w-1)&3)))&7)%R.gm;
      case 11:return t?1u<<((c%3)*2+((w-1)&1)):0; case 12:return c?1u<<((c-1)+((w-1)&1?0:0)):0;
      case 13:return (u32)mix(((u64)R.gs<<40)^((u64)cont<<20)^t)&(R.gm-1);
      case 14:return (c?1u<<(c-1):0)|((w&&!((w-1)&1))?32:0);
      case 15:return c?(((R.wv>>(3*c))&7)%R.gm+R.gm*(((R.wv2>>(3*c))&7)%R.gm)):0;
      case 16:return c?(((R.wv>>(3*c))&7)%R.gm+R.gm*(w?((R.wv2>>(3*((w-1)&3)))&7)%R.gm:0)):0;
      case 20:return ((R.wv>>(3*c))&7)%R.gm;
      case 21:return (((R.wv>>(3*c))&7)+(w&&!((w-1)&1)?R.gs/256:0))%R.gm;
      default:return 0;}}
  u32 ainv(u32 a){for(u32 x=1;x<(u32)R.gm;x++)if(a*x%R.gm==1)return x;return 1;}
  u32 gsize(){switch(R.gf){case 0:return 1;case 1:return 32;case 2:return 243;case 3:case 8:return 16;case 4:case 6:return 256;case 5:case 9:case 10:return R.gm;case 7:case 13:return R.gm;case 11:case 14:return 64;case 12:return 32;case 20:case 21:return R.gm;case 15:case 16:return R.gm*R.gm;default:return 1;}}
  u32 gadd(u32 a,u32 b,bool neg){ if(R.gf==2){u32 out=0,v=1;for(int i=0;i<5;i++){u32 x=(a/v)%3,y=(b/v)%3;out+=((x+(neg?3-y:y))%3)*v;v*=3;}return out;}
    if(R.gf==15||R.gf==16){u32 m=R.gm; return (a%m+(neg?m-b%m:b%m))%m+m*((a/m+(neg?m-b/m:b/m))%m);}
    if(R.gf==5||R.gf==9||R.gf==10) return (a+(neg?R.gm-b:b))%R.gm; return a^b;}
  // head memory: two independent small components
  static int regsize(int k,int nk){switch(k){case 0:return 1;case 1:return 4;case 2:case 3:case 6:case 8:case 17:return 2;case 4:case 7:case 18:return 3;case 5:case 9:return 4;
    case 10:case 11:case 12:case 21:return nk;case 13:return 9;case 14:return 8;case 15:case 16:case 19:case 20:case 22:return nk*nk;case 23:case 24:return nk*nk*nk;case 25:case 26:return 1<<nk;case 27:return nk*2;case 28:return nk*3;case 29:return nk*nk*2;case 30:return 4;case 31:return nk*nk;case 32:case 40:case 42:case 45:case 47:return 8;case 33:case 39:case 43:case 48:return 16;case 34:case 41:return 32;case 35:case 44:case 46:return 64;case 36:return 5;case 37:return 6;case 38:return 12;default:return 1;}}
  u32 regnext(int k,u32 r,u32 qs,u32 d,bool turn,bool changed,u64 old,u64 nw,u64 t){u32 nk=M.nk,c=nw%nk,o=old%nk;
    switch(k){case 0:return 0;case 1:return qs;case 2:return (r+turn)&1;case 3:return (r+1)&1;case 4:return (r+turn)%3;case 5:return (r+turn)&3;case 6:return (r+changed)&1;case 7:return (r+1)%3;case 8:return turn?qs&1:r;
      case 9:return (r+(d?1:3))&3;case 18:return (r+(d?1:2))%3;case 30:return (r+1)&3;case 17:return turn?(qs>>1):r;
      case 10:return c;case 11:return o;case 12:return c?c:r;case 21:return turn?c:r;case 13:return t%9;case 14:return (t/59049)%8;
      case 15:return (r%nk)*nk+c; case 16:return c==r%nk?r:(r%nk)*nk+c; case 23:return (r%(nk*nk))*nk+c; case 24:return c==r%nk?r:(r%(nk*nk))*nk+c;
      case 19:return turn?(r%nk)*nk+c:r; case 20:return d?(r/nk)*nk+c:c*nk+r%nk; case 22:return o==r%nk?r:(r%nk)*nk+o; case 31:return changed?(r%nk)*nk+c:r;
      case 25:return (turn?0:r)^(1u<<c); case 26:return r^(1u<<c)^(1u<<o);
      case 27:return (r/2==c)?c*2+((r&1)^1):c*2+1; case 28:return (r/3==c)?c*3+(r+1)%3:c*3+1;
      case 29:{u32 pc=(r/2)%nk,pp=r/(2*nk);return (pc==c)?pp*2*nk+c*2+((r&1)^1):pc*2*nk+c*2+1;}
      case 32:return (r+turn)&7; case 33:return (r+turn)&15; case 34:return (r+turn)&31; case 35:return (r+turn)&63;
      case 36:return (r+turn)%5; case 37:return (r+turn)%6; case 38:return (r+turn)%12; case 39:return (r+(turn&&d))&15;
      case 40:return (r+changed)&7; case 41:return (r+changed)&31; case 42:return (r+(turn&&!t))&7; case 43:return (r+!t)&15; case 44:return (r+!t)&63;
      case 45:return (r+1)&7; case 46:return (r+1)&63; case 47:return (r+(turn&&(qs>>1)))&7; case 48:return (r+(turn&&changed))&15;
      default:return 0;}}
  // tag and register for a block step: returns (symbol<<8 | newreg)
  u32 tagstep(u32 qs,u32 reg,u32 a,u32 res,bool nc=false){u64 k=((u64)a<<14)|(qs<<10)|reg;if(!nc)if(u32*p=trc.find(k))return *p;
    u32 ci=scont[a],wi=res>>8,d=(res>>4)&1;u64 t=stag[a];
    u64 old=content[ci],nw=content[wi];u32 w=qs+1;
    u64 W=t%59049,V=(t/59049)%64,X=(t/3779136)&0x1fffff,U=(t/3779136)>>21;
    bool turn=(int)(qs&1)==(int)d;   // entered from right edge (1) and left to the right (1)
    bool changed=old!=nw; int ix=(turn?4:0)+(d?2:0)+(changed?1:0);
    bool cnt=R.ev==0||(R.ev==1&&changed)||(R.ev==3&&!turn)||(R.ev==4&&(W%9)!=w)||(R.ev==5&&!turn&&d==1)||(R.ev==6&&d==1)||R.ev==7||(R.ev==10&&!turn&&changed)||(R.ev==12&&(W%9)==w)||(R.ev==16&&((R.em>>ix)&1));
    u64 newt;
    if(R.keep&&!changed) newt=t;
    else{ u64 md=1;for(int i=0;i<R.wd;i++)md*=9; u64 W2=R.wd?(w+9*W)%md:0;
      bool wu=R.wk==0||(R.wk==1&&changed)||(R.wk==2&&turn)||(R.wk==3&&!turn)||(R.wk==4&&(W%9)!=w)||(R.wk==5&&d==1)||(R.wk==6&&d==0)||(R.wk==7&&(changed||turn))||(R.wk==8&&W==0);
      if(!wu)W2=W;
      u64 V2=V;
      if((R.ev==7&&turn)||(R.ev==16&&((R.rm>>ix)&1)))V2=0;
      else if(cnt&&(R.vc+R.vm)>1){V2=V+1; if(V2>=(u64)(R.vc+R.vm))V2=R.vc+(V+1-R.vc)%R.vm;}
      u64 X2=0; u64 nk=M.nk;
      switch(R.ex){case 1:X2=old%nk;break;case 5:X2=reg;break;case 11:X2=(u64)reg*nk+old%nk;break;case 12:X2=changed?reg:X%256;break;case 13:X2=turn?reg:X%256;break;
        case 14:X2=(X%256)*1024+reg;break;case 15:X2=(u64)reg*2+turn;break;case 16:X2=turn?X%256:reg;break;case 17:X2=(u64)reg*3+((X%3)+turn)%3;break;
        case 20:X2=mix(((u64)R.xs<<32)^((u64)(X%256)<<20)^((u64)reg<<8)^(turn*2+d))%R.xm;break;case 6:X2=old%nk+nk*(X%nk);break;case 7:X2=(X+turn)%3;break;case 9:X2=(X+!turn)%2;break;case 10:X2=turn?0:(X+1)%4;break;}
      u64 U2=0;
      if(R.um>1){bool uc=R.ue==0||(R.ue==2&&turn)||(R.ue==3&&!turn)||(R.ue==4&&d==1)||(R.ue==5&&d==0)||R.ue==6||R.ue==7||(R.ue==8&&!turn&&d==1);
        bool ur=(R.ue==6&&turn)||(R.ue==7&&changed); U2=ur?0:uc?(U+1)%R.um:U;}
      newt=W2+59049*V2+3779136*(X2+2097152*U2);}
    u64 nk=M.nk; int n1=regsize(R.rg,M.nk);
    u32 gz=gsize(); u32 lr=reg/gz;
    u32 nr=regnext(R.rg,lr%n1,qs,d,turn,changed,old,nw,t);
    if(R.rg2) nr+=n1*regnext(R.rg2,lr/n1,qs,d,turn,changed,old,nw,t);
    if(R.gf>=20){u32 al=R.gs%256,f=d?ainv(al):al; nr=nr*gz+f*((reg%gz+R.gm-phi(old,t)+phi(nw,newt))%R.gm)%R.gm;}
    else if(R.gf) nr=nr*gz+gadd(gadd(reg%gz,phi(old,t),true),phi(nw,newt),false);
    u32 sy=sym(wi,newt);u32 out=(sy<<10)|nr;if(!nc)trc.put(k,out);return out;}
  // ---- the closure: left side abstracted by the history automaton, right side exact (pushdown saturation)
  u32 newnode(u64 ctl){u32 i=npn++;if(i>=pout.size()){pout.emplace_back();psub.emplace_back();pctl.push_back(0);}else{pout[i].clear();psub[i].clear();}pctl[i]=ctl;return i;}
  u32 ctrl(u32 qs,u32 reg,u32 x){u64 k=((u64)x<<14)|(qs<<10)|reg;if(u32*p=PC.find(k))return *p;u32 i=newnode(k+1);PC.put(k,i);return i;}
  void addT(u32 n,u32 b,u32 m){u64 k=((u64)n<<40)|((u64)b<<20)|m;if(!PT.add(k))return;nA++;pout[n].push_back({b,m});
    if(nA>R.maxT)return; if(pctl[n])pq.push_back({n,(u32)(pout[n].size()-1)}); for(size_t i=0;i<psub[n].size();i++)addT(psub[n][i],b,m);}
  void addeps(u32 p,u32 n){if(p==n)return;u64 k=((u64)p<<32)|n;if(!PE.add(k))return;psub[n].push_back(p);for(size_t i=0;i<pout[n].size();i++){auto t=pout[n][i];addT(p,t.first,t.second);if(nA>R.maxT)return;}}
  void fire(const Pw&w,u32 c,u32 x2){u32 p=ctrl(w.qs2,w.reg,x2);u64 k=((u64)p<<20)|c;u32 m;if(u32*q=PM.find(k))m=*q;else{m=newnode(0);PM.put(k,m);}addT(p,c,m);addT(m,w.w,w.n);}
  int go(){
    PT.init();PE.init();PC.init(256);PM.init(256);npn=0;pq.clear();for(auto&v:pwait)v.clear(); if(pwait.empty())pwait.resize(1);
    newnode(0); addT(0,0,0);
    if(!R.ph&&!R.st){u32 p0=ctrl(0,0,0);addT(p0,0,0);}
    else{ // run the initial block from position ph, then st further block steps, and start from that configuration
      vector<u32>L,Rt;u32 qs=0,reg=0,head=0;
      for(int k=0;k<=R.st;k++){u32 res=step(qs,scont[head],k?-1:R.ph);if(res==0)return 0;if(res<16)return -1;res-=16;
        u32 ts=tagstep(qs,reg,head,res,!k&&R.ph);u32 w=ts>>10,d=(res>>4)&1;qs=res&15;reg=ts&1023;if(R.rs){w=sym(res>>8,0);reg=0;}
        if(d){if(w||!L.empty())L.push_back(w);if(Rt.empty())head=0;else{head=Rt.back();Rt.pop_back();}}
        else{if(w||!Rt.empty())Rt.push_back(w);if(L.empty())head=0;else{head=L.back();L.pop_back();}}
        if(scont.size()>30000)return -1;}
      u32 x=0;for(u32 c:L){u32*p=E.find(((u64)x<<24)|c);u32 nx;if(p)nx=*p;else{nx=trans(x,c);edge(x,c,nx);}x=nx;}
      u32 p=ctrl(qs,reg,x);u32 n=0;for(u32 c:Rt){u32 m=newnode(0);addT(m,c,n);n=m;}addT(p,head,n);
      if(nst>R.maxS||nA>R.maxT)return -1;}
    for(size_t h=0;h<pq.size();){u32 n,ix;if(R.lf){n=pq.back().first;ix=pq.back().second;pq.pop_back();}else{n=pq[h].first;ix=pq[h].second;h++;}u32 a=pout[n][ix].first,m=pout[n][ix].second;u64 k=pctl[n]-1;u32 x=k>>14,qs=(k>>10)&15,reg=k&1023;
      u32 res=step(qs,scont[a]);if(res==0)return 0;if(res==1)continue;if(res==2)return -1;res-=16;
      u32 ts=tagstep(qs,reg,a,res);u32 w=ts>>10,d=(res>>4)&1,q2=res&15,reg2=ts&1023;
      if(d){u32 nx;u32*p=E.find(((u64)x<<24)|w);
        if(p)nx=*p;else{nx=trans(x,w);edge(x,w,nx);if(nx<pwait.size())for(size_t i=0;i<pwait[nx].size();i++){Pw pw=pwait[nx][i];fire(pw,w,x);}}
        addeps(ctrl(q2,reg2,nx),m);}
      else{if(pwait.size()<=x)pwait.resize(x+1);Pw pw{q2,reg2,w,m};pwait[x].push_back(pw);
        for(size_t i=0;i<pre[x].size();i++){auto pr=pre[x][i];fire(pw,pr.first,pr.second);}}
      if(nst>R.maxS||nA>R.maxT||npn>(1u<<19)||scont.size()>30000)return -1;}
    return 1;}
  void cert(const char*id){printf("CERT %s {\"kind\":\"blockdfa_pds\",\"rung\":\"%s\",\"b\":%d,\"blocks\":[",id,R.text.c_str(),b);
    for(size_t i=0;i<scont.size();i++){printf("%s[",i?",":"");u64 c=content[scont[i]];for(int j=0;j<b;j++){printf("%s%d",j?",":"",(int)(c%M.nk));c/=M.nk;}printf("]");}
    printf("],\"tags\":[");for(size_t i=0;i<stag.size();i++)printf("%s%llu",i?",":"",(unsigned long long)stag[i]);
    printf("],\"states\":%zu,\"edges\":[",nst);bool f=1;for(size_t j=0;j<E.K.size();j++)if(E.K[j]!=~0ULL){printf("%s[%llu,%llu,%u]",f?"":",",(unsigned long long)(E.K[j]>>24),(unsigned long long)(E.K[j]&0xffffff),E.V[j]);f=0;}
    printf("],\"nodes\":[");for(size_t i=0;i<npn;i++){u64 k=pctl[i];if(!k)printf("%s0",i?",":"");else{k--;printf("%s[%u,%u,%u]",i?",":"",(u32)((k>>10)&15),(u32)(k&1023),(u32)(k>>14));}}
    printf("],\"nfa\":[");f=1;for(size_t n=0;n<npn;n++)for(auto&t:pout[n]){printf("%s[%zu,%u,%u]",f?"":",",n,t.first,t.second);f=0;}printf("]}\n");}
};
static bool parse_rung(const char*ln,Rung&r){ // key=value tokens
  r=Rung(); r.text=ln; while(r.text.size()&&(r.text.back()=='\n'||r.text.back()==' '))r.text.pop_back();
  struct K{const char*k;int*v;}; int S=800,T=12000;
  K keys[]={{"b",&r.b},{"Ln",&r.L.mnc},{"Lm",&r.L.mod},{"La",&r.L.l1},{"Lz",&r.L.l2},{"Rn",&r.R.mnc},{"Rm",&r.R.mod},{"Ra",&r.R.l1},{"Rz",&r.R.l2},{"pm",&r.pm},{"pmw",&r.pmw},{"wv",&r.wv},{"wt",&r.wt},
    {"bag",&r.bag},{"bs",&r.bs},{"wd",&r.wd},{"vc",&r.vc},{"vm",&r.vm},{"ev",&r.ev},{"em",&r.em},{"rm",&r.rm},{"ex",&r.ex},{"keep",&r.keep},{"rg",&r.rg},{"rg2",&r.rg2},{"wk",&r.wk},{"br",&r.br},{"bk",&r.bk},{"bm",&r.bm},{"ht",&r.ht},{"hk",&r.hk},{"hm",&r.hm},{"hp",&r.hp},{"hx",&r.hx},{"hs",&r.hs},{"gs",&r.gs},{"gm",&r.gm},{"gf",&r.gf},{"wv2",&r.wv2},{"wn",&r.wn},{"lf",&r.lf},{"wr",&r.wr},{"wc",&r.wc},{"wi",&r.wi},{"ph",&r.ph},{"st",&r.st},{"fo",&r.fo},{"fk",&r.fk},{"rs",&r.rs},{"xs",&r.xs},{"xm",&r.xm},{"ue",&r.ue},{"um",&r.um},{"S",&S},{"T",&T},{"mir",&r.mir}};
  const char*p=ln;char key[16];int v,n;
  while(sscanf(p," %15[a-zA-Z0-9]=%d%n",key,&v,&n)==2){p+=n;bool hit=0;for(auto&k:keys)if(!strcmp(k.k,key)){*k.v=v;hit=1;break;}if(!hit)return false;}
  while(*p==' '||*p=='\n')p++; if(*p)return false; r.maxS=S;r.maxT=T;
  auto in=[](int x,std::initializer_list<int>a){for(int y:a)if(x==y)return true;return false;};
  return r.ph>=0&&r.ph<r.b&&r.st>=0&&r.st<=100000000&&r.fo>=0&&r.fk>=0&&r.fk<=5&&r.rs>=0&&r.rs<=1&&r.wn>=0&&r.wn<=12&&r.wc>=1&&r.wc<=200&&r.wr>=0&&r.wr<=1&&r.wi>=0&&r.wi<=3&&r.b>=1&&r.b<=8&&r.L.l1+r.L.l2<=8&&r.R.l1+r.R.l2<=8&&r.L.mnc>=1&&r.R.mnc>=1&&r.L.mnc<64&&r.R.mnc<64&&r.L.mod>=1&&r.R.mod>=1&&r.L.mod<64&&r.R.mod<64&&r.wd>=0&&r.wd<=5&&r.vc>=0&&r.vm>=1&&r.vc+r.vm<=60
    &&in(r.ev,{0,1,3,4,5,6,7,10,12,16})&&in(r.ex,{0,1,5,6,7,9,10,11,12,13,14,15,16,17,20})&&r.rg>=0&&r.rg<=48&&r.rg2>=0&&r.rg2<=48&&r.wk>=0&&r.wk<=8&&r.gf>=0&&(r.gf<=14||((r.gf==15||r.gf==16)&&r.gm>=2&&r.gm<=8)||((r.gf==20||r.gf==21)&&(r.gm==2||r.gm==3||r.gm==5||r.gm==7||r.gm==11||r.gm==13||r.gm==17||r.gm==31||r.gm==61||r.gm==127||r.gm==251)&&(r.gs%256)>=1&&(r.gs%256)<r.gm))&&(r.gf>=20||r.gf<5||r.gf==8||r.gf==11||r.gf==12||r.gf==14||r.gm<=1024)&&((r.gf!=7&&r.gf!=13)||(r.gm&(r.gm-1))==0)&&Run::regsize(r.rg,6)*Run::regsize(r.rg2,6)*(r.gf==1||r.gf==12?32:r.gf==2?243:r.gf==3||r.gf==8?16:r.gf==4||r.gf==6?256:r.gf==11||r.gf==14?64:r.gf==15||r.gf==16?r.gm*r.gm:r.gf?r.gm:1)<=1024&&r.br>=0&&r.br<=6&&r.bk>=0&&r.bk<=2&&r.bm>=0&&r.bm<64&&Run::regsize(r.rg,6)*Run::regsize(r.rg2,6)<=256&&r.ht>=0&&r.ht<=5&&r.hk>=1&&r.hk<=10&&r.hm>=1&&r.hm<64&&r.hp>=0&&r.hp<=5&&r.hx>=0&&r.hx<128&&r.hs>=0&&r.hs<=2&&r.gm>=1&&r.gm<=1024&&r.xm>=1&&r.xm<=256&&in(r.ue,{0,2,3,4,5,6,7,8})&&r.um>=1&&r.um<=8&&r.em>=0&&r.em<256&&r.rm>=0&&r.rm<256
    &&in(r.bag,{0,1,5,7,8,9,11,13,16,19,21,22,23,24,25,26,27,28,29})&&r.bs>=0&&r.bs<=2&&S>=1&&S<=500000&&T>=1&&r.gm>0&&T<=3000000;}
int main(int argc,char**argv){
  if(argc<2)return 2;bool all=0,cert=0;for(int i=2;i<argc;i++){if(!strcmp(argv[i],"--all"))all=1;if(!strcmp(argv[i],"--cert"))cert=1;}
  vector<Rung>rs;FILE*f=fopen(argv[1],"r");if(!f)return 2;char ln[512];
  while(fgets(ln,sizeof ln,f)){Rung r;if(ln[0]=='#'||ln[0]=='\n')continue;if(!parse_rung(ln,r)){fprintf(stderr,"bad rung %s",ln);return 2;}rs.push_back(r);}
  fclose(f);
  char id[64],ms[256];
  while(scanf("%63s %255s",id,ms)==2){Mach m;if(!parse(ms,m))continue;
    int won=-1;
    for(size_t i=0;i<rs.size();i++){chrono::steady_clock::time_point t0;if(all)t0=chrono::steady_clock::now();Mach mm=m;if(rs[i].mir)for(int q=0;q<m.nq;q++)for(int a=0;a<m.nk;a++)mm.D[q][a]=-mm.D[q][a];
      Run run(mm,rs[i]);int res=run.go();
      if(all){double us=chrono::duration<double,micro>(chrono::steady_clock::now()-t0).count();printf("R %s %zu %d %.0f %zu %zu\n",id,i,res,us,nst,run.nA);}
      if(res==1&&won<0){won=i;printf("P %s %zu %zu %zu\n",id,i,nst,run.nA);if(cert)run.cert(id);}
      if(won>=0&&!all)break;}
    printf("D %s %d\n",id,won);fflush(stdout);}
}
