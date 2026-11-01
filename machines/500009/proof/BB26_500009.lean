/-!
# Holdout line 500009:  `1RB3RA4LB1LA5LB0RA_2LA5LA---5LA3RB1RB`

Lean 4 (core only, no Mathlib).  **COMPLETE NON-HALTING PROOF** (`never_halts`).

STATUS: fully proved: no unproved placeholders, no `native_decide`, no extra hypotheses.
`#print axioms never_halts` (bottom of file) reports only the standard axioms `propext`, `Quot.sound`.

Structure of the proof (all lemmas are proved for symbolic parameters):
* sweep lemmas `AR1`, `AL`, `BR5`, `BAL` (a head running over a block of 1s / 3s / 5s);
* level 1 (`Al`,`Be`,`Be1`): `Be_Al`, `Al_Be`, `Al_exit`, iterated by `chain1`
  (6j²+18j+7 steps);
* level 2 (`X`,`D0`): `Be1_D0`, `D0_X`, `X_step` iterated by `chain2`;
  the two ends of the level-2 loop are `exit_odd` and `exit_even`, followed by `final_sweep`;
* one macro round each: `alpha` : `E (m+2)` → `Be 0 (3m+5) (m+2)` in 8m²+50m+74 steps,
  `beta` : `Be 0 (3m+2) (m+1)` → `E (m+2)` in 8m²+42m+50 steps;
* `rule_ge2` : `E m` reaches `E (m+1)` in exactly `16m²+44m+22` steps (m ≥ 2); `rule_one` : m = 1
  (by `decide`); `prologue` : `init` reaches `E 1` in 22 steps;
* `never_halts : ∀ n, ∃ c, runN n init = some c`.

`E m` : state A, head on a blank cell, to its right `1^(3m-1) 2 5^m`, blank elsewhere.
-/
namespace BB500009

inductive St | A | B deriving DecidableEq
inductive Dir | L | R

def delta : St → Nat → Option (Nat × Dir × St)
  | .A, 0 => some (1, .R, .B) | .A, 1 => some (3, .R, .A) | .A, 2 => some (4, .L, .B)
  | .A, 3 => some (1, .L, .A) | .A, 4 => some (5, .L, .B) | .A, 5 => some (0, .R, .A)
  | .B, 0 => some (2, .L, .A) | .B, 1 => some (5, .L, .A) | .B, 2 => none
  | .B, 3 => some (5, .L, .A) | .B, 4 => some (3, .R, .B) | .B, 5 => some (1, .R, .B)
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

theorem AR1 : ∀ k l r, runN (k+1) ⟨l, 1, rep k 1 ++ r, .A⟩
    = some ⟨rep (k+1) 3 ++ l, (hd r).1, (hd r).2, .A⟩ := by
  intro k
  induction k with
  | zero => intro l r; simp [runN, step, delta, hd]
  | succ k ih =>
    intro l r
    have h := ih (3 :: l) r
    simp only [rep_succ, List.cons_append] at h ⊢
    rw [runN_succ]; simp only [step, delta, hd, Option.bind]
    rw [h]; simp [rep_snoc, hd]

theorem AL : ∀ k l r, runN (k+1) ⟨rep k 3 ++ l, 3, r, .A⟩
    = some ⟨(hd l).2, (hd l).1, rep (k+1) 1 ++ r, .A⟩ := by
  intro k
  induction k with
  | zero => intro l r; simp [runN, step, delta, hd]
  | succ k ih =>
    intro l r
    have h := ih l (1 :: r)
    simp only [rep_succ, List.cons_append] at h ⊢
    rw [runN_succ]; simp only [step, delta, hd, Option.bind]
    rw [h]; simp [rep_snoc, hd]

theorem BR5 : ∀ k l r, runN (k+1) ⟨l, 5, rep k 5 ++ r, .B⟩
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

