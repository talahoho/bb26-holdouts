// bdfa2: tagged block-DFA closure with a head register.  Search only: every proof is re-checked by tools/deciders/blockdfa_reg_check.py.  A failure proves nothing.
// usage: bdfa2 LADDER [--all] [--cert] < "id machine" lines      ladder line: key=value settings (see README.md)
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
struct Map{ vector<u64>K; vector<u32>V; size_t n=0,mask=0;
  void init(size_t c){if(K.size()>c*4||K.size()<c){K.assign(c,~0ULL);V.resize(c);}else std::fill(K.begin(),K.end(),~0ULL);mask=K.size()-1;n=0;}
  u32* find(u64 k){size_t i=mix(k)&mask;while(true){if(K[i]==k)return &V[i];if(K[i]==~0ULL)return 0;i=(i+1)&mask;}}
  void put(u64 k,u32 v){if(2*n>=mask){vector<u64>ok;vector<u32>ov;ok.swap(K);ov.swap(V);K.assign(ok.size()*2,~0ULL);V.resize(ok.size()*2);mask=K.size()-1;n=0;for(size_t j=0;j<ok.size();j++)if(ok[j]!=~0ULL)put(ok[j],ov[j]);}
    size_t i=mix(k)&mask;while(K[i]!=~0ULL&&K[i]!=k)i=(i+1)&mask;if(K[i]!=k){K[i]=k;n++;}V[i]=v;}
};
struct St{u32 r[8];u32 n,pm,bag; bool operator==(const St&o)const{return n==o.n&&pm==o.pm&&bag==o.bag&&!memcmp(r,o.r,n*4);}};
static u64 hst(const St&s){u64 h=s.n*31+s.pm+((u64)s.bag<<20);for(u32 i=0;i<s.n;i++)h=mix(h^s.r[i]);return mix(h);}
struct Gen{int mnc,mod,l1,l2;};
struct Rung{int b=1;Gen L{1,1,2,2},R{1,1,2,2};int pm=0,pmw=0,wv=0,wt=0,bag=0,bs=0,wd=2,vc=0,vm=3,ev=0,em=0,rm=0,ex=0,keep=0,rg=0,ue=0,um=1;u32 maxS=800,maxT=12000;int mir=0;string text;};
struct Mach{int nq,nk;int W[4][6],D[4][6],N[4][6];};
static bool parse(const char*s,Mach&m){ vector<string>rows(1);for(const char*p=s;*p;p++){if(*p=='_')rows.push_back("");else rows.back()+=*p;}
  m.nq=rows.size();m.nk=rows[0].size()/3;if(m.nq!=2||m.nk>6)return false;
  for(int q=0;q<m.nq;q++)for(int a=0;a<m.nk;a++){const char*c=rows[q].c_str()+3*a;if(c[0]=='-'){m.W[q][a]=-1;continue;}m.W[q][a]=c[0]-'0';m.D[q][a]=c[1]=='R'?1:-1;m.N[q][a]=c[2]-'A';}
  return true;}
