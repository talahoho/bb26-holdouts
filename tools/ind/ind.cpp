// ind: inductive rule-proving accelerator with a second-level "round map" prover.
//  level 0  block macro machine with run-length tape and chain steps
//  level 1  loop rules (exponent vectors x -> x+delta), proved by symbolic simulation, applied in bulk
//  level 2  anchor with one large exponent n: round map n = D*y+r -> A*y+C proved symbolically,
//           closed -> non-halting, or iterated by divide and conquer -> halting after many rounds
#include "num.h"
#include <cstdio>
#include <cstring>
#include <ctime>
#include <vector>
#include <map>
#include <set>
#include <unordered_map>
#include <algorithm>
#include <functional>
using std::vector; using std::string;

static const int NV = 6;
struct Exp {
    Num c; int co[NV] = {0,0,0,0,0,0};
    Exp() {} Exp(long x) : c(x) {}
    bool isc() const { for (int i = 0; i < NV; i++) if (co[i]) return false; return true; }
};
struct Blk { uint64_t s; uint64_t h; Exp e; };
struct Cfg {
    int q = 0, dir = 1; vector<Blk> S[2];
    int low[2] = {1 << 30, 1 << 30}; bool emp[2] = {false, false};
    void marks() { for (int s = 0; s < 2; s++) { low[s] = S[s].size(); emp[s] = false; } }
};
struct Ctx { long minv[NV], inst[NV]; int nv = 0; bool fail = false; int dvar = -1; long dfac = 1; };

static inline uint64_t mix(uint64_t h, uint64_t x) { h ^= x + 0x9e3779b97f4a7c15ULL + (h << 6) + (h >> 2); h *= 0xbf58476d1ce4e5b9ULL; return h ^ (h >> 31); }
static inline bool isOne(const Exp& e) { return !e.c.z && e.c.v == 1 && e.isc(); }
static inline uint64_t blkhash(const vector<Blk>& S, size_t i) { return mix(mix(i ? S[i - 1].h : 1234567, S[i].s), isOne(S[i].e)); }

// ---------------- machine ----------------
struct Trans { int st; int q, dir; uint64_t s; long steps; };  // st 0 ok, 1 halt, 2 loop inside block
struct Machine {
    int w[2][8], d[2][8], n[2][8]; int b = 1; string code;
    std::unordered_map<uint64_t, Trans> cache;
    bool parse(const string& c) {
        code = c; if (c.size() != 37) return false;
        for (int s = 0; s < 2; s++) for (int v = 0; v < 6; v++) { const char* t = &c[s * 19 + 3 * v];
            if (t[0] == '-') n[s][v] = -1; else { w[s][v] = t[0] - '0'; d[s][v] = t[1] == 'R'; n[s][v] = t[2] - 'A'; } }
        return true;
    }
    const Trans& get(int q, int dir, uint64_t s) {
        uint64_t key = (s << 2) | (q << 1) | dir;
        auto it = cache.find(key); if (it != cache.end()) return it->second;
        int cell[24]; uint64_t t = s; for (int i = 0; i < b; i++) { cell[i] = t & 7; t >>= 3; }
        int pos = dir ? 0 : b - 1, st = q; long k = 0; Trans r{0, 0, 0, 0, 0};
        long cap = 2L * b; for (int i = 0; i < b && cap < 3000000; i++) cap *= 6;
        if (cap > 3000000) cap = 3000000;
        while (pos >= 0 && pos < b) {
            int v = cell[pos]; if (n[st][v] < 0) { r.st = 1; break; }
            if (++k > cap) { r.st = 2; break; }
            cell[pos] = w[st][v]; int nx = n[st][v]; pos += d[st][v] ? 1 : -1; st = nx; }
        r.q = st; r.dir = pos >= b; r.steps = k;
        uint64_t o = 0; for (int i = b - 1; i >= 0; i--) o = o * 8 + cell[i]; r.s = o;
        return cache.emplace(key, r).first->second;
    }
};

// ---------------- exponent helpers ----------------
static void addE(Exp& a, const Exp& b) { a.c = nadd(a.c, b.c); for (int i = 0; i < NV; i++) a.co[i] += b.co[i]; }
static Num minval(const Exp& e, const Ctx* x, bool& ok) {
    ok = true; Num m = e.c; if (!x) return m;
    for (int i = 0; i < NV; i++) if (e.co[i]) { if (e.co[i] < 0) { ok = false; return m; } m = nadd(m, nmul(Num(e.co[i]), Num(x->minv[i]))); }
    return m;
}
// make sure e >= L everywhere on the (possibly narrowed) domain
static bool needGe(const Exp& e, long L, Ctx* x) {
    bool ok; Num m = minval(e, x, ok); if (!ok) return false;
    if (ncmp(m, Num(L)) >= 0) return true;
    if (!x) return false;
    Num gap = nsub(Num(L), m); if (gap.big()) return false;
    for (int i = 0; i < NV; i++) if (e.co[i] > 0) {
        long need = (gap.v + e.co[i] - 1) / e.co[i];
        if (x->minv[i] + need <= x->inst[i]) { x->minv[i] += need; return true; } }
    return false;
}
static bool expEq(const Exp& a, const Exp& b) { if (memcmp(a.co, b.co, sizeof a.co)) return false; return ncmp(a.c, b.c) == 0; }

// push block onto stack side s (merging with equal symbol, dropping blanks at the bottom)
static void pushBlk(Cfg& c, int s, uint64_t sym, Exp&& e) {
    vector<Blk>& S = c.S[s];
    if (S.empty()) { c.emp[s] = true; c.low[s] = 0; if (sym) S.push_back(Blk{sym, 0, std::move(e)}); return; }
    int top = S.size() - 1; if (top < c.low[s]) c.low[s] = top;
    if (S[top].s == sym) addE(S[top].e, e);
    else { S[top].h = blkhash(S, top); S.push_back(Blk{sym, 0, std::move(e)}); }
}

enum { OK = 0, HALT, RUNAWAY, STUCK, SYMFAIL, NOAPPLY, INFRULE };

