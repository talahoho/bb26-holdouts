// linwin.h - Lin-recurrence / run-away test on a FINITE WINDOW of tape at a blank frontier.  Used by tools/hl2.cpp and
// sweeps/bmm_sweep/src/bmm.cpp, whose tapes are not plain arrays.  C and C++.
//
// Situation: at some step t the head stands on a cell with everything beyond it (in direction s) blank, in state q; the W cells
// win[0..W-1] are the head cell (win[0], must be blank) and the W-1 cells behind it (win[k] = cell at distance k behind the head).
// lin_window() simulates the machine from that window with a WALL after the last window cell (cell W-1 is read-only territory:
// the head must never step to the left of cell W-1 of the window, i.e. behind its last cell).  While the head stays in the window the simulation is exactly the real machine, so
//   * RUNAWAY  (kind 5): reading blanks from q keeps moving in direction s for ever (state cycle): the machine runs away;
//   * TRANSLATED (kind 7): at two frontier times t_a = pre < t_b = pre + period of the window run the head is on the frontier in the same state,
//     moved `offset` > 0 cells, and the cells it can have read between (head down to `back` cells behind the start) are equal at both
//     times: a Lin recurrence.  Then from step t on the real machine repeats these `period` steps shifted by `offset` for ever.
// Neither result says the machine reaches this configuration: the caller supplies the step count t (certificate
// {"kind":"translated_window","t":t,"dir":s,"state":q,"pre":pre,"period":P,"offset":d,"window":"<digits win[0..W-1]>"}), re-checked by tools/cycler_check.py
// (the state in the certificate is the state at step t, the window run starts there; the recurrence starts `pre` steps into the window run).
// tab[(q*8+a)*3 + 0/1/2] = write, move (+1 R / -1 L), next state (<0 halt).
#ifndef LINWIN_H
#define LINWIN_H
#include <stdlib.h>
#include <string.h>
typedef struct { int kind; unsigned long long period, pre; long long offset, back; unsigned long long t_detect; int q; } LinOut;
static int lin_window(const unsigned char *win, int Wd, int q, int s, const int *tab, unsigned long long maxsteps, LinOut *o) {
  memset(o, 0, sizeof *o);
  if (Wd < 1 || win[0] != 0) return 0;
  long long cap = (long long)Wd + (long long)maxsteps + 16;
  unsigned char *b = (unsigned char *)calloc(cap, 1), *snap = (unsigned char *)malloc(cap);
  if (!b || !snap) { free(b); free(snap); return 0; }
  for (int k = 0; k < Wd; k++) b[Wd - 1 - k] = win[k];        // normalised frame: the direction of travel is +x
  long long x = Wd - 1, hi = x, p1 = 0, mnc = x; int sv = 0, q1 = 0, ev = 1, res = 0;
  unsigned long long t = 0, rec = 0, pw = 1, st1 = 0;
  for (;;) {
    if (ev) {
      ev = 0;
      { int seen = 0, qq = q, ok = 1;                           // blank chain from q
        for (;;) { if (seen >> qq & 1) break; seen |= 1 << qq; const int *e = tab + (qq * 8) * 3; if (e[2] < 0 || e[1] * s != 1) { ok = 0; break; } qq = e[2]; }
        if (ok) { o->kind = 5; o->t_detect = t; o->q = q; res = 5; break; } }   // run-away: t_detect steps after the caller's step count, in state q
      rec++;
      if (sv && q1 == q) {
        long long back = p1 - mnc, k = 0;
        for (; k <= back; k++) if (snap[p1 - k] != b[x - k]) break;
        if (k > back) { o->kind = 7; o->pre = st1; o->period = t - st1; o->offset = x - p1; o->back = back; o->t_detect = t; res = 7; break; }
      }
      if (rec == pw) { memcpy(snap, b, (size_t)x + 1); sv = 1; st1 = t; p1 = x; q1 = q; mnc = x; pw <<= 1; }
    }
    if (t >= maxsteps) break;
    const int *e = tab + (q * 8 + b[x]) * 3;
    if (e[2] < 0) break;                                        // halting cell reachable: the caller's engine will find the halt
    b[x] = (unsigned char)e[0]; x += e[1] * s; q = e[2]; t++;
    if (x < 0) break;                                           // the head left the window: inconclusive
    if (x < mnc) mnc = x;
    if (x > hi) { hi = x; ev = 1; }
  }
  free(b); free(snap); return res;
}
#endif