// tables reused between runs
static vector<St>states; static Map blk,symi,cache,trc,sidx,E[2],A;
static vector<vector<pair<u32,u32>>>pre[2],mv[2]; static size_t nst=0;
struct Run{
  const Mach&M;const Rung&R;int b;
  vector<u64>content; // content codes by content id
  vector<u32>scont; vector<u64>stag; // symbol -> content id, tag
  vector<u64>Q;size_t nA=0;
  Run(const Mach&m,const Rung&r):M(m),R(r),b(r.b){blk.init(64);symi.init(64);cache.init(64);trc.init(64);sidx.init(512);E[0].init(64);E[1].init(256);A.init(1024);nst=0;
    cid(0);sym(0,0);St z;z.n=0;z.pm=0;z.bag=0;intern(z);edge(0,0,0,0);edge(1,0,0,0);}
  u32 cid(u64 c){if(u32*p=blk.find(c))return *p;u32 i=content.size();content.push_back(c);blk.put(c,i);return i;}
  u32 sym(u32 c,u64 t){u64 h=mix(t)^((u64)c*0x9E3779B97F4A7C15ULL);while(true){if(h==~0ULL)h=0;u32*p=symi.find(h);if(!p){u32 i=scont.size();scont.push_back(c);stag.push_back(t);symi.put(h,i);return i;}
      if(scont[*p]==c&&stag[*p]==t)return *p;h=mix(h+1);}}
  u32 intern(const St&s){u64 h=hst(s);while(true){u32*p=sidx.find(h);if(!p){u32 i=nst++;if(i>=states.size()){states.push_back(s);for(int d=0;d<2;d++){pre[d].emplace_back();mv[d].emplace_back();}}else{states[i]=s;for(int d=0;d<2;d++){pre[d][i].clear();mv[d][i].clear();}}sidx.put(h,i);return i;}if(states[*p]==s)return *p;h=mix(h+1);}}
  void edge(int side,u32 p,u32 c,u32 q){E[side].put(((u64)p<<24)|c,q);pre[side][q].push_back({c,p});}
  u32 weight(u32 y){ if(!y) return R.pmw==0?1:0; u64 c=content[scont[y]],t=stag[y]; switch(R.pmw){case 0:return 1;case 1:return c!=0;case 2:{u32 s=0;for(int i=0;i<b;i++){s+=c%M.nk;c/=M.nk;}return s;}
      case 3:return ((t%9)-1)/2==0; case 4:return (t/59049)%64; case 5:{u32 s=0;for(int i=0;i<b;i++){s+=(c%M.nk)&1;c/=M.nk;}return s;} case 6:{u32 s=0;for(int i=0;i<b;i++){s+=(R.wv>>(3*(c%M.nk)))&7;c/=M.nk;}if(R.wt&&((t%9)-1)/2==0)s+=R.wt;return s;} default:return 1;}}
  // extra part of the history state ("bag"): it only shapes which automata are generated, the checker never reads it
  void bagstep(St&s,u32 y){u64 cc=content[scont[y]],t=stag[y];
    switch(R.bag){case 5:s.bag^=1u<<(cc%16);break;
      case 7:s.bag^=1u<<(mix(y)%16);break;
      case 8:{u32 sh=2*(cc%12),o=(s.bag>>sh)&3;s.bag=(s.bag&~(3u<<sh))|(((o+1)%3)<<sh);}break;
      case 9:s.bag^=1u<<((u32)((cc%12)*2+(((t%9)-1)/2))%32);break;
      case 11:s.bag^=1u<<((u32)((cc%6)+6*((t/59049)%4))%32);break;
      case 19:s.bag^=1u<<(cc%8);s.bag^=1u<<(8+(t%9));break;}}
  void bagrun(St&s,u32 y){u32 top=s.n?s.r[0]>>12:0; if(!y&&!top)return; u64 cy=content[scont[y]];
    if(R.bag==13){if(top!=y)s.bag^=1u<<(mix(cy*64+content[scont[top]])%24);} else if(cy)s.bag^=1;}
  u32 trans(int side,u32 p,u32 y){const Gen&g=side?R.R:R.L;St s=states[p];
    if(R.pm>1&&(p!=0||y!=0)){s.pm=(s.pm+weight(y))%R.pm;}
    if(R.bag&&y&&(!R.bs||R.bs==side+1)) bagstep(s,y);
    if(R.bag&&(R.bag==13||R.bag==16)&&(!R.bs||R.bs==side+1)) bagrun(s,y);
    if(!s.n){if(y){s.r[0]=(y<<12)|(1<<6)|(1%g.mod);s.n=1;}}
    else{u32 x=s.r[0]>>12,n=(s.r[0]>>6)&63,m=s.r[0]&63;
      if(x==y)s.r[0]=(x<<12)|(min<u32>(n+1,g.mnc)<<6)|((m+1)%g.mod);
      else{u32 t[10];t[0]=(y<<12)|(1<<6)|(1%g.mod);for(u32 i=0;i<s.n;i++)t[i+1]=s.r[i];u32 len=s.n+1;
        if(len>(u32)(g.l1+g.l2)){ if(R.bag==1){u32 v=t[g.l1]>>12;s.bag|=1u<<(content[scont[v]]%16);}
          for(u32 i=g.l1;i+1<len;i++)t[i]=t[i+1];len--;}
        s.n=len;memcpy(s.r,t,len*4);}}
    return intern(s);}
  void add(u32 qr,u32 a,u32 x,u32 r){u64 k=((u64)qr<<57)|((u64)a<<40)|((u64)x<<20)|r;if(!A.find(k)){A.put(k,1);Q.push_back(k);nA++;}}
  // block simulation on content only: 0 halt, 1 loop, 2 timeout, else ((cid<<8)|(dir<<4)|qs2)+16
  u32 step(u32 qs,u32 ci){u64 k=((u64)ci<<4)|qs;if(u32*p=cache.find(k))return *p;
    int q=qs>>1;int cells[16];u64 c=content[ci];for(int i=0;i<b;i++){cells[i]=c%M.nk;c/=M.nk;}
    int pos=(qs&1)?b-1:0;auto enc=[&](){u64 v=0;for(int i=b-1;i>=0;i--)v=v*M.nk+cells[i];return v;};
    int sq=q,sp=pos;u64 sc=enc();long lim=1;u32 res=2;
    for(long st=1;st<=200000;st++){int s=cells[pos];if(M.W[q][s]<0){res=0;break;}cells[pos]=M.W[q][s];int d=M.D[q][s];q=M.N[q][s];pos+=d;
      if(pos<0||pos>=b){u32 w=cid(enc());res=((w<<8)|((d==1?1:0)<<4)|(2*q+(d==1?0:1)))+16;break;}
      if(q==sq&&pos==sp&&enc()==sc){res=1;break;}
      if(st==lim){sq=q;sp=pos;sc=enc();lim*=2;}}
    cache.put(k,res);return res;}
  // tag and register for a block step: returns (symbol<<4 | newreg)
  u32 tagstep(u32 qs,u32 reg,u32 a,u32 res){u64 k=((u64)a<<12)|(qs<<4)|reg;if(u32*p=trc.find(k))return *p;
    u32 ci=scont[a],wi=res>>8,d=(res>>4)&1;u64 t=stag[a];
    u64 old=content[ci],nw=content[wi];u32 w=qs+1;
    u64 W=t%59049,V=(t/59049)%64,X=(t/3779136)&0x1fffff,U=(t/3779136)>>21;
    bool turn=(int)(qs&1)==(int)d;   // entered from right edge (1) and left to the right (1)
    bool changed=old!=nw; int ix=(turn?4:0)+(d?2:0)+(changed?1:0);
    bool cnt=R.ev==0||(R.ev==1&&changed)||(R.ev==3&&!turn)||(R.ev==4&&(W%9)!=w)||(R.ev==5&&!turn&&d==1)||(R.ev==6&&d==1)||R.ev==7||(R.ev==10&&!turn&&changed)||(R.ev==12&&(W%9)==w)||(R.ev==16&&((R.em>>ix)&1));
    u64 newt;
    if(R.keep&&!changed) newt=t;
    else{ u64 md=1;for(int i=0;i<R.wd;i++)md*=9; u64 W2=R.wd?(w+9*W)%md:0;
      u64 V2=V;
      if((R.ev==7&&turn)||(R.ev==16&&((R.rm>>ix)&1)))V2=0;
      else if(cnt&&(R.vc+R.vm)>1){V2=V+1; if(V2>=(u64)(R.vc+R.vm))V2=R.vc+(V+1-R.vc)%R.vm;}
      u64 X2=0; u64 nk=M.nk;
      switch(R.ex){case 1:X2=old%nk;break;case 5:X2=reg;break;case 6:X2=old%nk+nk*(X%nk);break;case 7:X2=(X+turn)%3;break;case 9:X2=(X+!turn)%2;break;case 10:X2=turn?0:(X+1)%4;break;}
      u64 U2=0;
      if(R.um>1){bool uc=R.ue==0||(R.ue==2&&turn)||(R.ue==3&&!turn)||(R.ue==4&&d==1)||(R.ue==5&&d==0)||R.ue==6||R.ue==7||(R.ue==8&&!turn&&d==1);
        bool ur=(R.ue==6&&turn)||(R.ue==7&&changed); U2=ur?0:uc?(U+1)%R.um:U;}
      newt=W2+59049*V2+3779136*(X2+2097152*U2);}
    u32 nr=0; switch(R.rg){case 1:nr=w;break;case 2:nr=(reg+turn)&1;break;case 4:nr=nw%4;break;case 8:nr=nw%M.nk;break;case 9:nr=old%M.nk;break;case 12:nr=(t/59049)%8;break;}
    u32 sy=sym(wi,newt);u32 out=(sy<<4)|nr;trc.put(k,out);return out;}
  int go(){
    add(0,0,0,0);
    while(!Q.empty()){u64 k=Q.back();Q.pop_back();u32 qr=k>>57,qs=qr>>4,reg=qr&15,a=(k>>40)&0x1ffff,x=(k>>20)&0xfffff,r=k&0xfffff;
      u32 res=step(qs,scont[a]);if(res==0)return 0;if(res==1)continue;if(res==2)return -1;res-=16;
      u32 ts=tagstep(qs,reg,a,res);u32 w=ts>>4,d=(res>>4)&1,q2=(res&15)*16+(ts&15);int s=d?0:1;u32 from=d?x:r,other=d?r:x;
      u32 nx;u32*p=E[s].find(((u64)from<<24)|w);
      if(p)nx=*p;else{nx=trans(s,from,w);edge(s,from,w,nx);for(auto&pr:mv[s][nx]){
            if(s==0)add(pr.first,w,from,pr.second);else add(pr.first,w,pr.second,from);}}
      int o=1-s; mv[o][other].push_back({q2,nx});
      for(size_t i=0;i<pre[o][other].size();i++){u32 c=pre[o][other][i].first,src=pre[o][other][i].second;
        if(d)add(q2,c,nx,src);else add(q2,c,src,nx);}
      if(nst>R.maxS||nA>R.maxT||scont.size()>60000)return -1;}
    return 1;}
  void cert(const char*id){printf("CERT %s {\"kind\":\"blockdfa_reg\",\"rung\":\"%s\",\"b\":%d,\"blocks\":[",id,R.text.c_str(),b);
    for(size_t i=0;i<scont.size();i++){printf("%s[",i?",":"");u64 c=content[scont[i]];for(int j=0;j<b;j++){printf("%s%d",j?",":"",(int)(c%M.nk));c/=M.nk;}printf("]");}
    printf("],\"tags\":[");for(size_t i=0;i<stag.size();i++)printf("%s%llu",i?",":"",(unsigned long long)stag[i]);
    printf("],\"states\":%zu",nst);
    for(int s=0;s<2;s++){printf(",\"edges%c\":[",s?'R':'L');bool f=1;for(size_t j=0;j<E[s].K.size();j++)if(E[s].K[j]!=~0ULL){printf("%s[%llu,%llu,%u]",f?"":",",(unsigned long long)(E[s].K[j]>>24),(unsigned long long)(E[s].K[j]&0xffffff),E[s].V[j]);f=0;}printf("]");}
    printf(",\"tuples\":[");bool f=1;for(size_t j=0;j<A.K.size();j++)if(A.K[j]!=~0ULL){u64 k=A.K[j];printf("%s[%u,%u,%u,%u,%u]",f?"":",",(u32)(k>>61),(u32)((k>>57)&15),(u32)((k>>40)&0x1ffff),(u32)((k>>20)&0xfffff),(u32)(k&0xfffff));f=0;}printf("]}\n");}
};
static bool parse_rung(const char*ln,Rung&r){ // key=value tokens
  r=Rung(); r.text=ln; while(r.text.size()&&(r.text.back()=='\n'||r.text.back()==' '))r.text.pop_back();
  struct K{const char*k;int*v;}; int S=800,T=12000;
  K keys[]={{"b",&r.b},{"Ln",&r.L.mnc},{"Lm",&r.L.mod},{"La",&r.L.l1},{"Lz",&r.L.l2},{"Rn",&r.R.mnc},{"Rm",&r.R.mod},{"Ra",&r.R.l1},{"Rz",&r.R.l2},{"pm",&r.pm},{"pmw",&r.pmw},{"wv",&r.wv},{"wt",&r.wt},
    {"bag",&r.bag},{"bs",&r.bs},{"wd",&r.wd},{"vc",&r.vc},{"vm",&r.vm},{"ev",&r.ev},{"em",&r.em},{"rm",&r.rm},{"ex",&r.ex},{"keep",&r.keep},{"rg",&r.rg},{"ue",&r.ue},{"um",&r.um},{"S",&S},{"T",&T},{"mir",&r.mir}};
  const char*p=ln;char key[16];int v,n;
  while(sscanf(p," %15[a-zA-Z0-9]=%d%n",key,&v,&n)==2){p+=n;bool hit=0;for(auto&k:keys)if(!strcmp(k.k,key)){*k.v=v;hit=1;break;}if(!hit)return false;}
  while(*p==' '||*p=='\n')p++; if(*p)return false; r.maxS=S;r.maxT=T;
  auto in=[](int x,std::initializer_list<int>a){for(int y:a)if(x==y)return true;return false;};
  return r.b>=1&&r.b<=8&&r.L.l1+r.L.l2<=8&&r.R.l1+r.R.l2<=8&&r.L.mnc>=1&&r.R.mnc>=1&&r.L.mnc<64&&r.R.mnc<64&&r.L.mod>=1&&r.R.mod>=1&&r.L.mod<64&&r.R.mod<64&&r.wd>=0&&r.wd<=5&&r.vc>=0&&r.vm>=1&&r.vc+r.vm<=60
    &&in(r.ev,{0,1,3,4,5,6,7,10,12,16})&&in(r.ex,{0,1,5,6,7,9,10})&&in(r.rg,{0,1,2,4,8,9,12})&&in(r.ue,{0,2,3,4,5,6,7,8})&&r.um>=1&&r.um<=8&&r.em>=0&&r.em<256&&r.rm>=0&&r.rm<256
    &&in(r.bag,{0,1,5,7,8,9,11,13,16,19})&&r.bs>=0&&r.bs<=2&&S>=1&&S<=500000&&T>=1&&T<=3000000;}