static int macroStep(Machine& M, Cfg& c, Ctx* x) {
    int s = c.dir; vector<Blk>& S = c.S[s];
    if (S.empty()) {
        c.emp[s] = true; c.low[s] = 0;
        const Trans& t = M.get(c.q, c.dir, 0);
        if (t.st == 1) return HALT; if (t.st == 2) return STUCK;
        if (t.q == c.q && t.dir == c.dir) return RUNAWAY;
        pushBlk(c, t.dir == c.dir ? 1 - s : s, t.s, Exp(1)); c.q = t.q; c.dir = t.dir; return OK;
    }
    int top = S.size() - 1; if (top < c.low[s]) c.low[s] = top;
    const Trans& t = M.get(c.q, c.dir, S[top].s);
    if (t.st == 1) return HALT; if (t.st == 2) return STUCK;
    if (t.q == c.q && t.dir == c.dir) { Exp e = std::move(S[top].e); S.pop_back(); pushBlk(c, 1 - s, t.s, std::move(e)); return OK; }
    Exp rem = S[top].e; rem.c = nsub(rem.c, Num(1));
    if (rem.isc() && rem.c.sign() == 0) S.pop_back();
    else { if (!needGe(rem, 1, x)) return SYMFAIL; S[top].e = std::move(rem); }
    pushBlk(c, t.dir == c.dir ? 1 - s : s, t.s, Exp(1)); c.q = t.q; c.dir = t.dir; return OK;
}

// ---------------- rules ----------------
struct RB { uint64_t s; bool var; long lit, m, res, xmin, delta; };
struct Rule { int q, dir; bool exact[2]; vector<RB> B[2]; long uses = 0; };
struct Rules {
    vector<Rule> all; std::unordered_map<uint64_t, vector<int>> idx;
    static uint64_t key(int q, int dir, uint64_t a, uint64_t b) { return mix(mix(q * 2 + dir, a), b); }
    static uint64_t topsym(const vector<Blk>& S) { return S.empty() ? ~0ULL : S.back().s; }
    void add(Rule&& r) {
        uint64_t a = r.B[0].empty() ? ~0ULL : r.B[0][0].s, b = r.B[1].empty() ? ~0ULL : r.B[1][0].s;
        idx[key(r.q, r.dir, a, b)].push_back(all.size()); all.push_back(std::move(r));
    }
};

static int applyRule(Rule& r, Cfg& c, Ctx* x) {
    if (r.q != c.q || r.dir != c.dir) return NOAPPLY;
    for (int s = 0; s < 2; s++) { size_t n = r.B[s].size();
        if (c.S[s].size() < n || (r.exact[s] && c.S[s].size() != n)) return NOAPPLY;
        for (size_t i = 0; i < n; i++) { const Blk& b = c.S[s][c.S[s].size() - 1 - i]; const RB& p = r.B[s][i];
            if (b.s != p.s) return NOAPPLY;
            if (!p.var) { if (!b.e.isc() || b.e.c.z || b.e.c.v != p.lit) return NOAPPLY; }
            else if (b.e.isc()) { if (ncmp(b.e.c, Num(p.xmin)) < 0 || (p.m > 1 && nfmod(b.e.c, p.m) != p.res)) return NOAPPLY; }
        }
    }
    // symbolic blocks: residues and bounds
    if (x) for (int s = 0; s < 2; s++) for (size_t i = 0; i < r.B[s].size(); i++) {
        const Blk& b = c.S[s][c.S[s].size() - 1 - i]; const RB& p = r.B[s][i];
        if (!p.var || b.e.isc()) continue;
        bool div = true; for (int v = 0; v < NV; v++) if (p.m > 1 && b.e.co[v] % p.m) { div = false; if (x->dvar < 0) { x->dvar = v; x->dfac = p.m / std::__gcd((long)std::abs(b.e.co[v]), p.m); } }
        if (!div) return NOAPPLY;
        if (p.m > 1 && nfmod(b.e.c, p.m) != p.res) return NOAPPLY;
        bool ok; Num mv = minval(b.e, x, ok); if (!ok) return NOAPPLY;
        if (ncmp(mv, Num(p.xmin)) < 0 && !needGe(b.e, p.xmin, x)) return NOAPPLY;
    }
    // number of applications
    bool have = false; Exp k;
    for (int s = 0; s < 2; s++) for (size_t i = 0; i < r.B[s].size(); i++) {
        const RB& p = r.B[s][i]; if (!p.var || p.delta >= 0) continue;
        const Blk& b = c.S[s][c.S[s].size() - 1 - i]; long d = -p.delta; Exp ki;
        for (int v = 0; v < NV; v++) { if (b.e.co[v] % d) { if (x && x->dvar < 0) { x->dvar = v; x->dfac = d / std::__gcd((long)std::abs(b.e.co[v]), d); } return NOAPPLY; } ki.co[v] = b.e.co[v] / d; }
        ki.c = nadd(nfdiv(nsub(b.e.c, Num(p.xmin)), d), Num(1));
        if (!have) { k = std::move(ki); have = true; continue; }
        if (k.isc() && ki.isc()) { if (ncmp(ki.c, k.c) < 0) k = std::move(ki); continue; }
        Exp diff = ki; diff.c = nsub(ki.c, k.c); for (int v = 0; v < NV; v++) diff.co[v] -= k.co[v];
        bool ok; Num mv = minval(diff, x, ok); if (ok && mv.sign() >= 0) continue;          // k is the smaller
        for (int v = 0; v < NV; v++) diff.co[v] = -diff.co[v]; diff.c = nsub(Num(0), diff.c);
        mv = minval(diff, x, ok); if (ok && mv.sign() >= 0) { k = std::move(ki); continue; }
        // not ordered yet: narrow the domain so that the one with the smaller slope stays below
        if (needGe(diff, 0, x)) { k = std::move(ki); continue; }
        for (int v = 0; v < NV; v++) diff.co[v] = -diff.co[v]; diff.c = nsub(Num(0), diff.c);
        if (needGe(diff, 0, x)) continue;
        return NOAPPLY;
    }
    if (!have) return INFRULE;
    // apply
    int lo[2];
    for (int s = 0; s < 2; s++) {
        vector<Blk>& S = c.S[s]; size_t n = r.B[s].size(); lo[s] = S.size() - n;
        if (lo[s] < c.low[s]) c.low[s] = lo[s];
        if (r.exact[s]) { c.emp[s] = true; c.low[s] = 0; }
        for (size_t i = 0; i < n; i++) {
            const RB& p = r.B[s][i]; if (!p.var || !p.delta) continue;
            Blk& b = S[S.size() - 1 - i];
            b.e.c = nadd(b.e.c, nmul(k.c, Num(p.delta)));
            for (int v = 0; v < NV; v++) b.e.co[v] += k.co[v] * p.delta;
        }
        // drop empty blocks, merge neighbours
        bool need = false;
        for (size_t i = lo[s]; i < S.size(); i++) if (S[i].e.isc() && S[i].e.c.sign() == 0) need = true;
        for (size_t i = lo[s]; i < S.size(); i++) if (!(S[i].e.isc() && S[i].e.c.sign() == 0) && !needGe(S[i].e, 1, x)) { if (x) x->fail = true; }
        if (need) {
            vector<Blk> T; for (size_t i = lo[s]; i < S.size(); i++) T.push_back(std::move(S[i]));
            S.resize(lo[s]);
            for (auto& b : T) if (!(b.e.isc() && b.e.c.sign() == 0)) pushBlk(c, s, b.s, std::move(b.e));
        }
        size_t from = std::min<size_t>(std::max(lo[s] - 1, 0), S.size());
        for (size_t i = from; i + 1 < S.size(); i++) S[i].h = blkhash(S, i);
    }
    r.uses++;
    return OK;
}
static int tryRules(Rules& R, Cfg& c, Ctx* x) {
    auto it = R.idx.find(Rules::key(c.q, c.dir, Rules::topsym(c.S[0]), Rules::topsym(c.S[1])));
    int out = NOAPPLY;
    if (it != R.idx.end()) for (int i : it->second) { int a = applyRule(R.all[i], c, x); if (a != NOAPPLY) return a; }
    // rules that never look at one side (its stack list is empty in the rule)
    for (int side = 0; side < 2; side++) {
        if (c.S[side].empty()) continue;
        uint64_t a = side == 0 ? ~0ULL : Rules::topsym(c.S[0]), b = side == 1 ? ~0ULL : Rules::topsym(c.S[1]);
        auto j = R.idx.find(Rules::key(c.q, c.dir, a, b));
        if (j != R.idx.end()) for (int i : j->second) { int ap = applyRule(R.all[i], c, x); if (ap != NOAPPLY) return ap; }
    }
    return out;
}

