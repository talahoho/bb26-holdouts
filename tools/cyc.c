// cyc.c - plain direct simulator for k-symbol, q-state Turing machines with CERTIFYING non-halting detectors.
//
//   cyc run   CODE maxsteps [refine_limit=4e9]      one machine, key=value result line
//   cyc batch maxsteps [refine_limit]               stdin: "id code" lines; stdout: id TAB result line
//   CODE is a machine string such as 1RB2LA1LA---..._... (halting cell '---'); start state A, blank tape, head at cell 0.
//
// Result line:  RES kind=<KIND> steps=<n> ...   KIND is one of
//   HALT        steps = transitions executed (the halting transition is not counted; same convention as tools/fast.c).
//   RUNAWAY     the head is on a never-visited cell, everything beyond is blank, and reading blanks the machine keeps moving
//               the same way forever (a cycle of states over blank tape).  t = first such step, dir, state, chain_pre/chain_len, trail.
//   INPLACE     the exact configuration (state, head, tape) at step mu equals the one at mu+period: a cycle in a bounded region.
//   TRANSLATED  Lin recurrence (translated cycler): at steps t1 and t1+period the head is on the frontier in the same state,
//               everything beyond it is blank, and the tape window the head used in between (cells back..head) is identical
//               at both times shifted by `offset` cells; from then on the behaviour repeats forever shifted.
//   BUDGET      maxsteps used up without a decision.   OVERFLOW  the tape buffer edge was reached.
// Every non-halting kind carries a certificate  cert={...}  that tools/cycler_check.py re-checks by replaying the machine
// with its own simulator (soundness arguments in that file's docstring).
//
// Fields: steps=step at which the detector fired (first detection; for HALT the halting step),
//   t1/period/offset/dir/state/head/lo/hi/nonblank/window; mu = EXACT minimal preperiod when mu_exact=1 (found by a second
//   pass that runs a leader `period` steps ahead of a follower), otherwise mu is the detection time t1 (an upper bound).
//   Definitions of mu: INPLACE least t with config(t)=config(t+period).  TRANSLATED least t such that the Lin condition
//   holds between t and t+period (head on the extreme visited cell, state equal, same offset, equal windows).
// Cost: about the speed of tools/fast.c (one compare per step for the window minimum, one counter for Brent).
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
typedef long long ll; typedef unsigned long long u64;
static int Q, K, W[8][8], D[8][8], NX[8][8];
#define SZ (1LL << 27)
static unsigned char *A, *B;            // main tape and the refine tape, both [0, 2*SZ), origin at SZ, zero outside the touched spans
static int chainlen[2][8], chainpre[2][8];   // [dir>0][state]: blank-chain loop length/pre-length, 0 = not a runaway chain

static int parse(const char *c) {
  const char *e = strchr(c, '_'); int len = e ? (int)(e - c) : (int)strlen(c);
  if (len % 3) return 0; K = len / 3; Q = 0; const char *p = c;
  while (*p && *p != '\n' && *p != ' ' && Q < 8) {
    for (int a = 0; a < K; a++) { W[Q][a] = p[0] == '-' ? 0 : p[0] - '0'; D[Q][a] = p[1] == 'L' ? -1 : 1; NX[Q][a] = p[2] == '-' ? -1 : p[2] - 'A'; p += 3; }
    Q++; if (*p == '_') p++;
  }
  return K >= 2 && K <= 8 && Q >= 1;
}
// blank chain: from state q reading blanks while always moving in direction sgn; loops forever iff a state repeats before a halt / turn.
static void mkchain(void) {
  for (int d = 0; d < 2; d++) for (int q0 = 0; q0 < Q; q0++) {
    int sgn = d ? 1 : -1, first[8], s = q0, n = 0, ok = 1, pre = 0, len = 0;
    for (int i = 0; i < 8; i++) first[i] = -1;
    for (;;) {
      if (first[s] >= 0) { pre = first[s]; len = n - first[s]; break; }
      first[s] = n;
      if (NX[s][0] < 0 || D[s][0] != sgn) { ok = 0; break; }
      s = NX[s][0]; n++;
    }
    chainlen[d][q0] = ok ? len : 0; chainpre[d][q0] = ok ? pre : 0;
  }
}
typedef struct { unsigned char *tp; ll pos, lo, hi; int q; u64 t; } Sim;
static inline int step(Sim *s) {      // 0 ok, 1 halt
  int a = s->tp[s->pos], nx = NX[s->q][a]; if (nx < 0) return 1;
  s->tp[s->pos] = W[s->q][a]; s->pos += D[s->q][a]; s->q = nx; s->t++;
  if (s->pos > s->hi) s->hi = s->pos; if (s->pos < s->lo) s->lo = s->pos; return 0;
}
static void simclear(Sim *s) { memset(s->tp + s->lo, 0, s->hi - s->lo + 1); }
static void siminit(Sim *s, unsigned char *tp) { s->tp = tp; s->pos = s->lo = s->hi = SZ; s->q = 0; s->t = 0; }

