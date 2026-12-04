/-!
# Holdout line 500020:  `1RB3RB------3RB0LB_2LA5RB1LB4RB5LA1LA`
-/
namespace BB500020

inductive St | A | B deriving DecidableEq
inductive Dir | L | R

def delta : St → Nat → Option (Nat × Dir × St)
  | .A, 0 => some (1, .R, .B)
  | .A, 1 => some (3, .R, .B)
  | .A, 4 => some (3, .R, .B)
  | .A, 5 => some (0, .L, .B)
  | .B, 0 => some (2, .L, .A)
  | .B, 1 => some (5, .R, .B)
  | .B, 2 => some (1, .L, .B)
  | .B, 3 => some (4, .R, .B)
  | .B, 4 => some (5, .L, .A)
  | .B, 5 => some (1, .L, .A)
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

def runN : Nat → Cfg → Option Cfg
  | 0, c => some c
  | n+1, c => match step c with
    | none => none
    | some c' => runN n c'

def init : Cfg := ⟨[], 0, [], .A⟩

theorem runN_add (a b : Nat) (c : Cfg) :
    runN (a + b) c = (runN a c).bind (runN b) := by
  induction a generalizing c with
  | zero => simp [runN]
  | succ a ih =>
    have : a + 1 + b = (a + b) + 1 := by omega
    rw [this]; simp only [runN]
    cases step c <;> simp [ih]

theorem runN_prefix {n m : Nat} (h : n ≤ m) {c c' : Cfg} (hr : runN m c = some c') :
    ∃ c'', runN n c = some c'' := by
  obtain ⟨k, rfl⟩ := Nat.exists_eq_add_of_le h
  rw [runN_add] at hr
  cases h1 : runN n c with
  | none => simp [h1] at hr
  | some c'' => exact ⟨c'', rfl⟩

theorem rt_trans {n m : Nat} {a b c : Cfg} (h1 : runN n a = some b) (h2 : runN m b = some c) :
    runN (n + m) a = some c := by rw [runN_add, h1]; exact h2

def rep (k x : Nat) : List Nat := List.replicate k x
@[simp] theorem rep_zero (x : Nat) : rep 0 x = [] := rfl
@[simp] theorem rep_succ (k x : Nat) : rep (k+1) x = x :: rep k x := rfl
theorem rep_snoc (k x : Nat) (l : List Nat) : rep k x ++ x :: l = rep (k+1) x ++ l := by
  induction k with
  | zero => rfl
  | succ k ih => simp only [rep_succ, List.cons_append]; rw [ih]; rfl

def mkR (l r : List Nat) (s : St) : Cfg := ⟨l, (hd r).1, (hd r).2, s⟩
def mkL (l r : List Nat) (s : St) : Cfg := ⟨(hd l).2, (hd l).1, r, s⟩

/-- the left-edge configuration: `A` on the edge cell `4`, blank to the left, word `w` to the right -/
def E (w : List Nat) : Cfg := ⟨[], 4, w, .A⟩

/-- `(10)^k` and `(01)^k` -/
def P10 : Nat → List Nat
  | 0 => []
  | k+1 => 1 :: 0 :: P10 k
def P01 : Nat → List Nat
  | 0 => []
  | k+1 => 0 :: 1 :: P01 k

theorem P10_snoc (k : Nat) (r : List Nat) : P10 k ++ 1 :: 0 :: r = P10 (k+1) ++ r := by
  induction k with
  | zero => simp [P10]
  | succ k ih => simp only [P10, List.cons_append]; rw [ih]; rfl

theorem P01_snoc (k : Nat) (r : List Nat) : P01 k ++ 0 :: 1 :: r = P01 (k+1) ++ r := by
  induction k with
  | zero => simp [P01]
  | succ k ih => simp only [P01, List.cons_append]; rw [ih]; rfl

/-! ### sweeps -/