// ---------------- prover (finds loop rules from the history of the run) ----------------
struct Hist { int cnt = 0; long s1 = 0, s2 = 0; int n1 = 0; vector<Num> e1, e2; int fails = 0; long wait = 0; };
struct Sim {
    Machine& M; Rules& R;
    std::unordered_map<uint64_t, Hist> H; long step = 0; long proofs = 0, proofTries = 0; int maxTape = 120;
    long maxGap = 40000;
    Sim(Machine& m, Rules& r) : M(m), R(r) {}

    static uint64_t sig(const Cfg& c) {
        uint64_t h = mix(c.q * 2 + c.dir, 77);
        for (int s = 0; s < 2; s++) h = mix(h, c.S[s].empty() ? 3 : blkhash(c.S[s], c.S[s].size() - 1));
        return h;
    }

    // one accelerated step: a rule if one applies, else one macro step
    int advance(Cfg& c, Ctx* x) {
        int a = tryRules(R, c, x);
        if (a == OK) return (x && x->fail) ? SYMFAIL : OK;
        if (a == INFRULE) return x ? SYMFAIL : INFRULE;
        return macroStep(M, c, x);
    }

    // try to prove the loop seen at c; delta is the observed change over 'gap' steps
    int prove(const Cfg& c, const vector<long>& delta, long gap) {
        proofTries++;
        // concrete pre-pass: which blocks does the loop look at, how many steps
        Cfg t = c; t.marks(); long len = 0;
        {
            long lim = gap + 2 + gap / 4;
            for (;;) {
                int a = advance(t, nullptr); if (a != OK) return 0; len++;
                if (t.q == c.q && t.dir == c.dir && t.S[0].size() == c.S[0].size() && t.S[1].size() == c.S[1].size()) {
                    bool same = true; size_t j = 0;
                    for (int s = 0; s < 2 && same; s++) for (size_t i = 0; i < c.S[s].size(); i++, j++) {
                        if (t.S[s][i].s != c.S[s][i].s) { same = false; break; }
                        if ((int)i >= t.low[s]) { Num d = nsub(t.S[s][i].e.c, c.S[s][i].e.c); if (d.z || d.v != delta[s == 0 ? i : c.S[0].size() + i]) { same = false; break; } }
                    }
                    if (same) break;
                }
                if (len > lim) return 0;
            }
        }
        // variables: touched blocks that change, then touched large ones
        int vs[NV], vi[NV], nv = 0;
        for (int pass = 0; pass < 2; pass++) for (int s = 0; s < 2; s++) for (size_t i = t.low[s]; i < c.S[s].size(); i++) {
            long d = delta[s == 0 ? i : c.S[0].size() + i];
            bool want = pass == 0 ? d != 0 : (d == 0 && ncmp(c.S[s][i].e.c, Num(3)) >= 0);
            if (!want) continue;
            if (nv == NV) { if (pass == 0) return 0; continue; }
            vs[nv] = s; vi[nv] = i; nv++;
        }
        long m[NV]; for (int v = 0; v < NV; v++) m[v] = 1;
        for (int attempt = 0; attempt < 5; attempt++) {
            Cfg y = c; y.marks(); Ctx x; x.nv = nv; long res[NV];
            for (int v = 0; v < NV; v++) { x.minv[v] = 0; x.inst[v] = 0; }
            for (int v = 0; v < nv; v++) {
                const Num& val = c.S[vs[v]][vi[v]].e.c; res[v] = nfmod(val, m[v]);
                Num q = nfdiv(nsub(val, Num(res[v])), m[v]);
                x.inst[v] = q.z ? (1L << 60) : q.v;
                x.minv[v] = res[v] >= 1 ? 0 : 1; if (x.inst[v] < x.minv[v]) return 0;
                Exp e(res[v]); e.co[v] = m[v]; y.S[vs[v]][vi[v]].e = e;
            }
            for (int s = 0; s < 2; s++) for (size_t i = 0; i + 1 < y.S[s].size(); i++) y.S[s][i].h = blkhash(y.S[s], i);
            Cfg start = y; long k = 0, lim = 2 * len + 20; bool found = false; int st = OK;
            while (k < lim) {
                st = advance(y, &x); if (st != OK) break; k++;
                if (y.q != start.q || y.dir != start.dir || y.S[0].size() != start.S[0].size() || y.S[1].size() != start.S[1].size()) continue;
                bool same = true;
                for (int s = 0; s < 2 && same; s++) for (size_t i = y.low[s]; i < start.S[s].size(); i++) {
                    if (y.S[s][i].s != start.S[s][i].s) { same = false; break; }
                    const Exp& a = y.S[s][i].e; const Exp& b = start.S[s][i].e;
                    if (memcmp(a.co, b.co, sizeof a.co)) { same = false; break; }
                    Num d = nsub(a.c, b.c); long want = delta[s == 0 ? i : c.S[0].size() + i];
                    if (d.z || d.v != want) { same = false; break; }
                }
                if (same) { found = true; break; }
            }
            if (!found) {
                if (x.dvar >= 0 && x.dvar < nv && x.dfac > 1 && m[x.dvar] * x.dfac <= 64) { m[x.dvar] *= x.dfac; continue; }
                return 0;
            }
            // assemble the rule from the segments that were looked at
            Rule r; r.q = c.q; r.dir = c.dir;
            for (int s = 0; s < 2; s++) {
                r.exact[s] = y.emp[s];
                for (int i = (int)c.S[s].size() - 1; i >= (y.emp[s] ? 0 : y.low[s]); i--) {
                    int v = -1; for (int j = 0; j < nv; j++) if (vs[j] == s && vi[j] == i) v = j;
                    long d = delta[s == 0 ? i : c.S[0].size() + i];
                    RB p{c.S[s][i].s, false, 0, 1, 0, 0, 0};
                    if (v >= 0) { if (d % m[v]) return 0; p.var = true; p.m = m[v]; p.res = res[v]; p.xmin = m[v] * x.minv[v] + res[v]; p.delta = d;
                                  if (p.xmin + d < 1) { long need = (1 - d - res[v] + m[v] - 1) / m[v]; p.xmin = m[v] * std::max(need, x.minv[v]) + res[v]; if (ncmp(c.S[s][i].e.c, Num(p.xmin)) < 0) return 0; } }
                    else { if (d != 0 || c.S[s][i].e.c.z) return 0; p.lit = c.S[s][i].e.c.v; }
                    r.B[s].push_back(p);
                }
            }
            R.add(std::move(r)); proofs++; return 1;
        }
        return 0;
    }