typedef struct { int valid, full; u64 t1, rec, pw; ll p1, K; int q1; unsigned char *snap; } Trk;
static const ll SNAPCAP = 1LL << 24;
#define tp_at(x) A[(x)]

typedef struct {
  char kind[12]; u64 steps, t1, period, mu; int mu_exact; ll offset; int dir, state; ll head, lo, hi, nonblank, window;
  int chain_pre, chain_len; char trail[40]; int sym;
} Res;

// ---------- refine: exact minimal preperiod (second pass, leader `period` steps ahead of follower) ----------
static int refine_inplace(u64 P, u64 limit, u64 *mu) {
  if (P + (limit > 0 ? 0 : 0) > limit) return 0;
  Sim F, L; siminit(&F, A); siminit(&L, B);
  for (u64 i = 0; i < P; i++) if (step(&L)) return 0;
  for (u64 t = 0; t <= limit; t++) {
    if (F.q == L.q && F.pos == L.pos) {
      ll lo = F.lo < L.lo ? F.lo : L.lo, hi = F.hi > L.hi ? F.hi : L.hi;
      if (!memcmp(A + lo, B + lo, hi - lo + 1)) { *mu = t; simclear(&F); simclear(&L); return 1; }
    }
    if (step(&F) || step(&L)) break;
  }
  simclear(&F); simclear(&L); return 0;
}
static int refine_lin(u64 P, ll off, int s, u64 limit, u64 *mu) {
  if (P > 4000000ULL) return 0;
  Sim F, L; siminit(&F, A); siminit(&L, B);
  u64 cap = P + 2; ll *dv = malloc(cap * sizeof(ll)); u64 *di = malloc(cap * sizeof(u64)); u64 head = 0, cnt = 0;
#define DPUSH(idx, val) { ll v_ = (val); while (cnt > 0 && dv[(head + cnt - 1) % cap] >= v_) cnt--; u64 w_ = (head + cnt) % cap; dv[w_] = v_; di[w_] = (idx); cnt++; }
  DPUSH(0, 0);
  for (u64 i = 1; i <= P; i++) { if (step(&L)) { free(dv); free(di); return 0; } DPUSH(i, s * (L.pos - SZ)); }
  int ok = 0;
  for (u64 t = 0; t <= limit; t++) {
    if (F.q == L.q && s * (L.pos - F.pos) == off && F.pos == (s > 0 ? F.hi : F.lo) && L.pos == (s > 0 ? L.hi : L.lo)) {
      ll back = s * (F.pos - SZ) - dv[head];        // dv[head] = min over the window of s*(pos-SZ)
      ll k = 0;
      for (; k <= back; k++) if (F.tp[F.pos - s * k] != L.tp[L.pos - s * k]) break;
      if (k > back) { *mu = t; ok = 1; break; }
    }
    if (step(&F) || step(&L)) break;
    DPUSH(t + 1 + P, s * (L.pos - SZ));
    while (di[head] < t + 1) { head = (head + 1) % cap; cnt--; }
  }
  simclear(&F); simclear(&L); free(dv); free(di); return ok;
}
static void trail(Res *r, int d, int q) {   // symbols written along pre+len blank steps
  int s = q, n = r->chain_pre + r->chain_len; if (n > 39) n = 39; (void)d;
  for (int i = 0; i < n; i++) { r->trail[i] = '0' + W[s][0]; s = NX[s][0]; } r->trail[n] = 0;
}