/-- B moving right over `k` ones turns them into fives (k steps) -/
theorem RP : ∀ (k : Nat) (l r : List Nat),
    runN k (mkR l (rep k 1 ++ r) .B) = some (mkR (rep k 5 ++ l) r .B) := by
  intro k
  induction k with
  | zero => intro l r; simp [runN]
  | succ k ih =>
    intro l r
    have e : runN 1 (mkR l (rep (k+1) 1 ++ r) .B) = some (mkR (5 :: l) (rep k 1 ++ r) .B) := by
      simp [runN, step, delta, hd, mkR, rep_succ]
    have h := ih (5 :: l) r
    have e2 : rep k 5 ++ 5 :: l = rep (k+1) 5 ++ l := rep_snoc k 5 l
    rw [e2] at h
    have := rt_trans e h
    rwa [Nat.add_comm] at this

/-- A moving left over `2k` fives: writes `(10)^k`, state stays A (2k steps) -/
theorem SA2 : ∀ (k : Nat) (l r : List Nat),
    runN (2*k) (mkL (rep (2*k) 5 ++ l) r .A) = some (mkL l (P10 k ++ r) .A) := by
  intro k
  induction k with
  | zero => intro l r; simp [runN, P10]
  | succ k ih =>
    intro l r
    have e2 : 2*(k+1) = 2*k+1+1 := by omega
    have e : runN 2 (mkL (rep (2*(k+1)) 5 ++ l) r .A)
        = some (mkL (rep (2*k) 5 ++ l) (1 :: 0 :: r) .A) := by
      rw [e2]
      simp [runN, step, delta, hd, mkL, rep_succ]
    have h := ih l (1 :: 0 :: r)
    rw [P10_snoc] at h
    have := rt_trans e h
    rwa [show 2 + 2*k = 2*(k+1) by omega] at this

/-- B moving left over `2k` fives: writes `(01)^k`, state stays B (2k steps) -/
theorem SB2 : ∀ (k : Nat) (l r : List Nat),
    runN (2*k) (mkL (rep (2*k) 5 ++ l) r .B) = some (mkL l (P01 k ++ r) .B) := by
  intro k
  induction k with
  | zero => intro l r; simp [runN, P01]
  | succ k ih =>
    intro l r
    have e2 : 2*(k+1) = 2*k+1+1 := by omega
    have e : runN 2 (mkL (rep (2*(k+1)) 5 ++ l) r .B)
        = some (mkL (rep (2*k) 5 ++ l) (0 :: 1 :: r) .B) := by
      rw [e2]
      simp [runN, step, delta, hd, mkL, rep_succ]
    have h := ih l (0 :: 1 :: r)
    rw [P01_snoc] at h
    have := rt_trans e h
    rwa [show 2 + 2*k = 2*(k+1) by omega] at this

/-! ### the four macro rules (exact step counts = 2M+4) -/

/-- d1 = 1, run of M = 2k+1 ones, terminator 0 -/
theorem Ra (k : Nat) (Z : List Nat) :
    runN (4*k+6) (E (rep (2*k+1) 1 ++ 0 :: Z)) = some (E (2 :: (P10 k ++ 2 :: Z))) := by
  have s1 : runN 1 (E (rep (2*k+1) 1 ++ 0 :: Z)) = some (mkR [3] (rep (2*k+1) 1 ++ 0 :: Z) .B) := by
    simp [runN, step, delta, hd, mkR, E, rep_succ]
  have s2 := RP (2*k+1) [3] (0 :: Z)
  have s3 : runN 1 (mkR (rep (2*k+1) 5 ++ [3]) (0 :: Z) .B)
      = some (mkL (rep (2*k) 5 ++ 5 :: [3]) (2 :: Z) .A) := by
    rw [rep_snoc]; simp [runN, step, delta, hd, mkR, mkL]
  have s4 := SA2 k (5 :: [3]) (2 :: Z)
  have s5 : runN 3 (mkL (5 :: [3]) (P10 k ++ 2 :: Z) .A) = some (E (2 :: (P10 k ++ 2 :: Z))) := by
    simp [runN, step, delta, hd, mkL, E]
  have h := rt_trans s1 (rt_trans s2 (rt_trans s3 (rt_trans s4 s5)))
  rwa [show 1 + ((2*k+1) + (1 + (2*k + 3))) = 4*k+6 by omega] at h

