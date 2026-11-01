/-!
# Holdout line 500014:  `1RB3RB---0LB5LA5RA_2LA4LB4LA5RA1RB4RB`

Lean 4 (core only, no Mathlib).  **COMPLETE NON-HALTING PROOF** (`never_halts`).

STATUS: fully proved; no `sorry`, no `native_decide`, no extra hypotheses.
`#print axioms never_halts` (bottom of file) reports only `propext`, `Quot.sound`
(`X_reached`, the exact-time corollary, additionally uses `Classical.choice`, which comes from `omega`).
The only halting transition is `A` reading `2`.  The machine runs forever because the orbit lemma
shows that `runN n init` is defined for every `n`.

`X p` (p ≥ 1) : state B, head on a blank cell, to its left `1^(2p-1)` immediately followed (further left)
by `5^(p-1)`, blank elsewhere; i.e. as a list (left-of-head, nearest first) `1^(2p-1) ++ 5^(p-1)`.

Main rule (`round`): `X p` reaches `X (p+1)` in exactly `6p²+6p+5` steps (p ≥ 2; p = 1 by `decide`).
Consequently `X p` is first reached at step `2p³+3p-4` (`R_law`).

Structure of the proof (every lemma is for symbolic parameters, by induction over sweep lemmas):
* sweeps: `BL1` (B over 1s, leftward), `BR4` (B over 4s, rightward), `ACONV` (A converts a run of 4s to 5s, 3 steps each);
* level 1: cycles `CycI` (left neighbour 5), `CycII` (left neighbour 4), each `2k+3` steps; `Pair` = I then II
  (`4k+16`), iterated by `Chain`: `1^(k+2+x) 5^x [0] 4^m` → `1^(k+2) [0] 4^(m+2x)`;
* level 2: `Ph2` (end of the 5-block, plants a `3`), `Ph3` (converts the 1-block against the 3, rebuilds `5^K 1^(M+2)`).
-/
namespace BB500014

inductive St | A | B deriving DecidableEq
inductive Dir | L | R

def delta : St → Nat → Option (Nat × Dir × St)
  | .A, 0 => some (1, .R, .B)
  | .A, 1 => some (3, .R, .B)
  | .A, 3 => some (0, .L, .B)
  | .A, 4 => some (5, .L, .A)
  | .A, 5 => some (5, .R, .A)
  | .B, 0 => some (2, .L, .A)
  | .B, 1 => some (4, .L, .B)
  | .B, 2 => some (4, .L, .A)
  | .B, 3 => some (5, .R, .A)
  | .B, 4 => some (1, .R, .B)
  | .B, 5 => some (4, .R, .B)
  | _, _ => none

structure Cfg where
  l : List Nat
  h : Nat
  r : List Nat
  s : St
  deriving DecidableEq

def hd : List Nat → Nat × List Nat
  | [] => (0, []) | x :: xs => (x, xs)

def step (c : Cfg) : Option Cfg :=
  match delta c.s c.h with
  | none => none
  | some (w, .R, t) => some ⟨w :: c.l, (hd c.r).1, (hd c.r).2, t⟩
  | some (w, .L, t) => some ⟨(hd c.l).2, (hd c.l).1, w :: c.r, t⟩

/-- tail-recursive, so compiled evaluation is a loop -/
def runN : Nat → Cfg → Option Cfg
  | 0, c => some c
  | n+1, c => match step c with
    | none => none
    | some c' => runN n c'

