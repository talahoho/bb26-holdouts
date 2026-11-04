/* MITM-WFAR search core (C port of the search in wfar.py; the two visit the same nodes in the same order).
 * Not trusted: it only proposes a pair of weighted automata; wfar.py re-derives the accept set and wfar_check.py proves everything.
 * usage: wfar_search <machine> <nmax> <maxL> <maxR> <wpairs> <mem> <nodecap> <maxw> <nmin>
 * output: first line  FOUND <nodes> <target> <nL> <nR>   then two lines with "next weight" pairs for the left / right automaton
 *         (before the memory rounds), or  EXHAUSTED <nodes>  or  LIMIT <nodes>.
 * Credit: method and search strategy are Iijil1's MITM-WFAR (https://github.com/Iijil1/MITMWFAR, MIT). */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define MAXQ 96
#define MAXK 6
#define MAXS 6
#define DEAD 1

typedef struct { int n; int nxt[MAXQ][MAXK]; int wt[MAXQ][MAXK]; } WA;

static int nS, nK;
static int tw[MAXS][MAXK], td[MAXS][MAXK], tq[MAXS][MAXK];   /* tw < 0: halting */
static int occ[MAXK], nocc;
static int g_wpairs, g_mem, g_maxw, g_maxL, g_maxR, g_target;
static long long g_nodes, g_cap;
static int stop_flag;
static WA fL, fR;     /* the base pair that succeeded */

static void wa_init(WA *w) {
    w->n = 2;
    for (int s = 0; s < 2; s++) for (int a = 0; a < MAXK; a++) { w->nxt[s][a] = DEAD; w->wt[s][a] = 0; }
    w->nxt[0][0] = 0;
}
static int wa_new_state(WA *w) {
    int s = w->n++;
    for (int a = 0; a < MAXK; a++) { w->nxt[s][a] = DEAD; w->wt[s][a] = 0; }
    return s;
}

/* special sets */
static void special(const WA *w, unsigned char *nn, unsigned char *np) {
    unsigned char neg[MAXQ], pos[MAXQ]; int todo[MAXQ * 2], nt;
    for (int pass = 0; pass < 2; pass++) {
        unsigned char *seen = pass ? pos : neg;
        memset(seen, 0, MAXQ); nt = 0;
        for (int s = 0; s < w->n; s++) for (int i = 0; i < nocc; i++) {
            int a = occ[i]; int bad = pass ? (w->wt[s][a] > 0) : (w->wt[s][a] < 0);
            if (bad && !seen[w->nxt[s][a]]) { seen[w->nxt[s][a]] = 1; todo[nt++] = w->nxt[s][a]; }
        }
        while (nt) {
            int s = todo[--nt];
            for (int i = 0; i < nocc; i++) { int t = w->nxt[s][occ[i]]; if (!seen[t]) { seen[t] = 1; todo[nt++] = t; } }
        }
    }
    for (int s = 0; s < w->n; s++) { nn[s] = !neg[s]; np[s] = !pos[s]; }
}

typedef struct { int q, a, ls, rs, d; } Succ;

/* successors in the order of wfar.succ: symbol outer, WA state inner */
static int succs(int q, int a, int ls, int rs, const WA *L, const WA *R, Succ *out) {
    if (tw[q][a] < 0) return 0;
    int w = tw[q][a], d = td[q][a], q2 = tq[q][a], n = 0;
    if (d == -1) {
        int t2 = R->nxt[rs][w], wr = R->wt[rs][w];
        for (int i = 0; i < nocc; i++) { int c = occ[i];
            for (int s = 0; s < L->n; s++) if (L->nxt[s][c] == ls) { out[n].q = q2; out[n].a = c; out[n].ls = s; out[n].rs = t2; out[n].d = wr - L->wt[s][c]; n++; } }
    } else {
        int t2 = L->nxt[ls][w], wl = L->wt[ls][w];
        for (int i = 0; i < nocc; i++) { int b = occ[i];
            for (int s = 0; s < R->n; s++) if (R->nxt[s][b] == rs) { out[n].q = q2; out[n].a = b; out[n].ls = t2; out[n].rs = s; out[n].d = wl - R->wt[s][b]; n++; } }
    }
    return n;
}