/-- d1 = 1, run of M = 2k+2 ones, terminator 2 -/
theorem Rb (k : Nat) (Z : List Nat) :
    runN (4*k+8) (E (rep (2*k+2) 1 ++ 2 :: Z)) = some (E (2 :: 1 :: (P01 k ++ 1 :: Z))) := by
  have s1 : runN 1 (E (rep (2*k+2) 1 ++ 2 :: Z)) = some (mkR [3] (rep (2*k+2) 1 ++ 2 :: Z) .B) := by
    simp [runN, step, delta, hd, mkR, E, rep_succ]
  have s2 := RP (2*k+2) [3] (2 :: Z)
  have s3 : runN 1 (mkR (rep (2*k+2) 5 ++ [3]) (2 :: Z) .B)
      = some (mkL (rep (2*(k+1)) 5 ++ [3]) (1 :: Z) .B) := by
    rw [show 2*(k+1) = 2*k+2 by omega]; simp [runN, step, delta, hd, mkR, mkL]
  have s4 := SB2 (k+1) [3] (1 :: Z)
  have s5 : runN 2 (mkL [3] (P01 (k+1) ++ 1 :: Z) .B) = some (E (2 :: 1 :: (P01 k ++ 1 :: Z))) := by
    simp [runN, step, delta, hd, mkL, E, P01]
  have h := rt_trans s1 (rt_trans s2 (rt_trans s3 (rt_trans s4 s5)))
  rwa [show 1 + ((2*k+2) + (1 + (2*(k+1) + 2))) = 4*k+8 by omega] at h

/-- d1 = 2, M = 2k+2 (the first of the run is the `2`, read as a 1), terminator 0 -/
theorem Rc (k : Nat) (Z : List Nat) :
    runN (4*k+8) (E (2 :: (rep (2*k+1) 1 ++ 0 :: Z))) = some (E (P10 (k+1) ++ 2 :: Z)) := by
  have s1 : runN 3 (E (2 :: (rep (2*k+1) 1 ++ 0 :: Z))) = some (mkR [4] (rep (2*k+2) 1 ++ 0 :: Z) .B) := by
    simp [runN, step, delta, hd, mkR, E, rep_succ]
  have s2 := RP (2*k+2) [4] (0 :: Z)
  have s3 : runN 1 (mkR (rep (2*k+2) 5 ++ [4]) (0 :: Z) .B)
      = some (mkL (rep (2*(k+1)) 5 ++ [4]) (2 :: Z) .A) := by
    rw [show 2*(k+1) = 2*k+2 by omega]; simp [runN, step, delta, hd, mkR, mkL]
  have s4 := SA2 (k+1) [4] (2 :: Z)
  have h := rt_trans s1 (rt_trans s2 (rt_trans s3 s4))
  have e : mkL [4] (P10 (k+1) ++ 2 :: Z) .A = E (P10 (k+1) ++ 2 :: Z) := by simp [mkL, E, hd]
  rw [e] at h
  rwa [show 3 + ((2*k+2) + (1 + 2*(k+1))) = 4*k+8 by omega] at h