theorem BAL : ∀ k l r, runN (k+1) ⟨rep k 3 ++ l, 3, r, .B⟩
    = some ⟨(hd l).2, (hd l).1, rep k 1 ++ 5 :: r, .A⟩ := by
  intro k l r
  cases k with
  | zero => simp [runN, step, delta, hd]
  | succ k =>
    have h := AL k l (5 :: r)
    simp only [rep_succ, List.cons_append] at h ⊢
    rw [runN_succ]; simp only [step, delta, hd, Option.bind]
    rw [h]; simp [rep_snoc, hd]

theorem seq {n m : Nat} {c c1 c2 : Cfg} (h1 : runN n c = some c1) (h2 : runN m c1 = some c2) :
    runN (n + m) c = some c2 := by rw [runN_add, h1]; exact h2

theorem cast_run {n m : Nat} {c : Cfg} {o : Option Cfg} (e : n = m) (h : runN n c = o) :
    runN m c = o := e ▸ h

macro "nl" : tactic => `(tactic| (simp only [Nat.mul_add, Nat.add_mul, Nat.mul_one, Nat.one_mul, Nat.mul_assoc]; omega))

/-- level-1 configurations: tape `3^a 1 [B1] 1^n (2 | 5 4) 5^c` -/
def Al (a n c : Nat) : Cfg := ⟨1 :: rep a 3, 1, rep n 1 ++ 2 :: rep c 5, .B⟩
def Be (a n c : Nat) : Cfg := ⟨1 :: rep a 3, 1, rep n 1 ++ 5 :: 4 :: rep c 5, .B⟩
def Be1 (a c : Nat) : Cfg := ⟨1 :: rep a 3, 5, 4 :: rep c 5, .B⟩

theorem Be_Al (a n c : Nat) : runN (2*n+9) (Be a (n+1) c) = some (Al (a+1) n (c+1)) := by
  have e1 : runN 3 (Be a (n+1) c) = some ⟨0 :: 3 :: rep a 3, 1, rep n 1 ++ 5 :: 4 :: rep c 5, .A⟩ := by
    simp [runN, step, delta, hd, Be]
  have e2 : runN (n+1) (⟨0 :: 3 :: rep a 3, 1, rep n 1 ++ 5 :: 4 :: rep c 5, .A⟩ : Cfg)
      = some ⟨rep (n+1) 3 ++ 0 :: 3 :: rep a 3, 5, 4 :: rep c 5, .A⟩ := by
    have := AR1 n (0 :: 3 :: rep a 3) (5 :: 4 :: rep c 5); simpa [hd] using this
  have e3 : runN 3 (⟨rep (n+1) 3 ++ 0 :: 3 :: rep a 3, 5, 4 :: rep c 5, .A⟩ : Cfg)
      = some ⟨rep n 3 ++ 0 :: 3 :: rep a 3, 3, 2 :: 5 :: rep c 5, .A⟩ := by
    simp [runN, step, delta, hd]
  have e4 : runN (n+1) (⟨rep n 3 ++ 0 :: 3 :: rep a 3, 3, 2 :: 5 :: rep c 5, .A⟩ : Cfg)
      = some ⟨3 :: rep a 3, 0, rep (n+1) 1 ++ 2 :: 5 :: rep c 5, .A⟩ := by
    have := AL n (0 :: 3 :: rep a 3) (2 :: 5 :: rep c 5); simpa [hd] using this
  have e5 : runN 1 (⟨3 :: rep a 3, 0, rep (n+1) 1 ++ 2 :: 5 :: rep c 5, .A⟩ : Cfg) = some (Al (a+1) n (c+1)) := by
    simp [runN, step, delta, hd, Al]
  have := seq e1 (seq e2 (seq e3 (seq e4 e5)))
  rw [show 2*n+9 = 3 + ((n+1) + (3 + ((n+1) + 1))) by omega]; exact this

theorem Al_Be (a n c : Nat) : runN (2*n+9) (Al a (n+2) c) = some (Be (a+1) n c) := by
  have e1 : runN 3 (Al a (n+2) c) = some ⟨0 :: 3 :: rep a 3, 1, rep (n+1) 1 ++ 2 :: rep c 5, .A⟩ := by
    simp [runN, step, delta, hd, Al]
  have e2 : runN (n+2) (⟨0 :: 3 :: rep a 3, 1, rep (n+1) 1 ++ 2 :: rep c 5, .A⟩ : Cfg)
      = some ⟨rep (n+2) 3 ++ 0 :: 3 :: rep a 3, 2, rep c 5, .A⟩ := by
    have := AR1 (n+1) (0 :: 3 :: rep a 3) (2 :: rep c 5); simpa [hd] using this
  have e3 : runN 1 (⟨rep (n+2) 3 ++ 0 :: 3 :: rep a 3, 2, rep c 5, .A⟩ : Cfg)
      = some ⟨rep (n+1) 3 ++ 0 :: 3 :: rep a 3, 3, 4 :: rep c 5, .B⟩ := by
    simp [runN, step, delta, hd]
  have e4 : runN (n+2) (⟨rep (n+1) 3 ++ 0 :: 3 :: rep a 3, 3, 4 :: rep c 5, .B⟩ : Cfg)
      = some ⟨3 :: rep a 3, 0, rep (n+1) 1 ++ 5 :: 4 :: rep c 5, .A⟩ := by
    have := BAL (n+1) (0 :: 3 :: rep a 3) (4 :: rep c 5); simpa [hd] using this
  have e5 : runN 1 (⟨3 :: rep a 3, 0, rep (n+1) 1 ++ 5 :: 4 :: rep c 5, .A⟩ : Cfg) = some (Be (a+1) n c) := by
    simp [runN, step, delta, hd, Be]
  have := seq e1 (seq e2 (seq e3 (seq e4 e5)))
  rw [show 2*n+9 = 3 + ((n+2) + (1 + ((n+2) + 1))) by omega]; exact this

theorem Al_exit (a c : Nat) : runN 7 (Al a 1 c) = some (Be1 (a+1) c) := by
  simp [runN, step, delta, hd, Al, Be1]

theorem chain1 : ∀ j a c, runN (6*j*j+18*j+7) (Al a (3*j+1) c) = some (Be1 (a+2*j+1) (c+j)) := by
  intro j
  induction j with
  | zero => intro a c; simpa using Al_exit a c
  | succ j ih =>
    intro a c
    have h1 := Al_Be a (3*j+2) c
    have h2 := Be_Al (a+1) (3*j+1) c
    have h3 := ih (a+1+1) (c+1)
    have := seq (seq h1 h2) h3
    rw [show 6*(j+1)*(j+1)+18*(j+1)+7 = (2*(3*j+2)+9 + (2*(3*j+1)+9)) + (6*j*j+18*j+7) by nl]
    rw [show 3*(j+1)+1 = 3*j+2+2 by omega, show a+2*(j+1)+1 = a+1+1+2*j+1 by omega,
        show c+(j+1) = c+1+j by omega]
    exact this

/-- level-2 configurations -/
def ctx (a : Nat) : List Nat := 3 :: 1 :: 1 :: rep a 3
def X (a p q j : Nat) : Cfg := ⟨rep q 3 ++ rep p 1 ++ ctx a, 0, rep j 5, .B⟩
def D0 (a k : Nat) : Cfg := ⟨rep k 1 ++ ctx a, 1, [2], .A⟩

theorem Be1_D0 (a k : Nat) : runN (k+4) (Be1 a (k+1)) = some (D0 a k) := by
  have e1 : runN 2 (Be1 a (k+1)) = some ⟨ctx a, 5, rep k 5, .B⟩ := by
    simp [runN, step, delta, hd, Be1, ctx]
  have e2 : runN (k+1) (⟨ctx a, 5, rep k 5, .B⟩ : Cfg) = some ⟨rep (k+1) 1 ++ ctx a, 0, [], .B⟩ := by
    have := BR5 k (ctx a) []; simpa [hd] using this
  have e3 : runN 1 (⟨rep (k+1) 1 ++ ctx a, 0, [], .B⟩ : Cfg) = some (D0 a k) := by
    simp [runN, step, delta, hd, D0]
  have := seq e1 (seq e2 e3)
  rw [show k+4 = 2 + ((k+1) + 1) by omega]; exact this

theorem D0_X (a p : Nat) : runN 6 (D0 a (p+1)) = some (X a p 1 1) := by
  simp [runN, step, delta, hd, D0, X, ctx]

theorem X_step (a p q j : Nat) : runN (4*q+11) (X a (p+2) (q+1) j) = some (X a p (q+2) (j+1)) := by
  have e1 : runN 1 (X a (p+2) (q+1) j) = some ⟨rep q 3 ++ rep (p+2) 1 ++ ctx a, 3, 2 :: rep j 5, .A⟩ := by
    simp [runN, step, delta, hd, X]
  have e2 : runN (q+1) (⟨rep q 3 ++ rep (p+2) 1 ++ ctx a, 3, 2 :: rep j 5, .A⟩ : Cfg)
      = some ⟨rep (p+1) 1 ++ ctx a, 1, rep (q+1) 1 ++ 2 :: rep j 5, .A⟩ := by
    have := AL q (rep (p+2) 1 ++ ctx a) (2 :: rep j 5); simpa [hd] using this
  have e3 : runN (q+2) (⟨rep (p+1) 1 ++ ctx a, 1, rep (q+1) 1 ++ 2 :: rep j 5, .A⟩ : Cfg)
      = some ⟨rep (q+2) 3 ++ rep (p+1) 1 ++ ctx a, 2, rep j 5, .A⟩ := by
    have := AR1 (q+1) (rep (p+1) 1 ++ ctx a) (2 :: rep j 5); simpa [hd] using this
  have e4 : runN 1 (⟨rep (q+2) 3 ++ rep (p+1) 1 ++ ctx a, 2, rep j 5, .A⟩ : Cfg)
      = some ⟨rep (q+1) 3 ++ rep (p+1) 1 ++ ctx a, 3, 4 :: rep j 5, .B⟩ := by
    simp [runN, step, delta, hd]
  have e5 : runN (q+2) (⟨rep (q+1) 3 ++ rep (p+1) 1 ++ ctx a, 3, 4 :: rep j 5, .B⟩ : Cfg)
      = some ⟨rep p 1 ++ ctx a, 1, rep (q+1) 1 ++ 5 :: 4 :: rep j 5, .A⟩ := by
    have := BAL (q+1) (rep (p+1) 1 ++ ctx a) (4 :: rep j 5); simpa [hd] using this
  have e6 : runN (q+2) (⟨rep p 1 ++ ctx a, 1, rep (q+1) 1 ++ 5 :: 4 :: rep j 5, .A⟩ : Cfg)
      = some ⟨rep (q+2) 3 ++ rep p 1 ++ ctx a, 5, 4 :: rep j 5, .A⟩ := by
    have := AR1 (q+1) (rep p 1 ++ ctx a) (5 :: 4 :: rep j 5); simpa [hd] using this
  have e7 : runN 2 (⟨rep (q+2) 3 ++ rep p 1 ++ ctx a, 5, 4 :: rep j 5, .A⟩ : Cfg)
      = some (X a p (q+2) (j+1)) := by
    simp [runN, step, delta, hd, X]
  have := seq e1 (seq e2 (seq e3 (seq e4 (seq e5 (seq e6 e7)))))
  rw [show 4*q+11 = 1 + ((q+1) + ((q+2) + (1 + ((q+2) + ((q+2) + 2))))) by omega]; exact this

theorem chain2 : ∀ t p0 a q j, runN (4*q*t+2*t*t+9*t) (X a (2*t+p0) (q+1) j) = some (X a p0 (q+1+t) (j+t)) := by
  intro t
  induction t with
  | zero => intro p0 a q j; simp [runN]
  | succ t ih =>
    intro p0 a q j
    have h1 := X_step a (2*t+p0) q j
    have h2 := ih p0 a (q+1) (j+1)
    have := seq h1 h2
    rw [show 2*(t+1)+p0 = 2*t+p0+2 by omega, show q+1+(t+1) = q+1+1+t by omega,
        show j+(t+1) = j+1+t by omega,
        show 4*q*(t+1)+2*(t+1)*(t+1)+9*(t+1) = (4*q+11) + (4*(q+1)*t+2*t*t+9*t) by nl]
    exact this

theorem exit_odd (a q j : Nat) :
    runN (7*q+a+27) (X a 1 (q+1) j) = some (Be 0 (q+a+2) (j+1)) := by
  have e1 : runN 1 (X a 1 (q+1) j) = some ⟨rep q 3 ++ 1 :: ctx a, 3, 2 :: rep j 5, .A⟩ := by
    simp [runN, step, delta, hd, X]
  have e2 : runN (q+1) (⟨rep q 3 ++ 1 :: ctx a, 3, 2 :: rep j 5, .A⟩ : Cfg)
      = some ⟨ctx a, 1, rep (q+1) 1 ++ 2 :: rep j 5, .A⟩ := by
    have := AL q (1 :: ctx a) (2 :: rep j 5); simpa [hd] using this
  have e3 : runN (q+2) (⟨ctx a, 1, rep (q+1) 1 ++ 2 :: rep j 5, .A⟩ : Cfg)
      = some ⟨rep (q+2) 3 ++ ctx a, 2, rep j 5, .A⟩ := by
    have := AR1 (q+1) (ctx a) (2 :: rep j 5); simpa [hd] using this
  have e4 : runN 1 (⟨rep (q+2) 3 ++ ctx a, 2, rep j 5, .A⟩ : Cfg)
      = some ⟨rep (q+2) 3 ++ 1 :: 1 :: rep a 3, 3, 4 :: rep j 5, .B⟩ := by
    simp [runN, step, delta, hd, ctx, rep_snoc]
  have e5 : runN (q+3) (⟨rep (q+2) 3 ++ 1 :: 1 :: rep a 3, 3, 4 :: rep j 5, .B⟩ : Cfg)
      = some ⟨1 :: rep a 3, 1, rep (q+2) 1 ++ 5 :: 4 :: rep j 5, .A⟩ := by
    have := BAL (q+2) (1 :: 1 :: rep a 3) (4 :: rep j 5); simpa [hd] using this
  have e6 : runN (q+3) (⟨1 :: rep a 3, 1, rep (q+2) 1 ++ 5 :: 4 :: rep j 5, .A⟩ : Cfg)
      = some ⟨rep (q+3) 3 ++ 1 :: rep a 3, 5, 4 :: rep j 5, .A⟩ := by
    have := AR1 (q+2) (1 :: rep a 3) (5 :: 4 :: rep j 5); simpa [hd] using this
  have e7 : runN 3 (⟨rep (q+3) 3 ++ 1 :: rep a 3, 5, 4 :: rep j 5, .A⟩ : Cfg)
      = some ⟨rep (q+2) 3 ++ 1 :: rep a 3, 3, 2 :: rep (j+1) 5, .A⟩ := by
    simp [runN, step, delta, hd]
  have e8 : runN (q+3) (⟨rep (q+2) 3 ++ 1 :: rep a 3, 3, 2 :: rep (j+1) 5, .A⟩ : Cfg)
      = some ⟨rep a 3, 1, rep (q+3) 1 ++ 2 :: rep (j+1) 5, .A⟩ := by
    have := AL (q+2) (1 :: rep a 3) (2 :: rep (j+1) 5); simpa [hd] using this
  have e9 : runN (q+4) (⟨rep a 3, 1, rep (q+3) 1 ++ 2 :: rep (j+1) 5, .A⟩ : Cfg)
      = some ⟨rep (q+4) 3 ++ rep a 3, 2, rep (j+1) 5, .A⟩ := by
    have := AR1 (q+3) (rep a 3) (2 :: rep (j+1) 5); simpa [hd] using this
  have e10 : runN 1 (⟨rep (q+4) 3 ++ rep a 3, 2, rep (j+1) 5, .A⟩ : Cfg)
      = some ⟨rep (q+a+3) 3, 3, 4 :: rep (j+1) 5, .B⟩ := by
    simp [runN, step, delta, hd]
    exact (rep_add q a 3).symm
  have e11 : runN (q+a+4) (⟨rep (q+a+3) 3, 3, 4 :: rep (j+1) 5, .B⟩ : Cfg)
      = some ⟨[], 0, rep (q+a+3) 1 ++ 5 :: 4 :: rep (j+1) 5, .A⟩ := by
    have := BAL (q+a+3) [] (4 :: rep (j+1) 5); simpa [hd] using this
  have e12 : runN 1 (⟨[], 0, rep (q+a+3) 1 ++ 5 :: 4 :: rep (j+1) 5, .A⟩ : Cfg)
      = some (Be 0 (q+a+2) (j+1)) := by
    simp [runN, step, delta, hd, Be]
  have := seq e1 (seq e2 (seq e3 (seq e4 (seq e5 (seq e6 (seq e7 (seq e8 (seq e9 (seq e10 (seq e11 e12))))))))))
  exact cast_run (by omega) this

theorem exit_even (a q j : Nat) :
    runN (4*q+15) (X a 0 (q+1) j) = some ⟨rep (q+a+3) 3, 0, rep (j+1) 5, .B⟩ := by
  have e1 : runN 1 (X a 0 (q+1) j) = some ⟨rep (q+1) 3 ++ 1 :: 1 :: rep a 3, 3, 2 :: rep j 5, .A⟩ := by
    simp [runN, step, delta, hd, X, ctx, rep_snoc]
  have e2 : runN (q+2) (⟨rep (q+1) 3 ++ 1 :: 1 :: rep a 3, 3, 2 :: rep j 5, .A⟩ : Cfg)
      = some ⟨1 :: rep a 3, 1, rep (q+2) 1 ++ 2 :: rep j 5, .A⟩ := by
    have := AL (q+1) (1 :: 1 :: rep a 3) (2 :: rep j 5); simpa [hd] using this
  have e3 : runN (q+3) (⟨1 :: rep a 3, 1, rep (q+2) 1 ++ 2 :: rep j 5, .A⟩ : Cfg)
      = some ⟨rep (q+3) 3 ++ 1 :: rep a 3, 2, rep j 5, .A⟩ := by
    have := AR1 (q+2) (1 :: rep a 3) (2 :: rep j 5); simpa [hd] using this
  have e4 : runN 1 (⟨rep (q+3) 3 ++ 1 :: rep a 3, 2, rep j 5, .A⟩ : Cfg)
      = some ⟨rep (q+2) 3 ++ 1 :: rep a 3, 3, 4 :: rep j 5, .B⟩ := by
    simp [runN, step, delta, hd]
  have e5 : runN (q+3) (⟨rep (q+2) 3 ++ 1 :: rep a 3, 3, 4 :: rep j 5, .B⟩ : Cfg)
      = some ⟨rep a 3, 1, rep (q+2) 1 ++ 5 :: 4 :: rep j 5, .A⟩ := by
    have := BAL (q+2) (1 :: rep a 3) (4 :: rep j 5); simpa [hd] using this
  have e6 : runN (q+3) (⟨rep a 3, 1, rep (q+2) 1 ++ 5 :: 4 :: rep j 5, .A⟩ : Cfg)
      = some ⟨rep (q+3) 3 ++ rep a 3, 5, 4 :: rep j 5, .A⟩ := by
    have := AR1 (q+2) (rep a 3) (5 :: 4 :: rep j 5); simpa [hd] using this
  have e7 : runN 2 (⟨rep (q+3) 3 ++ rep a 3, 5, 4 :: rep j 5, .A⟩ : Cfg)
      = some ⟨rep (q+a+3) 3, 0, rep (j+1) 5, .B⟩ := by
    simp [runN, step, delta, hd]
    exact (rep_add q a 3).symm
  have := seq e1 (seq e2 (seq e3 (seq e4 (seq e5 (seq e6 e7)))))
  exact cast_run (by omega) this

theorem final_sweep (n c : Nat) :
    runN (n+2) (⟨rep (n+1) 3, 0, rep c 5, .B⟩ : Cfg) = some ⟨[], 0, rep (n+1) 1 ++ 2 :: rep c 5, .A⟩ := by
  have e1 : runN 1 (⟨rep (n+1) 3, 0, rep c 5, .B⟩ : Cfg) = some ⟨rep n 3, 3, 2 :: rep c 5, .A⟩ := by
    simp [runN, step, delta, hd]
  have e2 : runN (n+1) (⟨rep n 3, 3, 2 :: rep c 5, .A⟩ : Cfg)
      = some ⟨[], 0, rep (n+1) 1 ++ 2 :: rep c 5, .A⟩ := by
    have := AL n [] (2 :: rep c 5); simpa [hd] using this
  have := seq e1 e2
  rw [show n+2 = 1 + (n+1) by omega]; exact this

def E (m : Nat) : Cfg := ⟨[], 0, rep (3*m-1) 1 ++ 2 :: rep m 5, .A⟩
def tm (m : Nat) : Nat := 16*m*m + 44*m + 22
def Rule (m : Nat) : Prop := Reach (tm m) (E m) (E (m+1))

theorem E_step (m : Nat) : runN 1 (E (m+2)) = some (Al 0 (3*m+4) (m+2)) := by
  have h : 3*(m+2)-1 = (3*m+4)+1 := by omega
  simp [runN, step, delta, hd, E, Al, h]

theorem alpha (m : Nat) : runN (8*m*m+50*m+74) (E (m+2)) = some (Be 0 (3*m+5) (m+2)) := by
  have s0 := E_step m
  have s1 : runN (6*(m+1)*(m+1)+18*(m+1)+7) (Al 0 (3*m+4) (m+2)) = some (Be1 (2*m+3) (2*m+3)) := by
    have := chain1 (m+1) 0 (m+2)
    rw [show 3*(m+1)+1 = 3*m+4 by omega, show 0+2*(m+1)+1 = 2*m+3 by omega,
        show m+2+(m+1) = 2*m+3 by omega] at this
    exact this
  have s2 : runN (2*m+2+4) (Be1 (2*m+3) (2*m+3)) = some (D0 (2*m+3) (2*m+2)) := Be1_D0 (2*m+3) (2*m+2)
  have s3 : runN 6 (D0 (2*m+3) (2*m+2)) = some (X (2*m+3) (2*m+1) 1 1) := D0_X (2*m+3) (2*m+1)
  have s4 : runN (2*m*m+9*m) (X (2*m+3) (2*m+1) 1 1) = some (X (2*m+3) 1 (m+1) (m+1)) := by
    have h := chain2 m 1 (2*m+3) 0 1
    rw [show 4*0*m+2*m*m+9*m = 2*m*m+9*m by nl, show 0+1+m = m+1 by omega] at h
    exact h
  have s5 : runN (7*m+(2*m+3)+27) (X (2*m+3) 1 (m+1) (m+1)) = some (Be 0 (3*m+5) (m+2)) := by
    have h := exit_odd (2*m+3) m (m+1)
    rw [show m+(2*m+3)+2 = 3*m+5 by omega] at h
    exact h
  have := seq s0 (seq s1 (seq s2 (seq s3 (seq s4 s5))))
  exact cast_run (by nl) this

theorem beta (m : Nat) : runN (8*m*m+42*m+50) (Be 0 (3*m+2) (m+1)) = some (E (m+2)) := by
  have s0 : runN (2*(3*m+1)+9) (Be 0 (3*m+1+1) (m+1)) = some (Al (0+1) (3*m+1) (m+1+1)) := Be_Al 0 (3*m+1) (m+1)
  have s1 : runN (6*m*m+18*m+7) (Al 1 (3*m+1) (m+2)) = some (Be1 (2*m+2) (2*m+2)) := by
    have := chain1 m 1 (m+2)
    rw [show 1+2*m+1 = 2*m+2 by omega, show m+2+m = 2*m+2 by omega] at this
    exact this
  have s2 : runN (2*m+1+4) (Be1 (2*m+2) (2*m+1+1)) = some (D0 (2*m+2) (2*m+1)) := Be1_D0 (2*m+2) (2*m+1)
  have s3 : runN 6 (D0 (2*m+2) (2*m+1)) = some (X (2*m+2) (2*m) 1 1) := D0_X (2*m+2) (2*m)
  have s4 : runN (2*m*m+9*m) (X (2*m+2) (2*m) 1 1) = some (X (2*m+2) 0 (m+1) (m+1)) := by
    have h := chain2 m 0 (2*m+2) 0 1
    rw [show 4*0*m+2*m*m+9*m = 2*m*m+9*m by nl, show 0+1+m = m+1 by omega, Nat.add_zero] at h
    exact h
  have s5 : runN (4*m+15) (X (2*m+2) 0 (m+1) (m+1)) = some ⟨rep (3*m+4+1) 3, 0, rep (m+2) 5, .B⟩ := by
    have h := exit_even (2*m+2) m (m+1)
    rw [show m+(2*m+2)+3 = 3*m+4+1 by omega] at h
    exact h
  have s6 := final_sweep (3*m+4) (m+2)
  have := seq s0 (seq s1 (seq s2 (seq s3 (seq s4 (seq s5 s6)))))
  have hE : E (m+2) = ⟨[], 0, rep (3*m+4+1) 1 ++ 2 :: rep (m+2) 5, .A⟩ := by
    unfold E; rw [show 3*(m+2)-1 = 3*m+4+1 by omega]
  rw [hE]
  exact cast_run (by nl) this

theorem rule_ge2 (m : Nat) : Reach (tm (m+2)) (E (m+2)) (E (m+3)) := by
  have a := alpha m
  have b := beta (m+1)
  rw [show 3*(m+1)+2 = 3*m+5 by omega, show m+1+1 = m+2 by omega] at b
  have := seq a b
  unfold Reach tm
  exact cast_run (by nl) this

theorem prologue : Reach 22 init (E 1) := by
  unfold Reach; decide

theorem rule_one : Rule 1 := by
  unfold Rule Reach tm; decide

theorem rule_all (m : Nat) (hm : 1 ≤ m) : Rule m := by
  match m, hm with
  | 1, _ => exact rule_one
  | m+2, _ => exact rule_ge2 m

def ns : Nat → Nat
  | 0 => 22
  | m+1 => ns m + tm (m+1)

theorem ns_ge (m : Nat) : m ≤ ns m := by
  induction m with
  | zero => exact Nat.zero_le _
  | succ m ih => simp only [ns, tm]; omega

theorem orbit : ∀ k, Reach (ns k) init (E (k+1)) := by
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

/-- step count at which the tape first has the shape `E m` (m ≥ 1) -/
theorem E_reached (m : Nat) (hm : 1 ≤ m) : ∃ n, Reach n init (E m) := by
  cases m with
  | zero => omega
  | succ k => exact ⟨ns k, orbit k⟩

#print axioms never_halts

end BB500009
