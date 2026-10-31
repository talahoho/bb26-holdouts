// Stage 1 profiling simulator for BB(2,6).
// usage: prof "<machine>" maxsteps outdir [maxev]
// Writes outdir/summary.json, outdir/ext_L.txt, outdir/ext_R.txt ("pos step" per edge extension, capped at maxev
// per side, default 2000000), outdir/snaps.jsonl (tape snapshots at geometrically spaced extension events).
// Step counts = transitions executed.  A halt is reported when the halting cell is about to be executed.
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <time.h>
typedef long long ll;
static int W[2][6], D[2][6], T[2][6], H[2][6];
static unsigned char *tp;
static const ll SZ = 1LL << 28;

static void rle(FILE *f, ll mn, ll mx) {
  // run-length string "sym*count sym*count ..." of cells mn..mx; if more than 600 runs keep 300 + ... + 300
  ll n = 0; ll i = mn;
  // first pass: count runs
  ll runs = 0; for (ll j = mn; j <= mx; j++) if (j == mn || tp[j] != tp[j - 1]) runs++;
  ll idx = 0; int printed_dots = 0;
  fputc('"', f);
  while (i <= mx) {
    ll j = i; while (j + 1 <= mx && tp[j + 1] == tp[i]) j++;
    if (runs <= 600 || idx < 300 || idx >= runs - 300) fprintf(f, "%s%d*%lld", (idx ? " " : ""), tp[i], j - i + 1);
    else if (!printed_dots) { fprintf(f, " ..."); printed_dots = 1; }
    idx++; i = j + 1; n++;
  }
  fputc('"', f); (void)n;
}

static unsigned long long fnv(ll mn, ll mx) {
  unsigned long long h = 1469598103934665603ULL;
  for (ll i = mn; i <= mx; i++) { h ^= tp[i]; h *= 1099511628211ULL; }
  return h;
}

