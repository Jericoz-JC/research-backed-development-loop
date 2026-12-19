import Std
theorem remUp (n d : Nat) (hd : 0 < d) :
    (n+d-1)/d = n/d + (if n%d = 0 then 0 else 1) := by
  have h := Nat.mod_add_div n d
  rw [Nat.mul_comm d] at h
  have r := Nat.mod_lt n hd
  split <;> apply Nat.div_eq_of_lt_le <;> simp only [Nat.add_mul, Nat.one_mul, Nat.zero_mul] <;> omega

theorem guardUp (n d : Nat) (hd : 0 < d) :
    (n+d-1)/d = if n = 0 then 0 else (n-1)/d+1 := by
  split
  case isTrue => apply Nat.div_eq_of_lt <;> omega
  case isFalse => rw [show n+d-1 = n-1+d by omega, Nat.add_div_right _ hd]

theorem boundUp (n d : Nat) (hd : 0 < d) : (n+d-1)/d <= n := by
  rw [guardUp n d hd]
  have := Nat.div_le_self (n-1) d
  split <;> omega

#print remUp
#print guardUp
#print boundUp
#print axioms remUp
#print axioms guardUp
#print axioms boundUp