    // record the configuration and try to prove a rule when its change is regular
    void observe(const Cfg& c) {
        size_t n = c.S[0].size() + c.S[1].size(); if (n > (size_t)maxTape) return;
        Hist& h = H[sig(c)];
        if (step < h.wait) return;
        vector<Num> e; e.reserve(n);
        if (h.cnt == 0) { h.cnt = 1; h.s2 = step; return; }   // first sight: cheap
        for (int s = 0; s < 2; s++) for (const Blk& b : c.S[s]) e.push_back(b.e.c);
        if (h.cnt >= 2 && h.e2.size() == n && h.e1.size() == n) {
            vector<long> d(n); bool reg = true, nz = false;
            for (size_t i = 0; i < n && reg; i++) {
                Num a = nsub(h.e2[i], h.e1[i]), b = nsub(e[i], h.e2[i]);
                if (a.z || b.z || a.v != b.v) reg = false; else { d[i] = b.v; if (b.v) nz = true; }
            }
            long gap = step - h.s2;
            if (reg && nz && gap <= maxGap) {
                if (prove(c, d, gap)) { h = Hist(); return; }
                h.fails++; h.wait = step + (gap << std::min(h.fails, 16)) + (16L << std::min(h.fails, 16)); h.cnt = 0; h.e1.clear(); h.e2.clear(); return;
            }
        }
        h.e1 = std::move(h.e2); h.e2 = std::move(e); h.s1 = h.s2; h.s2 = step; h.cnt++;
    }
};

// ---------------- round map ----------------
typedef vector<std::pair<uint64_t, long>> Word;   // blocks from the head outwards
struct Template { int q, dir; Word prefix; uint64_t bsym; bool operator<(const Template& o) const { if (q != o.q) return q < o.q; if (dir != o.dir) return dir < o.dir; if (bsym != o.bsym) return bsym < o.bsym; return prefix < o.prefix; } };
struct Entry { bool halt = false; int next = -1; long A = 0, C = 0, ymin = 0; };
struct Limits { long macro = 200000; long emax = 1 << 20; long closure = 600; long table = 1500; long bigt = 64; double secs = 1e9; long maxBits = 200000; int tries = 6; long ymin0 = 8; long dmax = 64; double dsecs = 60; };
struct Out { int st = 0; /*0 undecided 1 halt 2 nonhalt*/ string how; double log10n = 0; long epochs = 0; long mapEntries = 0; long rules = 0; long steps = 0; long D = 0; string note; bool deep = false; };
static double gDeep = 0;   // seconds of long iteration already spent on this machine

static double nowS() { timespec t; clock_gettime(CLOCK_MONOTONIC, &t); return t.tv_sec + 1e-9 * t.tv_nsec; }

static bool anchorMatch(const Cfg& c, const Template& T, int& bigpos) {
    if (c.q != T.q || c.dir != T.dir || !c.S[c.dir].empty()) return false;
    const vector<Blk>& O = c.S[1 - c.dir]; size_t np = T.prefix.size();
    if (O.size() <= np) return false;
    for (size_t i = 0; i < np; i++) { const Blk& b = O[O.size() - 1 - i]; if (b.s != T.prefix[i].first || !b.e.isc() || b.e.c.z || b.e.c.v != T.prefix[i].second) return false; }
    bigpos = O.size() - 1 - np; return O[bigpos].s == T.bsym;
}

static string blkStr(uint64_t s, int b);
static string wordStr(const Word& w, int b);
struct MapProver {
    Sim& S; Template T; long D = 1; Limits L;
    vector<Word> words; std::map<Word, int> wid;
    std::unordered_map<uint64_t, Entry> tab; bool needRestart = false, jumping = false; double deepEnd = 0; string err; double t0 = 0;
    MapProver(Sim& s, const Template& t, const Limits& l) : S(s), T(t), L(l) {}
    int intern(const Word& w) { auto it = wid.find(w); if (it != wid.end()) return it->second; int i = words.size(); words.push_back(w); wid[w] = i; return i; }

    Cfg build(int w, const Exp& n) {
        Cfg c; c.q = T.q; c.dir = T.dir; vector<Blk>& O = c.S[1 - T.dir];
        const Word& word = words[w];
        for (int i = (int)word.size() - 1; i >= 0; i--) O.push_back(Blk{word[i].first, 0, Exp(word[i].second)});
        O.push_back(Blk{T.bsym, 0, n});
        for (int i = (int)T.prefix.size() - 1; i >= 0; i--) O.push_back(Blk{T.prefix[i].first, 0, Exp(T.prefix[i].second)});
        for (size_t i = 0; i + 1 < O.size(); i++) O[i].h = blkhash(O, i);
        c.marks(); return c;
    }

