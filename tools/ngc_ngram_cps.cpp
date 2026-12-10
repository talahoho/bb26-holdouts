// ngc: n-gram Closed Position Set decider with per-cell history (fixed or LRU), C++ port of tools/deciders/ngram_cps.py
// Reads "id\tcode" lines on stdin; for each, tries the rungs given as args "n:h:lru:maxctx" (first success wins).
// Output (stdout): id \t RESULT \t rung \t contexts \t secs [\t certificate-json]  ; RESULT = PROVED | HALT_ABS | LIMIT
// A certificate is only trusted after tools/deciders/certcheck.py accepts it.
#include <bits/stdc++.h>
#include <chrono>
using namespace std;
typedef unsigned __int128 u128; typedef uint64_t u64; typedef uint16_t u16;
struct H128{size_t operator()(const u128&x)const{u64 a=(u64)x,b=(u64)(x>>64);a^=b*0x9E3779B97F4A7C15ULL;a^=a>>29;a*=0xBF58476D1CE4E5B9ULL;a^=a>>32;return a;}};
struct Tr{int w,d,q;};
static Tr T[2][6]; static bool haltT[2][6];
static bool parse(const string&s){ if(s.size()!=37||s[18]!='_')return false; for(int q=0;q<2;q++)for(int v=0;v<6;v++){const char*c=s.c_str()+q*19+v*3; if(c[0]=='-'){haltT[q][v]=1;}else{haltT[q][v]=0;T[q][v]={c[0]-'0',c[1]=='R'?1:-1,c[2]-'A'};}} return true;}
struct Res{string res;long long ctx;double secs;string cert;};
typedef vector<pair<int,int>> Hist; // (state, read)
static Hist newhist(const Hist&h,bool lru,int H,int q,int v){ pair<int,int>p(q,v); Hist r; if(lru){r.push_back(p);for(auto&x:h)if(x!=p)r.push_back(x); if((int)r.size()>H)r.resize(H);} else { r=h; r.push_back(p); if(H&&(int)r.size()>H)r.erase(r.begin()); if(!H)r.clear(); } return r; }
Res decide(int n,int H,bool lru,long long maxctx,double secs){
  auto t0=chrono::steady_clock::now(); auto el=[&](){return chrono::duration<double>(chrono::steady_clock::now()-t0).count();};
  vector<pair<int,Hist>> syms; map<pair<int,Hist>,int> idx; syms.push_back({0,{}}); idx[syms[0]]=0;
  // trans cache: key (q,i)
  vector<array<int,4>> tc[2]; // per state: [j,d,q2,valid]
  auto step=[&](int q,int i,int&j,int&d,int&q2)->bool{ auto&v=tc[q]; if((int)v.size()<=i) v.resize(syms.size()+16,array<int,4>{0,0,0,-1}); if(v[i][3]==-1){ int val=syms[i].first; if(haltT[q][val]){v[i]={0,0,0,0};} else { Tr r=T[q][val]; pair<int,Hist> s2={r.w,newhist(syms[i].second,lru,H,q,val)}; auto it=idx.find(s2); int jj; if(it==idx.end()){jj=syms.size();syms.push_back(s2);idx[s2]=jj;} else jj=it->second; if((int)v.size()<=i) v.resize(i+16,array<int,4>{0,0,0,-1}); v[i]={jj,r.d,r.q,1}; } } if(v[i][3]==0)return false; j=v[i][0];d=v[i][1];q2=v[i][2];return true;};
  auto G=[&](const vector<int>&c){u64 x=0;for(int a:c)x=(x<<16)|a;return x;};
  // gram sets and continuation maps keyed by (n-1)-prefix packed u64
  unordered_set<u64> SL,SR; unordered_map<u64,vector<int>> cL,cR;
  // contexts: encode (q,hd,Lp[n-1],Rp[n-1]) into u128
  int m=n-1;
  auto enc=[&](int q,int hd,const int*L,const int*R){u128 x=q; x=(x<<16)|hd; for(int i=0;i<m;i++)x=(x<<16)|L[i]; for(int i=0;i<m;i++)x=(x<<16)|R[i]; return x;};
  struct Ctx{int q,hd; int L[4],R[4];};
  vector<Ctx> ctxs; unordered_set<u128,H128> seen;
  // pending lists: contexts waiting for new continuation keyed by prefix. moveRight (d=+1) uses cR[Rp]; moveLeft uses cL[Lp]
  unordered_map<u64,vector<int>> waitR, waitL; // ctx index (post-step info recomputed on demand)
  auto packm=[&](const int*a){u64 x=0;for(int i=0;i<m;i++)x=(x<<16)|a[i];return x;};
  vector<int> work;
  auto addctx=[&](int q,int hd,const int*L,const int*R){u128 e=enc(q,hd,L,R); if(seen.insert(e).second){Ctx c;c.q=q;c.hd=hd;for(int i=0;i<m;i++){c.L[i]=L[i];c.R[i]=R[i];} ctxs.push_back(c); work.push_back(ctxs.size()-1);} };
  int Z[4]={0,0,0,0};
  { vector<int> z(n,0); u64 zg=G(z); SL.insert(zg);SR.insert(zg); u64 zp=0; cL[zp].push_back(0); cR[zp].push_back(0);} // prefix of zero gram = zero (m zeros)
  addctx(0,0,Z,Z);
  auto fail=[&](const string&r){return Res{r,(long long)ctxs.size(),el(),""};};
  // processing a context: compute step; ensure gram in set (add -> may trigger wake-ups); then successors for existing continuations; register waiting
  // new gram addition: add to set; push continuation; wake waiting contexts keyed by that prefix.
  deque<pair<int,u64>> wakeQ; // (side 0=L grams,1=R, gram)
  auto addGram=[&](bool left,const int*g){ // g[0..n-1]
    u64 gk=G(vector<int>(g,g+n)); auto&S=left?SL:SR; if(!S.insert(gk).second)return; u64 pk=0; for(int i=0;i<m;i++)pk=(pk<<16)|g[i]; (left?cL:cR)[pk].push_back(g[n-1]); wakeQ.push_back({left?0:1,gk}); };
  long long iter=0;
  while(true){
    while(!work.empty()){
      int ci=work.back(); work.pop_back(); Ctx c=ctxs[ci];
      if(((++iter)&1023)==0 && (el()>secs)) return fail("LIMIT");
      if((long long)ctxs.size()>maxctx) return fail("LIMIT");
      int j,d,q2; if(!step(c.q,c.hd,j,d,q2)) return Res{"HALT_ABS",(long long)ctxs.size(),el(),""};
      if(d==1){ int g[5]; g[0]=j; for(int i=0;i<m;i++)g[1+i]=c.L[i]; addGram(true,g);
        int nL[4]; for(int i=0;i<m;i++)nL[i]=g[i]; u64 rk=packm(c.R); waitR[rk].push_back(ci);
        auto it=cR.find(rk); if(it!=cR.end()){ vector<int> xs=it->second; for(int x:xs){ int nR[4]; for(int i=0;i+1<m;i++)nR[i]=c.R[i+1]; nR[m-1]=x; if(m==0){} addctx(q2,c.R[0],nL,nR);} } }
      else { int g[5]; g[0]=j; for(int i=0;i<m;i++)g[1+i]=c.R[i]; addGram(false,g);
        int nR[4]; for(int i=0;i<m;i++)nR[i]=g[i]; u64 lk=packm(c.L); waitL[lk].push_back(ci);
        auto it=cL.find(lk); if(it!=cL.end()){ vector<int> xs=it->second; for(int x:xs){ int nL[4]; for(int i=0;i+1<m;i++)nL[i]=c.L[i+1]; nL[m-1]=x; addctx(q2,c.L[0],nL,nR);} } }
    }
    if(wakeQ.empty())break;
    while(!wakeQ.empty()){ auto [side,gk]=wakeQ.front(); wakeQ.pop_front();
      // decode gram: n symbols, prefix = first m, last = continuation x
      int x=gk&0xFFFF; u64 pk=gk>>16;
      auto&W=side==0?waitL:waitR; auto it=W.find(pk); if(it==W.end())continue; vector<int> cs=it->second;
      for(int ci:cs){ Ctx c=ctxs[ci]; int j,d,q2; step(c.q,c.hd,j,d,q2);
        if(side==1){ // right grams: contexts that moved right
          int g[5]; g[0]=j; for(int i=0;i<m;i++)g[1+i]=c.L[i]; int nL[4]; for(int i=0;i<m;i++)nL[i]=g[i]; int nR[4]; for(int i=0;i+1<m;i++)nR[i]=c.R[i+1]; nR[m-1]=x; addctx(q2,c.R[0],nL,nR);
        } else { int g[5]; g[0]=j; for(int i=0;i<m;i++)g[1+i]=c.R[i]; int nR[4]; for(int i=0;i<m;i++)nR[i]=g[i]; int nL[4]; for(int i=0;i+1<m;i++)nL[i]=c.L[i+1]; nL[m-1]=x; addctx(q2,c.L[0],nL,nR);} }
      if(!work.empty())break; }
    if(work.empty()&&wakeQ.empty())break;
  }
  // certificate
  string cert="{\"kind\":\"ngram_cps\",\"n\":"+to_string(n)+",\"hist\":"+to_string(H)+",\"lru\":"+(lru?"true":"false")+",\"symbols\":[";
  for(size_t i=0;i<syms.size();i++){ if(i)cert+=","; cert+="["+to_string(syms[i].first)+",["; for(size_t k=0;k<syms[i].second.size();k++){ if(k)cert+=","; cert+="["+to_string(syms[i].second[k].first)+","+to_string(syms[i].second[k].second)+"]"; } cert+="]]"; }
  auto dump=[&](unordered_set<u64>&S){ vector<u64> v(S.begin(),S.end()); sort(v.begin(),v.end()); string s="["; for(size_t i=0;i<v.size();i++){ if(i)s+=","; s+="["; for(int k=0;k<n;k++){ if(k)s+=","; s+=to_string((int)((v[i]>>(16*(n-1-k)))&0xFFFF)); } s+="]"; } return s+"]"; };
  cert+="],\"SL\":"+dump(SL)+",\"SR\":"+dump(SR)+"}";
  return Res{"PROVED",(long long)ctxs.size(),el(),cert};
}
int main(int argc,char**argv){
  bool nocert=false; vector<array<long long,4>> rungs; double secs=60; 
  for(int i=1;i<argc;i++){ string a=argv[i]; if(a=="--nocert"){nocert=true;continue;} if(a.rfind("--secs=",0)==0){secs=atof(a.c_str()+7);continue;} long long n,h,l,mc; if(sscanf(a.c_str(),"%lld:%lld:%lld:%lld",&n,&h,&l,&mc)==4)rungs.push_back({n,h,l,mc}); }
  string id,code; 
  while(cin>>id>>code){ if(!parse(code))continue; bool done=false;
    for(auto&r:rungs){ Res R=decide(r[0],r[1],r[2],r[3],secs); char buf[96]; snprintf(buf,96,"%lld:%lld:%lld",r[0],r[1],r[2]);
      printf("%s\t%s\t%s\t%lld\t%.3f",id.c_str(),R.res.c_str(),buf,R.ctx,R.secs); if(R.res=="PROVED"&&!nocert)printf("\t%s",R.cert.c_str()); printf("\n"); fflush(stdout); if(R.res=="PROVED"){done=true;break;} }
    (void)done; }
}
