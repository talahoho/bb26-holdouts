/-!
# Holdout line 500013:  `1RB4RB5RB4LB3RA0LA_2LB3LA---4LA0RA3LB`

Lean 4 (core only, no Mathlib).

**RESULT: THIS MACHINE HALTS.**  After exactly `3398524063` steps it is in state B reading `2`,
the undefined transition (`---`).  Found by the hashlife accelerator `hl.py`, confirmed by three
independent plain simulators (`fast.c`, `snap.c`, `indep.c`: same step count, head at cell 34783,
sigma = 41897 nonzero cells, tape span -213..51443).

STATUS (stated honestly): **Computation-verified** in Lean by `native_decide` (axiom `Lean.ofReduceBool`,
i.e. the compiler/interpreter is trusted), NOT a kernel-checked proof.  The check runs the machine
model below for 3,398,524,063 steps (about an hour in the Lean interpreter, ~1e6 steps/s).
`runN n init = some c` means all `n` steps were executed with no earlier halt, so the statement
`halts` below is exactly "halts after N steps, and the next transition is undefined".
No closed-form rule is known for the irregular drifting-window dynamics before the halt.
-/
namespace BB500013

inductive St | A | B deriving DecidableEq
inductive Dir | L | R

def delta : St → Nat → Option (Nat × Dir × St)
  | .A, 0 => some (1, .R, .B)
  | .A, 1 => some (4, .R, .B)
  | .A, 2 => some (5, .R, .B)
  | .A, 3 => some (4, .L, .B)
  | .A, 4 => some (3, .R, .A)
  | .A, 5 => some (0, .L, .A)
  | .B, 0 => some (2, .L, .B)
  | .B, 1 => some (3, .L, .A)
  | .B, 3 => some (4, .L, .A)
  | .B, 4 => some (0, .R, .A)
  | .B, 5 => some (3, .L, .B)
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

/-- exact halting time (number of transitions executed before the undefined one) -/
def N : Nat := 3398524063

def haltChk : Bool :=
  match runN N init with
  | some c => (step c).isNone && decide (c.s = .B) && c.h == 2
  | none => false

theorem haltChk_true : haltChk = true := by native_decide

/-- THE RESULT: the machine halts after exactly `N` steps, in state B reading 2. -/
theorem halts : ∃ c, runN N init = some c ∧ step c = none ∧ c.s = .B ∧ c.h = 2 := by
  have h := haltChk_true
  unfold haltChk at h
  cases hr : runN N init with
  | none => simp [hr] at h
  | some c =>
    simp [hr] at h
    exact ⟨c, rfl, by simpa using h.1.1, h.1.2, h.2⟩

#print axioms halts

end BB500013