    // prove the image of (w, r): word w with exponent D*y+r
    const Entry* get(int w, long r) {
        uint64_t key = ((uint64_t)w << 16) | r;
        auto it = tab.find(key); if (it != tab.end()) return &it->second;
        double tlim = jumping ? deepEnd - t0 : L.secs;
        if ((long)tab.size() >= L.table) { err = "map table full"; return nullptr; }
        if (nowS() - t0 > tlim) { err = "time"; return nullptr; }
        // concrete warm-up so that the loop rules of this round get discovered
        {
            long Y = 200; Cfg c = build(w, Exp(D * Y + r)); S.H.clear();
            for (long i = 0; i < 60000; i++) {
                int before = c.dir; int a = S.advance(c, nullptr); S.step++; if (a != OK) break;
                if (before == 0 && c.dir == 1) S.observe(c);
                int bp; if (anchorMatch(c, T, bp) && ncmp(c.S[1 - c.dir][bp].e.c, Num(100)) > 0) break;
            }
        }
        Exp n(r); n.co[0] = D;
        Ctx x; for (int v = 0; v < NV; v++) { x.minv[v] = 0; x.inst[v] = 0; }
        x.nv = 1; x.minv[0] = L.ymin0; x.inst[0] = 1L << 40;
        Cfg c = build(w, n);
        Entry e;
        for (long i = 0;; i++) {
            if (i > 40000) { err = "round too long"; return nullptr; }
            int a = S.advance(c, &x);
            if (a == HALT) { e.halt = true; e.ymin = x.minv[0]; break; }
            if (x.dvar >= 0) {
                if (D * x.dfac > L.dmax) { err = "modulus"; return nullptr; }
                D *= x.dfac; needRestart = true; return nullptr;
            }
            if (a != OK) { err = a == SYMFAIL ? "symbolic fail" : a == RUNAWAY ? "runaway in round" : "stuck"; return nullptr; }
            int bp;
            if (anchorMatch(c, T, bp)) {
                const vector<Blk>& O = c.S[1 - c.dir]; const Exp& big = O[bp].e;
                if (big.co[0] <= 0) continue;
                bool other = false; Word nw;
                for (int j = bp - 1; j >= 0; j--) { if (!O[j].e.isc() || O[j].e.c.z) { other = true; break; } nw.push_back({O[j].s, O[j].e.c.v}); }
                if (other) continue;
                if (big.c.z) { err = "big const"; return nullptr; }
                if (nw.size() > 200) { err = "word too long"; return nullptr; }
                if (words.size() > 20000) { err = "too many words"; return nullptr; }
                e.next = intern(nw); e.A = big.co[0]; e.C = big.c.v; e.ymin = x.minv[0]; break;
            }
        }
        return &tab.emplace(key, e).first->second;
    }

    bool grows(const Entry& e, long r) const { return e.A >= D && (__int128)e.A * e.ymin + e.C > (__int128)D * e.ymin + r; }

    // all residues of all reachable words: a closed set without a halting entry proves non-halting
    int closure(int w0, long r0, long y0min) {
        vector<std::pair<int, long>> todo{{w0, r0}}; std::set<std::pair<int, long>> seen{{w0, r0}};
        long maxmin = 0; vector<std::pair<long, long>> maps;
        while (!todo.empty()) {
            auto [w, r] = todo.back(); todo.pop_back();
            if ((long)seen.size() > L.closure) return 0;
            const Entry* e = get(w, r); if (!e) return 0;
            if (e->halt || e->A < D) return 0;
            maxmin = std::max(maxmin, e->ymin); maps.push_back({e->A, e->C});
            Entry ee = *e;
            for (long y = 0; y < D; y++) {
                long r2 = (((ee.A % D) * y + ee.C % D) % D + D) % D;
                if (seen.insert({ee.next, r2}).second) todo.push_back({ee.next, r2});
            }
        }
        // every exponent reached later must still satisfy every lower bound
        if (y0min < maxmin) return 0;
        for (auto& m : maps) if ((__int128)m.first * maxmin + m.second < (__int128)D * maxmin + D - 1) return 0;
        return 1;
    }
};

// divide and conquer iteration of the round map
struct Jumper {
    MapProver& P; long haltAt = -1; int haltW = 0; long haltR = 0; int K0 = 0; mpz_t Dm; int shift = -1;
    std::map<long, std::pair<__mpz_struct*, bool>> pows;
    Jumper(MapProver& p) : P(p) { mpz_init(Dm); long D = P.D; if ((D & (D - 1)) == 0) shift = __builtin_ctzl(D); K0 = (int)(56.0 / log2((double)std::max(D, 2L))) - 1; if (K0 > 24) K0 = 24; if (D > 1) for (__int128 z = (__int128)D * D; z <= (1 << 14); z *= D) bk++; if (bk > 1) { for (int i = 0; i <= bk; i++) Dk1 *= D; K0 = std::max(K0, 4 * bk); } }
    ~Jumper() { mpz_clear(Dm); for (auto& kv : pows) { mpz_clear(kv.second.first); delete kv.second.first; } }
    struct Chunk { int w = -2; long y = 0; unsigned long P = 1; double lg = 0; };
    int bk = 0; long Dk1 = 1; std::unordered_map<uint64_t, Chunk> chunks;
    // bk rounds at once for exponent 'low' < D^(bk+1): only from entries already proved
    const Chunk* chunk_(int w, long low) {
        uint64_t key = ((uint64_t)w << 20) | low;
        auto it = chunks.find(key); if (it != chunks.end()) return it->second.w >= 0 ? &it->second : nullptr;
        if (chunks.size() > 4000000) return nullptr;
        Chunk c; long D = P.D, y = low; int cw = w; __int128 p = 1, q128;
        for (int i = 0; i < bk; i++) {
            long r = y % D;
            auto e = P.tab.find(((uint64_t)cw << 16) | r);
            if (e == P.tab.end()) return nullptr;
            const Entry& t = e->second;
            if (t.halt || t.A < D || t.A > 100000) { chunks[key] = c; return nullptr; }
            q128 = (__int128)t.A * ((y - r) / D) + t.C; p *= t.A;
            if (q128 < 0 || q128 > ((__int128)1 << 60) || p > ((__int128)1 << 60)) { chunks[key] = c; return nullptr; }
            y = (long)q128; cw = t.next; c.lg += log10((double)t.A / D);
        }
        c.w = cw; c.y = y; c.P = (unsigned long)p;
        return &(chunks[key] = c);
    }
    mpz_srcptr Dpow(long k) { auto it = pows.find(k); if (it != pows.end()) return it->second.first; __mpz_struct* z = new __mpz_struct; mpz_init(z); mpz_ui_pow_ui(z, P.D, k); pows[k] = {z, true}; return z; }
    void modD(mpz_t r, const mpz_t x, long k) { if (shift >= 0) mpz_fdiv_r_2exp(r, x, k * shift); else mpz_fdiv_r(r, x, Dpow(k)); }
    void divD(mpz_t r, const mpz_t x, long k) { if (shift >= 0) mpz_fdiv_q_2exp(r, x, k * shift); else mpz_fdiv_q(r, x, Dpow(k)); }

