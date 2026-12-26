// bdfa: block-DFA closure (RWL_mod family with extensions). A failure proves nothing; every proof is re-checked in Python.
// rung: b,mnc,mod,len1,len2,mncR,modR,len1R,len2R,pm,tag,maxS,maxT   (pm: modulus of half length in blocks; tag: 0 none, 1 writer state, 2 last two writers)
// usage: bdfa RUNGS [--all] [--cert] < "id machine" lines
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <cstdint>
#include <string>
#include <vector>
#include <chrono>
#include <ctime>
#include <algorithm>
using namespace std;
typedef uint64_t u64; typedef uint32_t u32;
static inline u64 mix(u64 x){x^=x>>30;x*=0xbf58476d1ce4e5b9ULL;x^=x>>27;x*=0x94d049bb133111ebULL;return x^(x>>31);}
struct Map{ vector<u64>K; vector<u32>V; size_t n=0,mask=0;
  void init(size_t c){K.assign(c,~0ULL);V.resize(c);mask=c-1;n=0;}
  u32* find(u64 k){size_t i=mix(k)&mask;while(true){if(K[i]==k)return &V[i];if(K[i]==~0ULL)return 0;i=(i+1)&mask;}}
  void put(u64 k,u32 v){if(2*n>=mask){vector<u64>ok;vector<u32>ov;ok.swap(K);ov.swap(V);init(ok.size()*2);for(size_t j=0;j<ok.size();j++)if(ok[j]!=~0ULL)put(ok[j],ov[j]);}
    size_t i=mix(k)&mask;while(K[i]!=~0ULL&&K[i]!=k)i=(i+1)&mask;if(K[i]!=k){K[i]=k;n++;}V[i]=v;}
};
struct St{u32 r[8];u32 n,pm; bool operator==(const St&o)const{return n==o.n&&pm==o.pm&&!memcmp(r,o.r,n*4);}};
static u64 hst(const St&s){u64 h=s.n*31+s.pm;for(u32 i=0;i<s.n;i++)h=mix(h^s.r[i]);return h;}
struct Gen{int mnc,mod,l1,l2;};
struct Rung{int b;Gen L,R;int pm,tag;u32 maxS,maxT;int mir;};
struct Mach{int nq,nk;int W[4][6],D[4][6],N[4][6];};
static bool parse(const char*s,Mach&m){ vector<string>rows(1);for(const char*p=s;*p;p++){if(*p=='_')rows.push_back("");else rows.back()+=*p;}
  m.nq=rows.size();m.nk=rows[0].size()/3;if(m.nq>4||m.nk>6)return false;
  for(int q=0;q<m.nq;q++)for(int a=0;a<m.nk;a++){const char*c=rows[q].c_str()+3*a;if(c[0]=='-'){m.W[q][a]=-1;continue;}m.W[q][a]=c[0]-'0';m.D[q][a]=c[1]=='R'?1:-1;m.N[q][a]=c[2]-'A';}
  return true;}
