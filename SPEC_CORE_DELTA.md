# BLVM Consensus — Intentional Deviations from Bitcoin Core

This document records every place where `blvm-consensus` deliberately differs from
Bitcoin Core's behaviour, along with the rationale and the formal-verification status
of each deviation.

All deviations are **intentional** and have been reviewed for consensus-safety.
Nothing here implies a consensus *incompatibility* with Bitcoin Core on a block a
supported network can produce. Compact targets, retarget products, and inverted
difficulty periods follow Core.

---

## D-01 — Signed `Integer` type for economic values

| Field | Detail |
|---|---|
| Bitcoin Core | `int64_t` for amounts, subsidies, fees (implicit non-negativity enforced by assertion) |
| BLVM | `Integer` (alias for `i64`) with explicit `#[ensures(result >= 0)]` postconditions |
| Files | `economic.rs`, `lib.rs` |
| Status | Annotated and Z3-checked. `get_block_subsidy` (`#[spec_locked("6.1")]`) and `total_supply` (`#[spec_locked("6.2")]`) carry `ensures(result >= 0)`. Both are on the older 93-of-224 list. The body-proof pass is 13 functions and does not include these two ([VERIFICATION.md](https://github.com/BTCDecoded/blvm-consensus/blob/main/docs/VERIFICATION.md)). |

**Rationale:** The Orange Paper models economic quantities as integers
($\mathbb{Z}$) so that the type system does not silently hide underflow bugs.
Non-negativity is a proof obligation, not an implicit type guarantee.  `Natural` (u64)
is reserved for counts and lengths that are *by construction* non-negative.

---

## D-02 — Script integer range: 5-byte CScriptNum sentinel

| Field | Detail |
|---|---|
| Bitcoin Core | `CScriptNum` (up to 5 bytes, range ±549,755,813,887) |
| BLVM | `script_num_decode` returns `Integer` with `#[axiom(result >= -549755813887)]` |
| Files | `script/mod.rs` |
| Status | Axiom trusted; Bitcoin Core numeric range encoded as blvm-spec-lock axiom |

**Rationale:** The 5-byte CScriptNum bound is a consensus rule.  BLVM's translator
cannot automatically derive it from the bitwise decoding loop, so it is encoded as a
trusted `#[axiom]` rather than a verified postcondition.  The axiom matches the
Bitcoin Core value exactly (BIP-65 reference).

---

## D-03 — Sequence-lock sentinel: `(-1, -1)`

| Field | Detail |
|---|---|
| Bitcoin Core | `std::pair<int32_t, int32_t>` where `-1` means "no constraint" |
| BLVM | `calculate_sequence_locks` returns `(Integer, Integer)` with `#[axiom(result_0 >= -1)]`, `#[axiom(result_1 >= -1)]` |
| Files | `sequence_locks.rs` |
| Status | Axioms trusted; loop body not Z3-translatable |

**Rationale:** The sentinel value `-1` is a Bitcoin Core convention for "sequence
lock does not apply".  BLVM preserves the semantics exactly and encodes the lower
bound as a trusted axiom because the loop-and-conditionals body is beyond the current
Z3 translator's scope.

---

## D-04 — Witness sigops: only v0 counted

| Field | Detail |
|---|---|
| Bitcoin Core | `WitnessSigOps` counts only version-0 (P2WPKH, P2WSH); v1 (Taproot) returns 0 |
| BLVM | `witness_sigop_count` follows the same rule: Taproot returns 0 |
| Files | `sigop.rs` |
| Status | Documented alignment — no deviation |

**Rationale:** Taproot (BIP-341) introduced a new sigop accounting model (`annex`
size-based limits) that is distinct from the legacy sigop budget.  Both Bitcoin Core
and BLVM return 0 for v1 witness sigops and rely on the Taproot-specific checks
separately.

---

## D-05 — Single OP_RETURN per transaction (policy, not consensus)

| Field | Detail |
|---|---|
| Bitcoin Core | Historical Core (< v30) rejected >1 OP_RETURN in policy; Core v30+ (`src/policy/policy.cpp`) permits multiple OP_RETURN outputs within `datacarrier_bytes_left` (default 100,000 bytes) |
| BLVM | `mempool.rs::is_standard_tx` rejects transactions with `> 1` OP_RETURN (configurable policy) |
| Files | `mempool.rs` |
| Status | Policy rule (Tier 3b); consensus accepts multiple OP_RETURN outputs in blocks |

**Rationale:** This is a *policy* rule enforced in the mempool, not a consensus rule.
Blocks can contain multiple OP_RETURN outputs and remain valid. BLVM's default standardness check retains the stricter pre-v30 single-OP_RETURN relay policy.

---

## D-06 — Merkle root: always returns a value (no `mutated` output parameter)

| Field | Detail |
|---|---|
| Bitcoin Core | `ComputeMerkleRoot(leaves, &mutated)` returns root and sets `mutated` bool |
| BLVM | `compute_merkle_root` / `compute_merkle_root_always` return `Hash`; mutation detection is separate |
| Files | `mining.rs` |
| Status | Behavioural equivalence; mutation detection split into `has_duplicate_txids` |

**Rationale:** The Orange Paper separates concerns.  The root computation is
pure `Hash → Hash`; mutation detection (duplicate txids that could enable CVE-2012-2459
attacks) is a separate predicate.  Bitcoin Core's in/out parameter pattern is refactored
for clarity and testability.

---

## D-07 — `calculate_fee` returns `Result<Integer>` (not a plain integer)

| Field | Detail |
|---|---|
| Bitcoin Core | Fee is computed inline; overflow aborts / returns error via exception or assert |
| BLVM | `calculate_fee` returns `Result<Integer>` with `#[ensures(result >= 0)]` on the inner value |
| Files | `economic.rs` |
| Status | Annotated and Z3-checked. `calculate_fee` (`#[spec_locked("6.5")]`) carries `ensures(result >= 0)` and is on the older 93-of-224 list (6 / 6). It is not one of the 13 functions proved from the body ([VERIFICATION.md](https://github.com/BTCDecoded/blvm-consensus/blob/main/docs/VERIFICATION.md)). |

**Rationale:** Explicit `Result` makes the overflow / invalid-input failure mode
part of the function's API contract instead of a runtime panic.  The postcondition
`ensures(result >= 0)` states the contract the Z3 check targets: fees are never
negative when inputs cover outputs.

---

## D-08 — `Natural` / `Integer` type aliases as Orange Paper primitives

| Field | Detail |
|---|---|
| Bitcoin Core | Uses C++ primitive types (`int64_t`, `uint32_t`, etc.) directly |
| BLVM | Uses `Natural = u64` and `Integer = i64` as semantic type aliases |
| Files | `blvm-consensus/src/` (all files via re-export) |
| Status | Representation only; no consensus impact |

**Rationale:** Aligns Rust types with Orange Paper mathematics ($\mathbb{N}$ and
$\mathbb{Z}$).  Enables the Z3 translator to reason about signed vs unsigned bounds
without heuristics.

---

## D-09 — Undo of a replaced coin

| Field | Detail |
|---|---|
| Bitcoin Core | `DisconnectBlock` restores spent inputs and removes the outputs the block created. A coin overwritten by a later output of the same id stays gone. Heights 91,722 and 91,812 are not an unclean disconnect when those created outputs do not match. |
| BLVM | `undo_log_from_overlay` records the coin the base view had (`script_cache.rs` 399–406). The merge into the scratch set records `previous_utxo: None` for an output the block adds (`script_cache.rs` 359–366). |
| Files | `block/script_cache.rs` |
| Status | Recorded. Neither path is changed. |

**Rationale:** `REORG-003` and Theorem 11.3.1 say disconnect restores the set, including a coin a later output replaced. The IBD undo log does that. The connect undo log does not. `DisconnectBlock` does not either. Reaching the two historical blocks means replacing the chain from below block 91,842.

---

## D-10 — Chain work past 256 bits

| Field | Detail |
|---|---|
| Bitcoin Core | `nChainWork` is an `arith_uint256`. Addition drops the carry, so a sum that does not fit wraps. `AddToBlockIndex` adds `GetBlockProof`. |
| BLVM | `calculate_chain_work` adds each `GetBlockProof` with `U256::saturating_add`, which stays at the maximum (`reorganization.rs` 777, `pow.rs` 549–551). The node stores that same saturating sum in `chainstate::chainwork_for_header` and `Storage::cumulative_chainwork_at`. |
| Files | `reorganization.rs`, `pow.rs` |
| Status | Recorded. `pow.rs` is not edited. No chain reaches the maximum. |

**Rationale:** `REORG-002` and `CalculateChainWork` sum `GetBlockProof` in $\mathbb{N}$. That sum and the 256-bit value agree until the total would overflow. Past that point this sum stays at the maximum. The `arith_uint256` sum wraps, so more work still reads as more work here.

---

## D-11 — Overlay inserts every output

| Field | Detail |
|---|---|
| Bitcoin Core | `AddCoin` leaves out an output whose script begins with `OP_RETURN` or is longer than `MAX_SCRIPT_SIZE` (10,000 bytes). `gettxoutsetinfo` counts that set. |
| BLVM consensus | `apply_transaction` and the UTXO overlay insert every output. |
| BLVM node | The chain set reported by `gettxout` leaves those outputs out. |
| Files | `blvm-consensus/src/block/apply.rs`, `blvm-consensus/src/utxo_overlay.rs` |
| Status | The overlay is a superset. Spending such an output fails either way. The attribute `spec_locked("5.3.2", "ApplyTransaction")` is not on `apply_transaction`. |

**Rationale:** Excluding `OP_RETURN`-led (Bitcoin Core 0.9.0) and `>10,000`-byte (Bitcoin Core 0.13.0) outputs from the coins cache is a storage optimization, not a consensus rule; spending such outputs fails script validation either way. Recording all outputs in the abstract UTXO model also avoids freezing Core's accidental BIP30 relaxation (where a duplicate txid whose only unspent outputs were excluded was accepted by Core 0.9+/0.13+).

---

## D-12 — Assume-valid script skip

| Field | Detail |
|---|---|
| Rule | Optional local sync optimization (Tier 5): script verification may be skipped for an ancestor of an assumed-valid block under the best header with two weeks of work above it. Signature-operation cost is still counted. |
| Bitcoin Core | Never treats `defaultAssumeValid` as a checkpoint; if the hash at that height does not match, Core falls back to validating all scripts. |
| BLVM consensus | `assume_valid_skips_signatures` requires the burial flag and does not reject a block on hash mismatch (matches Core after `blvm-consensus#69`). |
| BLVM node | `connect_block_ibd_with_undo` is called with the burial flag false (`parallel_ibd/mod.rs`). No best header is recorded on that path, so the skip does not run and all scripts are validated. |
| Status | Aligned with Core non-checkpoint semantics; skip remains an optional optimization. |

**Rationale:** Validating all scripts (Tier 1) and skipping buried ancestors of an assumed-valid block (Tier 5 optimization) reach the same mainnet validity verdict. Neither Core nor BLVM rejects a competing chain solely because a block at the assume-valid height has a different hash.

---

## Maintenance

When adding a new intentional deviation:

1. Add a new `D-NN` entry to this file.
2. If it can be formally captured, add an `#[ensures]` or `#[axiom]` annotation.
3. Reference this file's ID in the code comment near the deviation.
4. If it affects formal verification, update the **Status** column and any related `#[ensures]` / `#[axiom]` annotations in code.
