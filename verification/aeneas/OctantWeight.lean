import FrontierKernels

namespace frontier_kernels
open Aeneas Aeneas.Std

private def expectedWeight (h k m : Bool) : I32 :=
  match [h, k, m].count true with
  | 0 => 1#i32
  | 1 => 2#i32
  | 2 => 4#i32
  | _ => 8#i32

theorem translated_octant_weight_count (h k m : Bool) :
    cubic.octant_weight h k m = .ok (expectedWeight h k m) := by
  cases h <;> cases k <;> cases m <;> rfl

#print axioms translated_octant_weight_count
end frontier_kernels
