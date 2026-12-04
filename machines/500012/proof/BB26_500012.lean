/-!
# Holdout line 500012:  `1RB5RB0RB1LB2RA4RB_0LB2RB3LA4LA1RB---`

Lean 4.15.0, core only (no Mathlib).  STATUS (stated honestly): **CONDITIONAL**.

Only halting transition: state B reading 5.  No halt in 3e9 plain steps; the tape stays 24 cells wide (nested counter).

* PROVED (no extra hypotheses; axioms propext + Quot.sound only, see `#print axioms`): `not_halts_of_rules` : if `Rule1 m` holds for all `m` and `Rule2 j`
  holds for all `j`, the machine never halts.
* VERIFIED BY COMPUTATION (`native_decide`, uses `Lean.ofReduceBool`; separate from the conditional theorem): `Rule1 m` for m = 0..13 and
  `Rule2 j` for j = 0..8 (k = 2j <= 16), and that `Yc k` halts for odd k = 1, 3, 5.  (Plain C: Rule1 m = 0..24, Rule2 k = 0,2,..,22 exactly.)
* NOT PROVED: `Rule1`, `Rule2` for all parameters (nested Pell-type recursion, see README).

Configs (nothing else on the tape; left list stored reversed):
* `Xc m` : state B, head on the blank right of the word `2^m 1`.
* `Yc k` : state A, head on the blank left of the word `3 1^k`.
* Rule1 m : `Xc m  ->  Yc m` in `f m = 5 Q(m+1) - m - 6` steps (all m, odd too).
* Rule2 j : `Yc (2j)  ->  Xc (2j+2)` in `g (2j) = 15 H(2j) + 10 P(2j) - 2j - 2` steps.
  (`Q` companion Pell 2,2,6,14,34,..; `H = Q/2` 1,1,3,7,17,..; `P` Pell 0,1,2,5,12,29,..)
* For ODD k the machine halts from `Yc k` (after 24, 152, 900, 5268, ... steps), but the orbit from the blank tape only visits `Xc (2p)`, `Yc (2p)`.
* Orbit: blank tape --1 step--> `Xc 0`;  `Xc 0` -> `Yc 0` -> `Xc 2` -> `Yc 2` -> `Xc 4` -> ...
  Right edge reaches p at R(p) = 1, 18, 141, 910, ...; left edge at L(q) = 5, 80, 541, 3288, ... (both match `ns`, see README).
-/
namespace BB500012

inductive St | A | B deriving DecidableEq
inductive Dir | L | R

def delta : St → Nat → Option (Nat × Dir × St)
  | .A, 0 => some (1, .R, .B)
  | .A, 1 => some (5, .R, .B)
  | .A, 2 => some (0, .R, .B)
  | .A, 3 => some (1, .L, .B)
  | .A, 4 => some (2, .R, .A)
  | .A, 5 => some (4, .R, .B)
  | .B, 0 => some (0, .L, .B)
  | .B, 1 => some (2, .R, .B)
  | .B, 2 => some (3, .L, .A)
  | .B, 3 => some (4, .L, .A)
  | .B, 4 => some (1, .R, .B)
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

/-- `Xc m`: state B, head on the blank right of `2^m 1` (left list reversed). -/
def Xc (m : Nat) : Cfg := ⟨1 :: rep m 2, 0, [], .B⟩
/-- `Yc k`: state A, head on the blank left of `3 1^k`.  The right list ends in an explicit blank `0`
(the model pushes the blank it leaves behind when the head moves left; it is the same tape). -/
def Yc (k : Nat) : Cfg := ⟨[], 0, 3 :: (rep k 1 ++ [0]), .A⟩

/-- companion Pell numbers 2, 2, 6, 14, 34, ... -/
def Q : Nat → Nat
  | 0 => 2 | 1 => 2 | n+2 => 2 * Q (n+1) + Q n
/-- half of Q: 1, 1, 3, 7, 17, ... -/
def H : Nat → Nat
  | 0 => 1 | 1 => 1 | n+2 => 2 * H (n+1) + H n
/-- Pell numbers 0, 1, 2, 5, 12, ... -/
def P : Nat → Nat
  | 0 => 0 | 1 => 1 | n+2 => 2 * P (n+1) + P n

def f (m : Nat) : Nat := 5 * Q (m+1) - (m + 6)
def g (k : Nat) : Nat := 15 * H k + 10 * P k - (k + 2)

def Rule1 (m : Nat) : Prop := Reach (f m) (Xc m) (Yc m)
def Rule2 (j : Nat) : Prop := Reach (g (2*j)) (Yc (2*j)) (Xc (2*j+2))

def chk1 (m : Nat) : Bool := decide (runN (f m) (Xc m) = some (Yc m))
def chk2 (j : Nat) : Bool := decide (runN (g (2*j)) (Yc (2*j)) = some (Xc (2*j+2)))

theorem prologue : Reach 1 init (Xc 0) := by
  unfold Reach; decide

theorem rule1_upto : ∀ m ∈ List.range 14, chk1 m = true := by native_decide
theorem rule2_upto : ∀ j ∈ List.range 9, chk2 j = true := by native_decide

/-- why the parity matters: from `Yc k`, k odd, the machine halts (24, 152, 900 steps for k = 1, 3, 5). -/
theorem odd_halts_1 : (runN 25 (Yc 1)).isNone = true := by native_decide
theorem odd_halts_3 : (runN 153 (Yc 3)).isNone = true := by native_decide
theorem odd_halts_5 : (runN 901 (Yc 5)).isNone = true := by native_decide

theorem Q_ge : ∀ n, n + 1 ≤ Q n ∧ n + 2 ≤ Q (n+1) := by
  intro n
  induction n with
  | zero => simp [Q]
  | succ n ih =>
    refine ⟨ih.2, ?_⟩
    show n + 1 + 2 ≤ 2 * Q (n+1) + Q n
    have := ih.1; have := ih.2; omega

theorem f_pos (m : Nat) : 1 ≤ f m := by
  have := (Q_ge (m+1)).1
  unfold f; omega

/-- steps from `init` to `Xc (2j)` -/
def ns : Nat → Nat
  | 0 => 1
  | j+1 => ns j + f (2*j) + g (2*j)

theorem ns_ge (j : Nat) : j ≤ ns j := by
  induction j with
  | zero => exact Nat.zero_le _
  | succ j ih =>
    have := f_pos (2*j)
    simp only [ns]; omega

theorem orbit (h1 : ∀ m, Rule1 m) (h2 : ∀ j, Rule2 j) :
    ∀ j, Reach (ns j) init (Xc (2*j)) := by
  intro j
  induction j with
  | zero => exact prologue
  | succ j ih =>
    have a : Reach (f (2*j)) (Xc (2*j)) (Yc (2*j)) := h1 (2*j)
    have b : Reach (g (2*j)) (Yc (2*j)) (Xc (2*j+2)) := h2 j
    have e : 2*(j+1) = 2*j+2 := by omega
    rw [e]
    exact Reach.cast (by simp only [ns]) ((ih.trans a).trans b)

theorem not_halts_of_rules (h1 : ∀ m, Rule1 m) (h2 : ∀ j, Rule2 j) :
    ∀ n, ∃ c, runN n init = some c := by
  intro n
  exact runN_prefix (ns_ge n) (orbit h1 h2 n)

#print axioms not_halts_of_rules

end BB500012
