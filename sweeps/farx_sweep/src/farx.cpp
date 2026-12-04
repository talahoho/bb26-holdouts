// farx - FAR / generalised FAR search (independent left/right Boolean NFAs), SAT via CaDiCaL or Kissat.
// Same constraint system as tools/deciders/far.py; certificates are checked by tools/deciders/far_check.py.
// usage: farx [options] < "id code" lines ; options: d=5 conf=100000 sym=1 a0=0 seed=0 phase=-1 mirror=0 certs=FILE
// further options: a0=1 single initial state on both sides (the key restriction), ldet/rdet, nore, homog, z, cfg, k.<kissat option>=v
// Sweep settings: d=6|7 conf=10000 a0=1 sym=0 k.stable=2 k.simplify=0 (Kissat 4.0.4)
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <string>
#include <vector>
#include <ctime>
#ifdef USE_KISSAT
extern "C" {
#include "kissat.h"
}
#else
#include "cadical.hpp"
#endif
using std::vector; using std::string;
struct Opt{int d=5;long conf=100000;int sym=1,a0=0,seed=0,phase=-1,mirror=0,lexlen=64,cfg=0,ldet=0,rdet=0,nore=0,homog=0,addsink=0,z=0;const char*certs=0;}O;
struct CNF{int n=0;vector<int>c;long nc=0;int nv(){return ++n;}
 void add(std::initializer_list<int>l){for(int x:l)c.push_back(x);c.push_back(0);nc++;}
 void addv(const vector<int>&l){for(int x:l)c.push_back(x);c.push_back(0);nc++;}};