int main(int argc,char**argv){
  if(argc<2)return 2;bool all=0,cert=0;for(int i=2;i<argc;i++){if(!strcmp(argv[i],"--all"))all=1;if(!strcmp(argv[i],"--cert"))cert=1;}
  vector<Rung>rs;FILE*f=fopen(argv[1],"r");if(!f)return 2;char ln[512];
  while(fgets(ln,sizeof ln,f)){Rung r;if(ln[0]=='#'||ln[0]=='\n')continue;if(!parse_rung(ln,r)){fprintf(stderr,"bad rung %s",ln);return 2;}rs.push_back(r);}
  fclose(f);
  char id[64],ms[256];
  while(scanf("%63s %255s",id,ms)==2){Mach m;if(!parse(ms,m))continue;
    int won=-1;
    for(size_t i=0;i<rs.size();i++){chrono::steady_clock::time_point t0;if(all)t0=chrono::steady_clock::now();Mach mm=m;if(rs[i].mir)for(int q=0;q<m.nq;q++)for(int a=0;a<m.nk;a++)mm.D[q][a]=-mm.D[q][a];Run run(mm,rs[i]);int res=run.go();
      if(all){double us=chrono::duration<double,micro>(chrono::steady_clock::now()-t0).count();printf("R %s %zu %d %.0f %zu %zu\n",id,i,res,us,nst,run.nA);}
      if(res==1){if(won<0){won=i;printf("P %s %zu %zu %zu\n",id,i,nst,run.nA);if(cert)run.cert(id);}if(!all)break;}}
    printf("D %s %d\n",id,won);fflush(stdout);}
}