#define SUCCMAX (MAXK * MAXQ)
#define IDX(q, a, ls, rs, L, R) ((((q) * nK + (a)) * (L)->n + (ls)) * (R)->n + (rs))

/* DFA-level closure.  returns 1 if closed, else 0 with side (0 left / 1 right), state, symbol */
static int closure(const WA *L, const WA *R, int *side, int *bs, int *bsym) {
    int total = nS * nK * L->n * R->n;
    static unsigned char *seen = 0; static int *queue = 0; static int cap = 0;
    if (total > cap) { cap = total * 2; seen = realloc(seen, cap); queue = realloc(queue, cap * sizeof(int)); }
    memset(seen, 0, total);
    Succ sc[SUCCMAX];
    int qh = 0, qt = 0;
    int init = IDX(0, 0, 0, 0, L, R); seen[init] = 1; queue[qt++] = init;
    while (qh < qt) {
        int x = queue[qh++];
        int rs = x % R->n; int y = x / R->n; int ls = y % L->n; y /= L->n; int a = y % nK; int q = y / nK;
        int n = succs(q, a, ls, rs, L, R, sc);
        for (int i = 0; i < n; i++) {
            int id = IDX(sc[i].q, sc[i].a, sc[i].ls, sc[i].rs, L, R);
            if (seen[id]) continue;
            if (sc[i].ls == DEAD) { *side = 0; *bs = ls; *bsym = tw[q][a]; return 0; }
            if (sc[i].rs == DEAD) { *side = 1; *bs = rs; *bsym = tw[q][a]; return 0; }
            seen[id] = 1; queue[qt++] = id;
        }
    }
    return 1;
}

/* memory transform (wfar.add_memory) */
static void add_memory(const WA *W, WA *out) {
    static int num[MAXQ][MAXK]; int cur = 0;
    for (int i = 0; i < W->n; i++) for (int j = 0; j < nocc; j++) { int a = occ[j]; num[i][a] = -1;
        if (W->nxt[i][a] != DEAD) { num[i][a] = cur++; if (i == 0 && a == 0) cur++; } }
    if (cur > MAXQ) { fprintf(stderr, "too many states\n"); exit(2); }
    out->n = cur;
    for (int s = 0; s < cur; s++) for (int a = 0; a < MAXK; a++) { out->nxt[s][a] = DEAD; out->wt[s][a] = 0; }
    for (int i = 0; i < W->n; i++) for (int j = 0; j < nocc; j++) { int a = occ[j]; int to = W->nxt[i][a];
        if (to == DEAD) continue;
        int fr = num[i][a];
        for (int j2 = 0; j2 < nocc; j2++) { int b = occ[j2];
            if (W->nxt[to][b] != DEAD) { out->nxt[fr][b] = num[to][b]; out->wt[fr][b] = W->wt[to][b]; } }
    }
}

