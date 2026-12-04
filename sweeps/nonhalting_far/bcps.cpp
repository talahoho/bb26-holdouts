// bcps.cpp - C++ port of the project's block n-gram CPS with per-block history (tools/deciders/bcps_h.py, 'bcps_h-1').
// Same search, same certificate semantics (checked by the project's bcps_h_check.py).  2-state, 6-symbol machines.
// usage:
//   bcps B CHUNKFILE b n hist lru maxctx secs [certdir]     batch: one machine per line "code[<TAB>id]"; TSV per machine
//   bcps S CODE b n hist lru maxctx secs [certfile]         single machine
// result per machine: PROVED_NONHALT | HALT_REACHABLE_IN_ABSTRACTION | LIMIT | MACRO_LONG
// TSV: id code result contexts symbols blocks secs b n hist lru
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <cstdint>
#include <vector>
#include <string>
#include <unordered_map>
#include <unordered_set>
#include <time.h>
using namespace std;
typedef uint64_t u64; typedef uint32_t u32;
static double now(){timespec t;clock_gettime(CLOCK_MONOTONIC,&t);return t.tv_sec+t.tv_nsec*1e-9;}

struct Trans{int w,d,q;bool halt;};
static Trans T[2][6];
static bool parse(const char*c){
  const char*e=strchr(c,'_'); if(!e) return false;
  for(int st=0;st<2;st++){
    const char*p=st?e+1:c;
    for(int v=0;v<6;v++,p+=3){
      if(p[0]=='-'){T[st][v]={0,0,0,true};}
      else{ if(p[0]<'0'||p[0]>'5'||(p[1]!='L'&&p[1]!='R')||(p[2]!='A'&&p[2]!='B')) return false;
        T[st][v]={p[0]-'0',p[1]=='R'?1:-1,p[2]-'A',false}; }
    }
  }
  return true;
}

static int B,N,H;static bool LRU;
static u64 P6[20];
// ---- macro machine ----
struct MRes{int8_t kind; /*0 exit,1 halt,2 loop,3 toolong*/ int nb; int8_t d; int8_t q2;};
static vector<u64> blocks; static unordered_map<u64,int> bidx;
static unordered_map<u64,MRes> mcache;
static int intern(u64 code){auto it=bidx.find(code);if(it!=bidx.end())return it->second;int j=blocks.size();blocks.push_back(code);bidx[code]=j;return j;}
static const long MAXMACRO=20000000;
static MRes macroStep(int qs,int bid){
  u64 key=((u64)bid<<3)|qs; auto it=mcache.find(key); if(it!=mcache.end()) return it->second;
  int q=qs>>1,e=qs&1; int cells[20]; u64 c=blocks[bid];
  for(int i=0;i<B;i++){cells[i]=c%6;c/=6;}
  int pos=e==0?0:B-1; MRes r;
  // Brent loop detection on exact (q,pos,cells)
  int sq=q,spos=pos,scells[20];memcpy(scells,cells,sizeof(int)*B);long power=1,lam=0,steps=0;
  r.kind=3;r.nb=0;r.d=0;r.q2=0;
  while(true){
    const Trans&t=T[q][cells[pos]];
    if(t.halt){r.kind=1;break;}
    cells[pos]=t.w;pos+=t.d;q=t.q;
    if(pos<0||pos>=B){u64 code=0;for(int i=B-1;i>=0;i--)code=code*6+cells[i];
      r.kind=0;r.nb=intern(code);r.d=t.d;r.q2=2*q+(t.d==1?0:1);break;}
    if(q==sq&&pos==spos&&memcmp(cells,scells,sizeof(int)*B)==0){r.kind=2;break;}
    if(++lam==power){sq=q;spos=pos;memcpy(scells,cells,sizeof(int)*B);power*=2;lam=0;}
    if(++steps>MAXMACRO){r.kind=3;break;}
  }
  mcache[key]=r;return r;
}
// ---- augmented symbols ----
struct SymInfo{int bid; vector<u32> hs;};  // hs elements: (bid<<2)|qs  (qs<4 for 2 states)
static vector<SymInfo> syms; static unordered_map<string,int> sidx;
static string skey(int bid,const vector<u32>&hs){string k((char*)&bid,4);if(!hs.empty())k.append((const char*)hs.data(),hs.size()*4);return k;}
static int internSym(int bid,const vector<u32>&hs){string k=skey(bid,hs);auto it=sidx.find(k);if(it!=sidx.end())return it->second;int j=syms.size();syms.push_back({bid,hs});sidx.emplace(k,j);return j;}
struct SRes{int8_t kind;int w;int8_t d;int8_t q2;};
static unordered_map<u64,SRes> scache;
static SRes sstep(int q,int i){
  u64 key=((u64)i<<3)|q;auto it=scache.find(key);if(it!=scache.end())return it->second;
  int bid=syms[i].bid;MRes m=macroStep(q,bid);SRes r;r.kind=m.kind;r.w=0;r.d=0;r.q2=0;
  if(m.kind==0){
    vector<u32> hs=syms[i].hs; u32 pair=((u32)bid<<2)|q; vector<u32> nh;
    if(H>0){
      if(LRU){nh.push_back(pair);for(u32 x:hs)if(x!=pair)nh.push_back(x);if((int)nh.size()>H)nh.resize(H);}
      else{nh=hs;nh.push_back(pair);if((int)nh.size()>H)nh.erase(nh.begin(),nh.end()-H);}
    }
    r.w=internSym(m.nb,nh);r.d=m.d;r.q2=m.q2;
  }
  scache[key]=r;return r;
}
// ---- grams / contexts ----
struct G{u32 s[4];bool operator==(const G&o)const{return s[0]==o.s[0]&&s[1]==o.s[1]&&s[2]==o.s[2]&&s[3]==o.s[3];}};
struct GH{size_t operator()(const G&g)const{u64 h=1469598103934665603ull;for(int i=0;i<4;i++){h^=g.s[i]+0x9e3779b97f4a7c15ull+(h<<6)+(h>>2);h*=1099511628211ull;}return h;}};
struct Ctx{int q;u32 hd;G L,R;bool operator==(const Ctx&o)const{return q==o.q&&hd==o.hd&&L==o.L&&R==o.R;}};
struct CH{size_t operator()(const Ctx&c)const{GH g;return g(c.L)*1000003ull^g(c.R)*998244353ull^((u64)c.hd*0x9E3779B97F4A7C15ull)^c.q;}};
static G Z(){G g;memset(&g,0,sizeof g);return g;}
// gram of length n stored in s[0..n-1]; prefix (n-1) stored with s[n-1]=0
static G prefix(const G&g){G p=g;p.s[N-1]=0;return p;}
struct Wait{int q;u32 nh;G L,R;};