static std::vector<std::pair<std::string,int>>KO;
static double cpu(){timespec t;clock_gettime(CLOCK_THREAD_CPUTIME_ID,&t);return t.tv_sec+t.tv_nsec*1e-9;}
struct Res{int r;string cert;int vars;long cls;};
static Res decide(const string&code){
  int T[2][6][3];bool halt[2][6];bool occ[6]={1,0,0,0,0,0};
  for(int q=0;q<2;q++)for(int a=0;a<6;a++){const char*p=code.c_str()+q*19+a*3;halt[q][a]=p[0]=='-';
    if(!halt[q][a]){T[q][a][0]=p[0]-'0';T[q][a][1]=p[1]=='R'?1:-1;if(O.mirror)T[q][a][1]=-T[q][a][1];T[q][a][2]=p[2]-'A';occ[T[q][a][0]]=1;}}
  vector<int>S;for(int s=0;s<6;s++)if(occ[s])S.push_back(s);
  int d=O.d;CNF f;
  typedef vector<int>V;
  vector<V>L(6),R(6);V al(d),be(d);vector<V>B(12);
  auto mat=[&](){V m(d*d);for(int&x:m)x=f.nv();return m;};
  for(int s:S)L[s]=mat();for(int s:S)R[s]=mat();
  for(int&x:al)x=f.nv();for(int&x:be)x=f.nv();
  for(int q=0;q<2;q++)for(int a:S)B[q*6+a]=mat();
  #define M(m,i,j) ((m)[(i)*d+(j)])
  for(int j=0;j<d;j++){V ts;for(int i=0;i<d;i++){int t=f.nv();ts.push_back(t);f.add({-t,al[i]});f.add({-t,M(L[0],i,j)});f.add({t,-al[i],-M(L[0],i,j)});f.add({-t,al[j]});}
    V c{-al[j]};c.insert(c.end(),ts.begin(),ts.end());f.addv(c);}
  for(int i=0;i<d;i++){V ts;for(int j=0;j<d;j++){int t=f.nv();ts.push_back(t);f.add({-t,M(R[0],i,j)});f.add({-t,be[j]});f.add({t,-M(R[0],i,j),-be[j]});f.add({-t,be[i]});}
    V c{-be[i]};c.insert(c.end(),ts.begin(),ts.end());f.addv(c);}
  {V ss;for(int i=0;i<d;i++)for(int j=0;j<d;j++){int s=f.nv();ss.push_back(s);f.add({-s,al[i]});f.add({-s,M(B[0],i,j)});f.add({-s,be[j]});}f.addv(ss);}
  for(int q=0;q<2;q++)for(int a:S)if(halt[q][a])for(int x:B[q*6+a])f.add({-x});
  vector<V>PR(6*2*6),PL(6*2*6);
  auto aux=[&](vector<V>&tb,int key,const V&X,const V&Y)->V&{if(tb[key].empty()){V P(d*d*d);for(int i=0;i<d;i++)for(int m=0;m<d;m++)for(int j=0;j<d;j++){int p=f.nv();P[(i*d+m)*d+j]=p;f.add({-p,M(X,i,m)});f.add({-p,M(Y,m,j)});}tb[key]=P;}return tb[key];};
  V cl;
  vector<V>ZR(6*2*6),ZL(6*2*6);
  auto zed=[&](vector<V>&tb,int key,const V&P)->V&{if(tb[key].empty()){V Z(d*d);for(int i=0;i<d;i++)for(int j=0;j<d;j++){int z=f.nv();Z[i*d+j]=z;V c{-z};for(int m=0;m<d;m++)c.push_back(P[(i*d+m)*d+j]);f.addv(c);}tb[key]=Z;}return tb[key];};
  for(int q=0;q<2;q++)for(int a:S){if(halt[q][a])continue;int w=T[q][a][0],dr=T[q][a][1],q2=T[q][a][2];const V&Bqa=B[q*6+a];
    if(dr==1){for(int b:S){V&P=aux(PR,(w*2+q2)*6+b,L[w],B[q2*6+b]);if(O.z){V&Z=zed(ZR,(w*2+q2)*6+b,P);for(int i=0;i<d;i++)for(int j=0;j<d;j++)for(int k=0;k<d;k++)f.add({-M(Bqa,i,k),-M(R[b],k,j),Z[i*d+j]});continue;}for(int i=0;i<d;i++)for(int j=0;j<d;j++)for(int k=0;k<d;k++){cl={-M(Bqa,i,k),-M(R[b],k,j)};for(int m=0;m<d;m++)cl.push_back(P[(i*d+m)*d+j]);f.addv(cl);}}}
    else{for(int c:S){V&Q=aux(PL,(c*2+q2)*6+w,B[q2*6+c],R[w]);if(O.z){V&Z=zed(ZL,(c*2+q2)*6+w,Q);for(int i=0;i<d;i++)for(int j=0;j<d;j++)for(int k=0;k<d;k++)f.add({-M(L[c],i,k),-M(Bqa,k,j),Z[i*d+j]});continue;}for(int i=0;i<d;i++)for(int j=0;j<d;j++)for(int k=0;k<d;k++){cl={-M(L[c],i,k),-M(Bqa,k,j)};for(int m=0;m<d;m++)cl.push_back(Q[(i*d+m)*d+j]);f.addv(cl);}}}}
  for(int side=0;side<2;side++){if(!(side?O.rdet:O.ldet))continue;
    for(int s:S){V&m=side?R[s]:L[s];for(int i=0;i<d;i++){V c;for(int j=0;j<d;j++){int x=side?M(m,j,i):M(m,i,j);c.push_back(x);for(int k=j+1;k<d;k++)f.add({-x,-(side?M(m,k,i):M(m,i,k))});}f.addv(c);}}}
  if(O.nore)for(int side=0;side<2;side++)for(int s:S){V&m=side?R[s]:L[s];for(int i=1;i<d;i++)f.add({-(side?M(m,0,i):M(m,i,0))});if(s&&O.nore>1)f.add({-M(m,0,0)});}
  if(O.homog){ // every non-initial state is entered by one symbol only (states shared out among the occurring symbols)
    for(int side=0;side<2;side++)for(size_t k=0;k<S.size();k++){V&m=side?R[S[k]]:L[S[k]];for(int j=1;j<d;j++)if((size_t)((j-1)%S.size())!=k)for(int i=0;i<d;i++)f.add({-(side?M(m,j,i):M(m,i,j))});}}
  if(O.a0){f.add({al[0]});for(int i=1;i<d;i++)f.add({-al[i]});f.add({be[0]});for(int i=1;i<d;i++)f.add({-be[i]});}
  if(O.sym){ // lex-leader: x <=lex sigma(x) for adjacent state transpositions, independently on the left and the right automaton
    for(int side=0;side<2;side++)for(int t=(O.a0?1:0);t+1<d;t++){
      auto sg=[&](int i){return i==t?t+1:i==t+1?t:i;};
      V x,y;auto put=[&](int a,int b){if(a!=b&&(int)x.size()<O.lexlen){x.push_back(a);y.push_back(b);}};
      V&e=side?be:al;for(int i=0;i<d;i++)put(e[i],e[sg(i)]);
      for(int s:S){V&m=side?R[s]:L[s];for(int i=0;i<d;i++)for(int j=0;j<d;j++)put(M(m,i,j),M(m,sg(i),sg(j)));}
      for(int q=0;q<2;q++)for(int a:S){V&m=B[q*6+a];for(int i=0;i<d;i++)for(int j=0;j<d;j++)put(M(m,i,j),side?M(m,i,sg(j)):M(m,sg(i),j));}
      int ev=f.nv();f.add({ev});
      for(size_t k=0;k<x.size();k++){f.add({-ev,-x[k],y[k]});if(k+1<x.size()){int nx=f.nv();f.add({-ev,-x[k],nx});f.add({-ev,y[k],nx});ev=nx;}}
    }}
  int res;vector<char>val(f.n+1,0);
#ifdef USE_KISSAT
  kissat*s=kissat_init();kissat_set_option(s,"quiet",1);kissat_set_option(s,"seed",O.seed);if(O.phase>=0)kissat_set_option(s,"phase",O.phase);
  if(O.cfg==1)kissat_set_configuration(s,"sat");
  for(auto&o:KO)kissat_set_option(s,o.first.c_str(),o.second);
  for(int x:f.c)kissat_add(s,x);kissat_set_conflict_limit(s,(unsigned)O.conf);res=kissat_solve(s);
  if(res==10)for(int v=1;v<=f.n;v++)val[v]=kissat_value(s,v)>0;
  kissat_release(s);
#else
  CaDiCaL::Solver s;s.set("quiet",1);if(O.cfg==1)s.configure("sat");s.set("seed",O.seed);if(O.phase>=0)s.set("phase",O.phase);
  for(int x:f.c)s.add(x);s.limit("conflicts",(int)O.conf);res=s.solve();
  if(res==10)for(int v=1;v<=f.n;v++)val[v]=s.val(v)>0;
#endif
  Res out{res,"",f.n,f.nc};
  if(res==10){
    auto vec=[&](const V&v){string z="[";for(int i=0;i<d;i++){if(i)z+=",";z+=val[v[i]]?"1":"0";}return z+"]";};
    auto mj=[&](const V&m,int fill){string z="[";for(int i=0;i<d;i++){if(i)z+=",";z+="[";for(int j=0;j<d;j++){if(j)z+=",";z+=(m.empty()?(fill&&i==j):val[m[i*d+j]])?"1":"0";}z+="]";}return z+"]";};
    // mirrored search: map back by swapping the roles of the halves and transposing
    auto tr=[&](const V&m){V t=m;if(!m.empty())for(int i=0;i<d;i++)for(int j=0;j<d;j++)t[i*d+j]=m[j*d+i];return t;};
    string z="{\"kind\":\"far\",\"d\":"+std::to_string(d)+",\"shared\":false,\"det\":false,";
    z+="\"alpha\":"+vec(O.mirror?be:al)+",\"beta\":"+vec(O.mirror?al:be)+",\"L\":[";
    for(int k=0;k<6;k++){if(k)z+=",";z+=mj(O.mirror?tr(R[k]):L[k],1);}z+="],\"R\":[";
    for(int k=0;k<6;k++){if(k)z+=",";z+=mj(O.mirror?tr(L[k]):R[k],1);}z+="],\"B\":[";
    for(int q=0;q<2;q++){if(q)z+=",";z+="[";for(int a=0;a<6;a++){if(a)z+=",";z+=mj(O.mirror?tr(B[q*6+a]):B[q*6+a],0);}z+="]";}
    z+="]}";out.cert=z;}
  return out;}
