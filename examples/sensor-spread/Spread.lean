import Std

/-! A list represents readings in arrival order. Each repeated value occupies
    its own position. All arithmetic below is over the natural numbers. -/
namespace Spread

def row (x : Nat) : List Nat → Nat
  | [] => 0
  | y :: ys => (x - y) + (y - x) + row x ys

def direct : List Nat → Nat
  | [] => 0
  | x :: xs => row x xs + direct xs

def low (t : Nat) (xs : List Nat) := xs.countP fun x => decide (x ≤ t)
def high (t : Nat) (xs : List Nat) := xs.countP fun x => decide (t < x)

def cuts (xs : List Nat) : Nat → Nat
  | 0 => 0
  | h + 1 => cuts xs h + low h xs * high h xs

theorem partition (t : Nat) (xs : List Nat) : low t xs + high t xs = xs.length := by
  induction xs with
  | nil => rfl
  | cons x xs ih =>
    unfold low high at *
    by_cases hx : x ≤ t <;> simp [List.countP_cons, hx, Nat.lt_of_not_le, Nat.not_lt] <;> omega

private theorem rowStep (h x : Nat) (xs : List Nat) :
    row (min (h+1) x) (xs.map (min (h+1))) =
      row (min h x) (xs.map (min h)) + (if x ≤ h then high h xs else low h xs) := by
  induction xs with
  | nil => simp [row, low, high]
  | cons y ys ih =>
    simp only [List.map_cons, row, ih]
    by_cases hx : x ≤ h
    · by_cases hy : h < y <;> simp [low, high, List.countP_cons, hx, hy] <;> omega
    · by_cases hy : y ≤ h <;> simp [low, high, List.countP_cons, hx, hy] <;> omega

private theorem directStep (h : Nat) (xs : List Nat) :
    direct (xs.map (min (h+1))) =
      direct (xs.map (min h)) + low h xs * high h xs := by
  induction xs with
  | nil => rfl
  | cons x xs ih =>
    simp only [List.map_cons, direct, rowStep, ih, low, high, List.countP_cons, decide_eq_true_eq]
    by_cases hx : x ≤ h
    · simp only [if_pos hx, if_neg (Nat.not_lt.mpr hx), Nat.add_zero, Nat.add_mul, Nat.one_mul]
      omega
    · simp only [if_neg hx, if_pos (Nat.lt_of_not_le hx), Nat.add_zero, Nat.mul_add, Nat.mul_one]
      omega

private theorem rowZero (xs : List Nat) : row 0 (xs.map (min 0)) = 0 := by
  induction xs <;> simp_all [row, Nat.zero_min]

private theorem directZero (xs : List Nat) : direct (xs.map (min 0)) = 0 := by
  induction xs <;> simp_all [direct, rowZero, Nat.zero_min]

private theorem clipped (xs : List Nat) (h : Nat) :
    direct (xs.map (min h)) = cuts xs h := by
  induction h with
  | zero => exact directZero xs
  | succ h ih => rw [directStep, ih, cuts]

/-- Counting pairs on opposite sides of each threshold gives the exact total. -/
theorem histogramExact (xs : List Nat) (h : Nat) (bounded : ∀ x ∈ xs, x ≤ h) :
    direct xs = cuts xs h := by
  have same : xs.map (min h) = xs := by
    induction xs with
    | nil => rfl
    | cons x xs ih =>
      simp only [List.forall_mem_cons] at bounded
      rw [List.map_cons, Nat.min_eq_right bounded.1, ih bounded.2]
  have result := clipped xs h
  rw [same] at result
  exact result

private theorem square (a b : Nat) : 4 * (a * b) ≤ (a + b) * (a + b) := by
  have ordered (x y : Nat) (h : x ≤ y) : 4 * (x * y) ≤ (x + y) * (x + y) := by
    obtain ⟨k, rfl⟩ := Nat.le.dest h
    simp only [Nat.add_mul, Nat.mul_add, Nat.mul_comm k x]
    omega
  rcases Nat.le_total a b with h | h
  · exact ordered a b h
  · rw [Nat.mul_comm a b, Nat.add_comm a b]
    exact ordered b a h

theorem bound (xs : List Nat) (h b : Nat) (size : xs.length ≤ 2 * b) :
    cuts xs h ≤ h * (b * b) := by
  induction h with
  | zero => simp [cuts]
  | succ h ih =>
    have part := partition h xs
    have step := square (low h xs) (high h xs)
    rw [part] at step
    have sq := Nat.mul_le_mul size size
    have eq : 2 * b * (2 * b) = 4 * (b * b) := by
      rw [Nat.mul_mul_mul_comm, show 2 * 2 = 4 by rfl]
    rw [eq] at sq
    rw [cuts, Nat.succ_mul]
    omega

/-- Up to 512 readings, even the largest possible numerator fits in 32 bits. -/
theorem safe512 (xs : List Nat) (size : xs.length ≤ 512) (width : ∀ x ∈ xs, x ≤ 65535) :
    direct xs < 2^32 := by
  rw [histogramExact xs _ width]
  exact Nat.lt_of_le_of_lt (bound xs 65535 256 size) (by decide)

def extremes (a b h : Nat) := List.replicate a 0 ++ List.replicate b h

private theorem ends (a b h k : Nat) (hk : k ≤ h) :
    cuts (extremes a b h) k = k * (a * b) := by
  induction k with
  | zero => simp [cuts]
  | succ k ih =>
    have lt : k < h := hk
    rw [cuts, ih (by omega), Nat.succ_mul]
    simp [extremes, low, high, List.countP_append, List.countP_replicate, lt, Nat.not_le_of_lt lt]

/-- The next size already has a concrete overflow witness. -/
theorem fails513 : ∃ xs : List Nat, xs.length = 513 ∧ (∀ x ∈ xs, x ≤ 65535) ∧
    direct xs = 4311678720 ∧ 2^32 ≤ direct xs := by
  let xs := extremes 256 257 65535
  have width : ∀ x ∈ xs, x ≤ 65535 := by
    intro x hx
    simp only [xs, extremes, List.mem_append, List.mem_replicate] at hx
    omega
  have len : xs.length = 513 := by
    simp only [xs, extremes, List.length_append, List.length_replicate]
  refine ⟨xs, len, width, ?_⟩
  rw [histogramExact xs _ width, ends 256 257 65535 65535 (Nat.le_refl _)]
  decide

#print axioms histogramExact
#print axioms bound
#print axioms safe512
#print axioms fails513
end Spread
