module

public import Mathlib.Basic.Real.Basic
import Mathlib.Tactic.Ring

public section

/-!
# Conditional finite-size correction identities

Lengths, energies and potentials are supplied in consistent units. The propositions
below concern exact real arithmetic given the explicitly stated electrostatic model.
They do not compute or verify an observed potential, a dielectric tensor, or an Ewald sum.
-/

namespace Frontier.Materials

/-- Offset between the defect-induced and model potential at the chosen far-field marker.
The first two arguments are the charged and comparison-system potentials at that marker. -/
def farOffset (charged comparison model : ℝ) : ℝ := (charged - comparison) - model

/-- Eq. 4 of Naik and Jain, using isolated and periodic model energies and the
far-field planar offset from their Eq. 6. -/
def fnvCorrection (isolated periodic charge planarOffset : ℝ) : ℝ :=
  (isolated - periodic) - charge * planarOffset

/-- Eq. 11 of Kumagai and Oba, given the separately determined anisotropic
point-charge correction and the far-region atomic-site potential offset. -/
def kumagaiObaCorrection (pointImage charge siteOffset : ℝ) : ℝ :=
  pointImage - charge * siteOffset

/-- A common potential-reference shift of charged and comparison samples cancels. -/
theorem farOffset_common_shift (charged comparison model shift : ℝ) :
    farOffset (charged + shift) (comparison + shift) model = farOffset charged comparison model := by
  unfold farOffset
  ring

/-- The FNV correction removes exactly the finite-cell error postulated by the model. -/
theorem fnv_cancels_model_error (raw target isolated periodic charge planarOffset : ℝ)
    (h : raw = target + (periodic - isolated) + charge * planarOffset) :
    raw + fnvCorrection isolated periodic charge planarOffset = target := by
  rw [h]
  unfold fnvCorrection
  ring

/-- The extended correction removes an error decomposed into a point-image term
and a far-region site offset with the published sign convention. -/
theorem kumagaiOba_cancels_model_error (raw target pointImage charge siteOffset : ℝ)
    (h : raw = target - pointImage + charge * siteOffset) :
    raw + kumagaiObaCorrection pointImage charge siteOffset = target := by
  rw [h]
  unfold kumagaiObaCorrection
  ring

/-- Conditional comparison. Model mismatch and marker mismatch remain explicit. -/
theorem methods_difference (isolated periodic pointImage charge planarOffset siteOffset : ℝ) :
    fnvCorrection isolated periodic charge planarOffset -
      kumagaiObaCorrection pointImage charge siteOffset =
      ((isolated - periodic) - pointImage) - charge * (planarOffset - siteOffset) := by
  unfold fnvCorrection kumagaiObaCorrection
  ring

/-- Equal image terms and equal measured offsets are sufficient for the two formulas
to agree. Neither equality is assumed by the definitions. -/
theorem methods_agree_when_inputs_agree
    (isolated periodic pointImage charge planarOffset siteOffset : ℝ)
    (hImage : isolated - periodic = pointImage) (hOffset : planarOffset = siteOffset) :
    fnvCorrection isolated periodic charge planarOffset =
      kumagaiObaCorrection pointImage charge siteOffset := by
  unfold fnvCorrection kumagaiObaCorrection
  rw [hImage, hOffset]

/-- A shift of the measured planar offset changes only the charge-weighted alignment. -/
theorem fnv_offset_shift (isolated periodic charge planarOffset shift : ℝ) :
    fnvCorrection isolated periodic charge (planarOffset + shift) =
      fnvCorrection isolated periodic charge planarOffset - charge * shift := by
  unfold fnvCorrection
  ring

end Frontier.Materials
