/-!
# Holdout line 500011:  `1RB0RA3LB0LA---5RB_2LA5RB1RB4LB3RB4LA`

Lean 4 (core only, no Mathlib).  STATUS (stated honestly):

* PROVED (no extra hypotheses): `not_halts_of_rules` : if `Rule1 j` (j ≥ 1) and `Rule2 j` (j ≥ 1) hold for all j,
  the machine never halts.
* VERIFIED BY COMPUTATION (`native_decide`, uses `Lean.ofReduceBool`): the 10-step prologue, and both rules for j = 1..12.
* NOT PROVED: `Rule1`, `Rule2` for all j.  Rule1 is a polynomial-time sweep (should be provable with the 500009 sweep-lemma
  pattern); Rule2 is the exponential leg, a nested recursion (see README).

Configs (head on the blank cell just right of the word, nothing further right, state B):
* `Xc j` : word `1 5^j 1^(j+1)`;   `Yc m` : word `1 5 3^m`.
* Rule1 j : `Xc j  →  Yc (2j+1)` in `2j²+8j+9` steps.
* Rule2 j : `Yc (2j-1)  →  Xc j` in `2^(j+4) − 2j² − 8j − 15` steps.
-/
namespace BB500011

inductive St | A | B deriving DecidableEq
inductive Dir | L | R

def delta : St → Nat → Option (Nat × Dir × St)
  | .A, 0 => some (1, .R, .B) | .A, 1 => some (0, .R, .A) | .A, 2 => some (3, .L, .B)
  | .A, 3 => some (0, .L, .A) | .A, 4 => none | .A, 5 => some (5, .R, .B)
  | .B, 0 => some (2, .L, .A) | .B, 1 => some (5, .R, .B) | .B, 2 => some (1, .R, .B)
  | .B, 3 => some (4, .L, .B) | .B, 4 => some (3, .R, .B) | .B, 5 => some (4, .L, .A)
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

/-- left list is stored reversed -/
def Xc (j : Nat) : Cfg := ⟨rep (j+1) 1 ++ rep j 5 ++ [1], 0, [], .B⟩
def Yc (m : Nat) : Cfg := ⟨rep m 3 ++ [5, 1], 0, [], .B⟩

def t1 (j : Nat) : Nat := 2*j*j + 8*j + 9
def t2 (j : Nat) : Nat := 2^(j+4) - 2*j*j - 8*j - 15

def Rule1 (j : Nat) : Prop := Reach (t1 j) (Xc j) (Yc (2*j+1))
def Rule2 (j : Nat) : Prop := Reach (t2 j) (Yc (2*j-1)) (Xc j)

def chk1 (j : Nat) : Bool := decide (runN (t1 j) (Xc j) = some (Yc (2*j+1)))
def chk2 (j : Nat) : Bool := decide (runN (t2 j) (Yc (2*j-1)) = some (Xc j))

theorem prologue : Reach 10 init (Yc 1) := by
  unfold Reach; native_decide

theorem rule1_upto : ∀ j ∈ List.range' 1 12, chk1 j = true := by native_decide
theorem rule2_upto : ∀ j ∈ List.range' 1 12, chk2 j = true := by native_decide

/-- steps from `init` to `Yc (2k+1)` -/
def ns : Nat → Nat
  | 0 => 10
  | k+1 => ns k + t2 (k+1) + t1 (k+1)

theorem ns_ge (k : Nat) : k ≤ ns k := by
  induction k with
  | zero => exact Nat.zero_le _
  | succ k ih =>
    have h9 : 9 ≤ t1 (k+1) := Nat.le_add_left _ _
    simp only [ns]; omega

theorem orbit (h1 : ∀ j, 1 ≤ j → Rule1 j) (h2 : ∀ j, 1 ≤ j → Rule2 j) :
    ∀ k, Reach (ns k) init (Yc (2*k+1)) := by
  intro k
  induction k with
  | zero => exact prologue
  | succ k ih =>
    have e : 2*(k+1)-1 = 2*k+1 := by omega
    have a : Reach (t2 (k+1)) (Yc (2*k+1)) (Xc (k+1)) := by
      have := h2 (k+1) (by omega); unfold Rule2 at this; rw [e] at this; exact this
    have b : Reach (t1 (k+1)) (Xc (k+1)) (Yc (2*(k+1)+1)) := h1 (k+1) (by omega)
    have := (ih.trans a).trans b
    exact Reach.cast (by simp only [ns]) this

theorem not_halts_of_rules (h1 : ∀ j, 1 ≤ j → Rule1 j) (h2 : ∀ j, 1 ≤ j → Rule2 j) :
    ∀ n, ∃ c, runN n init = some c := by
  intro n
  exact runN_prefix (ns_ge n) (orbit h1 h2 n)

end BB500011