int main(int argc, char **argv) {
  if (argc < 4) { fprintf(stderr, "usage: prof machine maxsteps outdir [maxev]\n"); return 2; }
  const char *p = argv[1]; ll N = (ll)atof(argv[2]); const char *od = argv[3];
  ll maxev = argc > 4 ? (ll)atof(argv[4]) : 2000000;
  for (int s = 0; s < 2; s++) {
    for (int v = 0; v < 6; v++) {
      if (p[0] == '-') { H[s][v] = 1; W[s][v] = 0; D[s][v] = 0; T[s][v] = 0; }
      else { H[s][v] = 0; W[s][v] = p[0] - '0'; D[s][v] = p[1] == 'R' ? 1 : -1; T[s][v] = p[2] - 'A'; }
      p += 3;
    }
    if (*p == '_') p++;
  }
  tp = calloc(2 * SZ, 1);
  if (!tp) { fprintf(stderr, "alloc failed\n"); return 2; }
  char path[1024];
  snprintf(path, sizeof path, "%s/ext_L.txt", od); FILE *fl = fopen(path, "w");
  snprintf(path, sizeof path, "%s/ext_R.txt", od); FILE *fr = fopen(path, "w");
  snprintf(path, sizeof path, "%s/snaps.jsonl", od); FILE *fs = fopen(path, "w");
  snprintf(path, sizeof path, "%s/summary.json", od); FILE *fj = fopen(path, "w");
  if (!fl || !fr || !fs || !fj) { fprintf(stderr, "cannot open outputs in %s\n", od); return 2; }

  ll pos = SZ, mn = SZ, mx = SZ, nz = 0, t = 0; int st = 0;
  ll nL = 0, nR = 0, nextL = 1, nextR = 1;
  ll us[2][6]; memset(us, 0, sizeof us);
  // stops: powers of two from 1024, the check steps 1e4 1e5 1e6, and N
  ll checks[3] = {10000, 100000, 1000000};
  ll cp[128]; int ncp = 0;
  struct { ll t; int st; ll pos, mn, mx, nz, nL, nR; } cps[128];
  struct { ll t; int st; ll pos, mn, mx, nz; unsigned long long h; } chk[3]; int nchk = 0;
  ll nextcp = 1024; int halted = 0, overflow = 0;
  struct timespec t0, t1; clock_gettime(CLOCK_MONOTONIC, &t0);
  ll stop;
  while (t < N && !halted && !overflow) {
    stop = nextcp; if (stop > N) stop = N;
    for (int i = 0; i < 3; i++) if (checks[i] > t && checks[i] < stop) stop = checks[i];
    while (t < stop) {
      int v = tp[pos];
      if (H[st][v]) { halted = 1; break; }
      us[st][v]++;
      int w = W[st][v];
      tp[pos] = w;
      nz += (w != 0) - (v != 0);
      pos += D[st][v]; st = T[st][v]; t++;
      if (pos < mn) {
        mn = pos; nL++;
        if (nL <= maxev) fprintf(fl, "%lld %lld\n", mn - SZ, t);
        if (nL == nextL) {
          fprintf(fs, "{\"side\":\"L\",\"n\":%lld,\"t\":%lld,\"head\":%lld,\"state\":\"%c\",\"rle\":", nL, t, pos - SZ, 'A' + st);
          rle(fs, mn, mx); fprintf(fs, "}\n");
          nextL = nextL < 8 ? nextL + 1 : nextL + nextL / 2 + 1;
        }
        if (pos < 16) { overflow = 1; break; }
      } else if (pos > mx) {
        mx = pos; nR++;
        if (nR <= maxev) fprintf(fr, "%lld %lld\n", mx - SZ, t);
        if (nR == nextR) {
          fprintf(fs, "{\"side\":\"R\",\"n\":%lld,\"t\":%lld,\"head\":%lld,\"state\":\"%c\",\"rle\":", nR, t, pos - SZ, 'A' + st);
          rle(fs, mn, mx); fprintf(fs, "}\n");
          nextR = nextR < 8 ? nextR + 1 : nextR + nextR / 2 + 1;
        }
        if (pos > 2 * SZ - 16) { overflow = 1; break; }
      }
    }
    if (halted || overflow) break;
    if (t == nextcp) {
      cps[ncp].t = t; cps[ncp].st = st; cps[ncp].pos = pos - SZ; cps[ncp].mn = mn - SZ; cps[ncp].mx = mx - SZ;
      cps[ncp].nz = nz; cps[ncp].nL = nL; cps[ncp].nR = nR; ncp++; nextcp *= 2;
    }
    for (int i = 0; i < 3; i++) if (t == checks[i]) {
      chk[nchk].t = t; chk[nchk].st = st; chk[nchk].pos = pos - SZ; chk[nchk].mn = mn - SZ; chk[nchk].mx = mx - SZ;
      chk[nchk].nz = nz; chk[nchk].h = fnv(mn, mx); nchk++;
    }
  }
  clock_gettime(CLOCK_MONOTONIC, &t1);
  double secs = (t1.tv_sec - t0.tv_sec) + 1e-9 * (t1.tv_nsec - t0.tv_nsec);
  fclose(fl); fclose(fr);
  // final snapshot
  fprintf(fs, "{\"side\":\"F\",\"n\":0,\"t\":%lld,\"head\":%lld,\"state\":\"%c\",\"rle\":", t, pos - SZ, 'A' + st);
  rle(fs, mn, mx); fprintf(fs, "}\n"); fclose(fs);

  fprintf(fj, "{\n\"machine\":\"%s\",\"budget\":%lld,\"steps\":%lld,\"halted\":%s,\"overflow\":%s,\n", argv[1], N, t, halted ? "true" : "false", overflow ? "true" : "false");
  if (halted) fprintf(fj, "\"halt\":{\"steps\":%lld,\"state\":\"%c\",\"symbol\":%d,\"head\":%lld},\n", t, 'A' + st, tp[pos], pos - SZ);
  fprintf(fj, "\"state\":\"%c\",\"head\":%lld,\"mn\":%lld,\"mx\":%lld,\"nz\":%lld,\"nL\":%lld,\"nR\":%lld,\"evcap\":%lld,\"hash\":\"%016llx\",\"secs\":%.3f,\n",
          'A' + st, pos - SZ, mn - SZ, mx - SZ, nz, nL, nR, maxev, fnv(mn, mx), secs);
  fprintf(fj, "\"usage\":[");
  for (int s = 0; s < 2; s++) { fprintf(fj, "%s[", s ? "," : ""); for (int v = 0; v < 6; v++) fprintf(fj, "%s%lld", v ? "," : "", us[s][v]); fprintf(fj, "]"); }
  fprintf(fj, "],\n\"checkpoints\":[");
  for (int i = 0; i < ncp; i++)
    fprintf(fj, "%s{\"t\":%lld,\"state\":\"%c\",\"head\":%lld,\"mn\":%lld,\"mx\":%lld,\"nz\":%lld,\"nL\":%lld,\"nR\":%lld}", i ? "," : "", cps[i].t, 'A' + cps[i].st, cps[i].pos, cps[i].mn, cps[i].mx, cps[i].nz, cps[i].nL, cps[i].nR);
  fprintf(fj, "],\n\"checks\":[");
  for (int i = 0; i < nchk; i++)
    fprintf(fj, "%s{\"t\":%lld,\"state\":\"%c\",\"head\":%lld,\"mn\":%lld,\"mx\":%lld,\"nz\":%lld,\"hash\":\"%016llx\"}", i ? "," : "", chk[i].t, 'A' + chk[i].st, chk[i].pos, chk[i].mn, chk[i].mx, chk[i].nz, chk[i].h);
  fprintf(fj, "]\n}\n"); fclose(fj);
  return 0;
}