/-- d1 = 2, M = 2k+1, terminator 2 -/
theorem Rd (k : Nat) (Z : List Nat) :
    runN (4*k+6) (E (2 :: (rep (2*k) 1 ++ 2 :: Z))) = some (E (1 :: (P01 k ++ 1 :: Z))) := by
  have s1 : runN 3 (E (2 :: (rep (2*k) 1 ++ 2 :: Z))) = some (mkR [4] (rep (2*k+1) 1 ++ 2 :: Z) .B) := by
    simp [runN, step, delta, hd, mkR, E, rep_succ]
  have s2 := RP (2*k+1) [4] (2 :: Z)
  have s3 : runN 1 (mkR (rep (2*k+1) 5 ++ [4]) (2 :: Z) .B)
      = some (mkL (rep (2*k) 5 ++ 5 :: [4]) (1 :: Z) .B) := by
    rw [rep_snoc]; simp [runN, step, delta, hd, mkR, mkL]
  have s4 := SB2 k (5 :: [4]) (1 :: Z)
  have s5 : runN 1 (mkL (5 :: [4]) (P01 k ++ 1 :: Z) .B) = some (E (1 :: (P01 k ++ 1 :: Z))) := by
    simp [runN, step, delta, hd, mkL, E]
  have h := rt_trans s1 (rt_trans s2 (rt_trans s3 (rt_trans s4 s5)))
  rwa [show 3 + ((2*k+1) + (1 + (2*k + 1))) = 4*k+6 by omega] at h

/-! ### the round-end wrap: `E(2 1^(2j+2))` → next round start, 4j+19 steps -/

theorem Wrap (j : Nat) :
    runN (4*j+19) (E (2 :: rep (2*j+2) 1)) = some (E (2 :: 2 :: (P10 (j+1) ++ [2]))) := by
  have s1 : runN 3 (E (2 :: rep (2*j+2) 1)) = some (mkR [4] (rep (2*j+3) 1 ++ []) .B) := by
    simp [runN, step, delta, hd, mkR, E, rep_succ]
  have s2 := RP (2*j+3) [4] []
  have s3 : runN 1 (mkR (rep (2*j+3) 5 ++ [4]) [] .B)
      = some (mkL (rep (2*(j+1)) 5 ++ 5 :: [4]) [2] .A) := by
    rw [show 2*(j+1) = 2*j+2 by omega, rep_snoc]; simp [runN, step, delta, hd, mkR, mkL]
  have s4 := SA2 (j+1) (5 :: [4]) [2]
  -- A reads the last five (p1), then B on the edge cell 4 extends the tape to the left
  have s5 : runN 2 (mkL (5 :: [4]) (P10 (j+1) ++ [2]) .A)
      = some ⟨[], 0, 5 :: 0 :: (P10 (j+1) ++ [2]), .A⟩ := by
    simp [runN, step, delta, hd, mkL]
  -- the fixed 8-step tail
  have s6 : ∀ Q : List Nat, runN 8 (⟨[], 0, 5 :: 0 :: Q, .A⟩ : Cfg) = some (E (2 :: 2 :: Q)) := by
    intro Q; simp [runN, step, delta, hd, E]
  have h := rt_trans s1 (rt_trans s2 (rt_trans s3 (rt_trans s4 (rt_trans s5 (s6 _)))))
  rwa [show 3 + ((2*j+3) + (1 + (2*(j+1) + (2 + 8)))) = 4*j+19 by omega] at h

/-! ### word level: the macro relation `Vw` (rules Ra–Rd), block lemma, chain lift -/

inductive Vw : List Nat → List Nat → Prop
  | ra (k : Nat) (Z : List Nat) : Vw (rep (2*k+1) 1 ++ 0 :: Z) (2 :: (P10 k ++ 2 :: Z))
  | rb (k : Nat) (Z : List Nat) : Vw (rep (2*k+2) 1 ++ 2 :: Z) (2 :: 1 :: (P01 k ++ 1 :: Z))
  | rc (k : Nat) (Z : List Nat) : Vw (2 :: (rep (2*k+1) 1 ++ 0 :: Z)) (P10 (k+1) ++ 2 :: Z)
  | rd (k : Nat) (Z : List Nat) : Vw (2 :: (rep (2*k) 1 ++ 2 :: Z)) (1 :: (P01 k ++ 1 :: Z))