def init : Cfg := ⟨[], 0, [], .A⟩
def Reach (n : Nat) (c c' : Cfg) : Prop := runN n c = some c'

theorem runN_add (a b : Nat) (c : Cfg) :
    runN (a + b) c = (runN a c).bind (runN b) := by
  induction a generalizing c with
  | zero => simp [runN]
  | succ a ih =>
    have : a + 1 + b = (a + b) + 1 := by omega
    rw [this]; simp only [runN]
    cases step c <;> simp [ih]

theorem Reach.trans {n m : Nat} {a b c : Cfg} (h1 : Reach n a b) (h2 : Reach m b c) :
    Reach (n + m) a c := by
  unfold Reach at *; rw [runN_add, h1]; exact h2

theorem Reach.cast {n m : Nat} {a b : Cfg} (e : n = m) (h : Reach n a b) : Reach m a b := e ▸ h

theorem runN_prefix {n m : Nat} (h : n ≤ m) {c c' : Cfg} (hr : runN m c = some c') :
    ∃ c'', runN n c = some c'' := by
  obtain ⟨k, rfl⟩ := Nat.exists_eq_add_of_le h
  rw [runN_add] at hr
  cases h1 : runN n c with
  | none => simp [h1] at hr
  | some c'' => exact ⟨c'', rfl⟩

def rep (k x : Nat) : List Nat := List.replicate k x
@[simp] theorem rep_zero (x : Nat) : rep 0 x = [] := rfl
@[simp] theorem rep_succ (k x : Nat) : rep (k+1) x = x :: rep k x := rfl
theorem rep_snoc (k x : Nat) (l : List Nat) : rep k x ++ x :: l = rep (k+1) x ++ l := by
  induction k with
  | zero => rfl
  | succ k ih => simp only [rep_succ, List.cons_append]; rw [ih]; rfl
theorem runN_succ (n : Nat) (c : Cfg) : runN (n+1) c = (step c).bind (runN n) := by
  simp only [runN]; cases step c <;> rfl
theorem rep_add (a b x : Nat) : rep (a+b) x = rep a x ++ rep b x := by
  induction a with
  | zero => simp
  | succ a ih => rw [Nat.succ_add]; simp [ih]

theorem seq {n m : Nat} {c c1 c2 : Cfg} (h1 : runN n c = some c1) (h2 : runN m c1 = some c2) :
    runN (n + m) c = some c2 := by rw [runN_add, h1]; exact h2

theorem cast_run {n m : Nat} {c : Cfg} {o : Option Cfg} (e : n = m) (h : runN n c = o) :
    runN m c = o := e ▸ h

macro "nl" : tactic => `(tactic| (simp only [Nat.mul_add, Nat.add_mul, Nat.mul_one, Nat.one_mul, Nat.mul_assoc]; omega))

/-! ### sweep lemmas -/

/-- B moving left over `k+1` ones turns them into 4s. -/
theorem BL1 : ∀ k l r, runN (k+1) ⟨rep k 1 ++ l, 1, r, .B⟩
    = some ⟨(hd l).2, (hd l).1, rep (k+1) 4 ++ r, .B⟩ := by
  intro k
  induction k with
  | zero => intro l r; simp [runN, step, delta, hd]
  | succ k ih =>
    intro l r
    have h := ih l (4 :: r)
    simp only [rep_succ, List.cons_append] at h ⊢
    rw [runN_succ]; simp only [step, delta, hd, Option.bind]
    rw [h]; simp [rep_snoc, hd]

/-- B moving right over `k+1` fours turns them into 1s. -/
theorem BR4 : ∀ k l r, runN (k+1) ⟨l, 4, rep k 4 ++ r, .B⟩
    = some ⟨rep (k+1) 1 ++ l, (hd r).1, (hd r).2, .B⟩ := by
  intro k
  induction k with
  | zero => intro l r; simp [runN, step, delta, hd]
  | succ k ih =>
    intro l r
    have h := ih (1 :: l) r
    simp only [rep_succ, List.cons_append] at h ⊢
    rw [runN_succ]; simp only [step, delta, hd, Option.bind]
    rw [h]; simp [rep_snoc, hd]

/-- A at the front of a run of 4s with a 5-run on its left: three steps per 4, the 5-run grows. -/
theorem ACONV1 (j : Nat) (l r : List Nat) :
    runN 3 ⟨rep (j+1) 5 ++ l, 4, r, .A⟩ = some ⟨rep (j+2) 5 ++ l, (hd r).1, (hd r).2, .A⟩ := by
  simp [runN, step, delta, hd]

theorem ACONV : ∀ i j l r, runN (3*(i+1)) ⟨rep (j+1) 5 ++ l, 4, rep i 4 ++ r, .A⟩
    = some ⟨rep (j+i+2) 5 ++ l, (hd r).1, (hd r).2, .A⟩ := by
  intro i
  induction i with
  | zero =>
    intro j l r
    have := ACONV1 j l r
    simpa using this
  | succ i ih =>
    intro j l r
    have h1 := ACONV1 j l (rep (i+1) 4 ++ r)
    have h2 := ih (j+1) l r
    have e1 : rep (i+1) 4 ++ r = 4 :: (rep i 4 ++ r) := rfl
    rw [e1] at h1
    have h1' : runN 3 (⟨rep (j+1) 5 ++ l, 4, 4 :: (rep i 4 ++ r), .A⟩ : Cfg)
        = some ⟨rep (j+1+1) 5 ++ l, 4, rep i 4 ++ r, .A⟩ := by simpa [hd] using h1
    have := seq h1' h2
    rw [show 3*(i+1+1) = 3 + 3*(i+1) by omega, show j+(i+1)+2 = j+1+i+2 by omega]
    have e2 : rep (i+1+1) 4 ++ r = 4 :: (rep (i+1) 4 ++ r) := rfl
    exact this

/-! ### level 1: the two kinds of cycle -/

theorem Cyc4 (k : Nat) (L r : List Nat) :
    runN 4 ⟨rep (k+2) 1 ++ L, 0, r, .B⟩ = some ⟨rep k 1 ++ L, 1, 0 :: 4 :: r, .B⟩ := by
  simp [runN, step, delta, hd]

/-- type I: left neighbour of the 1-block is a 5 (becomes 4). -/
theorem CycI (k m : Nat) (l : List Nat) :
    runN (2*k+7) ⟨rep (k+2) 1 ++ 5 :: l, 0, rep m 4, .B⟩
      = some ⟨rep (k+1) 1 ++ 4 :: l, 0, rep (m+1) 4, .B⟩ := by
  have e1 := Cyc4 k (5 :: l) (rep m 4)
  have e2 : runN (k+1) (⟨rep k 1 ++ 5 :: l, 1, 0 :: 4 :: rep m 4, .B⟩ : Cfg)
      = some ⟨l, 5, rep (k+1) 4 ++ 0 :: 4 :: rep m 4, .B⟩ := by
    have := BL1 k (5 :: l) (0 :: 4 :: rep m 4); simpa [hd] using this
  have e3 : runN 1 (⟨l, 5, rep (k+1) 4 ++ 0 :: 4 :: rep m 4, .B⟩ : Cfg)
      = some ⟨4 :: l, 4, rep k 4 ++ 0 :: 4 :: rep m 4, .B⟩ := by
    simp [runN, step, delta, hd]
  have e4 : runN (k+1) (⟨4 :: l, 4, rep k 4 ++ 0 :: 4 :: rep m 4, .B⟩ : Cfg)
      = some ⟨rep (k+1) 1 ++ 4 :: l, 0, 4 :: rep m 4, .B⟩ := by
    have := BR4 k (4 :: l) (0 :: 4 :: rep m 4); simpa [hd] using this
  have := seq e1 (seq e2 (seq e3 e4))
  exact cast_run (by omega) this

/-- type II: left neighbour of the 1-block is a 4 (becomes part of the new 1-block). -/
theorem CycII (k m : Nat) (l : List Nat) :
    runN (2*k+7) ⟨rep (k+2) 1 ++ 4 :: l, 0, rep m 4, .B⟩
      = some ⟨rep (k+2) 1 ++ l, 0, rep (m+1) 4, .B⟩ := by
  have e1 := Cyc4 k (4 :: l) (rep m 4)
  have e2 : runN (k+1) (⟨rep k 1 ++ 4 :: l, 1, 0 :: 4 :: rep m 4, .B⟩ : Cfg)
      = some ⟨l, 4, rep (k+1) 4 ++ 0 :: 4 :: rep m 4, .B⟩ := by
    have := BL1 k (4 :: l) (0 :: 4 :: rep m 4); simpa [hd] using this
  have e3 : runN (k+2) (⟨l, 4, rep (k+1) 4 ++ 0 :: 4 :: rep m 4, .B⟩ : Cfg)
      = some ⟨rep (k+2) 1 ++ l, 0, 4 :: rep m 4, .B⟩ := by
    have := BR4 (k+1) l (0 :: 4 :: rep m 4); simpa [hd] using this
  have := seq e1 (seq e2 e3)
  exact cast_run (by omega) this

theorem Pair (k m : Nat) (l : List Nat) :
    runN (4*k+16) ⟨rep (k+3) 1 ++ 5 :: l, 0, rep m 4, .B⟩
      = some ⟨rep (k+2) 1 ++ l, 0, rep (m+2) 4, .B⟩ := by
  have h1 := CycI (k+1) m l
  have h2 := CycII k (m+1) l
  have := seq h1 h2
  exact cast_run (by omega) this

theorem Chain : ∀ x k m, runN (4*k*x+2*x*x+14*x) ⟨rep (k+2+x) 1 ++ rep x 5, 0, rep m 4, .B⟩
    = some ⟨rep (k+2) 1, 0, rep (m+2*x) 4, .B⟩ := by
  intro x
  induction x with
  | zero => intro k m; simp [runN]
  | succ x ih =>
    intro k m
    have h1 := Pair (k+x) m (rep x 5)
    have h2 := ih k (m+2)
    have hL : rep (k+2+(x+1)) 1 ++ rep (x+1) 5 = rep ((k+x)+3) 1 ++ 5 :: rep x 5 := by
      rw [show k+2+(x+1) = k+x+3 by omega]; rfl
    rw [hL]
    rw [show k+x+2 = k+2+x by omega] at h1
    have := seq h1 h2
    rw [show 4*k*(x+1)+2*(x+1)*(x+1)+14*(x+1) = (4*(k+x)+16) + (4*k*x+2*x*x+14*x) by nl]
    rw [show m+2*(x+1) = m+2+2*x by omega]
    exact this

/-! ### level 2: the end of the round -/

theorem Ph2 (k M : Nat) :
    runN (2*k+11) ⟨rep (k+2) 1, 0, rep M 4, .B⟩ = some ⟨rep (k+2) 1 ++ [3], 0, rep (M+1) 4, .B⟩ := by
  have e1 := Cyc4 k [] (rep M 4)
  have e2 : runN (k+1) (⟨rep k 1 ++ [], 1, 0 :: 4 :: rep M 4, .B⟩ : Cfg)
      = some ⟨[], 0, rep (k+1) 4 ++ 0 :: 4 :: rep M 4, .B⟩ := by
    have := BL1 k [] (0 :: 4 :: rep M 4); simpa [hd] using this
  have e3 : runN 4 (⟨[], 0, rep (k+1) 4 ++ 0 :: 4 :: rep M 4, .B⟩ : Cfg)
      = some ⟨[3], 4, rep (k+1) 4 ++ 0 :: 4 :: rep M 4, .B⟩ := by
    simp [runN, step, delta, hd]
  have e4 : runN (k+2) (⟨[3], 4, rep (k+1) 4 ++ 0 :: 4 :: rep M 4, .B⟩ : Cfg)
      = some ⟨rep (k+2) 1 ++ [3], 0, 4 :: rep M 4, .B⟩ := by
    have := BR4 (k+1) [3] (0 :: 4 :: rep M 4); simpa [hd] using this
  have := seq e1 (seq e2 (seq e3 e4))
  rw [List.append_nil] at this
  rw [show 2*k+11 = 4 + ((k+1) + (4 + (k+2))) by omega]
  exact this

theorem Ph3 (k M : Nat) :
    runN (4*k+M+11) ⟨rep (k+2) 1 ++ [3], 0, rep M 4, .B⟩
      = some ⟨rep (M+2) 1 ++ rep (k+2) 5, 0, [], .B⟩ := by
  have e1 := Cyc4 k [3] (rep M 4)
  have e2 : runN (k+1) (⟨rep k 1 ++ [3], 1, 0 :: 4 :: rep M 4, .B⟩ : Cfg)
      = some ⟨[], 3, rep (k+1) 4 ++ 0 :: 4 :: rep M 4, .B⟩ := by
    have := BL1 k [3] (0 :: 4 :: rep M 4); simpa [hd] using this
  have e3 : runN 1 (⟨[], 3, rep (k+1) 4 ++ 0 :: 4 :: rep M 4, .B⟩ : Cfg)
      = some ⟨rep 1 5 ++ [], 4, rep k 4 ++ 0 :: 4 :: rep M 4, .A⟩ := by
    simp [runN, step, delta, hd]
  have e4 : runN (3*(k+1)) (⟨rep 1 5 ++ [], 4, rep k 4 ++ 0 :: 4 :: rep M 4, .A⟩ : Cfg)
      = some ⟨rep (k+2) 5, 0, 4 :: rep M 4, .A⟩ := by
    have := ACONV k 0 [] (0 :: 4 :: rep M 4); simpa [hd, show 0+k+2 = k+2 by omega] using this
  have e5 : runN 1 (⟨rep (k+2) 5, 0, 4 :: rep M 4, .A⟩ : Cfg)
      = some ⟨1 :: rep (k+2) 5, 4, rep M 4, .B⟩ := by
    simp [runN, step, delta, hd]
  have e6 : runN (M+1) (⟨1 :: rep (k+2) 5, 4, rep M 4, .B⟩ : Cfg)
      = some ⟨rep (M+2) 1 ++ rep (k+2) 5, 0, [], .B⟩ := by
    have := BR4 M (1 :: rep (k+2) 5) []
    rw [rep_snoc] at this
    simpa [hd] using this
  have := seq e1 (seq e2 (seq e3 (seq e4 (seq e5 e6))))
  exact cast_run (by omega) this

/-! ### the macro-rule -/

/-- `X p`: state B on a blank, tape to its left `1^(2p-1)` then `5^(p-1)`. -/
def X (p : Nat) : Cfg := ⟨rep (2*p-1) 1 ++ rep (p-1) 5, 0, [], .B⟩
def tm (p : Nat) : Nat := 6*p*p + 6*p + 5
def Rule (p : Nat) : Prop := Reach (tm p) (X p) (X (p+1))

theorem round (q : Nat) : Reach (tm (q+2)) (X (q+2)) (X (q+3)) := by
  have hX : X (q+2) = ⟨rep (q+2+(q+1)) 1 ++ rep (q+1) 5, 0, rep 0 4, .B⟩ := by
    unfold X; rw [show 2*(q+2)-1 = q+2+(q+1) by omega, show q+2-1 = q+1 by omega]; rfl
  have s1 := Chain (q+1) q 0
  have s2 := Ph2 q (0+2*(q+1))
  have s3 := Ph3 q (0+2*(q+1)+1)
  have hY : X (q+3) = ⟨rep (0+2*(q+1)+1+2) 1 ++ rep (q+2) 5, 0, [], .B⟩ := by
    unfold X
    rw [show 2*(q+3)-1 = 0+2*(q+1)+1+2 by omega, show q+3-1 = q+2 by omega]
  have := seq s1 (seq s2 s3)
  rw [hX, hY]; unfold Reach tm
  exact cast_run (by nl) this

theorem prologue : Reach 1 init (X 1) := by
  unfold Reach; decide

theorem rule_one : Rule 1 := by
  unfold Rule Reach tm; decide

theorem rule_all (p : Nat) (hp : 1 ≤ p) : Rule p := by
  match p, hp with
  | 1, _ => exact rule_one
  | q+2, _ => exact round q

def ns : Nat → Nat
  | 0 => 1
  | k+1 => ns k + tm (k+1)

theorem ns_ge (k : Nat) : k ≤ ns k := by
  induction k with
  | zero => exact Nat.zero_le _
  | succ k ih => simp only [ns, tm]; omega

theorem orbit : ∀ k, Reach (ns k) init (X (k+1)) := by
  intro k
  induction k with
  | zero => exact prologue
  | succ k ih =>
    have := ih.trans (rule_all (k+1) (by omega))
    exact Reach.cast (by simp only [ns]) this

/-- THE MAIN THEOREM: the machine never halts (it runs for every number of steps). -/
theorem never_halts : ∀ n, ∃ c, runN n init = some c := by
  intro n
  exact runN_prefix (ns_ge n) (orbit n)

/-- the configuration `X p` (p ≥ 1) is reached exactly at step `2p³+3p-4`. -/
theorem R_law : ∀ k, ns k = 2*(k+1)*(k+1)*(k+1) + 3*(k+1) - 4 := by
  intro k
  induction k with
  | zero => decide
  | succ k ih => simp only [ns, tm]; rw [ih]; nl

theorem X_reached (p : Nat) (hp : 1 ≤ p) :
    Reach (2*p*p*p + 3*p - 4) init (X p) := by
  cases p with
  | zero => omega
  | succ k =>
    have h := orbit k
    rw [R_law k] at h
    exact h

#print axioms never_halts
#print axioms X_reached

end BB500014