static const char* run(const char*code,int maxctx,double secs,size_t&nctx,size_t&nsym,size_t&nblk,double&tm_,FILE*certf){
  double t0=now();
  blocks.clear();bidx.clear();mcache.clear();syms.clear();sidx.clear();scache.clear();
  intern(0);internSym(0,vector<u32>());
  unordered_set<G,GH> SL,SR; unordered_map<G,vector<u32>,GH> contL,contR; unordered_map<G,vector<Wait>,GH> waitL,waitR;
  G z=Z(); SL.insert(z);SR.insert(z); contL[prefix(z)].push_back(0); contR[prefix(z)].push_back(0);
  unordered_set<Ctx,CH> seen; vector<Ctx> work;
  Ctx st;st.q=0;st.hd=0;st.L=Z();st.R=Z();seen.insert(st);work.push_back(st);
  long ctr=0; const char*res=nullptr;
  auto add=[&](const Ctx&c){if(seen.insert(c).second)work.push_back(c);};
  while(!work.empty()){
    Ctx c=work.back();work.pop_back();
    SRes r=sstep(c.q,c.hd);
    if(r.kind==1){res="HALT_REACHABLE_IN_ABSTRACTION";break;}
    if(r.kind==3){res="MACRO_LONG";break;}
    if(r.kind==0){
      u32 w=r.w;
      if(r.d==1){
        G g;g.s[0]=w;for(int i=1;i<N;i++)g.s[i]=c.L.s[i-1];for(int i=N;i<4;i++)g.s[i]=0;
        if(!SL.count(g)){
          SL.insert(g);G pg=prefix(g);auto&cs=contL[pg];cs.push_back(g.s[N-1]);
          auto wi=waitL.find(pg);
          if(wi!=waitL.end()){ vector<Wait> ws=wi->second; for(auto&x:ws){Ctx n2;n2.q=x.q;n2.hd=x.nh;n2.R=x.R;n2.L=Z();for(int i=0;i<N-2;i++)n2.L.s[i]=x.L.s[i+1];n2.L.s[N-2]=g.s[N-1];add(n2);} }
        }
        G nL=Z();for(int i=0;i<N-1;i++)nL.s[i]=g.s[i];
        u32 nh=c.R.s[0];
        waitR[c.R].push_back({r.q2,nh,nL,c.R});
        auto ci=contR.find(c.R);
        if(ci!=contR.end()){ vector<u32> xs=ci->second; for(u32 x:xs){Ctx n2;n2.q=r.q2;n2.hd=nh;n2.L=nL;n2.R=Z();for(int i=0;i<N-2;i++)n2.R.s[i]=c.R.s[i+1];n2.R.s[N-2]=x;add(n2);} }
      }else{
        G g;g.s[0]=w;for(int i=1;i<N;i++)g.s[i]=c.R.s[i-1];for(int i=N;i<4;i++)g.s[i]=0;
        if(!SR.count(g)){
          SR.insert(g);G pg=prefix(g);auto&cs=contR[pg];cs.push_back(g.s[N-1]);
          auto wi=waitR.find(pg);
          if(wi!=waitR.end()){ vector<Wait> ws=wi->second; for(auto&x:ws){Ctx n2;n2.q=x.q;n2.hd=x.nh;n2.L=x.L;n2.R=Z();for(int i=0;i<N-2;i++)n2.R.s[i]=x.R.s[i+1];n2.R.s[N-2]=g.s[N-1];add(n2);} }
        }
        G nR=Z();for(int i=0;i<N-1;i++)nR.s[i]=g.s[i];
        u32 nh=c.L.s[0];
        waitL[c.L].push_back({r.q2,nh,c.L,nR});
        auto ci=contL.find(c.L);
        if(ci!=contL.end()){ vector<u32> xs=ci->second; for(u32 x:xs){Ctx n2;n2.q=r.q2;n2.hd=nh;n2.R=nR;n2.L=Z();for(int i=0;i<N-2;i++)n2.L.s[i]=c.L.s[i+1];n2.L.s[N-2]=x;add(n2);} }
      }
    }
    ctr++;
    if((long)seen.size()>maxctx||((ctr&255)==0&&now()-t0>secs)){res="LIMIT";break;}
  }
  if(!res)res="PROVED_NONHALT";
  nctx=seen.size();nsym=syms.size();nblk=blocks.size();tm_=now()-t0;
  if(certf&&!strcmp(res,"PROVED_NONHALT")){
    fprintf(certf,"{\"kind\":\"bcps_h\",\"b\":%d,\"n\":%d,\"hist\":%d,\"lru\":%s,\"blocks\":[",B,N,H,LRU?"true":"false");
    for(size_t i=0;i<blocks.size();i++){u64 cc=blocks[i];fprintf(certf,"%s[",i?",":"");for(int j=0;j<B;j++){fprintf(certf,"%s%d",j?",":"",(int)(cc%6));cc/=6;}fputc(']',certf);}
    fprintf(certf,"],\"symbols\":[");
    for(size_t i=0;i<syms.size();i++){fprintf(certf,"%s[%d,[",i?",":"",syms[i].bid);for(size_t k=0;k<syms[i].hs.size();k++){u32 p=syms[i].hs[k];fprintf(certf,"%s[%u,%u]",k?",":"",p&3,p>>2);}fprintf(certf,"]]");}
    fprintf(certf,"],\"SL\":[");
    bool f=true;for(auto&g:SL){fprintf(certf,"%s[",f?"":",");f=false;for(int i=0;i<N;i++)fprintf(certf,"%s%u",i?",":"",g.s[i]);fputc(']',certf);}
    fprintf(certf,"],\"SR\":[");f=true;for(auto&g:SR){fprintf(certf,"%s[",f?"":",");f=false;for(int i=0;i<N;i++)fprintf(certf,"%s%u",i?",":"",g.s[i]);fputc(']',certf);}
    fprintf(certf,"]}\n");
  }
  return res;
}
int main(int argc,char**argv){
  if(argc<9){fprintf(stderr,"usage: bcps B CHUNK b n hist lru maxctx secs [certdir] | bcps S CODE b n hist lru maxctx secs [certfile]\n");return 2;}
  bool batch=argv[1][0]=='B';
  B=atoi(argv[3]);N=atoi(argv[4]);H=atoi(argv[5]);LRU=atoi(argv[6])!=0;int maxctx=atoi(argv[7]);double secs=atof(argv[8]);
  if(B<1||B>16||N<2||N>4){fprintf(stderr,"b in 1..16, n in 2..4\n");return 2;}
  P6[0]=1;for(int i=1;i<20;i++)P6[i]=P6[i-1]*6;
  const char*certarg=argc>9?argv[9]:nullptr;
  if(!batch){
    if(!parse(argv[2])){puts("parse");return 2;}
    FILE*cf=certarg?fopen(certarg,"w"):nullptr;size_t a,b2,c;double t;
    const char*r=run(argv[2],maxctx,secs,a,b2,c,t,cf);if(cf)fclose(cf);
    printf("%s\t%s\t%zu\t%zu\t%zu\t%.3f\n",argv[2],r,a,b2,c,t);return 0;
  }
  FILE*f=fopen(argv[2],"r");if(!f)return 2;char line[512];
  while(fgets(line,sizeof line,f)){
    char code[128],id[64];id[0]=0;
    if(sscanf(line,"%127s %63s",code,id)<1)continue;
    if(!parse(code)){printf("%s\t%s\tPARSE\n",id,code);continue;}
    FILE*cf=nullptr;string cp;
    if(certarg&&id[0]){cp=string(certarg)+"/"+id+".json.tmp";cf=fopen(cp.c_str(),"w");}
    size_t a,b2,c;double t;const char*r=run(code,maxctx,secs,a,b2,c,t,cf);
    if(cf){fclose(cf);string fin=cp.substr(0,cp.size()-4);if(!strcmp(r,"PROVED_NONHALT"))rename(cp.c_str(),fin.c_str());else remove(cp.c_str());}
    printf("%s\t%s\t%s\t%zu\t%zu\t%zu\t%.4f\t%d\t%d\t%d\t%d\n",id,code,r,a,b2,c,t,B,N,H,(int)LRU);fflush(stdout);
  }
  return 0;
}