struct Run{
  const Mach&M;const Rung&R;int b;
  vector<u64>content;vector<u32>tagv;Map blk,symi,cache; vector<u64>blks;
  vector<St>states;Map sidx; Map E[2];vector<vector<pair<u32,u32>>>pre[2],mv[2];
  Map A;vector<u64>Q;size_t nA=0;
  Run(const Mach&m,const Rung&r):M(m),R(r),b(r.b){blk.init(64);symi.init(64);cache.init(64);sidx.init(256);E[0].init(64);E[1].init(256);A.init(1024);
    sym(0,0); St z;z.n=0;z.pm=0;intern(z);edge(0,0,0,0);edge(1,0,0,0);}
  u32 sym(u64 c,u32 t){u64 k=(c<<24)|t;if(u32*p=symi.find(k))return *p;u32 i=content.size();content.push_back(c);tagv.push_back(t);symi.put(k,i);return i;}
  u32 intern(const St&s){u64 h=hst(s);while(true){u32*p=sidx.find(h);if(!p){u32 i=states.size();states.push_back(s);sidx.put(h,i);for(int d=0;d<2;d++){pre[d].emplace_back();mv[d].emplace_back();}return i;}if(states[*p]==s)return *p;h=mix(h+1);}}
  void edge(int side,u32 p,u32 c,u32 q){E[side].put(((u64)p<<24)|c,q);pre[side][q].push_back({c,p});}
  u32 trans(int side,u32 p,u32 y){const Gen&g=side?R.R:R.L;St s=states[p];
    if(R.pm>1&&(p!=0||y!=0)){s.pm=(s.pm+1)%R.pm;}
    if(!s.n){if(y){s.r[0]=(y<<12)|(1<<6)|(1%g.mod);s.n=1;}}
    else{u32 x=s.r[0]>>12,n=(s.r[0]>>6)&63,m=s.r[0]&63;
      if(x==y)s.r[0]=(x<<12)|(min<u32>(n+1,g.mnc)<<6)|((m+1)%g.mod);
      else{u32 t[9];t[0]=(y<<12)|(1<<6)|(1%g.mod);for(u32 i=0;i<s.n;i++)t[i+1]=s.r[i];u32 len=s.n+1;
        if(len>(u32)(g.l1+g.l2)){for(u32 i=g.l1;i+1<len;i++)t[i]=t[i+1];len--;}
        s.n=len;memcpy(s.r,t,len*4);}}
    return intern(s);}
  static u64 key(u32 qs,u32 a,u32 x,u32 r){return ((u64)qs<<58)|((u64)a<<40)|((u64)x<<20)|r;}
  void add(u32 qs,u32 a,u32 x,u32 r){u64 k=key(qs,a,x,r);if(!A.find(k)){A.put(k,1);Q.push_back(k);nA++;}}
  // block step: 0 halt, 1 loop, 2 timeout, else (w<<8 | dir<<4 | qs2)+16
  u32 step(u32 qs,u32 a){u64 k=((u64)a<<4)|qs;if(u32*p=cache.find(k))return *p;
    int q=qs>>1;int cells[16];u64 c=content[a];for(int i=0;i<b;i++){cells[i]=c%M.nk;c/=M.nk;}
    int pos=(qs&1)?b-1:0;auto enc=[&](){u64 v=0;for(int i=b-1;i>=0;i--)v=v*M.nk+cells[i];return v;};
    int sq=q,sp=pos;u64 sc=enc();long lim=1;u32 res=2;
    for(long st=1;st<=200000;st++){int s=cells[pos];if(M.W[q][s]<0){res=0;break;}cells[pos]=M.W[q][s];int d=M.D[q][s];q=M.N[q][s];pos+=d;
      if(pos<0||pos>=b){u32 t=0;{u32 o=tagv[a],w1=qs+1;
          switch(R.tag){case 1:t=w1;break;                      // writer
          case 2:t=w1+9*(o%9);break;                            // last two writers
          case 3:t=w1+9*(o%81);break;                           // last three writers
          case 4:t=w1+9*(content[a]%M.nk);break;                // writer + first cell it replaced
          case 5:t=w1+9*((o/9+1)%2);break;                      // writer + visit parity
          case 6:t=w1+9*((o/9+1)%3);break;                      // writer + visits mod 3
          case 7:t=w1+9*min<u32>(o/9+1,3);break;                // writer + visits capped
          case 8:t=o?o:w1;break;                                // first writer (kept)
          case 9:t=(o?o%9:w1)+9*w1;break;
          case 10:case 11:case 12:case 13:case 14:case 15:case 16:case 17:t=w1+9*((o/9+1)%(R.tag-6));break;
          case 20:case 21:case 22:case 23:case 24:case 25:t=w1+9*min<u32>(o/9+1,R.tag-16);break;
          case 30:case 31:case 32:case 33:t=w1+9*(o%9)+81*((o/81+1)%(R.tag-28));break;
          case 40:case 41:case 42:case 43:t=(w1+1)/2+9*((o/9+1)%(R.tag-38));break;
          case 60:case 61:case 62:case 63:t=w1+9*(o%81)+729*((o/729+1)%(R.tag-58));break;
          case 64:case 65:case 66:case 67:t=w1+9*(o%9)+81*((o/81+1)%(R.tag-58));break;
          case 70:t=w1+9*(content[a]%M.nk)+54*(o%54);break;
          case 71:case 72:case 73:t=w1+9*(content[a]%M.nk)+54*((o/54+1)%(R.tag-69));break;
          case 80:case 81:case 82:case 83:case 84:case 85:case 86:case 87:{u32 c=2+(R.tag-80)/4*2,md=2+(R.tag-80)%4,v=o/81;v=v<c?v+1:c+(v+1-c)%md;t=w1+9*(o%9)+81*v;break;}
          case 90:t=w1+9*(o%729);break;
          case 91:t=w1+9*(o%6561);break;
          case 50:case 51:case 52:case 53:t=1+9*((o/9+1)%(R.tag-48));break;
                      // first and latest writer
          }}
        u32 w=sym(enc(),t);res=((w<<8)|((d==1?1:0)<<4)|(2*q+(d==1?0:1)))+16;break;}
      if(q==sq&&pos==sp&&enc()==sc){res=1;break;}
      if(st==lim){sq=q;sp=pos;sc=enc();lim*=2;}}
    cache.put(k,res);return res;}
  // 1 proved, 0 halt reached, -1 limit
  int go(){add(0,0,0,0);
    while(!Q.empty()){u64 k=Q.back();Q.pop_back();u32 qs=k>>58,a=(k>>40)&0x3ffff,x=(k>>20)&0xfffff,r=k&0xfffff;
      u32 res=step(qs,a);if(res==0)return 0;if(res==1)continue;if(res==2)return -1;res-=16;
      u32 w=res>>8,d=(res>>4)&1,q2=res&15;int s=d?0:1;u32 from=d?x:r,other=d?r:x;   // side written: left on a right move
      u32 nx;u32*p=E[s].find(((u64)from<<24)|w);
      if(p)nx=*p;else{nx=trans(s,from,w);edge(s,from,w,nx);for(auto&pr:mv[s][nx]){ // waiting moves that pop from side s
            if(s==0)add(pr.first,w,from,pr.second);else add(pr.first,w,pr.second,from);}}
      int o=1-s; mv[o][other].push_back({q2,nx});
      for(size_t i=0;i<pre[o][other].size();i++){u32 c=pre[o][other][i].first,src=pre[o][other][i].second;
        if(d)add(q2,c,nx,src);else add(q2,c,src,nx);}
      if(states.size()>R.maxS||nA>R.maxT||content.size()>60000)return -1;}
    return 1;}
  void cert(const char*id){printf("CERT %s {\"kind\":\"%s\",\"b\":%d,\"tag\":%d,\"blocks\":[",id,R.tag?"blockdfa_tag":"blockdfa",b,R.tag);
    for(size_t i=0;i<content.size();i++){printf("%s[",i?",":"");u64 c=content[i];for(int j=0;j<b;j++){printf("%s%d",j?",":"",(int)(c%M.nk));c/=M.nk;}printf("]");}
    printf("],\"tags\":[");for(size_t i=0;i<tagv.size();i++)printf("%s%u",i?",":"",tagv[i]);
    printf("],\"states\":%zu",states.size());
    for(int s=0;s<2;s++){printf(",\"edges%c\":[",s?'R':'L');bool f=1;for(size_t j=0;j<E[s].K.size();j++)if(E[s].K[j]!=~0ULL){printf("%s[%llu,%llu,%u]",f?"":",",(unsigned long long)(E[s].K[j]>>24),(unsigned long long)(E[s].K[j]&0xffffff),E[s].V[j]);f=0;}printf("]");}
    printf(",\"tuples\":[");bool f=1;for(size_t j=0;j<A.K.size();j++)if(A.K[j]!=~0ULL){u64 k=A.K[j];printf("%s[%u,%u,%u,%u]",f?"":",",(u32)(k>>58),(u32)((k>>40)&0x3ffff),(u32)((k>>20)&0xfffff),(u32)(k&0xfffff));f=0;}printf("]}\n");}
};
int main(int argc,char**argv){
  if(argc<2)return 2;bool all=0,cert=0;for(int i=2;i<argc;i++){if(!strcmp(argv[i],"--all"))all=1;if(!strcmp(argv[i],"--cert"))cert=1;}
  vector<Rung>rs;FILE*f=fopen(argv[1],"r");if(!f)return 2;char ln[512];
  while(fgets(ln,sizeof ln,f)){Rung r;r.mir=0;if(ln[0]=='#')continue;if(sscanf(ln,"%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%u,%u,%d",&r.b,&r.L.mnc,&r.L.mod,&r.L.l1,&r.L.l2,&r.R.mnc,&r.R.mod,&r.R.l1,&r.R.l2,&r.pm,&r.tag,&r.maxS,&r.maxT,&r.mir)>=13){
      if(r.b<1||r.b>12||r.L.l1+r.L.l2>8||r.R.l1+r.R.l2>8||r.L.mnc>63||r.R.mnc>63||r.L.mod>63||r.R.mod>63||r.maxS>1000000||r.maxT>3000000){fprintf(stderr,"bad rung %s",ln);return 2;}rs.push_back(r);}}
  fclose(f);
  char id[64],ms[256];
  while(scanf("%63s %255s",id,ms)==2){Mach m;if(!parse(ms,m))continue;
    int won=-1;
    for(size_t i=0;i<rs.size();i++){auto t0=chrono::steady_clock::now();Mach mm=m;if(rs[i].mir)for(int q=0;q<m.nq;q++)for(int a=0;a<m.nk;a++)mm.D[q][a]=-mm.D[q][a];Run run(mm,rs[i]);int res=run.go();
      double us=chrono::duration<double,micro>(chrono::steady_clock::now()-t0).count();
      if(all)printf("R %s %zu %d %.0f %zu %zu\n",id,i,res,us,run.states.size(),run.nA);
      if(res==1){if(won<0){won=i;printf("P %s %zu %zu %zu\n",id,i,run.states.size(),run.nA);if(cert)run.cert(id);}if(!all)break;}}
    printf("D %s %d\n",id,won);fflush(stdout);}
}