static void simulate(u64 N, u64 reflimit, Res *r) {
  memset(r, 0, sizeof *r); strcpy(r->kind, "BUDGET");
  static unsigned char *snapR, *snapL, *snapB;
  if (!snapR) { snapR = malloc(SNAPCAP); snapL = malloc(SNAPCAP); snapB = malloc(SNAPCAP); }
  Trk trk[2]; memset(trk, 0, sizeof trk); trk[1].snap = snapR; trk[0].snap = snapL; trk[0].pw = trk[1].pw = 1;
  ll mnR = SZ, mxL = SZ;                 // min / max head position since the right / left checkpoint
  u64 lam = 0, pw = 1, bt = 0; int bvalid = 0, bq = 0; ll bpos = 0, blo = 0, bhi = 0;   // Brent (exact configuration)
  ll pos = SZ, lo = SZ, hi = SZ; int q = 0; u64 t = 0; int ev = 3;     // ev bit0: new left cell, bit1: new right cell
  u64 mu = 0; int found = 0;
  for (;;) {
    if (ev) {
      for (int d = 0; d < 2 && !found; d++) {
        if (!(ev >> d & 1)) continue;
        int s = d ? 1 : -1;
        if (chainlen[d][q]) {            // head on a fresh cell, blank beyond, and blank-reading keeps it moving the same way for ever
          strcpy(r->kind, "RUNAWAY"); r->t1 = t; r->steps = t; r->dir = s; r->state = q; r->head = pos - SZ;
          r->chain_pre = chainpre[d][q]; r->chain_len = chainlen[d][q]; r->mu = t; r->mu_exact = 1;
          r->period = r->chain_len; r->offset = (ll)s * r->chain_len; trail(r, d, q); found = 1; break;
        }
        Trk *T = &trk[d]; T->rec++;
        if (T->valid && T->q1 == q) {    // Lin recurrence against the checkpoint
          ll back = s > 0 ? T->p1 - mnR : mxL - T->p1;
          if (back < T->K || T->full) {
            ll k = 0;
            for (; k <= back; k++) { unsigned char sc = k < T->K ? T->snap[k] : 0; if (sc != tp_at(pos - s * k)) break; }
            if (k > back) {
              strcpy(r->kind, "TRANSLATED"); r->steps = t; r->t1 = T->t1; r->period = t - T->t1; r->offset = s * (pos - T->p1);
              r->dir = s; r->state = q; r->head = T->p1 - SZ; r->window = back + 1; found = 2; break;
            }
          }
        }
        if (T->rec == T->pw) {           // new checkpoint (Brent: at record counts 1, 2, 4, ...)
          ll ext = s > 0 ? pos - lo + 1 : hi - pos + 1; ll kk = ext > SNAPCAP ? SNAPCAP : ext;
          for (ll k = 0; k < kk; k++) T->snap[k] = A[pos - s * k];
          T->K = kk; T->full = ext <= SNAPCAP; T->valid = 1; T->t1 = t; T->p1 = pos; T->q1 = q; T->pw <<= 1;
          if (s > 0) mnR = pos; else mxL = pos;
        }
      }
      ev = 0; if (found) break;
    }
    if (t >= N) break;
    int a = A[pos], nx = NX[q][a];
    if (nx < 0) { strcpy(r->kind, "HALT"); r->steps = t; r->state = q; r->sym = a; r->head = pos - SZ; found = 9; break; }
    A[pos] = W[q][a]; pos += D[q][a]; q = nx; t++;
    if (pos < mnR) mnR = pos; if (pos > mxL) mxL = pos;
    if (pos > hi) { hi = pos; ev = 2; } else if (pos < lo) { lo = pos; ev = 1; }
    if (pos < 16 || pos > 2 * SZ - 16) { strcpy(r->kind, "OVERFLOW"); r->steps = t; found = 9; break; }
    if (bvalid && q == bq && pos == bpos && lo == blo && hi == bhi && !memcmp(A + lo, snapB, hi - lo + 1)) {
      strcpy(r->kind, "INPLACE"); r->steps = t; r->t1 = bt; r->period = t - bt; r->state = q; r->head = pos - SZ; found = 3; break;
    }
    if (++lam == pw) {
      lam = 0; pw <<= 1;
      if (hi - lo + 1 <= SNAPCAP) { memcpy(snapB, A + lo, hi - lo + 1); bvalid = 1; bq = q; bpos = pos; blo = lo; bhi = hi; bt = t; } else bvalid = 0;
    }
  }
  if (!found) { r->steps = t; r->head = pos - SZ; r->state = q; }
  r->lo = lo - SZ; r->hi = hi - SZ;
  { ll nb = 0; for (ll x = lo; x <= hi; x++) nb += A[x] != 0; r->nonblank = nb; }
  memset(A + lo, 0, hi - lo + 1);        // leave the tape clean for the next machine
  if (found == 3) {
    r->mu = r->t1; r->mu_exact = 0;
    if (r->t1 + r->period <= reflimit && refine_inplace(r->period, reflimit, &mu)) { r->mu = mu; r->mu_exact = 1; }
  } else if (found == 2) {
    r->mu = r->t1; r->mu_exact = 0;
    if (r->t1 + r->period <= reflimit && refine_lin(r->period, r->offset > 0 ? r->offset : -r->offset, r->dir, reflimit, &mu)) { r->mu = mu; r->mu_exact = 1; }
  }
}
static void printres(const Res *r, int cert) {
  printf("RES kind=%s steps=%llu", r->kind, r->steps);
  int nh = strcmp(r->kind, "HALT") && strcmp(r->kind, "BUDGET") && strcmp(r->kind, "OVERFLOW");
  if (nh) {
    printf(" mu=%llu mu_exact=%d period=%llu offset=%lld dir=%d", r->mu, r->mu_exact, r->period, r->offset, r->dir);
    if (!strcmp(r->kind, "RUNAWAY")) printf(" chain_pre=%d chain_len=%d trail=%s", r->chain_pre, r->chain_len, r->trail);
    if (!strcmp(r->kind, "TRANSLATED")) printf(" t1=%llu window=%lld", r->t1, r->window);
    if (!strcmp(r->kind, "INPLACE")) printf(" t1=%llu", r->t1);
  }
  printf(" state=%c head=%lld span=%lld,%lld cells=%lld nonblank=%lld", 'A' + r->state, r->head, r->lo, r->hi, r->hi - r->lo + 1, r->nonblank);
  if (!strcmp(r->kind, "HALT")) printf(" sym=%d", r->sym);
  if (nh && cert) {
    if (!strcmp(r->kind, "RUNAWAY")) printf(" cert={\"kind\":\"runaway\",\"t\":%llu,\"dir\":%d,\"state\":%d}", r->mu, r->dir, r->state);
    else if (!strcmp(r->kind, "INPLACE")) printf(" cert={\"kind\":\"inplace\",\"t1\":%llu,\"period\":%llu}", r->mu, r->period);
    else printf(" cert={\"kind\":\"translated\",\"t1\":%llu,\"period\":%llu,\"dir\":%d,\"offset\":%lld}", r->mu, r->period, r->dir, r->offset < 0 ? -r->offset : r->offset);
  }
  printf("\n");
}
int main(int argc, char **argv) {
  if (argc < 3) { fprintf(stderr, "usage: cyc run CODE maxsteps [refine_limit] | cyc batch maxsteps [refine_limit]\n"); return 2; }
  A = calloc(2 * SZ, 1); B = calloc(2 * SZ, 1);
  int batch = !strcmp(argv[1], "batch");
  u64 N = (u64)strtod(argv[batch ? 2 : 3 > argc - 1 ? 2 : 3], 0);
  if (!batch) { if (argc < 4) { fprintf(stderr, "usage: cyc run CODE maxsteps [refine_limit]\n"); return 2; } N = (u64)strtod(argv[3], 0); }
  u64 RL = (u64)strtod(argc > (batch ? 3 : 4) ? argv[batch ? 3 : 4] : "4e9", 0);
  char code[128]; long id = 0; Res r;
  for (;;) {
    if (!batch) snprintf(code, sizeof code, "%s", argv[2]); else if (scanf("%ld %127s", &id, code) != 2) break;
    if (!parse(code)) { fprintf(stderr, "bad machine %s\n", code); return 2; }
    mkchain(); simulate(N, RL, &r);
    if (batch) printf("%ld\t", id);
    printres(&r, 1);
    if (!batch) break;
  }
  return 0;
}