theorem Vw.run {a b : List Nat} (h : Vw a b) : ∃ n, 0 < n ∧ runN n (E a) = some (E b) := by
  cases h with
  | ra k Z => exact ⟨_, by omega, Ra k Z⟩
  | rb k Z => exact ⟨_, by omega, Rb k Z⟩
  | rc k Z => exact ⟨_, by omega, Rc k Z⟩
  | rd k Z => exact ⟨_, by omega, Rd k Z⟩

/-- n-fold macro iteration -/
inductive VN : Nat → List Nat → List Nat → Prop
  | zero (a : List Nat) : VN 0 a a
  | cons {n : Nat} {a b c : List Nat} : Vw a b → VN n b c → VN (n+1) a c

theorem VN.run : ∀ {n : Nat} {a b : List Nat}, VN n a b → ∃ m, runN m (E a) = some (E b) := by
  intro n a b h
  induction h with
  | zero a => exact ⟨0, rfl⟩
  | cons hv _ ih =>
    obtain ⟨m1, _, e1⟩ := Vw.run hv
    obtain ⟨m2, e2⟩ := ih
    exact ⟨m1 + m2, rt_trans e1 e2⟩

theorem VN.trans : ∀ {n m : Nat} {a b c : List Nat}, VN n a b → VN m b c → VN (n+m) a c := by
  intro n m a b c h1 h2
  induction h1 with
  | zero a => simpa using h2
  | @cons n' a' b' c' hv _ ih =>
    have := VN.cons hv (ih h2)
    rwa [show n' + 1 + m = n' + m + 1 by omega]

theorem VN.one {a b : List Nat} (h : Vw a b) : VN 1 a b := VN.cons h (VN.zero b)

theorem rep2 (n x : Nat) : rep (n+2) x = x :: x :: rep n x := rfl

