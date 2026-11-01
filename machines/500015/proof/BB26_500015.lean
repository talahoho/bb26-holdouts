/-!
# Holdout line 500015:  `1RB3LA5RA1RA5RB2LA_2LB1LA4LA3RB---2RA`

Lean 4 (core only, no Mathlib).  **COMPLETE NON-HALTING PROOF** (`never_halts`).

The only halting transition is `B` reading `4`.  Cell symbols are named by what they do:
`3 = x`, `2 = y` ("unprocessed" U) and `1 = X`, `5 = Y` ("processed" P); `4` is a marker.

`Cc r` (r ≥ 0, q = r+3): state A, head on a blank, to its right `3^q` then `(2 2 3 2 3)^r` then `2`; blank elsewhere.
Main rule (`round`): `Cc r` reaches `Cc (r+1)` in exactly `6r²+40r+51` steps.
Consequently `Cc r` is first reached at step `2r³+17r²+32r+13` (`R_law`); in terms of q = r+3 this is the
time `2q³-q²-16q+16` at which the tape first extends to cell `-q`.

Structure of one round (all lemmas for symbolic parameters):
* `AR`/`AL`: A sweeping right over unprocessed cells (3→1, 2→5) / left over processed cells (1→3, 5→2).
* `Sc i n l0`: A has just turned at the left edge of a growing prefix; a marker `4` sits in the periodic word.
  `bounce`: `Sc i (n+1)` → `Sc (i+1) n` in `12i+21` steps (right sweep, a 10-step zig-zag that moves the marker
  5 cells, left sweep back, new turn one cell further left).  `chain` iterates it.
* the end of the word (marker falls off the right end): `end1` (extends the word by `y x y`), `end2`
  (full-tape bounce, appends `X y`), `end3` (final bounce, converts everything back, lands on the left blank).
-/
namespace BB500015

inductive St | A | B deriving DecidableEq
inductive Dir | L | R

def delta : St → Nat → Option (Nat × Dir × St)
  | .A, 0 => some (1, .R, .B)
  | .A, 1 => some (3, .L, .A)
  | .A, 2 => some (5, .R, .A)
  | .A, 3 => some (1, .R, .A)
  | .A, 4 => some (5, .R, .B)
  | .A, 5 => some (2, .L, .A)
  | .B, 0 => some (2, .L, .B)
  | .B, 1 => some (1, .L, .A)
  | .B, 2 => some (4, .L, .A)
  | .B, 3 => some (3, .R, .B)
  | .B, 5 => some (2, .R, .A)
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

theorem seq {n m : Nat} {c c1 c2 : Cfg} (h1 : runN n c = some c1) (h2 : runN m c1 = some c2) :
    runN (n + m) c = some c2 := by rw [runN_add, h1]; exact h2

theorem cast_run {n m : Nat} {c : Cfg} {o : Option Cfg} (e : n = m) (h : runN n c = o) :
    runN m c = o := e ▸ h

