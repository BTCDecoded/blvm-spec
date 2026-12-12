import SpecLock.Attr

namespace SpecLock

/-- Block witness commitment check mirroring F_WitnessCommitmentShape (§11.1.5 / CB-009). -/
@[spec_lock "PROTOCOL.md#Formula:F_WitnessCommitmentShape"]
def validateBlockWitnessCommitment
    (hasCommitment anyWitness : Bool)
    (reservedLen : Nat)
    (digestMatches : Bool) : Bool :=
  if hasCommitment then
    decide (reservedLen = 32) && digestMatches
  else
    !anyWitness

/-- A malformed commitment or wrong reserved-value length fails even when zero transactions carry witness data. -/
@[spec_lock "PROTOCOL.md#11.1.5#commitment-without-witness"]
theorem witness_commitment_checked_without_witness_txs
    (reservedLen : Nat) (digestMatches : Bool)
    (hbad : reservedLen ≠ 32 ∨ digestMatches = false) :
    validateBlockWitnessCommitment true false reservedLen digestMatches = false := by
  cases hbad with
  | inl hlen =>
      simp [validateBlockWitnessCommitment, hlen]
  | inr hdig =>
      simp [validateBlockWitnessCommitment, hdig]

/-- Any witness item in a block with no commitment output is rejected. -/
@[spec_lock "PROTOCOL.md#11.1.5#unexpected-witness"]
theorem witness_rejected_without_commitment
    (reservedLen : Nat) (digestMatches : Bool) :
    validateBlockWitnessCommitment false true reservedLen digestMatches = false := by
  rfl

/-- No commitment output and no witness items passes. -/
@[spec_lock "PROTOCOL.md#11.1.5#no-witness-no-commitment"]
theorem witness_absent_and_uncommitted_passes
    (reservedLen : Nat) (digestMatches : Bool) :
    validateBlockWitnessCommitment false false reservedLen digestMatches = true := by
  rfl

end SpecLock