int main(int argc,char**argv){
  for(int i=1;i<argc;i++){char*e=strchr(argv[i],'=');if(!e)continue;string k(argv[i],e-argv[i]);long v=atol(e+1);
    if(k=="d")O.d=v;else if(k=="conf")O.conf=v;else if(k=="sym")O.sym=v;else if(k=="a0")O.a0=v;else if(k=="seed")O.seed=v;else if(k=="phase")O.phase=v;else if(k=="mirror")O.mirror=v;else if(k=="lexlen")O.lexlen=v;else if(k=="cfg")O.cfg=v;else if(k=="ldet")O.ldet=v;else if(k=="rdet")O.rdet=v;else if(k=="nore")O.nore=v;else if(k=="z")O.z=v;else if(k=="homog")O.homog=v;else if(k=="certs")O.certs=e+1;else if(k.compare(0,2,"k.")==0)KO.push_back({k.substr(2),(int)v});}
  FILE*cf=O.certs?fopen(O.certs,"w"):0;char line[512],id[64],code[128];
  while(fgets(line,sizeof line,stdin)){if(sscanf(line,"%63s %127s",id,code)!=2)continue;double t=cpu();Res r=decide(code);t=cpu()-t;
    printf("%s\t%s\t%s\t%.4f\n",id,code,r.r==10?"PROVED_NONHALT":r.r==20?"NO_AUTOMATON":"LIMIT",t);fflush(stdout);
    if(r.r==10&&cf){fprintf(cf,"{\"id\":%s,\"code\":\"%s\",\"cert\":%s}\n",id,code,r.cert.c_str());fflush(cf);}}
  if(cf)fclose(cf);return 0;}