/-- block lemma: if `X ⟶ X'` then `1 1 X ⟶ 2 1 H ⟶ 1 0 X'` for a suitable `H` -/
theorem Block {X X' : List Nat} (h : Vw X X') :
    ∃ H, Vw (1 :: 1 :: X) (2 :: 1 :: H) ∧ Vw (2 :: 1 :: H) (1 :: 0 :: X') := by
  cases h with
  | ra k Z =>
    refine ⟨0 :: (P10 k ++ 2 :: Z), ?_, ?_⟩
    · have h1 := Vw.ra (k+1) Z
      rw [show 2*(k+1)+1 = (2*k+1)+2 by omega, rep2] at h1
      simpa [P10] using h1
    · have h2 := Vw.rc 0 (P10 k ++ 2 :: Z)
      simpa [P10] using h2
  | rb k Z =>
    refine ⟨0 :: (1 :: (P01 k ++ 1 :: Z)), ?_, ?_⟩
    · have h1 := Vw.rb (k+1) Z
      rw [show 2*(k+1)+2 = (2*k+2)+2 by omega, rep2] at h1
      simpa [P01] using h1
    · have h2 := Vw.rc 0 (1 :: (P01 k ++ 1 :: Z))
      simpa [P10] using h2
  | rc k Z =>
    refine ⟨1 :: (rep (2*k+1) 1 ++ 0 :: Z), ?_, ?_⟩
    · have h1 := Vw.rb 0 (rep (2*k+1) 1 ++ 0 :: Z)
      simpa [P01] using h1
    · have h2 := Vw.rc (k+1) Z
      rw [show 2*(k+1)+1 = (2*k+1)+2 by omega, rep2] at h2
      simpa [P10] using h2
  | rd k Z =>
    refine ⟨1 :: (rep (2*k) 1 ++ 2 :: Z), ?_, ?_⟩
    · have h1 := Vw.rb 0 (rep (2*k) 1 ++ 2 :: Z)
      simpa [P01] using h1
    · have h2 := Vw.rd (k+1) Z
      rw [show 2*(k+1) = (2*k)+2 by omega, rep2] at h2
      simpa [P01] using h2


/-- chain lift: a macro orbit of the tail `X` lifts to a macro orbit of `2 2 X`, 4 events per tail event -/
theorem Lift : ∀ {n : Nat} {X X' : List Nat}, VN n X X' → VN (4*n) (2 :: 2 :: X) (2 :: 2 :: X') := by
  intro n X X' h
  induction h with
  | zero a => simpa using VN.zero (2 :: 2 :: a)
  | @cons n' a b c hv _ ih =>
    obtain ⟨H, h1, h2⟩ := Block hv
    have g0 : Vw (2 :: 2 :: a) (1 :: 1 :: a) := by simpa [P01] using Vw.rd 0 a
    have g3 : Vw (1 :: 0 :: b) (2 :: 2 :: b) := by simpa [P10] using Vw.ra 0 b
    have four : VN 4 (2 :: 2 :: a) (2 :: 2 :: b) :=
      VN.cons g0 (VN.cons h1 (VN.cons h2 (VN.cons g3 (VN.zero _))))
    have := VN.trans four ih
    rwa [show 4 + 4*n' = 4*(n'+1) by omega] at this

def w0 (j : Nat) : List Nat := 2 :: 2 :: (P10 j ++ [2])
def xe (j : Nat) : List Nat := 2 :: rep (2*j+2) 1

/-- round j: the start word `2 2 (10)^j 2` runs through `4^(j+1)-1` words to `2 1^(2j+2)` -/
theorem Round : ∀ j, ∃ N, VN N (w0 j) (xe j) := by
  intro j
  induction j with
  | zero =>
    refine ⟨2, ?_⟩
    have a1 : Vw [2,2,2] [1,1,2] := by simpa [P01] using Vw.rd 0 [2]
    have a2 : Vw [1,1,2] [2,1,1] := by simpa [P01] using Vw.rb 0 []
    exact VN.cons a1 (VN.cons a2 (VN.zero _))
  | succ j ih =>
    obtain ⟨N, hN⟩ := ih
    have pre : Vw (P10 (j+1) ++ [2]) (w0 j) := by simpa [P10, w0] using Vw.ra 0 (P10 j ++ [2])
    have c1 : VN (N+1) (P10 (j+1) ++ [2]) (xe j) := VN.cons pre hN
    have c2 := Lift c1
    have e1 : Vw (2 :: 2 :: xe j) (1 :: 1 :: xe j) := by simpa [P01] using Vw.rd 0 (xe j)
    have e2 : Vw (1 :: 1 :: xe j) (xe (j+1)) := by
      have h := Vw.rb 0 (rep (2*j+2) 1)
      have : rep (2*(j+1)+2) 1 = 1 :: 1 :: rep (2*j+2) 1 := by
        rw [show 2*(j+1)+2 = (2*j+2)+2 by omega, rep2]
      simp only [xe, this, P01]
      simpa [rep2] using h
    have c3 := VN.trans c2 (VN.cons e1 (VN.cons e2 (VN.zero _)))
    exact ⟨_, by simpa [w0] using c3⟩

theorem start17 : runN 17 init = some (E (w0 0)) := by
  simp [runN, step, delta, hd, init, E, w0, P10]

theorem orbit : ∀ j, ∃ n, j ≤ n ∧ runN n init = some (E (w0 j)) := by
  intro j
  induction j with
  | zero => exact ⟨17, by omega, start17⟩
  | succ j ih =>
    obtain ⟨n, hn, hr⟩ := ih
    obtain ⟨N, hN⟩ := Round j
    obtain ⟨m, hm⟩ := VN.run hN
    have hw : runN (4*j+19) (E (xe j)) = some (E (w0 (j+1))) := Wrap j
    refine ⟨n + (m + (4*j+19)), by omega, ?_⟩
    rw [runN_add, hr]
    exact rt_trans hm hw

/-- THE MAIN THEOREM: the machine never halts (it runs for every number of steps). -/
theorem never_halts : ∀ n, ∃ c, runN n init = some c := by
  intro n
  obtain ⟨m, hm, hr⟩ := orbit n
  exact runN_prefix hm hr

#print axioms never_halts

end BB500020