macro "nl" : tactic => `(tactic| (simp only [Nat.mul_add, Nat.add_mul, Nat.mul_one, Nat.one_mul, Nat.mul_assoc]; omega))

/-! ### words and sweeps -/

/-- unprocessed ↔ processed -/
def bar : Nat → Nat | 2 => 5 | 3 => 1 | n => n
def unbar : Nat → Nat | 5 => 2 | 1 => 3 | n => n

/-- the periodic word block `y y x y x`, `i` times -/
def blk : Nat → List Nat
  | 0 => []
  | i+1 => [2,2,3,2,3] ++ blk i

@[simp] theorem blk_zero : blk 0 = [] := rfl
@[simp] theorem blk_succ (i : Nat) : blk (i+1) = [2,2,3,2,3] ++ blk i := rfl

theorem blk_snoc (i : Nat) : blk i ++ [2,2,3,2,3] = blk (i+1) := by
  induction i with
  | zero => simp
  | succ i ih => simp only [blk_succ, List.append_assoc] at ih ⊢; rw [ih]

theorem blk_length (i : Nat) : (blk i).length = 5 * i := by
  induction i with
  | zero => simp
  | succ i ih => simp [ih]; omega

def IsU (u : List Nat) : Prop := ∀ x ∈ u, x = 2 ∨ x = 3
def IsP (v : List Nat) : Prop := ∀ x ∈ v, x = 1 ∨ x = 5

theorem isU_append {a b : List Nat} (ha : IsU a) (hb : IsU b) : IsU (a ++ b) := by
  intro x hx; rcases List.mem_append.mp hx with h | h
  · exact ha x h
  · exact hb x h
theorem isU_rep (k : Nat) : IsU (rep k 3) := by
  intro x hx; simp [rep, List.mem_replicate] at hx; right; exact hx.2
theorem isU_blk (i : Nat) : IsU (blk i) := by
  induction i with
  | zero => intro x hx; simp at hx
  | succ i ih =>
    simp only [blk_succ]
    exact isU_append (by intro x hx; simp at hx; omega) ih
theorem isU_lit {u : List Nat} (h : ∀ x ∈ u, x = 2 ∨ x = 3) : IsU u := h

theorem isP_map_bar_rev {u : List Nat} (hu : IsU u) : IsP ((u.map bar).reverse) := by
  intro x hx
  simp only [List.mem_reverse, List.mem_map] at hx
  obtain ⟨y, hy, rfl⟩ := hx
  rcases hu y hy with rfl | rfl <;> simp [bar]
theorem isP_append {a b : List Nat} (ha : IsP a) (hb : IsP b) : IsP (a ++ b) := by
  intro x hx; rcases List.mem_append.mp hx with h | h
  · exact ha x h
  · exact hb x h
theorem isP_lit {v : List Nat} (h : ∀ x ∈ v, x = 1 ∨ x = 5) : IsP v := h

theorem unbar_bar {u : List Nat} (hu : IsU u) : (u.map bar).map unbar = u := by
  induction u with
  | nil => rfl
  | cons x u ih =>
    have hx := hu x (by simp)
    have hu' : IsU u := fun y hy => hu y (by simp [hy])
    simp only [List.map_cons]
    rw [ih hu']
    rcases hx with rfl | rfl <;> simp [bar, unbar]

/-- `rev (map unbar (rev (map bar u)))` collapses back to `u`. -/
theorem unb_rev {u : List Nat} (hu : IsU u) :
    ((((u.map bar).reverse).map unbar).reverse) = u := by
  rw [List.map_reverse, List.reverse_reverse, unbar_bar hu]

def mkR (l r : List Nat) (s : St) : Cfg := ⟨l, (hd r).1, (hd r).2, s⟩
def mkL (l r : List Nat) (s : St) : Cfg := ⟨(hd l).2, (hd l).1, r, s⟩

theorem stepAR (x : Nat) (hx : x = 2 ∨ x = 3) (l r : List Nat) :
    step (mkR l (x :: r) .A) = some (mkR (bar x :: l) r .A) := by
  rcases hx with rfl | rfl <;> simp [step, mkR, delta, hd, bar]

theorem stepAL (x : Nat) (hx : x = 1 ∨ x = 5) (l r : List Nat) :
    step (mkL (x :: l) r .A) = some (mkL l (unbar x :: r) .A) := by
  rcases hx with rfl | rfl <;> simp [step, mkL, delta, hd, unbar]

/-- A sweeping right over unprocessed cells turns each 3→1, 2→5 (one step per cell). -/
theorem AR : ∀ (u l r : List Nat), IsU u →
    runN u.length (mkR l (u ++ r) .A) = some (mkR ((u.map bar).reverse ++ l) r .A) := by
  intro u
  induction u with
  | nil => intro l r _; simp [runN]
  | cons x u ih =>
    intro l r hu
    have hx := hu x (by simp)
    have hu' : IsU u := fun y hy => hu y (by simp [hy])
    have h := ih (bar x :: l) r hu'
    rw [List.length_cons, runN_succ, List.cons_append, stepAR x hx]
    simp only [Option.bind]
    rw [h]
    simp [List.reverse_cons, List.append_assoc]

/-- A sweeping left over processed cells turns each 1→3, 5→2. -/
theorem AL : ∀ (v l r : List Nat), IsP v →
    runN v.length (mkL (v ++ l) r .A) = some (mkL l ((v.map unbar).reverse ++ r) .A) := by
  intro v
  induction v with
  | nil => intro l r _; simp [runN]
  | cons x v ih =>
    intro l r hv
    have hx := hv x (by simp)
    have hv' : IsP v := fun y hy => hv y (by simp [hy])
    have h := ih l (unbar x :: r) hv'
    rw [List.length_cons, runN_succ, List.cons_append, stepAL x hx]
    simp only [Option.bind]
    rw [h]
    simp [List.reverse_cons, List.append_assoc]

/-- B moving right over `k` threes leaves them unchanged. -/
theorem BR3 : ∀ k l r, runN k (mkR l (rep k 3 ++ r) .B) = some (mkR (rep k 3 ++ l) r .B) := by
  intro k
  induction k with
  | zero => intro l r; simp [runN]
  | succ k ih =>
    intro l r
    have h := ih (3 :: l) r
    rw [runN_succ, rep_succ, List.cons_append]
    have e : step (mkR l (3 :: (rep k 3 ++ r)) .B) = some (mkR (3 :: l) (rep k 3 ++ r) .B) := by
      simp [step, mkR, delta, hd]
    rw [e]; simp only [Option.bind]; rw [h, rep_snoc]; simp

/-! ### fixed-length pieces (symbolic contexts) -/

/-- the marker `4` jumps over `x y x y` and lands on the second `y` of the next block: 10 steps -/
theorem ZIG (L rest : List Nat) :
    runN 10 ⟨L, 4, [3,2,3,2,2] ++ rest, .A⟩ = some ⟨[1,5,1,5] ++ L, 5, 4 :: rest, .A⟩ := by
  simp [runN, step, delta, hd]

/-- the marker meets the right end of the word (`x y x y`, then blank): 18 steps -/
theorem HEND (L : List Nat) :
    runN 18 ⟨L, 4, [3,2,3,2], .A⟩ = some ⟨[5,5,1,5,1,5] ++ L, 1, [2], .A⟩ := by
  simp [runN, step, delta, hd]

/-- A arrives at the blank right end (no marker): 3 steps, writes `X y` -/
theorem H2 (l : List Nat) :
    runN 3 ⟨l, 0, [], .A⟩ = some (mkL l [1,2] .A) := by
  simp [runN, step, delta, hd, mkL]

/-- first bounce of a round (marker right next to the head): 27 steps -/
theorem S0toS1 (s : Nat) (l0 : List Nat) :
    runN 27 ⟨3 :: 3 :: rep (s+2) 3 ++ 1 :: l0, 3, [4,2,3,2,3,2,2,3,2,3] ++ blk s ++ [2], .A⟩
      = some ⟨1 :: rep (s+2) 3 ++ 1 :: l0, 3, [3,2,2,3,2,3,2,4,3,2,3] ++ blk s ++ [2], .A⟩ := by
  simp [runN, step, delta, hd]

/-! ### the bounce -/

/-- `Sc i n l0`: A has just turned at the left edge of the processed-prefix; the head is on an `x`;
    to its right `x^i`, `i` blocks, `y`, then the marker `4`, then `x y x`, `n` blocks and the last `y`. -/
def Sc (i n : Nat) (l0 : List Nat) : Cfg :=
  ⟨1 :: rep (n+2) 3 ++ 1 :: l0, 3, rep i 3 ++ blk i ++ [2,4,3,2,3] ++ blk n ++ [2], .A⟩

/-- the word swept by one bounce -/
def U1 (i : Nat) : List Nat := rep (i+1) 3 ++ blk i ++ [2]

theorem isU_U1 (i : Nat) : IsU (U1 i) :=
  isU_append (isU_append (isU_rep _) (isU_blk _)) (by intro x hx; simp at hx; omega)

theorem U1_length (i : Nat) : (U1 i).length = 6*i+2 := by
  simp [U1, rep, blk_length]; omega

theorem U1_tail (i : Nat) (T : List Nat) :
    U1 i ++ [2,3,2,3,2] ++ T = rep (i+1) 3 ++ blk (i+1) ++ [2] ++ T := by
  rw [← blk_snoc i]; simp [U1, List.append_assoc]

theorem bounce (i n : Nat) (l0 : List Nat) :
    runN (12*i+21) (Sc i (n+1) l0) = some (Sc (i+1) n l0) := by
  have hU := isU_U1 i
  have hlen := U1_length i
  have e0 : Sc i (n+1) l0 = mkR (1 :: rep (n+3) 3 ++ 1 :: l0)
      (U1 i ++ (4 :: ([3,2,3,2,2] ++ ([3,2,3] ++ blk n ++ [2])))) .A := by
    simp [Sc, mkR, hd, U1, List.append_assoc]
  have s1 := AR (U1 i) (1 :: rep (n+3) 3 ++ 1 :: l0) (4 :: ([3,2,3,2,2] ++ ([3,2,3] ++ blk n ++ [2]))) hU
  have s2 := ZIG (((U1 i).map bar).reverse ++ (1 :: rep (n+3) 3 ++ 1 :: l0)) ([3,2,3] ++ blk n ++ [2])
  have hP : IsP ([5,1,5,1,5] ++ ((U1 i).map bar).reverse ++ [1]) :=
    isP_append (isP_append (isP_lit (by intro x hx; simp at hx; omega)) (isP_map_bar_rev hU))
      (isP_lit (by intro x hx; simp at hx; omega))
  have s3 := AL ([5,1,5,1,5] ++ ((U1 i).map bar).reverse ++ [1]) (rep (n+3) 3 ++ 1 :: l0)
    (4 :: ([3,2,3] ++ blk n ++ [2])) hP
  have eR : ((([5,1,5,1,5] ++ ((U1 i).map bar).reverse ++ [1]).map unbar).reverse) = [3] ++ U1 i ++ [2,3,2,3,2] := by
    have h := unb_rev hU
    simp only [List.map_append, List.reverse_append]
    rw [h]; simp [unbar]
  have s4 : runN 1 (mkL (rep (n+3) 3 ++ 1 :: l0) ([3] ++ U1 i ++ [2,3,2,3,2] ++ 4 :: ([3,2,3] ++ blk n ++ [2])) .A)
      = some ⟨1 :: rep (n+2) 3 ++ 1 :: l0, 3, U1 i ++ [2,3,2,3,2] ++ 4 :: ([3,2,3] ++ blk n ++ [2]), .A⟩ := by
    simp [runN, step, delta, hd, mkL, List.append_assoc]
  have hlenv : ([5,1,5,1,5] ++ ((U1 i).map bar).reverse ++ [1]).length = 6*i+8 := by
    simp [hlen]
  rw [e0]
  have m1 : mkR (((U1 i).map bar).reverse ++ (1 :: rep (n+3) 3 ++ 1 :: l0))
        (4 :: ([3,2,3,2,2] ++ ([3,2,3] ++ blk n ++ [2]))) .A
      = ⟨((U1 i).map bar).reverse ++ (1 :: rep (n+3) 3 ++ 1 :: l0), 4,
          [3,2,3,2,2] ++ ([3,2,3] ++ blk n ++ [2]), .A⟩ := by simp [mkR, hd]
  have m2 : (⟨[1,5,1,5] ++ (((U1 i).map bar).reverse ++ (1 :: rep (n+3) 3 ++ 1 :: l0)), 5,
        4 :: ([3,2,3] ++ blk n ++ [2]), .A⟩ : Cfg)
      = mkL ([5,1,5,1,5] ++ ((U1 i).map bar).reverse ++ [1] ++ (rep (n+3) 3 ++ 1 :: l0))
          (4 :: ([3,2,3] ++ blk n ++ [2])) .A := by
    simp [mkL, hd, List.append_assoc]
  rw [m1] at s1
  rw [← m2] at s3
  rw [eR] at s3
  have tot := seq s1 (seq s2 (seq s3 s4))
  have eS : Sc (i+1) n l0 = ⟨1 :: rep (n+2) 3 ++ 1 :: l0, 3,
      U1 i ++ [2,3,2,3,2] ++ 4 :: ([3,2,3] ++ blk n ++ [2]), .A⟩ := by
    rw [U1_tail i (4 :: ([3,2,3] ++ blk n ++ [2]))]
    simp [Sc, List.append_assoc]
  rw [eS]
  exact cast_run (by omega) tot

theorem chain : ∀ (m i n : Nat) (l0 : List Nat),
    runN (12*i*m + 6*m*m + 15*m) (Sc i (n+m) l0) = some (Sc (i+m) n l0) := by
  intro m
  induction m with
  | zero => intro i n l0; simp [runN]
  | succ m ih =>
    intro i n l0
    have h1 := bounce i (n+m) l0
    have h2 := ih (i+1) n l0
    have e : n + (m+1) = n + m + 1 := by omega
    rw [e]
    have := seq h1 h2
    rw [show i + 1 + m = i + (m+1) by omega] at this
    exact cast_run (by nl) this

/-! ### the end of the round -/

def E1 (t : Nat) (l0 : List Nat) : Cfg :=
  ⟨1 :: 3 :: 1 :: l0, 3, rep t 3 ++ blk t ++ [2,2,3,2], .A⟩
def E2 (t : Nat) (l0 : List Nat) : Cfg :=
  ⟨1 :: 1 :: l0, 3, rep (t+1) 3 ++ blk t ++ [2,2,3,2,1,2], .A⟩
/-- `Cc r` (q = r+3): A on a blank, right of it `3^q (2 2 3 2 3)^r 2`. -/
def Cc (r : Nat) : Cfg := ⟨[], 0, rep (r+3) 3 ++ blk r ++ [2], .A⟩

/-- the marker falls off the right end; the word is extended by `y x y`. -/
theorem end1 (i : Nat) (l0 : List Nat) :
    runN (12*i+31) (Sc i 0 l0) = some (E1 (i+1) l0) := by
  have hU := isU_U1 i
  have hlen := U1_length i
  have e0 : Sc i 0 l0 = mkR (1 :: rep 2 3 ++ 1 :: l0) (U1 i ++ (4 :: [3,2,3,2])) .A := by
    simp [Sc, mkR, hd, U1, List.append_assoc]
  have s1 := AR (U1 i) (1 :: rep 2 3 ++ 1 :: l0) (4 :: [3,2,3,2]) hU
  have s2 := HEND (((U1 i).map bar).reverse ++ (1 :: rep 2 3 ++ 1 :: l0))
  have hP : IsP ([1,5,5,1,5,1,5] ++ ((U1 i).map bar).reverse ++ [1]) :=
    isP_append (isP_append (isP_lit (by intro x hx; simp at hx; omega)) (isP_map_bar_rev hU))
      (isP_lit (by intro x hx; simp at hx; omega))
  have s3 := AL ([1,5,5,1,5,1,5] ++ ((U1 i).map bar).reverse ++ [1]) (3 :: 3 :: 1 :: l0) [2] hP
  have eR : ((([1,5,5,1,5,1,5] ++ ((U1 i).map bar).reverse ++ [1]).map unbar).reverse)
      = [3] ++ U1 i ++ [2,3,2,3,2,2,3] := by
    have h := unb_rev hU
    simp only [List.map_append, List.reverse_append]
    rw [h]; simp [unbar]
  have s4 : runN 1 (mkL (3 :: 3 :: 1 :: l0) ([3] ++ U1 i ++ [2,3,2,3,2,2,3] ++ [2]) .A)
      = some ⟨1 :: 3 :: 1 :: l0, 3, U1 i ++ [2,3,2,3,2,2,3] ++ [2], .A⟩ := by
    simp [runN, step, delta, hd, mkL, List.append_assoc]
  have hlenv : ([1,5,5,1,5,1,5] ++ ((U1 i).map bar).reverse ++ [1]).length = 6*i+10 := by
    simp [hlen]
  rw [e0]
  have m1 : mkR (((U1 i).map bar).reverse ++ (1 :: rep 2 3 ++ 1 :: l0)) (4 :: [3,2,3,2]) .A
      = ⟨((U1 i).map bar).reverse ++ (1 :: rep 2 3 ++ 1 :: l0), 4, [3,2,3,2], .A⟩ := by
    simp [mkR, hd]
  have m2 : (⟨[5,5,1,5,1,5] ++ (((U1 i).map bar).reverse ++ (1 :: rep 2 3 ++ 1 :: l0)), 1, [2], .A⟩ : Cfg)
      = mkL ([1,5,5,1,5,1,5] ++ ((U1 i).map bar).reverse ++ [1] ++ (3 :: 3 :: 1 :: l0)) [2] .A := by
    simp [mkL, hd, List.append_assoc]
  rw [m1] at s1
  rw [← m2] at s3
  rw [eR] at s3
  have tot := seq s1 (seq s2 (seq s3 s4))
  have eS : E1 (i+1) l0 = ⟨1 :: 3 :: 1 :: l0, 3, U1 i ++ [2,3,2,3,2,2,3] ++ [2], .A⟩ := by
    have e := U1_tail i [2,3,2]
    simp only [E1]
    simp only [List.append_assoc, List.cons_append, List.nil_append] at e ⊢
    rw [e]
  rw [eS]
  exact cast_run (by omega) tot

def U2 (t : Nat) : List Nat := rep (t+1) 3 ++ blk t ++ [2,2,3,2]
theorem isU_U2 (t : Nat) : IsU (U2 t) :=
  isU_append (isU_append (isU_rep _) (isU_blk _)) (by intro x hx; simp at hx; omega)
theorem U2_length (t : Nat) : (U2 t).length = 6*t+5 := by
  simp [U2, rep, blk_length]; omega

/-- full-tape bounce (no marker): the last cell is blank; `X y` is appended. -/
theorem end2 (t : Nat) (l0 : List Nat) :
    runN (12*t+15) (E1 t l0) = some (E2 t l0) := by
  have hU := isU_U2 t
  have hlen := U2_length t
  have e0 : E1 t l0 = mkR (1 :: 3 :: 1 :: l0) (U2 t ++ []) .A := by
    simp [E1, mkR, hd, U2, List.append_assoc]
  have s1 := AR (U2 t) (1 :: 3 :: 1 :: l0) [] hU
  have s2 := H2 (((U2 t).map bar).reverse ++ (1 :: 3 :: 1 :: l0))
  have hP : IsP (((U2 t).map bar).reverse ++ [1]) :=
    isP_append (isP_map_bar_rev hU) (isP_lit (by intro x hx; simp at hx; omega))
  have s3 := AL (((U2 t).map bar).reverse ++ [1]) (3 :: 1 :: l0) [1,2] hP
  have eR : (((((U2 t).map bar).reverse ++ [1]).map unbar).reverse) = [3] ++ U2 t := by
    have h := unb_rev hU
    simp only [List.map_append, List.reverse_append]
    rw [h]; simp [unbar]
  have s4 : runN 1 (mkL (3 :: 1 :: l0) ([3] ++ U2 t ++ [1,2]) .A)
      = some ⟨1 :: 1 :: l0, 3, U2 t ++ [1,2], .A⟩ := by
    simp [runN, step, delta, hd, mkL, List.append_assoc]
  have hlenv : (((U2 t).map bar).reverse ++ [1]).length = 6*t+6 := by simp [hlen]
  rw [e0]
  have m1 : mkR (((U2 t).map bar).reverse ++ (1 :: 3 :: 1 :: l0)) [] .A
      = ⟨((U2 t).map bar).reverse ++ (1 :: 3 :: 1 :: l0), 0, [], .A⟩ := by simp [mkR, hd]
  have m2 : mkL (((U2 t).map bar).reverse ++ (1 :: 3 :: 1 :: l0)) [1,2] .A
      = mkL ((((U2 t).map bar).reverse ++ [1]) ++ (3 :: 1 :: l0)) [1,2] .A := by
    simp [List.append_assoc]
  rw [m1] at s1
  rw [m2] at s2
  rw [eR] at s3
  have tot := seq s1 (seq s2 (seq s3 s4))
  have eS : E2 t l0 = ⟨1 :: 1 :: l0, 3, U2 t ++ [1,2], .A⟩ := by
    simp [E2, U2, List.append_assoc]
  rw [eS]
  exact cast_run (by omega) tot

def U3 (t : Nat) : List Nat := rep (t+2) 3 ++ blk t ++ [2,2,3,2]
theorem isU_U3 (t : Nat) : IsU (U3 t) :=
  isU_append (isU_append (isU_rep _) (isU_blk _)) (by intro x hx; simp at hx; omega)
theorem U3_length (t : Nat) : (U3 t).length = 6*t+6 := by
  simp [U3, rep, blk_length]; omega

/-- final bounce: stops at the leftover `X`, then everything is converted back; A lands on the left blank. -/
theorem end3 (t : Nat) :
    runN (12*t+15) (E2 t []) = some (Cc (t+1)) := by
  have hU := isU_U3 t
  have hlen := U3_length t
  have e0 : E2 t [] = mkR [1,1] (U3 t ++ [1,2]) .A := by
    simp [E2, mkR, hd, U3, List.append_assoc]
  have s1 := AR (U3 t) [1,1] [1,2] hU
  have hP : IsP ([1] ++ ((U3 t).map bar).reverse ++ [1,1]) :=
    isP_append (isP_append (isP_lit (by intro x hx; simp at hx; omega)) (isP_map_bar_rev hU))
      (isP_lit (by intro x hx; simp at hx; omega))
  have s3 := AL ([1] ++ ((U3 t).map bar).reverse ++ [1,1]) [] [2] hP
  have eR : ((([1] ++ ((U3 t).map bar).reverse ++ [1,1]).map unbar).reverse) = [3,3] ++ U3 t ++ [3] := by
    have h := unb_rev hU
    simp only [List.map_append, List.reverse_append]
    rw [h]; simp [unbar]
  have hlenv : ([1] ++ ((U3 t).map bar).reverse ++ [1,1]).length = 6*t+9 := by simp [hlen]
  rw [e0]
  have m1 : mkR (((U3 t).map bar).reverse ++ [1,1]) [1,2] .A
      = mkL ([1] ++ ((U3 t).map bar).reverse ++ [1,1] ++ []) [2] .A := by
    simp [mkR, mkL, hd, List.append_assoc]
  rw [m1] at s1
  rw [eR] at s3
  have tot := seq s1 s3
  have eS : Cc (t+1) = mkL [] ([3,3] ++ U3 t ++ [3] ++ [2]) .A := by
    have e := blk_snoc t
    simp only [Cc, mkL, hd, U3]
    rw [← e]
    simp [List.append_assoc]
  rw [eS]
  exact cast_run (by omega) tot

/-! ### the prelude of a round and the round itself -/

theorem pre (s : Nat) : runN (s+34) (Cc (s+2)) = some (Sc 1 s []) := by
  have p1 : runN 1 (Cc (s+2)) = some (mkR [1] (rep (s+5) 3 ++ (blk (s+2) ++ [2])) .B) := by
    simp [Cc, runN, step, delta, hd, mkR, List.append_assoc]
  have p2 := BR3 (s+5) [1] (blk (s+2) ++ [2])
  have p3 : runN 1 (mkR (rep (s+5) 3 ++ [1]) (blk (s+2) ++ [2]) .B)
      = some ⟨3 :: 3 :: rep (s+2) 3 ++ 1 :: [], 3, [4,2,3,2,3,2,2,3,2,3] ++ blk s ++ [2], .A⟩ := by
    simp [runN, step, delta, hd, mkR, List.append_assoc]
  have p4 := S0toS1 s []
  have eS : Sc 1 s [] = ⟨1 :: rep (s+2) 3 ++ 1 :: [], 3, [3,2,2,3,2,3,2,4,3,2,3] ++ blk s ++ [2], .A⟩ := by
    simp [Sc, List.append_assoc]
  rw [eS]
  exact cast_run (by omega) (seq p1 (seq p2 (seq p3 p4)))

def tm (r : Nat) : Nat := 6*r*r + 40*r + 51

/-- one round of the machine: `Cc r` → `Cc (r+1)` in `6r²+40r+51` steps (q = r+3 ≥ 5, i.e. r = s+2). -/
theorem round_gen (s : Nat) : Reach (tm (s+2)) (Cc (s+2)) (Cc (s+3)) := by
  have h1 := pre s
  have h2 := chain s 1 0 []
  rw [Nat.zero_add] at h2
  have h3 := end1 (1+s) []
  have h4 := end2 (s+2) []
  have h5 := end3 (s+2)
  rw [show 1 + s + 1 = s + 2 by omega] at h3
  have tot := seq h1 (seq h2 (seq h3 (seq h4 h5)))
  unfold Reach tm
  exact cast_run (by nl) tot

theorem round_zero : Reach (tm 0) (Cc 0) (Cc 1) := by
  unfold Reach tm Cc; decide

theorem round_one : Reach (tm 1) (Cc 1) (Cc 2) := by
  unfold Reach tm Cc; decide

theorem round (r : Nat) : Reach (tm r) (Cc r) (Cc (r+1)) := by
  match r with
  | 0 => exact round_zero
  | 1 => exact round_one
  | s+2 => exact round_gen s

theorem prologue : Reach 13 init (Cc 0) := by
  unfold Reach init Cc; decide

def ns : Nat → Nat
  | 0 => 13
  | k+1 => ns k + tm k

theorem ns_ge (k : Nat) : k ≤ ns k := by
  induction k with
  | zero => exact Nat.zero_le _
  | succ k ih => simp only [ns, tm]; omega

theorem orbit : ∀ k, Reach (ns k) init (Cc k) := by
  intro k
  induction k with
  | zero => exact prologue
  | succ k ih =>
    have := ih.trans (round k)
    exact Reach.cast (by simp only [ns]) this

/-- THE MAIN THEOREM: the machine never halts (it runs for every number of steps). -/
theorem never_halts : ∀ n, ∃ c, runN n init = some c := by
  intro n
  exact runN_prefix (ns_ge n) (orbit n)

/-- `Cc r` is reached exactly at step `2r³+17r²+32r+13`; with q = r+3 the tape first reaches cell `-q`
    at step `2q³-q²-16q+16`. -/
theorem R_law : ∀ k, ns k = 2*k*k*k + 17*k*k + 32*k + 13 := by
  intro k
  induction k with
  | zero => decide
  | succ k ih => simp only [ns, tm]; rw [ih]; nl

theorem Cc_reached (r : Nat) : Reach (2*r*r*r + 17*r*r + 32*r + 13) init (Cc r) := by
  have h := orbit r
  rw [R_law r] at h
  exact h

#print axioms never_halts
#print axioms Cc_reached

end BB500015