    static void set128(mpz_t z, __int128 v) {
        bool neg = v < 0; unsigned __int128 u = neg ? -(unsigned __int128)v : (unsigned __int128)v;
        mpz_set_ui(z, (unsigned long)(u >> 64)); mpz_mul_2exp(z, z, 64); mpz_add_ui(z, z, (unsigned long)u); if (neg) mpz_neg(z, z);
    }
    // K rounds starting from word w and exponent x (x >= 0 representative modulo D^(K+1)); returns word id, or -1 (halt), -2 (failure)
    // yout = exact image of x, Pout = product of the multipliers.  top: images are not needed, only the halt
    int jump(int w, const mpz_t x, long K, long done, mpz_t yout, mpz_t Pout, long& Psh, double& lg, bool top) {
        long D = P.D;
        if (K <= K0) {
            __int128 y = (__int128)mpz_get_ui(x), p = 1; __int128 x0 = y; bool bigp = false;
            Psh = 0; mpz_t Pm; mpz_init_set_ui(Pm, 1); mpz_t ym; mpz_init(ym); set128(ym, y); bool usem = false;
            const __int128 LIM = (__int128)1 << 100;
            for (long i = 0; i < K; i++) {
                if (bk > 1 && i + bk <= K && !usem && (int)w < 20000) {
                    __int128 mm = y % Dk1; if (mm < 0) mm += Dk1; long low = (long)mm;
                    const Chunk* ch = chunk_(w, low);
                    if (ch) {
                        __int128 h = (y - low) / Dk1;
                        if (h < LIM / (__int128)ch->P / D && h > -LIM / (__int128)ch->P / D) {
                            y = ch->y + (__int128)ch->P * D * h; lg += ch->lg; { int tz = __builtin_ctzl(ch->P); mpz_mul_ui(Pm, Pm, ch->P >> tz); Psh += tz; } w = ch->w;
                            bigp = true; i += bk - 1; continue;
                        }
                    }
                }
                long r; __int128 q = 0;
                if (!usem) { r = (long)(y % D); if (r < 0) r += D; q = (y - r) / D; }
                else r = mpz_fdiv_ui(ym, D);
                uint64_t key = ((uint64_t)w << 16) | r;
                auto it = P.tab.find(key); const Entry* e = it != P.tab.end() ? &it->second : P.get(w, r);
                if (!e) { mpz_clear(Pm); mpz_clear(ym); return -2; }
                if (e->halt) { haltAt = done + i; haltW = w; haltR = r; mpz_clear(Pm); mpz_clear(ym); return -1; }
                if (e->A < D || e->A > 100000) { P.err = "shrinking round"; mpz_clear(Pm); mpz_clear(ym); return -2; }
                lg += log10((double)e->A / D);
                if (!usem && (q > LIM / e->A || q < -LIM / e->A)) { usem = true; set128(ym, y); }
                if (!usem) y = (__int128)e->A * q + e->C;
                else { mpz_sub_ui(ym, ym, r); mpz_divexact_ui(ym, ym, D); mpz_mul_si(ym, ym, e->A); if (e->C >= 0) mpz_add_ui(ym, ym, e->C); else mpz_sub_ui(ym, ym, -e->C); }
                if (!bigp && p > LIM / e->A) bigp = true;
                if (!bigp) p *= e->A;
                { int tz = __builtin_ctzl(e->A); mpz_mul_ui(Pm, Pm, e->A >> tz); Psh += tz; }
                w = e->next;
            }
            if (!usem) set128(yout, y); else mpz_set(yout, ym);
            mpz_set(Pout, Pm); (void)x0; mpz_clear(Pm); mpz_clear(ym); return w;
        }
        long a = K / 2, b = K - a, s1 = 0, s2 = 0;
        mpz_t t, z, y1, P1, y2, P2, hi; mpz_inits(t, z, y1, P1, y2, P2, hi, NULL);
        auto done_ = [&]() { mpz_clears(t, z, y1, P1, y2, P2, hi, NULL); };
        modD(t, x, a + 1);
        w = jump(w, t, a, done, y1, P1, s1, lg, false);
        if (w < 0) { done_(); return w; }
        divD(hi, x, a + 1); mpz_mul(z, P1, hi); mpz_mul_2exp(z, z, s1); mpz_mul_ui(z, z, D); mpz_add(z, z, y1);   // exact image of x after a rounds
        modD(t, z, b + 1);
        w = jump(w, t, b, done + a, y2, P2, s2, lg, top);
        if (w < 0 || top) { done_(); return w; }
        divD(hi, z, b + 1); mpz_mul(yout, P2, hi); mpz_mul_2exp(yout, yout, s2); mpz_mul_ui(yout, yout, D); mpz_add(yout, yout, y2);
        mpz_mul(Pout, P1, P2); Psh = s1 + s2;
        done_(); return w;
    }
};

// ---------------- certificate ----------------
static string blkStr(uint64_t s, int b) { string r; for (int i = 0; i < b; i++) r += '0' + ((s >> (3 * i)) & 7); return r; }
static void writeRules(FILE* f, const Machine& M, const Rules& R) {
    for (const Rule& r : R.all) {
        fprintf(f, "rule %d %d %d %d", r.q, r.dir, r.exact[0], r.exact[1]);
        for (int s = 0; s < 2; s++) { fprintf(f, " |");
            for (const RB& p : r.B[s]) if (p.var) fprintf(f, " %s:v:%ld:%ld:%ld:%ld", blkStr(p.s, M.b).c_str(), p.m, p.res, p.xmin, p.delta); else fprintf(f, " %s:l:%ld", blkStr(p.s, M.b).c_str(), p.lit); }
        fprintf(f, "\n");
    }
}
static string wordStr(const Word& w, int b) { string r; for (auto& p : w) r += " " + blkStr(p.first, b) + ":" + std::to_string(p.second); return r; }