/* accept-set derivation with widening (wfar.derive_accept).  returns 1 if an accept set exists (no halting tuple reached) */
typedef struct { unsigned char present, inq, hasl, hash; long long lo, hi; } Bnd;
static int derive(const WA *L, const WA *R) {
    int total = nS * nK * L->n * R->n;
    static Bnd *acc = 0; static int *queue = 0; static int cap = 0;
    if (total > cap) { cap = total * 2; acc = realloc(acc, cap * sizeof(Bnd)); queue = realloc(queue, (size_t)cap * sizeof(int)); }
    memset(acc, 0, total * sizeof(Bnd));
    unsigned char nnL[MAXQ], npL[MAXQ], nnR[MAXQ], npR[MAXQ];
    special(L, nnL, npL); special(R, nnR, npR);
    Succ sc[SUCCMAX];
    /* circular queue of capacity total+1 (each tuple at most once in the queue) */
    int qcap = total + 1, qh = 0, qt = 0;
    int init = IDX(0, 0, 0, 0, L, R);
    acc[init].present = 1; acc[init].hasl = acc[init].hash = 1; acc[init].lo = acc[init].hi = 0; acc[init].inq = 1; queue[qt++] = init;
    while (qh != qt) {
        int x = queue[qh]; qh = (qh + 1) % qcap; acc[x].inq = 0;
        int rs = x % R->n; int y = x / R->n; int ls = y % L->n; y /= L->n; int a = y % nK; int q = y / nK;
        int n = succs(q, a, ls, rs, L, R, sc);
        if (n == 0 && tw[q][a] < 0) return 0;
        const int shl = acc[x].hasl, shh = acc[x].hash; const long long slo = acc[x].lo, shi = acc[x].hi;   /* snapshot: a self-loop must not see its own update */
        for (int i = 0; i < n; i++) {
            int id = IDX(sc[i].q, sc[i].a, sc[i].ls, sc[i].rs, L, R);
            int hl = shl, hh = shh; long long l2 = slo + sc[i].d, h2 = shi + sc[i].d;
            int hard_lo = nnL[sc[i].ls] && nnR[sc[i].rs], hard_hi = npL[sc[i].ls] && npR[sc[i].rs];
            if (hard_lo && (!hl || l2 < 0)) { hl = 1; l2 = 0; }
            if (hard_hi && (!hh || h2 > 0)) { hh = 1; h2 = 0; }
            if (hl && hh && h2 < l2) continue;
            Bnd *b = &acc[id];
            if (!b->present) {
                b->present = 1; b->hasl = hl; b->hash = hh; b->lo = l2; b->hi = h2;
                if (!b->inq) { b->inq = 1; queue[qt] = id; qt = (qt + 1) % qcap; }
                continue;
            }
            int change = 0;
            if (b->hasl && (!hl || b->lo > l2)) {
                change = 1;
                if (!b->hash || !hl || b->hi - l2 > g_maxw) { if (hard_lo) { b->hasl = 1; b->lo = 0; } else b->hasl = 0; }
                else b->lo = l2;
            }
            if (b->hash && (!hh || b->hi < h2)) {
                change = 1;
                if (!b->hasl || !hh || h2 - b->lo > g_maxw) { if (hard_hi) { b->hash = 1; b->hi = 0; } else b->hash = 0; }
                else b->hi = h2;
            }
            if (change && !b->inq) { b->inq = 1; queue[qt] = id; qt = (qt + 1) % qcap; }
        }
    }
    return 1;
}

static int weights(const WA *L, const WA *R, int npairs) {
    WA tl = *L, tr = *R, tmp;
    for (int m = 0; m < g_mem; m++) { add_memory(&tl, &tmp); tl = tmp; add_memory(&tr, &tmp); tr = tmp; }
    if (derive(&tl, &tr)) { fL = *L; fR = *R; return 1; }
    if (npairs >= g_wpairs) return 0;
    int nperm = npairs > 0 ? 2 : 1;
    for (int p = 0; p < nperm; p++) {
        int wl = p == 0 ? 1 : -1, wr = p == 0 ? -1 : 1;
        for (int ls = 0; ls < L->n; ls++) for (int lc = 0; lc < nK; lc++) {
            if (L->nxt[ls][lc] == DEAD || (ls == 0 && lc == 0)) continue;
            WA nl = *L; nl.wt[ls][lc] += wl;
            for (int rsn = 0; rsn < R->n; rsn++) for (int rc = 0; rc < nK; rc++) {
                if (R->nxt[rsn][rc] == DEAD || (rsn == 0 && rc == 0)) continue;
                WA nr = *R; nr.wt[rsn][rc] += wr;
                if (weights(&nl, &nr, npairs + 1)) return 1;
                if (stop_flag) return 0;
            }
        }
    }
    return 0;
}

