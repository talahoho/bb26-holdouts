// hlw.cpp - hashlife halting decider for 2-state 6-symbol machines: ONE engine, ONE setting, one fixed work budget for every machine.
// The tools/hl2.cpp two-sided unbounded hashlife in batch form.  No clock, no filters, no stages.  The only budget is the number of node
// runs (hlrun calls above level 0), plus the node table size, so a rerun gives identical rows.  A reported halt is an exact step count.
// Non-halting findings carry a certificate for tools/cycler_check.py.
//   usage: hlw batch [calls=16000000] [l0=12] [phase=40000] [mb=23] [memo=23] [linw=1024] [lins=20000]   < "id code" lines
//   stdout: id  status  steps  log10  calls  nodes  level  cert
//   status: 0 call budget used up, 1 HALT, 2 node table full, 8 level cap, 5 run-away, 6 in-place cycle, 7 translated cycle
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <cstdint>
#include <cmath>
#include <string>
#include <sys/mman.h>
#include "../../../tools/linwin.h"
typedef uint64_t u64; typedef uint32_t u32; typedef unsigned __int128 u128;
enum { K = 6, NQ = 2 };
static int W[NQ][K], D[NQ][K], NX[NQ][K];
struct Ent { u128 steps; u32 nblk; int8_t nq, ex, status; };
// Layout: one cache line per lookup.  The two children of a node are adjacent; a hash-cons slot holds its own key and generation; a memo
// entry is 16 bytes: steps (64 bit; a result of 2^64 steps or more is simply not memoised), k = node | tag << 23, v = nblk | meta << 23
// with meta = e | q << 1 | nq << 2 | ex << 3 | status << 4.  tag (1..511) is the memo generation; the memo is cleared when it wraps.
struct Node { u32 l, r; }; struct Slot { u32 l, r, id, gen; };
static u32 MAXN; static Node *ND; static Slot *NHT; static size_t NHS; static u32 NN;
struct MemoE { u64 steps; u32 k, v; };                    // two entries per bucket (32 bytes), newest first
static_assert(sizeof(MemoE) == 16 && sizeof(Slot) == 16, "layout");
static MemoE *HM; static size_t HMS; static u32 GEN = 0, TAG = 0;
static bool OOM, ABORT; static u64 calls, LIMIT; static u128 ACC, CYCP; static int CYCQ;
static u32 BL[72];
static inline u64 hh(u64 a, u64 b) { u64 h = (a * 0x9E3779B97F4A7C15ull) ^ (b * 0xC2B2AE3D27D4EB4Full); h ^= h >> 29; h *= 0xBF58476D1CE4E5B9ull; h ^= h >> 32; return h; }
static void *huge(size_t n) { size_t a = 1ull << 21; n = (n + a - 1) & ~(a - 1); void *p = aligned_alloc(a, n); if (!p) { perror("alloc"); exit(1); } madvise(p, n, MADV_HUGEPAGE); memset(p, 0, n); return p; }
static void init(int mb, int memo_log2) {
  if (mb > 23) { fprintf(stderr, "mb <= 23\n"); exit(2); }
  MAXN = 1u << mb; NHS = (size_t)MAXN * 2; HMS = (size_t)1 << memo_log2;
  ND = (Node *)huge((size_t)MAXN * sizeof(Node)); NHT = (Slot *)huge(NHS * sizeof(Slot)); HM = (MemoE *)huge(HMS * sizeof(MemoE));
}
static inline u32 mk(u32 l, u32 r) {
  size_t i = hh(l, r) & (NHS - 1);
  for (;;) { const Slot &s = NHT[i]; if (s.gen != GEN) break; if (s.l == l && s.r == r) return s.id; i = (i + 1) & (NHS - 1); }
  if (NN >= MAXN) { OOM = true; return 0; }
  u32 id = NN++; ND[id] = {l, r}; NHT[i] = {l, r, id, GEN}; return id;
}
static Ent hlrun(int lev, u32 node, int e, int q) {
  Ent r; r.steps = 0; r.nblk = 0; r.nq = 0; r.ex = 0; r.status = 0;
  if (lev == 0) { int nx = NX[q][node]; if (nx < 0) { r.status = 1; return r; } r.nblk = W[q][node]; r.ex = D[q][node] > 0; r.nq = nx; r.steps = 1; return r; }
  if (ABORT || OOM) { r.status = 3; return r; }
  if (++calls > LIMIT) { ABORT = true; r.status = 3; return r; }
  MemoE *B = HM + (hh(node, (u64)(q * 2 + e + 1)) & (HMS - 2));
  u32 key = (u32)(e | q << 1), mk_ = node | TAG << 23;
  for (int w = 0; w < 2; w++) { const MemoE &m = B[w]; if (m.k == mk_ && ((m.v >> 23) & 3) == key) { r.steps = m.steps; r.nblk = m.v & 0x7FFFFF; r.nq = (m.v >> 25) & 1; r.ex = (m.v >> 26) & 1; r.status = m.v >> 27; return r; } }
  u32 A = ND[node].l, Bn = ND[node].r; int half = e, ent = e, qq = q; u128 s = 0;
  u32 bA = 0, bB = 0; int bh = -1, bq = 0; u128 bs = 0; u64 bpw = 1, it = 0;   // Brent: exact repeat of the node-level configuration
  for (;; it++) {
    Ent t = hlrun(lev - 1, half == 0 ? A : Bn, ent, qq);
    if (t.status == 1) { r.status = 1; r.steps = s + t.steps; if (!ABORT && !OOM) { if (!(r.steps >> 64)) { B[1] = B[0]; B[0] = {(u64)r.steps, mk_, (key | 1u << 4) << 23}; } } return r; }
    if (t.status == 6) { r.status = 6; r.steps = s + t.steps; return r; }
    if (t.status) { r.status = t.status; if (ABORT) ACC += s; return r; }
    s += t.steps; qq = t.nq; if (half == 0) A = t.nblk; else Bn = t.nblk;
    if (half == 0 && t.ex == 0) { r.ex = 0; break; }
    if (half == 1 && t.ex == 1) { r.ex = 1; break; }
    if (bh == half && bq == qq && bA == A && bB == Bn) { CYCP = s - bs; CYCQ = qq; r.status = 6; r.steps = bs; return r; }
    if (it + 1 == bpw) { bA = A; bB = Bn; bh = half; bq = qq; bs = s; bpw <<= 1; }
    if (half == 0) { half = 1; ent = 0; } else { half = 0; ent = 1; }
  }
  r.nblk = mk(A, Bn); if (OOM) { r.status = 3; return r; } r.nq = qq; r.steps = s;
  if (!(s >> 64)) { B[1] = B[0]; B[0] = {(u64)s, mk_, r.nblk | (key | (u32)qq << 2 | (u32)r.ex << 3) << 23}; }
  return r;
}
static Ent runAt(int lev, u32 node, u64 pos, int q) {   // run from an arbitrary head position inside a node
  Ent r; r.steps = 0; r.nblk = 0; r.nq = 0; r.ex = 0; r.status = 0;
  if (lev == 0) return hlrun(0, node, 0, q);
  if (pos == 0) return hlrun(lev, node, 0, q);
  if (pos == ((1ull << lev) - 1)) return hlrun(lev, node, 1, q);
  if (ABORT || OOM) { r.status = 3; return r; }
  u64 hf = 1ull << (lev - 1); int half = pos >= hf; u32 A = ND[node].l, Bn = ND[node].r; int qq = q; u128 s = 0;
  Ent t = runAt(lev - 1, half ? Bn : A, pos - (half ? hf : 0), qq);
  u32 bA = 0, bB = 0; int bh = -1, bq = 0; u128 bs = 0; u64 bpw = 1;
  for (u64 it = 0;; it++) {
    if (t.status == 1 || t.status == 6) { r.status = t.status; r.steps = s + t.steps; return r; }
    if (t.status) { r.status = t.status; if (ABORT) ACC += s; return r; }
    s += t.steps; qq = t.nq; if (half == 0) A = t.nblk; else Bn = t.nblk;
    if (half == 0 && t.ex == 0) { r.ex = 0; break; }
    if (half == 1 && t.ex == 1) { r.ex = 1; break; }
    if (bh == half && bq == qq && bA == A && bB == Bn) { CYCP = s - bs; CYCQ = qq; r.status = 6; r.steps = bs; return r; }
    if (it + 1 == bpw) { bA = A; bB = Bn; bh = half; bq = qq; bs = s; bpw <<= 1; }
    int ent; if (half == 0) { half = 1; ent = 0; } else { half = 0; ent = 1; }
    t = hlrun(lev - 1, half == 0 ? A : Bn, ent, qq);
  }
  r.nblk = mk(A, Bn); if (OOM) { r.status = 3; return r; } r.nq = qq; r.steps = s; return r;
}
static void p128(u128 x, char *b) { if (!x) { strcpy(b, "0"); return; } char t[48]; int n = 0; while (x) { t[n++] = '0' + (int)(x % 10); x /= 10; } for (int i = 0; i < n; i++) b[i] = t[n - 1 - i]; b[n] = 0; }
static inline double lg(u128 x) { return x ? (double)log10l((long double)x) : 0.0; }