// ---------------- driver ----------------
static Out mapMode(Sim& S, const Template& T, int w0side, const Word& w0, const Num& n0, const Limits& L, FILE* cert, double t0, long startStep) {
    Out o; (void)w0side;
    MapProver P(S, T, L); P.t0 = t0; P.D = 1;
    // modulus: start from the drain sizes of the known rules (largest single one), refined on demand
    mpz_t n, y, m; mpz_inits(n, y, m, NULL);
    for (int restart = 0; restart < 12; restart++) {
        P.needRestart = false; P.tab.clear(); P.words.clear(); P.wid.clear(); P.err.clear();
        int w = P.intern(w0); n0.get(n); double lg = n0.log10v(); long ep = 0; bool fail = false; long E1 = 1500;
        for (; ep < std::min(E1, L.emax); ep++) {
            long r = mpz_fdiv_ui(n, P.D);
            const Entry* e = P.get(w, r); if (!e) { fail = true; break; }
            mpz_sub_ui(y, n, r); mpz_divexact_ui(y, y, P.D);
            if (mpz_cmp_si(y, e->ymin) < 0) { P.err = "below bound"; fail = true; break; }
            if (e->halt) {
                o.st = 1; o.how = "roundmap"; o.epochs = ep; o.log10n = lg; o.mapEntries = P.tab.size(); o.D = P.D; o.rules = S.R.all.size();
                if (cert) { fprintf(cert, "halting_round %ld word%s residue %ld\n", ep, wordStr(P.words[w], S.M.b).c_str(), r); }
                goto done;
            }
            mpz_mul_si(m, y, e->A); if (e->C >= 0) mpz_add_ui(m, m, e->C); else mpz_sub_ui(m, m, -e->C);
            if (mpz_sgn(m) < 0) { P.err = "negative"; fail = true; break; }
            if (e->A > 0) lg += log10((double)e->A / P.D); mpz_swap(n, m); w = e->next;
            if (mpz_sizeinbase(n, 2) > 400000) break;
        }
        if (P.needRestart) continue;
        if (fail) { o.note = P.err; goto done; }
        {   // closed set of rounds: non-halting
            long r = mpz_fdiv_ui(n, P.D); mpz_sub_ui(y, n, r); mpz_divexact_ui(y, y, P.D);
            long ymin = mpz_fits_slong_p(y) ? mpz_get_si(y) : (1L << 62);
            int c = P.closure(w, r, ymin);
            if (P.needRestart) continue;
            if (c) { o.st = 2; o.how = "closed-map"; o.epochs = ep; o.log10n = lg; o.mapEntries = P.tab.size(); o.D = P.D; o.rules = S.R.all.size(); if (cert) fprintf(cert, "closed_map %ld\n", ep); goto done; }
            P.err.clear();
        }
        {
            P.jumping = true; double d0 = nowS(); P.deepEnd = d0 + L.dsecs - gDeep; o.deep = true; Jumper J(P); mpz_t x, Pm, yo; mpz_inits(x, Pm, yo, NULL);
            long chunk = 1024;
            while (ep < L.emax) {
                long K = std::min(std::max(chunk, ep), L.emax - ep);
                if (nowS() > P.deepEnd) { P.err = "time"; break; }
                // exact images are only needed if another chunk follows
                bool last = ep + K >= L.emax;
                J.modD(x, n, K + 1);
                double lg0 = lg;
                long psh = 0; int w2 = J.jump(w, x, K, ep, yo, Pm, psh, lg, last);
                if (P.needRestart || w2 == -2) break;
                if (w2 == -1) {
                    o.st = 1; o.how = "roundmap"; o.epochs = J.haltAt; o.log10n = lg; o.mapEntries = P.tab.size(); o.D = P.D; o.rules = S.R.all.size();
                    if (cert) fprintf(cert, "halting_round %ld word%s residue %ld\n", J.haltAt, wordStr(P.words[J.haltW], S.M.b).c_str(), J.haltR);
                    break;
                }
                (void)lg0;
                if (!last) { mpz_t hi; mpz_init(hi); J.divD(hi, n, K + 1); mpz_mul(n, Pm, hi); mpz_mul_2exp(n, n, psh); mpz_mul_ui(n, n, P.D); mpz_add(n, n, yo); mpz_clear(hi); }
                ep += K; w = w2;
            }
            mpz_clears(x, Pm, yo, NULL);
            gDeep += nowS() - d0; P.jumping = false;
            if (P.needRestart) continue;
            if (!o.st) { o.note = P.err.empty() ? "no halt within round budget" : P.err; o.epochs = ep; o.mapEntries = P.tab.size(); o.D = P.D; o.log10n = lg; }
        }
        goto done;
    }
    o.note = "modulus restarts";
done:
    if (cert && o.st) {
        fprintf(cert, "template %d %d %s D %ld start_step %ld n0 %s\n", T.q, T.dir, blkStr(T.bsym, S.M.b).c_str(), P.D, startStep, n0.str().c_str());
        fprintf(cert, "prefix%s\nword0%s\n", wordStr(T.prefix, S.M.b).c_str(), wordStr(w0, S.M.b).c_str());
        for (auto& kv : P.tab) { const Entry& e = kv.second; int w = kv.first >> 16; long r = kv.first & 0xffff;
            fprintf(cert, "entry %ld |%s |", r, wordStr(P.words[w], S.M.b).c_str());
            if (e.halt) fprintf(cert, " HALT %ld\n", e.ymin); else fprintf(cert, "%s | %ld %ld %ld\n", wordStr(P.words[e.next], S.M.b).c_str(), e.A, e.C, e.ymin); }
    }
    mpz_clears(n, y, m, NULL);
    return o;
}