static int rec(const WA *L, const WA *R, int cur) {
    if (++g_nodes > g_cap) { stop_flag = 1; return 0; }
    int side, bs, bsym;
    if (closure(L, R, &side, &bs, &bsym)) {
        if (cur != g_target) return 0;
        return weights(L, R, 0);
    }
    if (cur >= g_target) return 0;
    if (side == 0) {
        if (L->n < g_maxL) { WA nl = *L; int ns = wa_new_state(&nl); nl.nxt[bs][bsym] = ns; if (rec(&nl, R, cur + 1)) return 1; if (stop_flag) return 0; }
        for (int i = 0; i < L->n; i++) { if (i == DEAD) continue; WA nl = *L; nl.nxt[bs][bsym] = i; if (rec(&nl, R, cur + 1)) return 1; if (stop_flag) return 0; }
    } else {
        if (R->n < g_maxR) { WA nr = *R; int ns = wa_new_state(&nr); nr.nxt[bs][bsym] = ns; if (rec(L, &nr, cur + 1)) return 1; if (stop_flag) return 0; }
        for (int i = 0; i < R->n; i++) { if (i == DEAD) continue; WA nr = *R; nr.nxt[bs][bsym] = i; if (rec(L, &nr, cur + 1)) return 1; if (stop_flag) return 0; }
    }
    return 0;
}

int main(int argc, char **argv) {
    if (argc < 10) { fprintf(stderr, "usage\n"); return 2; }
    char *s = argv[1];
    int len = strlen(s); int rowlen = 0;
    while (rowlen < len && s[rowlen] != '_') rowlen++;
    nK = rowlen / 3; nS = (len + 1) / (rowlen + 1);
    if (nK > MAXK || nS > MAXS || nK < 1) { fprintf(stderr, "unsupported size\n"); return 2; }
    for (int q = 0; q < nS; q++) for (int a = 0; a < nK; a++) {
        char *c = s + q * (rowlen + 1) + 3 * a;
        if (c[0] == '-') { tw[q][a] = -1; td[q][a] = 0; tq[q][a] = 0; }
        else { tw[q][a] = c[0] - '0'; td[q][a] = c[1] == 'R' ? 1 : -1; tq[q][a] = c[2] - 'A'; }
    }
    int has[MAXK] = {0}; has[0] = 1;
    for (int q = 0; q < nS; q++) for (int a = 0; a < nK; a++) if (tw[q][a] >= 0) has[tw[q][a]] = 1;
    nocc = 0; for (int a = 0; a < nK; a++) if (has[a]) occ[nocc++] = a;
    int nmax = atoi(argv[2]); g_maxL = atoi(argv[3]); g_maxR = atoi(argv[4]); g_wpairs = atoi(argv[5]); g_mem = atoi(argv[6]);
    g_cap = atoll(argv[7]); g_maxw = atoi(argv[8]); int nmin = atoi(argv[9]);
    for (g_target = nmin; g_target <= nmax; g_target++) {
        WA L, R; wa_init(&L); wa_init(&R);
        if (rec(&L, &R, 2)) {
            printf("FOUND %lld %d %d %d\n", g_nodes, g_target, fL.n, fR.n);
            for (int p = 0; p < 2; p++) { WA *w = p ? &fR : &fL;
                for (int st = 0; st < w->n; st++) for (int a = 0; a < nK; a++) printf("%d %d ", w->nxt[st][a], w->wt[st][a]);
                printf("\n"); }
            return 0;
        }
        if (stop_flag) { printf("LIMIT %lld\n", g_nodes); return 0; }
    }
    printf("EXHAUSTED %lld\n", g_nodes);
    return 0;
}
