// bmx.cpp - an independent exact verifier: block-macro simulation with run-length chain steps, written from scratch (shares no code with
// bmm.cpp / bmmc.cpp / hlw / cascr / acck), no memo, no pruning, no cycle detection.  It only answers two questions exactly:
//   (1) does the machine halt, and after how many steps (HALT, exact);
//   (2) what is the full configuration after exactly T steps (stopat mode, with a tape dump in the cascr dump format).
//   usage: bmx CODE b phase maxmacro [stopat T [dumpfile]]       CODE like 1RB4RA4RB4RB3LA2LA_2LB3LA5LA0RA2LB---
//   prints one line:  RES status=S steps=N macro=M blocks=K
//   status: 1 HALT (exact steps, the halting transition is not counted), 2 stopped at exactly T steps (dump written), 0 macro budget used
//           up, 4 more than 2e6 steps inside one block, 5 head runs away over blank tape in a chain (nothing is claimed), 6 block table full
//   dump file: line 1 "state head 0 last", line 2 the tape cells as digits (blank cells at both ends trimmed, the head cell kept).
// Model: tape = two stacks of runs (block id, count); a block is b cells (b <= 16, 6 symbols => key fits a u64), the head starts at cell
// `phase` of an all-blank block.  A macro step enters the top block of the stack in front of the head from its near edge and simulates cell
// by cell until the head leaves the block (or halts).  If it leaves on the far side in the state it entered with, every identical block
// of the run is crossed the same way, so the whole run is crossed at once (steps = count * steps per block).
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <cstdint>
#include <vector>
#include <unordered_map>
#include <string>
typedef uint64_t u64; typedef unsigned __int128 u128; typedef int64_t i64;
static const int NS = 6, NQ = 2;
static int W[NQ][NS], D[NQ][NS], NX[NQ][NS];
static bool parse(const char* p) {
  if (strlen(p) != 37 || p[18] != '_') return false;
  for (int q = 0; q < NQ; q++) {
    for (int a = 0; a < NS; a++, p += 3) {
      if (p[0] == '-') { NX[q][a] = -1; W[q][a] = 0; D[q][a] = 1; }
      else { W[q][a] = p[0] - '0'; D[q][a] = p[1] == 'R' ? 1 : -1; NX[q][a] = p[2] - 'A'; }
    }
    p++;
  }
  return true;
}
static int B, PH;
struct Blk { uint8_t c[16]; };
static std::vector<Blk> blocks;
static std::unordered_map<u64, int> idof;
static u64 keyof(const Blk& k) { u64 v = 0; for (int i = 0; i < B; i++) v = v * 6 + k.c[i]; return v; }
static int intern(const Blk& k) {
  u64 v = keyof(k); auto it = idof.find(v); if (it != idof.end()) return it->second;
  int id = (int)blocks.size(); blocks.push_back(k); idof[v] = id; return id;
}
struct Res { int nid; int8_t ex; int8_t nq; uint32_t st; int8_t hq, ha; };   // ex: +1 left the block on the right, -1 on the left, 0 halted, 2 too long
static std::vector<Res> results;
static std::vector<int> tr;   // (id*2+side)*2+q -> index into results, -1 unknown
static Res lookup(int id, int side, int q) {
  size_t k = ((size_t)id * 2 + side) * 2 + q;
  if (tr.size() <= k) tr.resize((blocks.size() + 1) * 4 + 4096, -1);
  if (tr[k] >= 0) return results[tr[k]];
  Blk c = blocks[id]; int pos = side ? B - 1 : 0, s = q; uint32_t st = 0; Res r; r.ex = 2; r.nid = id; r.nq = 0; r.st = 0; r.hq = -1; r.ha = -1;
  for (;;) {
    if (pos < 0) { r.ex = -1; break; }
    if (pos >= B) { r.ex = 1; break; }
    int a = c.c[pos];
    if (NX[s][a] < 0) { r.ex = 0; r.hq = s; r.ha = a; break; }
    c.c[pos] = W[s][a]; pos += D[s][a]; s = NX[s][a]; st++;
    if (st > 2000000) { r.ex = 2; break; }
  }
  r.st = st; r.nq = s; r.nid = (r.ex == 2) ? id : intern(c);
  if (tr.size() <= k) tr.resize((blocks.size() + 1) * 4 + 4096, -1);
  results.push_back(r); tr[k] = (int)results.size() - 1; return r;
}
struct Run { int id; u64 n; };
static void push(std::vector<Run>& S, int id, u64 n) {
  if (n == 0) return;
  if (S.empty()) { if (id == 0) return; S.push_back({id, n}); return; }
  if (S.back().id == id) S.back().n += n; else S.push_back({id, n});
}
int main(int argc, char** argv) {
  if (argc < 5 || !parse(argv[1])) { puts("RES status=4 note=usage"); return 2; }
  B = atoi(argv[2]); PH = atoi(argv[3]); u64 maxmacro = strtoull(argv[4], 0, 10);
  bool stop = argc > 6 && !strcmp(argv[5], "stopat"); u128 T = 0; const char* dumpf = 0;
  if (stop) { T = strtoull(argv[6], 0, 10); if (argc > 7) dumpf = argv[7]; }
  if (B < 1 || B > 16 || PH < 0 || PH >= B) { puts("RES status=4 note=badargs"); return 2; }
  Blk z; memset(&z, 0, sizeof z); intern(z);
  int haltcell = -1; std::vector<Run> L, R; u128 steps = 0; u64 macro = 0; int q = 0, d = 0; int status = 0;
  // first block: the head starts inside it at cell PH
  {
    Blk c = z; int pos = PH, s = 0; uint32_t st = 0; int ex = 2;
    for (;;) {
      if (pos < 0) { ex = -1; break; } if (pos >= B) { ex = 1; break; }
      int a = c.c[pos]; if (NX[s][a] < 0) { ex = 0; break; }
      if (stop && (u128)st >= T) { ex = 3; break; }
      c.c[pos] = W[s][a]; pos += D[s][a]; s = NX[s][a]; st++;
      if (st > 2000000) { ex = 2; break; }
    }
    steps = st; q = s;
    if (ex == 0) { status = 1; goto done; }
    if (ex == 2) { status = 4; goto done; }
    if (ex == 3) { /* stop inside the first block */
      std::vector<uint8_t> cells(c.c, c.c + B);
      if (dumpf) { FILE* f = fopen(dumpf, "w"); int lo = 0, hi = B - 1; fprintf(f, "%d %d 0 %d\n", s, pos - lo, hi - lo); for (int i = lo; i <= hi; i++) fputc('0' + cells[i], f); fputc('\n', f); fclose(f); }
      status = 2; goto done;
    }
    int id = intern(c);
    if (ex > 0) { push(L, id, 1); d = 1; } else { push(R, id, 1); d = -1; }
  }
  while (macro < maxmacro) {
    std::vector<Run>& S = d > 0 ? R : L; std::vector<Run>& O = d > 0 ? L : R;
    int side = d > 0 ? 0 : 1; int id = 0; u64 cnt = 1; bool real = !S.empty();
    if (real) { id = S.back().id; cnt = S.back().n; }
    Res r = lookup(id, side, q);
    if (r.ex == 2) { status = 4; break; }
    macro++;
    if (stop) {
      u128 rem = T - steps;
      if (r.ex != 0 && r.st > 0 && (u128)r.st > rem) goto partial;
      if (r.ex == 0 && (u128)r.st > rem) goto partial;
    }
    if (r.ex == 0) { steps += r.st; status = 1; haltcell = r.hq * 10 + r.ha; break; }
    if (r.ex == d && r.nq == q) {   // chain: whole run crossed
      if (!real) { status = 5; break; }
      u64 k = cnt;
      if (stop && r.st > 0) { u128 m = (T - steps) / r.st; if (m < k) k = (u64)m; }
      steps += (u128)k * r.st;
      S.back().n -= k; if (S.back().n == 0) S.pop_back();
      push(O, r.nid, k);
      if (stop && steps == T) { status = 2; goto dumpnow_nocur; }
      continue;
    }
    if (real) { S.back().n -= 1; if (S.back().n == 0) S.pop_back(); }
    steps += r.st; q = r.nq;
    if (r.ex == d) { push(O, r.nid, 1); }
    else { push(S, r.nid, 1); d = -d; }
    if (stop && steps == T) { status = 2; goto dumpnow_nocur; }
    continue;
  partial: {
      // finish the last < r.st steps inside this block cell by cell
      if (real) { S.back().n -= 1; if (S.back().n == 0) S.pop_back(); }
      Blk c = blocks[id]; int pos = side ? B - 1 : 0, s = q; u128 todo = T - steps;
      for (u128 i = 0; i < todo; i++) { int a = c.c[pos]; c.c[pos] = W[s][a]; pos += D[s][a]; s = NX[s][a]; }
      steps = T; q = s;
      if (pos < 0 || pos >= B) { status = 7; break; }   // cannot happen: fewer steps than the block takes
      // dump: L bottom..top, current block, R top..bottom
      std::vector<uint8_t> tape; u64 total = 0;
      for (auto& e : L) total += (u64)e.n * B; for (auto& e : R) total += (u64)e.n * B;
      if (total > 800000000ULL) { fprintf(stderr, "tape too large\n"); status = 7; break; }
      tape.reserve(total + B);
      for (auto& e : L) for (u64 j = 0; j < e.n; j++) for (int i = 0; i < B; i++) tape.push_back(blocks[e.id].c[i]);
      u64 head = tape.size() + pos; for (int i = 0; i < B; i++) tape.push_back(c.c[i]);
      for (size_t k = R.size(); k-- > 0;) for (u64 j = 0; j < R[k].n; j++) for (int i = 0; i < B; i++) tape.push_back(blocks[R[k].id].c[i]);
      u64 lo = 0, hi = tape.size() - 1; while (lo < head && tape[lo] == 0) lo++; while (hi > head && tape[hi] == 0) hi--;
      if (dumpf) { FILE* f = fopen(dumpf, "w"); fprintf(f, "%d %llu 0 %llu\n", q, (unsigned long long)(head - lo), (unsigned long long)(hi - lo)); for (u64 i = lo; i <= hi; i++) fputc('0' + tape[i], f); fputc('\n', f); fclose(f); }
      status = 2; break;
    }
  }
  goto done;
dumpnow_nocur: {
    // stopped exactly at a block boundary: the head is between blocks; enter the next block at its edge without moving
    std::vector<Run>& S = d > 0 ? R : L; std::vector<Run>& O = d > 0 ? L : R;
    (void)O;
    int id = 0; if (!S.empty()) { id = S.back().id; S.back().n -= 1; if (S.back().n == 0) S.pop_back(); }
    Blk c = blocks[id]; int pos = d > 0 ? 0 : B - 1;
    std::vector<uint8_t> tape; u64 total = 0;
    for (auto& e : L) total += (u64)e.n * B; for (auto& e : R) total += (u64)e.n * B;
    if (total > 800000000ULL) { fprintf(stderr, "tape too large\n"); status = 7; goto done; }
    for (auto& e : L) for (u64 j = 0; j < e.n; j++) for (int i = 0; i < B; i++) tape.push_back(blocks[e.id].c[i]);
    u64 head = tape.size() + pos; for (int i = 0; i < B; i++) tape.push_back(c.c[i]);
    for (size_t k = R.size(); k-- > 0;) for (u64 j = 0; j < R[k].n; j++) for (int i = 0; i < B; i++) tape.push_back(blocks[R[k].id].c[i]);
    u64 lo = 0, hi = tape.size() - 1; while (lo < head && tape[lo] == 0) lo++; while (hi > head && tape[hi] == 0) hi--;
    if (dumpf) { FILE* f = fopen(dumpf, "w"); fprintf(f, "%d %llu 0 %llu\n", q, (unsigned long long)(head - lo), (unsigned long long)(hi - lo)); for (u64 i = lo; i <= hi; i++) fputc('0' + tape[i], f); fputc('\n', f); fclose(f); }
  }
done:
  {
    unsigned long long hi = (unsigned long long)(steps / 1000000000000000000ULL), lo = (unsigned long long)(steps % 1000000000000000000ULL);
    if (hi) printf("RES status=%d steps=%llu%018llu macro=%llu blocks=%zu halt=%d\n", status, hi, lo, (unsigned long long)macro, blocks.size(), haltcell);
    else printf("RES status=%d steps=%llu macro=%llu blocks=%zu halt=%d\n", status, lo, (unsigned long long)macro, blocks.size(), haltcell);
  }
  return 0;
}