// ---- one machine ----
struct Cfg { u64 calls; int l0; u64 phase; int linw; u64 lins; };
struct Res { int status; u128 steps; int level; };
static char CERT[4600];
static Res run(const Cfg &c) {
  GEN++; NN = K; OOM = ABORT = false;
  if (++TAG == 512) { TAG = 1; memset(HM, 0, HMS * sizeof(MemoE)); } calls = 0; ACC = 0; CERT[0] = 0; LIMIT = c.calls;
  BL[0] = 0; for (int i = 1; i < 66; i++) BL[i] = mk(BL[i - 1], BL[i - 1]);
  static int LT[8 * 8 * 3]; for (int a = 0; a < NQ; a++) for (int b = 0; b < K; b++) { int *e = LT + (a * 8 + b) * 3; e[0] = W[a][b]; e[1] = D[a][b]; e[2] = NX[a][b]; }
  int l = c.l0; u32 R = BL[l]; u64 pos = (l >= 16) ? (c.phase << (l - 16)) : (c.phase >> (16 - l)); int q = 0; u128 steps = 0;
  Res res = {0, 0, 0};
  for (;;) {
    ACC = 0;
    Ent t = runAt(l, R, pos, q);
    if (t.status == 1) { res.status = 1; steps += t.steps; break; }
    if (t.status == 6) { res.status = 6; steps += t.steps; char a[48], b[48]; p128(steps, a); p128(CYCP, b); snprintf(CERT, sizeof CERT, "{\"kind\":\"inplace\",\"t1\":%s,\"period\":%s}", a, b); break; }
    if (t.status) { res.status = OOM ? 2 : 0; steps += ACC; break; }   // table full or budget used up: steps = a lower bound on the steps passed
    steps += t.steps; q = t.nq; R = t.nblk;
    if (c.linw > 0) {   // the head has just left the root over blank tape: run-away / translated-cycle test on the window at that edge
      int sd = t.ex ? 1 : -1; int Wd = (int)(((u64)c.linw <= (1ull << l)) ? (u64)c.linw : (1ull << l) + 1);
      static unsigned char win[1 << 16]; win[0] = 0;
      for (int k = 1; k < Wd; k++) { u64 idx = sd > 0 ? (1ull << l) - k : (u64)(k - 1); u32 nd = R; for (int lv = l; lv > 0; lv--) nd = ((idx >> (lv - 1)) & 1) ? ND[nd].r : ND[nd].l; win[k] = (unsigned char)nd; }
      LinOut lo; int kd = lin_window(win, Wd, q, sd, LT, c.lins, &lo);
      if (kd) {
        char a[48], b[48];
        if (kd == 5) { res.status = 5; p128(steps + lo.t_detect, a); snprintf(CERT, sizeof CERT, "{\"kind\":\"runaway\",\"t\":%s,\"dir\":%d,\"state\":%d}", a, sd, lo.q); }
        else { res.status = 7; p128(steps, a); p128((u128)lo.period, b); int n = snprintf(CERT, sizeof CERT, "{\"kind\":\"translated_window\",\"t\":%s,\"dir\":%d,\"state\":%d,\"pre\":%llu,\"period\":%s,\"offset\":%lld,\"window\":\"", a, sd, q, (unsigned long long)lo.pre, b, lo.offset);
          for (int k = 0; k < Wd && n < (int)sizeof CERT - 8; k++) CERT[n++] = '0' + win[k]; CERT[n++] = '"'; CERT[n++] = '}'; CERT[n] = 0; }
        break;
      }
    }
    if (l >= 62) { res.status = 8; break; }
    if (t.ex == 0) { R = mk(BL[l], R); pos = (1ull << l) - 1; } else { R = mk(R, BL[l]); pos = 1ull << l; }
    if (OOM) { res.status = 2; break; }
    l++;
  }
  res.steps = steps; res.level = l; return res;
}
static bool parse(const char *p) {
  if (strlen(p) != 37 || p[18] != '_') return false;
  for (int q = 0; q < 2; q++) { for (int a = 0; a < 6; a++, p += 3) {
      if (p[0] == '-') { NX[q][a] = -1; W[q][a] = 0; D[q][a] = 1; }
      else { W[q][a] = p[0] - '0'; D[q][a] = p[1] == 'L' ? -1 : 1; NX[q][a] = p[2] - 'A'; } }
    p++; }
  return true;
}
int main(int argc, char **argv) {
  if (argc < 2 || strcmp(argv[1], "batch")) { fprintf(stderr, "usage: hlw batch [key=value ...] < 'id code' lines\n"); return 2; }
  Cfg c = {16000000, 12, 40000, 1024, 20000}; int mb = 23, memo = 23;
  for (int i = 2; i < argc; i++) {
    char *e = strchr(argv[i], '='); if (!e) return 2; std::string k(argv[i], e - argv[i]); double v = atof(e + 1);
    if (k == "calls") c.calls = (u64)v; else if (k == "l0") c.l0 = (int)v; else if (k == "phase") c.phase = (u64)v; else if (k == "mb") mb = (int)v;
    else if (k == "memo") memo = (int)v; else if (k == "linw") c.linw = (int)v; else if (k == "lins") c.lins = (u64)v; else { fprintf(stderr, "unknown key %s\n", k.c_str()); return 2; }
  }
  if (c.l0 < 4 || c.l0 > 60 || c.phase >= 65536) return 2;
  init(mb, memo);
  long id; char code[64];
  while (scanf("%ld %63s", &id, code) == 2) {
    if (!parse(code)) { fprintf(stderr, "bad machine %s\n", code); return 2; }
    Res r = run(c); char s[48]; p128(r.steps, s);
    printf("%ld\t%d\t%s\t%.3f\t%llu\t%u\t%d\t%s\n", id, r.status, s, lg(r.steps), (unsigned long long)(calls > LIMIT ? LIMIT : calls), NN, r.level, CERT[0] ? CERT : "-");
    fflush(stdout);
  }
  return 0;
}
