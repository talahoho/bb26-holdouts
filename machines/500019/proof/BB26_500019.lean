/-!
# Holdout line 500019:  `1RB0RB3LB2RA0RB3RB_2LA5RA3LA4LB0RB---`
-/
namespace BB500019

inductive St | A | B deriving DecidableEq
inductive Dir | L | R

def delta : St → Nat → Option (Nat × Dir × St)
  | .A, 0 => some (1, .R, .B)
  | .A, 1 => some (0, .R, .B)
  | .A, 2 => some (3, .L, .B)
  | .A, 3 => some (2, .R, .A)
  | .A, 4 => some (0, .R, .B)
  | .A, 5 => some (3, .R, .B)
  | .B, 0 => some (2, .L, .A)
  | .B, 1 => some (5, .R, .A)
  | .B, 2 => some (3, .L, .A)
  | .B, 3 => some (4, .L, .B)
  | .B, 4 => some (0, .R, .B)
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

/-- reachability in some number of steps -/
def Rch (c c' : Cfg) : Prop := ∃ n, runN n c = some c'

theorem Rch.refl (c : Cfg) : Rch c c := ⟨0, rfl⟩
theorem Rch.trans {a b c : Cfg} (h1 : Rch a b) (h2 : Rch b c) : Rch a c := by
  obtain ⟨n, hn⟩ := h1; obtain ⟨m, hm⟩ := h2
  exact ⟨n + m, by rw [runN_add, hn]; exact hm⟩
theorem Rch.run {a b : Cfg} (n : Nat) (h : runN n a = some b) : Rch a b := ⟨n, h⟩

def rep (k x : Nat) : List Nat := List.replicate k x
@[simp] theorem rep_zero (x : Nat) : rep 0 x = [] := rfl
@[simp] theorem rep_succ (k x : Nat) : rep (k+1) x = x :: rep k x := rfl
theorem rep_snoc (k x : Nat) (l : List Nat) : rep k x ++ x :: l = rep (k+1) x ++ l := by
  induction k with
  | zero => rfl
  | succ k ih => simp only [rep_succ, List.cons_append]; rw [ih]; rfl
theorem rep_add (a b x : Nat) : rep a x ++ rep b x = rep (a + b) x := by
  induction a with
  | zero => simp
  | succ a ih =>
    have : a + 1 + b = (a + b) + 1 := by omega
    rw [this]; simp only [rep_succ, List.cons_append]; rw [ih]

def mkR (l r : List Nat) (s : St) : Cfg := ⟨l, (hd r).1, (hd r).2, s⟩
def mkL (l r : List Nat) (s : St) : Cfg := ⟨(hd l).2, (hd l).1, r, s⟩

/-! ### sweeps -/

/-- B moving right over `4`s turns them into `0`s -/
theorem BS : ∀ (j : Nat) (l r : List Nat),
    Rch (mkR l (rep j 4 ++ r) .B) (mkR (rep j 0 ++ l) r .B) := by
  intro j
  induction j with
  | zero => intro l r; exact Rch.refl _
  | succ j ih =>
    intro l r
    have e : runN 1 (mkR l (rep (j+1) 4 ++ r) .B) = some (mkR (0 :: l) (rep j 4 ++ r) .B) := by
      simp [runN, step, delta, hd, mkR, rep_succ]
    have h := ih (0 :: l) r
    have e2 : rep j 0 ++ 0 :: l = rep (j+1) 0 ++ l := rep_snoc j 0 l
    rw [e2] at h
    exact (Rch.run 1 e).trans h

/-- A moving left over an even block of `2`s turns them into `3`s -/
theorem SW : ∀ (q : Nat) (l r : List Nat),
    Rch (mkL (rep (2*q) 2 ++ l) r .A) (mkL l (rep (2*q) 3 ++ r) .A) := by
  intro q
  induction q with
  | zero => intro l r; simp; exact Rch.refl _
  | succ q ih =>
    intro l r
    have e2 : 2 * (q+1) = 2*q + 1 + 1 := by omega
    have e : runN 2 (mkL (rep (2*(q+1)) 2 ++ l) r .A)
        = some (mkL (rep (2*q) 2 ++ l) (3 :: 3 :: r) .A) := by
      rw [e2]
      simp [runN, step, delta, hd, mkL, rep_succ]
    have h := ih l (3 :: 3 :: r)
    have e3 : rep (2*q) 3 ++ (3 :: 3 :: r) = rep (2*(q+1)) 3 ++ r := by
      rw [e2]; simp only [rep_succ, List.cons_append]
      rw [rep_snoc, rep_snoc]; rfl
    rw [e3] at h
    exact (Rch.run 2 e).trans h

/-- zone sweep (one 5-step cell) -/
theorem Zc (l' r : List Nat) :
    runN 5 ⟨0 :: l', 0, r, .B⟩ = some ⟨l', 0, 4 :: r, .B⟩ := by
  simp [runN, step, delta, hd]

theorem ZN1 : ∀ (j m a : Nat) (X U : List Nat),
    Rch ⟨rep j 0 ++ a :: X, 0, rep m 4 ++ U, .B⟩ ⟨X, a, 2 :: (rep (m + j) 4 ++ U), .A⟩ := by
  intro j
  induction j with
  | zero =>
    intro m a X U
    exact Rch.run 1 (by simp [runN, step, delta, hd])
  | succ j ih =>
    intro m a X U
    have h := ih (m+1) a X U
    have e : runN 5 ⟨rep (j+1) 0 ++ a :: X, 0, rep m 4 ++ U, .B⟩
        = some ⟨rep j 0 ++ a :: X, 0, 4 :: (rep m 4 ++ U), .B⟩ := by
      simpa using Zc (rep j 0 ++ a :: X) (rep m 4 ++ U)
    have e1 : rep (m+1) 4 ++ U = 4 :: (rep m 4 ++ U) := by simp
    rw [e1] at h
    have e2 : m + 1 + j = m + (j+1) := by omega
    rw [e2] at h
    exact (Rch.run 5 e).trans h

theorem ZN (k a : Nat) (X U : List Nat) :
    Rch ⟨rep (k+1) 0 ++ a :: X, 3, U, .B⟩ ⟨X, a, 2 :: (rep (k+1) 4 ++ U), .A⟩ := by
  have e : runN 1 ⟨rep (k+1) 0 ++ a :: X, 3, U, .B⟩ = some ⟨rep k 0 ++ a :: X, 0, 4 :: U, .B⟩ := by
    simp [runN, step, delta, hd]
  have h := ZN1 k 1 a X U
  have e1 : rep 1 4 ++ U = 4 :: U := by simp
  rw [e1] at h
  have e2 : 1 + k = k + 1 := by omega
  rw [e2] at h
  exact (Rch.run 1 e).trans h

theorem Efin (j : Nat) (X U : List Nat) :
    Rch ⟨X, 5, 2 :: (rep (j+1) 4 ++ U), .A⟩ ⟨rep (j+1) 0 ++ 2 :: 2 :: X, (hd U).1, (hd U).2, .B⟩ := by
  have e : runN 5 ⟨X, 5, 2 :: (rep (j+1) 4 ++ U), .A⟩
      = some (mkR (0 :: 2 :: 2 :: X) (rep j 4 ++ U) .B) := by
    simp [runN, step, delta, hd, mkR]
  have h := BS j (0 :: 2 :: 2 :: X) U
  have e2 : rep j 0 ++ 0 :: 2 :: 2 :: X = rep (j+1) 0 ++ 2 :: 2 :: X := rep_snoc j 0 _
  rw [e2] at h
  exact (Rch.run 5 e).trans h

/-- even round: the cursor `5` becomes `2 2` -/
theorem Eround (k : Nat) (L U : List Nat) :
    Rch ⟨rep (k+1) 0 ++ 5 :: L, 3, U, .B⟩
        ⟨rep (k+1) 0 ++ 2 :: 2 :: L, (hd U).1, (hd U).2, .B⟩ :=
  (ZN k 5 L U).trans (Efin k L U)

/-- finishing sweep of an odd round -/
theorem O4 (h k : Nat) (R0 U : List Nat) :
    Rch ⟨rep (h+1) 0 ++ R0, 2, rep (k+1) 4 ++ U, .B⟩
        ⟨rep (k+2) 0 ++ 5 :: (rep h 0 ++ R0), (hd U).1, (hd U).2, .B⟩ := by
  have e : runN 5 ⟨rep (h+1) 0 ++ R0, 2, rep (k+1) 4 ++ U, .B⟩
      = some (mkR (0 :: 5 :: (rep h 0 ++ R0)) (rep (k+1) 4 ++ U) .B) := by
    simp [runN, step, delta, hd, mkR, rep_succ]
  have h2 := BS (k+1) (0 :: 5 :: (rep h 0 ++ R0)) U
  have e2 : rep (k+1) 0 ++ 0 :: 5 :: (rep h 0 ++ R0) = rep (k+2) 0 ++ 5 :: (rep h 0 ++ R0) :=
    rep_snoc (k+1) 0 _
  rw [e2] at h2
  exact (Rch.run 5 e).trans h2


macro "nl" : tactic => `(tactic| (simp only [Nat.mul_add, Nat.add_mul, Nat.pow_succ, Nat.mul_one, Nat.one_mul, Nat.mul_zero, Nat.zero_mul, Nat.mul_assoc, Nat.mul_comm, Nat.mul_left_comm] at * <;> omega))

theorem rep_congr {a b : Nat} (h : a = b) (x : Nat) : rep a x = rep b x := by rw [h]

/-! ### the counter word: digit `t` is `2^t` zeros when 0 and `2^(t+1)` twos when 1 -/

def LA : Nat → Nat → Nat → List Nat
  | 0, _, _ => []
  | f+1, e, c => (if c % 2 = 1 then rep (2*e) 2 else rep e 0) ++ LA f (2*e) (c/2)

theorem LA_succ (f e c : Nat) :
    LA (f+1) e c = (if c % 2 = 1 then rep (2*e) 2 else rep e 0) ++ LA f (2*e) (c/2) := rfl

def Left (T c : Nat) : List Nat := LA T 1 c

theorem LA_zero : ∀ (f e : Nat), ∃ z, z + e = e * 2^f ∧ LA f e 0 = rep z 0 := by
  intro f
  induction f with
  | zero => intro e; exact ⟨0, by simp, by simp [LA]⟩
  | succ f ih =>
    intro e
    obtain ⟨z, hz, hl⟩ := ih (2*e)
    refine ⟨e + z, ?_, ?_⟩
    · nl
    · rw [LA_succ]; simp only [Nat.zero_div, hl]; simp [rep_add]

theorem LA_ones : ∀ (f e : Nat), ∃ z, z + 2*e = e * 2^(f+1) ∧ LA f e (2^f - 1) = rep z 2 := by
  intro f
  induction f with
  | zero => intro e; exact ⟨0, by omega, by simp [LA]⟩
  | succ f ih =>
    intro e
    obtain ⟨z, hz, hl⟩ := ih (2*e)
    have hp : 1 ≤ 2^f := Nat.one_le_two_pow
    have e1 : (2^(f+1) - 1) % 2 = 1 := by rw [Nat.pow_succ]; omega
    have e2 : (2^(f+1) - 1) / 2 = 2^f - 1 := by rw [Nat.pow_succ]; omega
    refine ⟨2*e + z, ?_, ?_⟩
    · nl
    · rw [LA_succ, e1, e2, hl]; simp [rep_add]

theorem LA_ext : ∀ (T e c : Nat), c < 2^T → LA (T+1) e c = LA T e c ++ rep (e * 2^T) 0 := by
  intro T
  induction T with
  | zero =>
    intro e c hc
    have : c = 0 := by simpa using hc
    subst this; simp [LA]
  | succ T ih =>
    intro e c hc
    have h2 : c / 2 < 2^T := by rw [Nat.pow_succ] at hc; omega
    have h := ih (2*e) (c/2) h2
    rw [LA_succ, h, LA_succ T e c, List.append_assoc]
    have e3 : 2 * e * 2^T = e * 2^(T+1) := by nl
    rw [e3]

theorem LAdec : ∀ (f e c : Nat), c + 1 < 2^f → ∃ (w q : Nat) (H : List Nat), w < f ∧ 2^w = q+1 ∧
    LA f e c = rep (e*(2*q)) 2 ++ (rep (e*(q+1)) 0 ++ H) ∧
    LA f e (c+1) = rep (e*q) 0 ++ (rep (e*(2*q+2)) 2 ++ H) := by
  intro f
  induction f with
  | zero => intro e c h; simp at h
  | succ f ih =>
    intro e c h
    rcases Nat.mod_two_eq_zero_or_one c with hc | hc
    · have h1 : (c+1) % 2 = 1 := by omega
      have h2 : (c+1) / 2 = c / 2 := by omega
      refine ⟨0, 0, LA f (2*e) (c/2), by omega, by simp, ?_, ?_⟩
      · rw [LA_succ, hc]; simp
      · rw [LA_succ, h1, h2]; simp [Nat.mul_comm]
    · have h1 : (c+1) % 2 = 0 := by omega
      have h2 : (c+1) / 2 = c / 2 + 1 := by omega
      have h3 : c / 2 + 1 < 2^f := by rw [Nat.pow_succ] at h; omega
      obtain ⟨w, q, H, hw, hq, e1, e2⟩ := ih (2*e) (c/2) h3
      refine ⟨w+1, 2*q+1, H, by omega, by rw [Nat.pow_succ]; omega, ?_, ?_⟩
      · rw [LA_succ, if_pos hc, e1]
        have k1 : rep (2*e) 2 ++ rep (2*e*(2*q)) 2 = rep (e*(2*(2*q+1))) 2 := by
          rw [rep_add]; exact rep_congr (by nl) 2
        have k2 : rep (2*e*(q+1)) 0 = rep (e*(2*q+1+1)) 0 := rep_congr (by nl) 0
        rw [← List.append_assoc, k1, k2]
      · rw [LA_succ, if_neg (by omega), h2, e2]
        have k1 : rep e 0 ++ rep (2*e*q) 0 = rep (e*(2*q+1)) 0 := by
          rw [rep_add]; exact rep_congr (by nl) 0
        have k2 : rep (2*e*(2*q+2)) 2 = rep (e*(2*(2*q+1)+2)) 2 := rep_congr (by nl) 2
        rw [← List.append_assoc, k1, k2]

/-! ### odd round and replay -/

/-- replay property for a block of `2q+2` cells, `q+1 = 2^w`: the machine's own run restarted on `3^(2q+2)`. -/
def RepQ (q : Nat) : Prop := ∀ (H V : List Nat),
  Rch ⟨rep q 0 ++ H, 0, rep (2*q+2) 3 ++ V, .A⟩
      ⟨rep (q+1) 0 ++ (rep (2*q+2) 2 ++ H), (hd V).1, (hd V).2, .B⟩

/-- odd round: zone sweep, block sweep, replay, finishing sweep -/
theorem Oround (q : Nat) (hq : RepQ q) (k : Nat) (H U : List Nat) :
    Rch ⟨rep (k+1) 0 ++ (rep (2*q+2) 2 ++ (rep (q+1) 0 ++ H)), 3, U, .B⟩
        ⟨rep (k+2) 0 ++ 5 :: (rep q 0 ++ (rep (2*q+2) 2 ++ H)), (hd U).1, (hd U).2, .B⟩ := by
  have e1 : rep (k+1) 0 ++ (rep (2*q+2) 2 ++ (rep (q+1) 0 ++ H))
      = rep (k+1) 0 ++ 2 :: (rep (2*q+1) 2 ++ (rep (q+1) 0 ++ H)) := by
    have : 2*q+2 = (2*q+1)+1 := by omega
    rw [this, rep_succ]; rfl
  rw [e1]
  have z := ZN k 2 (rep (2*q+1) 2 ++ (rep (q+1) 0 ++ H)) U
  have s := SW (q+1) (rep (q+1) 0 ++ H) (2 :: (rep (k+1) 4 ++ U))
  have eB1 : mkL (rep (2*(q+1)) 2 ++ (rep (q+1) 0 ++ H)) (2 :: (rep (k+1) 4 ++ U)) .A
      = ⟨rep (2*q+1) 2 ++ (rep (q+1) 0 ++ H), 2, 2 :: (rep (k+1) 4 ++ U), .A⟩ := by
    have : 2*(q+1) = (2*q+1)+1 := by omega
    rw [this, rep_succ]; simp [mkL, hd]
  have eB2 : mkL (rep (q+1) 0 ++ H) (rep (2*(q+1)) 3 ++ (2 :: (rep (k+1) 4 ++ U))) .A
      = ⟨rep q 0 ++ H, 0, rep (2*q+2) 3 ++ (2 :: (rep (k+1) 4 ++ U)), .A⟩ := by
    have : 2*(q+1) = 2*q+2 := by omega
    rw [this, rep_succ]; simp [mkL, hd]
  rw [eB1, eB2] at s
  have r := hq H (2 :: (rep (k+1) 4 ++ U))
  simp only [hd] at r
  have o := O4 q k (rep (2*q+2) 2 ++ H) U
  exact z.trans (s.trans (r.trans o))

/-- the odd round on a counter word with `c+1 < 2^T`: the carry run is `2^(w+1)` twos -/
theorem OroundLeft (T : Nat) (hT : ∀ q, (∃ w, w < T ∧ 2^w = q+1) → RepQ q)
    (c : Nat) (hc : c + 1 < 2^T) (k : Nat) (l0 U : List Nat) :
    Rch ⟨rep (k+1) 0 ++ 2 :: 2 :: (Left T c ++ l0), 3, U, .B⟩
        ⟨rep (k+2) 0 ++ 5 :: (Left T (c+1) ++ l0), (hd U).1, (hd U).2, .B⟩ := by
  obtain ⟨w, q, H, hw, hq, e1, e2⟩ := LAdec T 1 c hc
  have hRep := hT q ⟨w, hw, hq⟩
  have o := Oround q hRep k (H ++ l0) U
  have a1 : Left T c = rep (2*q) 2 ++ (rep (q+1) 0 ++ H) := by
    unfold Left; rw [e1]; simp
  have a2 : Left T (c+1) = rep q 0 ++ (rep (2*q+2) 2 ++ H) := by
    unfold Left; rw [e2]; simp
  rw [a1, a2]
  have b1 : rep (k+1) 0 ++ 2 :: 2 :: ((rep (2*q) 2 ++ (rep (q+1) 0 ++ H)) ++ l0)
      = rep (k+1) 0 ++ (rep (2*q+2) 2 ++ (rep (q+1) 0 ++ (H ++ l0))) := by
    have : 2*q+2 = (2*q)+1+1 := by omega
    rw [this, rep_succ, rep_succ, List.append_assoc]; simp [List.append_assoc]
  have b2 : (rep q 0 ++ (rep (2*q+2) 2 ++ H)) ++ l0 = rep q 0 ++ (rep (2*q+2) 2 ++ (H ++ l0)) := by
    simp [List.append_assoc]
  rw [b1, b2]; exact o

/-- one increment of the counter: even round then odd round, in a tail of threes -/
theorem IncT (T : Nat) (hT : ∀ q, (∃ w, w < T ∧ 2^w = q+1) → RepQ q)
    (c : Nat) (hc : c + 1 < 2^T) (k : Nat) (l0 U : List Nat) :
    Rch ⟨rep (k+1) 0 ++ 5 :: (Left T c ++ l0), 3, 3 :: U, .B⟩
        ⟨rep (k+2) 0 ++ 5 :: (Left T (c+1) ++ l0), (hd U).1, (hd U).2, .B⟩ := by
  have e := Eround k (Left T c ++ l0) (3 :: U)
  simp only [hd] at e
  exact e.trans (OroundLeft T hT c hc k l0 U)

/-- first four steps of a replay -/
theorem prelR (L0 R' : List Nat) :
    runN 4 ⟨L0, 0, 3 :: 3 :: R', .A⟩ = some ⟨0 :: 5 :: L0, 3, R', .B⟩ := by
  simp [runN, step, delta, hd]

/-- iterating the increment along a tail of threes (`2*(m+j)` cells in the tail become `2*m`) -/
theorem Chain (w : Nat) (hT : ∀ q, (∃ w', w' < w ∧ 2^w' = q+1) → RepQ q) (z0 : Nat) (hz : 2^w = z0+1)
    (H V : List Nat) : ∀ (j m c k0 : Nat), c + j ≤ z0 →
    Rch ⟨rep (k0+1) 0 ++ 5 :: (Left w c ++ H), 3, rep (2*(m+j)) 3 ++ V, .B⟩
        ⟨rep (k0+j+1) 0 ++ 5 :: (Left w (c+j) ++ H), 3, rep (2*m) 3 ++ V, .B⟩ := by
  intro j
  induction j with
  | zero => intro m c k0 _; exact Rch.refl _
  | succ j ih2 =>
    intro m c k0 hcj
    have e1 : rep (2*(m+(j+1))) 3 ++ V = 3 :: (3 :: (rep (2*(m+j)) 3 ++ V)) := by
      have : 2*(m+(j+1)) = 2*(m+j)+1+1 := by omega
      rw [this, rep_succ, rep_succ]; rfl
    have inc := IncT w hT c (by omega) k0 H (3 :: (rep (2*(m+j)) 3 ++ V))
    simp only [hd] at inc
    have h2 := ih2 m (c+1) (k0+1) (by omega)
    have e2 : c + 1 + j = c + (j+1) := by omega
    have e3 : k0 + 1 + j + 1 = k0 + (j+1) + 1 := by omega
    rw [e2, e3] at h2
    rw [e1]
    exact inc.trans h2

/-- the replay property holds for every `q+1 = 2^w` (strong induction on `w`) -/
theorem Replay : ∀ (w q : Nat), 2^w = q+1 → RepQ q := by
  intro w
  induction w using Nat.strongRecOn with
  | _ w ih =>
    intro q hq H V
    have hT : ∀ q', (∃ w', w' < w ∧ 2^w' = q'+1) → RepQ q' := by
      intro q' ⟨w', hw', h'⟩; exact ih w' hw' q' h'
    obtain ⟨z0, hz0, hl0⟩ := LA_zero w 1
    have hzq : z0 = q := by omega
    subst hzq
    obtain ⟨z1, hz1, hl1⟩ := LA_ones w 1
    have hq' : 2^w - 1 = z0 := by omega
    rw [hq'] at hl1
    have hz1' : z1 = 2*z0 := by rw [Nat.pow_succ] at hz1; omega
    subst hz1'
    have e0 : rep (2*z0+2) 3 ++ V = 3 :: 3 :: (rep (2*z0) 3 ++ V) := by
      have : 2*z0+2 = (2*z0+1)+1 := by omega
      rw [this, rep_succ, rep_succ]; rfl
    have init : runN 4 ⟨rep z0 0 ++ H, 0, rep (2*z0+2) 3 ++ V, .A⟩
        = some ⟨0 :: 5 :: (rep z0 0 ++ H), 3, rep (2*z0) 3 ++ V, .B⟩ := by
      rw [e0]; exact prelR (rep z0 0 ++ H) (rep (2*z0) 3 ++ V)
    have S0 : (⟨0 :: 5 :: (rep z0 0 ++ H), 3, rep (2*(0+z0)) 3 ++ V, .B⟩ : Cfg)
        = ⟨rep (0+1) 0 ++ 5 :: (Left w 0 ++ H), 3, rep (2*(0+z0)) 3 ++ V, .B⟩ := by
      unfold Left; rw [hl0]; simp
    have ch := Chain w hT z0 hq H V z0 0 0 0 (by omega)
    have fin := Eround z0 (Left w z0 ++ H) V
    have hLeft : Left w z0 = rep (2*z0) 2 := by unfold Left; exact hl1
    rw [hLeft] at fin
    simp only [Nat.zero_add, Nat.mul_zero, rep_zero, List.nil_append] at ch S0
    rw [hLeft] at ch
    have a1 := Rch.run 4 init
    rw [S0] at a1
    have e5 : 2 :: 2 :: (rep (2*z0) 2 ++ H) = rep (2*z0+2) 2 ++ H := by
      have : 2*z0+2 = (2*z0+1)+1 := by omega
      rw [this, rep_succ, rep_succ]; rfl
    rw [e5] at fin
    exact a1.trans (ch.trans fin)

/-! ### the main orbit on a blank tail -/

theorem pre4 (l' r : List Nat) :
    runN 4 ⟨0 :: l', 0, r, .B⟩ = some ⟨0 :: l', 3, r, .B⟩ := by
  simp [runN, step, delta, hd]

theorem Rch.pos {a b c : Cfg} (h4 : runN 4 a = some b) (h : Rch b c) :
    ∃ n, 0 < n ∧ runN n a = some c := by
  obtain ⟨m, hm⟩ := h
  exact ⟨4 + m, by omega, by rw [runN_add, h4]; exact hm⟩

theorem allT (T : Nat) : ∀ q, (∃ w, w < T ∧ 2^w = q+1) → RepQ q :=
  fun q ⟨w, _, h⟩ => Replay w q h

/-- one counter increment on a blank tail (two rounds, each preceded by 4 steps) -/
theorem MainStep (T c : Nat) (hc : c + 1 < 2^T) (k : Nat) (l0 : List Nat) :
    ∃ n, 0 < n ∧ runN n ⟨rep (k+1) 0 ++ 5 :: (Left T c ++ l0), 0, [], .B⟩
      = some ⟨rep (k+2) 0 ++ 5 :: (Left T (c+1) ++ l0), 0, [], .B⟩ := by
  have p1 := pre4 (rep k 0 ++ 5 :: (Left T c ++ l0)) []
  have e1 : (⟨rep (k+1) 0 ++ 5 :: (Left T c ++ l0), 0, [], .B⟩ : Cfg)
      = ⟨0 :: (rep k 0 ++ 5 :: (Left T c ++ l0)), 0, [], .B⟩ := by simp
  rw [e1]
  have er := Eround k (Left T c ++ l0) []
  simp only [hd] at er
  have e2 : rep (k+1) 0 ++ 2 :: 2 :: (Left T c ++ l0) = 0 :: (rep k 0 ++ 2 :: 2 :: (Left T c ++ l0)) := by simp
  rw [e2] at er
  have p2 := pre4 (rep k 0 ++ 2 :: 2 :: (Left T c ++ l0)) []
  have e3 : rep (k+1) 0 ++ 2 :: 2 :: (Left T c ++ l0) = 0 :: (rep k 0 ++ 2 :: 2 :: (Left T c ++ l0)) := e2
  have o := OroundLeft T (allT T) c hc k l0 []
  simp only [hd] at o
  rw [e3] at o
  have tot : Rch ⟨0 :: (rep k 0 ++ 5 :: (Left T c ++ l0)), 3, [], .B⟩
      ⟨rep (k+2) 0 ++ 5 :: (Left T (c+1) ++ l0), 0, [], .B⟩ :=
    er.trans ((Rch.run 4 p2).trans o)
  exact Rch.pos p1 tot

/-- zero-padding of the left list does not change the run -/
def PdL (c' c : Cfg) : Prop := c'.h = c.h ∧ c'.r = c.r ∧ c'.s = c.s ∧ ∃ i, c'.l = c.l ++ rep i 0

theorem PdL_trans {a b c : Cfg} (h1 : PdL a b) (h2 : PdL b c) : PdL a c := by
  obtain ⟨a1, a2, a3, i, a4⟩ := h1
  obtain ⟨b1, b2, b3, j, b4⟩ := h2
  refine ⟨by rw [a1, b1], by rw [a2, b2], by rw [a3, b3], j + i, ?_⟩
  rw [a4, b4, List.append_assoc, rep_add]

theorem PdL_step {c' c d' : Cfg} (h : PdL c' c) (hs : step c' = some d') :
    ∃ d, step c = some d ∧ PdL d' d := by
  obtain ⟨h1, h2, h3, i, h4⟩ := h
  unfold step at hs ⊢
  rw [h1, h3] at hs
  rcases hdel : delta c.s c.h with _ | ⟨w, dir, t⟩
  · rw [hdel] at hs; simp at hs
  · rw [hdel] at hs
    cases dir
    · -- left move
      dsimp only at hs
      injection hs with hs
      subst hs
      rcases hl : c.l with _ | ⟨x, tl⟩
      · rw [hl] at h4
        simp only [List.nil_append] at h4
        cases i with
        | zero =>
          simp only [rep_zero] at h4
          refine ⟨_, rfl, ?_, ?_, ?_, 0, ?_⟩ <;> simp [h4, h2, hl, hd]
        | succ i =>
          simp only [rep_succ] at h4
          refine ⟨_, rfl, ?_, ?_, ?_, i, ?_⟩ <;> simp [h4, h2, hl, hd]
      · rw [hl] at h4
        refine ⟨_, rfl, ?_, ?_, ?_, i, ?_⟩ <;> simp [h4, h2, hl, hd]
    · dsimp only at hs
      injection hs with hs
      subst hs
      refine ⟨_, rfl, ?_, ?_, ?_, i, ?_⟩ <;> simp [h4, h2]

theorem runN_pd : ∀ (n : Nat) {c' c d' : Cfg}, PdL c' c → runN n c' = some d' →
    ∃ d, runN n c = some d ∧ PdL d' d := by
  intro n
  induction n with
  | zero => intro c' c d' hp h; simp [runN] at h; subst h; exact ⟨c, rfl, hp⟩
  | succ n ih =>
    intro c' c d' hp h
    simp only [runN] at h
    cases hs : step c' with
    | none => rw [hs] at h; simp at h
    | some e' =>
      rw [hs] at h; simp only at h
      obtain ⟨e, he, hpe⟩ := PdL_step hp hs
      obtain ⟨d, hd, hpd⟩ := ih hpe h
      exact ⟨d, by simp only [runN]; rw [he]; exact hd, hpd⟩

theorem lt_two_pow (n : Nat) : n < 2^n := by
  induction n with
  | zero => decide
  | succ n ih => rw [Nat.pow_succ]; omega

/-- the arrival configuration for counter value `c` (the machine's head on the first blank to the right) -/
def MS (c : Nat) : Cfg := ⟨rep (c+1) 0 ++ 5 :: Left (c+2) c, 0, [], .B⟩

theorem prologue : runN 8 init = some ⟨[0, 5], 0, [], .B⟩ := by
  simp [runN, step, delta, hd, init]

theorem MS0 : PdL (MS 0) ⟨[0, 5], 0, [], .B⟩ := by
  refine ⟨rfl, rfl, rfl, 3, ?_⟩
  simp [MS, Left, LA, rep]

theorem MS_next (c : Nat) : ∃ n, 0 < n ∧ ∃ d, runN n (MS c) = some d ∧ PdL (MS (c+1)) d := by
  have hc : c + 1 < 2^(c+2) := by have := lt_two_pow (c+2); omega
  obtain ⟨n, hn, h⟩ := MainStep (c+2) c hc c []
  have h' : runN n (MS c) = some ⟨rep (c+2) 0 ++ 5 :: Left (c+2) (c+1), 0, [], .B⟩ := by
    simp only [MS]; simpa using h
  refine ⟨n, hn, _, h', ?_⟩
  refine ⟨rfl, rfl, rfl, 2^(c+2), ?_⟩
  simp only [MS, Left]
  rw [show c + 1 + 2 = (c+2) + 1 by omega, LA_ext (c+2) 1 (c+1) hc]
  simp [List.append_assoc]

theorem orbit : ∀ c, ∃ n d, c ≤ n ∧ runN n init = some d ∧ PdL (MS c) d := by
  intro c
  induction c with
  | zero => exact ⟨8, _, by omega, prologue, MS0⟩
  | succ c ih =>
    obtain ⟨n, d, hn, hr, hp⟩ := ih
    obtain ⟨m, hm, e, he, hpe⟩ := MS_next c
    obtain ⟨d2, hd2, hp2⟩ := runN_pd m hp he
    refine ⟨n + m, d2, by omega, ?_, PdL_trans hpe hp2⟩
    rw [runN_add, hr]; exact hd2

/-- THE MAIN THEOREM: the machine never halts (it runs for every number of steps). -/
theorem never_halts : ∀ n, ∃ c, runN n init = some c := by
  intro n
  obtain ⟨m, d, hm, hr, _⟩ := orbit n
  exact runN_prefix hm hr

#print axioms never_halts

end BB500019
