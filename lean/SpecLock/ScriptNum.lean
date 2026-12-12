import SpecLock.Attr

namespace SpecLock

/-- Default maximum byte width for script numeric operands (§5.4.5). -/
@[spec_lock "PROTOCOL.md#5.4.5#L_num_default"]
def L_num_default : Nat := 4

/-- Maximum byte width for locktime script numeric operands (CLTV/CSV, §5.4.5). -/
@[spec_lock "PROTOCOL.md#5.4.5#L_num_locktime"]
def L_num_locktime : Nat := 5

/-- Width check for a script integer operand against a maximum byte width. -/
@[spec_lock "PROTOCOL.md#5.4.5#scriptNumWidthValid"]
def scriptNumWidthValid (byteLen maxWidth : Nat) : Bool :=
  decide (byteLen ≤ maxWidth)

theorem scriptNum_default_accepts_4 : scriptNumWidthValid 4 L_num_default = true := by
  decide

theorem scriptNum_default_rejects_5 : scriptNumWidthValid 5 L_num_default = false := by
  decide

theorem scriptNum_locktime_accepts_5 : scriptNumWidthValid 5 L_num_locktime = true := by
  decide

theorem scriptNum_locktime_rejects_6 : scriptNumWidthValid 6 L_num_locktime = false := by
  decide

theorem scriptNum_default_subsumed_by_locktime (byteLen : Nat)
    (h : scriptNumWidthValid byteLen L_num_default = true) :
    scriptNumWidthValid byteLen L_num_locktime = true := by
  simp only [scriptNumWidthValid, L_num_default, L_num_locktime, decide_eq_true_eq] at *
  omega

end SpecLock