static Out run(Machine& M, const Limits& L, const char* certPath, bool verbose) {
    M.cache.clear(); Rules R; Sim S(M, R); Cfg c; Out o; double t0 = nowS();
    std::map<Template, std::pair<int, long>> anchors;  // count, last big value
    int mapTries = 0; long lastMap = 0; long i;
    FILE* cert = nullptr; string buf;
    char* mem = nullptr; size_t memn = 0; if (certPath) cert = open_memstream(&mem, &memn);
    long hugeCheck = 0;
    for (i = 0; i < L.macro; i++) {
        int before = c.dir;
        int a = S.advance(c, nullptr); S.step++;
        if (a == HALT) { o.st = 1; o.how = "direct"; break; }
        if (a == RUNAWAY) { o.st = 2; o.how = "runaway"; break; }
        if (a == STUCK) { o.st = 2; o.how = "block-loop"; break; }
        if (a == INFRULE) { o.st = 2; o.how = "infinite-rule"; break; }
        if (before == 0 && c.dir == 1) S.observe(c);
        if (c.S[c.dir].empty() && mapTries < L.tries) {
            // anchor: record with exactly one large exponent
            const vector<Blk>& O = c.S[1 - c.dir]; int bp = -1, nb = 0;
            for (size_t j = 0; j < O.size(); j++) if (ncmp(O[j].e.c, Num(L.bigt)) > 0) { bp = j; nb++; }
            if (nb == 1 && O.size() - bp <= 12) {
                Template T; T.q = c.q; T.dir = c.dir; T.bsym = O[bp].s; bool ok = true;
                for (int j = (int)O.size() - 1; j > bp; j--) { if (O[j].e.c.z) ok = false; else T.prefix.push_back({O[j].s, O[j].e.c.v}); }
                if (ok && anchors.size() < 400) {
                    auto& an = anchors[T]; long val = O[bp].e.c.z ? (1L << 62) : O[bp].e.c.v;
                    if (val > an.second) { an.first++; an.second = val; }
                    else { an.second = val; }
                    if (an.first >= 4 && i >= lastMap) {
                        Word w0; bool okw = true; for (int j = bp - 1; j >= 0; j--) { if (O[j].e.c.z) { okw = false; break; } w0.push_back({O[j].s, O[j].e.c.v}); }
                        if (okw) {
                            mapTries++; an.first = -12 * mapTries; lastMap = i + (500L << mapTries);
                            std::unordered_map<uint64_t, Hist> keep; keep.swap(S.H);
                            Num n0 = O[bp].e.c;
                            Out m = mapMode(S, T, 1 - c.dir, w0, n0, L, cert, t0, i + 1);
                            keep.swap(S.H);
                            if (verbose) fprintf(stderr, "map try %d at step %ld: st=%d %s note=%s epochs=%ld entries=%ld D=%ld\n", mapTries, i, m.st, m.how.c_str(), m.note.c_str(), m.epochs, m.mapEntries, m.D);
                            if (m.st) { o = m; break; }
                            if (m.deep) { mapTries = L.tries; t0 = nowS(); }
                            if (m.mapEntries > o.mapEntries) { o.mapEntries = m.mapEntries; o.epochs = m.epochs; o.note = m.note; o.D = m.D; o.log10n = m.log10n; }
                            else if (o.note.empty()) o.note = m.note;
                            if (m.note == "no halt within round budget") break;   // a working map: nothing more to learn here
                        }
                    }
                }
            }
        }
        if ((i & 255) == 0) {
            if (nowS() - t0 > L.secs) { if (o.note.empty()) o.note = "time"; break; }
            size_t bits = 0; for (int s = 0; s < 2; s++) for (const Blk& b : c.S[s]) bits = std::max(bits, b.e.c.bits());
            if ((long)bits > L.maxBits) { o.note = "exponent over bit limit"; o.log10n = bits * 0.30103; hugeCheck = 1; break; }
            if (c.S[0].size() + c.S[1].size() > 4000) { if (o.note.empty()) o.note = "tape too irregular"; break; }
        }
    }
    (void)hugeCheck;
    o.steps = i; o.rules = R.all.size();
    if (o.st && o.how != "roundmap" && o.how != "closed-map") {
        double mx = 0; for (int s = 0; s < 2; s++) for (const Blk& b : c.S[s]) mx = std::max(mx, b.e.c.log10v()); o.log10n = mx;
    }
    if (cert) {
        fclose(cert);
        if (o.st) {
            FILE* f = fopen(certPath, "w"); fprintf(f, "machine %s\nblock %d\nverdict %s %s\n", M.code.c_str(), M.b, o.st == 1 ? "HALT" : "NONHALT", o.how.c_str());
            writeRules(f, M, R); fwrite(mem, 1, memn, f);
            if (o.how == "direct" || o.how == "infinite-rule") fprintf(f, "direct_steps %ld\n", o.steps + 1);
            fclose(f);
        }
        free(mem);
    }
    return o;
}

int main(int argc, char** argv) {
    Limits L; vector<int> blocks{1}; const char* cert = nullptr; const char* certdir = nullptr; bool verbose = false, batch = false; string code; vector<long> budgets;
    for (int i = 1; i < argc; i++) {
        string a = argv[i];
        if (a == "-b") { blocks.clear(); char* p = argv[++i]; for (char* t = strtok(p, ","); t; t = strtok(nullptr, ",")) blocks.push_back(atoi(t)); }
        else if (a == "-m") L.macro = atol(argv[++i]);
        else if (a == "-e") L.emax = atol(argv[++i]);
        else if (a == "-t") L.secs = atof(argv[++i]);
        else if (a == "-c") cert = argv[++i];
        else if (a == "-v") verbose = true;
        else if (a == "-closure") L.closure = atol(argv[++i]);
        else if (a == "-big") L.bigt = atol(argv[++i]);
        else if (a == "-tries") L.tries = atoi(argv[++i]);
        else if (a == "-certdir") certdir = argv[++i];
        else if (a == "-d") L.dsecs = atof(argv[++i]);
        else if (a == "-ymin") L.ymin0 = atol(argv[++i]);
        else if (a == "-dmax") L.dmax = atol(argv[++i]);
        else if (a == "batch") batch = true;
        else code = a;
    }
    auto one = [&](const string& id, const string& cd) {
        Machine M; if (!M.parse(cd)) return;
        double t0 = nowS(); gDeep = 0; Out best; int bb = blocks[0];
        for (int b : blocks) {
            M.b = b; string cp = certdir ? string(certdir) + "/" + id + ".cert" : string(); Out o = run(M, L, certdir ? cp.c_str() : cert, verbose);
            if (o.st) { best = o; bb = b; break; }
            if (o.mapEntries > best.mapEntries || best.note.empty()) { best = o; bb = b; }
        }
        printf("%s\t%s\t%s\t%s\tb=%d\trounds=%ld\tentries=%ld\tD=%ld\trules=%ld\tsteps=%ld\tlog10n=%.1f\t%.3f\t%s\n", id.c_str(), cd.c_str(),
               best.st == 1 ? "HALT" : best.st == 2 ? "NONHALT" : "UNDECIDED", best.how.empty() ? "-" : best.how.c_str(), bb, best.epochs, best.mapEntries, best.D, best.rules, best.steps, best.log10n, nowS() - t0, best.note.empty() ? "-" : best.note.c_str());
        fflush(stdout);
    };
    if (batch) { char id[64], cd[128]; while (scanf("%63s %127s", id, cd) == 2) one(id, cd); }
    else one("-", code);
    return 0;
}
