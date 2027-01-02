# BLVM Bitcoin Consensus Specification

**Version 1.0**  
**Status:** Draft protocol specification (RFC-style register)  
**Source of truth for mathematics:** [THE_ORANGE_PAPER.md](THE_ORANGE_PAPER.md) → [PROTOCOL.md](PROTOCOL.md)  
**Reference implementation:** [blvm-consensus](https://github.com/BTCDecoded/blvm-consensus)

---

## Introduction

This document is the BLVM Bitcoin Consensus Specification: a structured, numbered register of every Bitcoin consensus rule, invariant, and theorem covered by the Orange Paper and implemented in `blvm-consensus`. Each entry states what **must** hold on the network using RFC 2119 language (MUST, MUST NOT, SHALL, SHALL NOT). It is **implementation-agnostic** — it describes required outcomes, not how any node achieves them. The Orange Paper ([PROTOCOL.md](PROTOCOL.md)) provides the formal mathematical foundation (functions, theorems, and `F_*` formula witnesses) for each rule; `blvm-consensus` is the reference Rust implementation bound via `#[spec_locked]` annotations and Z3 verification through `blvm-spec-lock`.

**Rule entry format:**

| Field | Description |
|-------|-------------|
| **ID** | Stable identifier: category prefix + sequence number (e.g. `HDR-001`) |
| **Rule** | Single-sentence invariant in MUST/MUST NOT language |
| **Specification** | Orange Paper section and theorem/formula reference |
| **Implementation** | Function path and crate; `Z3-verified` means Z3 checked that `#[spec_locked]` function. A passing check means the spec-lock prover and Z3 accepted that function's contract. |
| **Enforcement** | `consensus` (`blvm-consensus`), `chain` (`blvm-node` / chain index), or `both` |

A body proof is a passing check that fails after two edits of the function body. That list is the blvm-spec-lock README. This register does not copy it.

Use **UNIMPLEMENTED** only when no crate enforces the rule yet. Use **UNSPECIFIED** when code exists but Orange Paper lacks a named function. Rules enforced outside `blvm-consensus` by design (e.g. parent hash linkage) are **not** UNIMPLEMENTED — cite the chain-layer function and set **Enforcement: chain**.

**Category prefixes:** `HDR` header · `BLK` block · `TX` transaction · `CB` coinbase · `SC` script · `UTX` UTXO · `CTX` contextual · `SF` soft fork · `CONST` constants · `ECO` economic · `POW` proof of work · `SEG` SegWit · `TAP` Taproot · `REORG` reorganization · `SEC` security · `ENG` engineering · `MEM` mempool relay policy

---

## 1. Header Validation

Rules H01–H08 from Orange Paper [§5.3.1](PROTOCOL.md#531-header-validation).

### HDR-001
- **Tier:** T1 (Mainnet Consensus)
- **Confidence:** high
- **Rule:** Before BIP34, header version 0 MUST be accepted. There is no unconditional version floor. From BIP34, BIP66, and BIP65, HDR-002 is the version rule.
- **Specification:** [§5.3.1](PROTOCOL.md#531-header-validation) H01, **F_HeaderVersionFloor**. The floor is not applied when BIP34 is inactive.
- **Implementation:** `bip_validation::check_bip90` — Z3-verified (F_HeaderVersionFloor)

### HDR-002
- **Tier:** T1 (Mainnet Consensus)
- **Confidence:** high
- **Rule:** A block header version MUST be at least the height-dependent minimum enforced by BIP90 (≥ 2 after BIP34, ≥ 3 after BIP66, ≥ 4 after BIP65).
- **Specification:** [§5.3.1](PROTOCOL.md#531-header-validation) H02, [§5.4.4](PROTOCOL.md#544-bip90-block-version-enforcement) BIP90Check, **Theorem 5.4.4**
- **Implementation:** `bip_validation::check_bip90` — Z3-verified (spec_locked)

### HDR-003
- **Tier:** T1 (Mainnet Consensus)
- **Confidence:** high
- **Rule:** A block header timestamp MUST NOT be zero. *(Derived early-rejection guard: implied by `HDR-005` on every block above genesis where MTP > 0; retained for ID stability.)*
- **Specification:** [§5.3.1](PROTOCOL.md#531-header-validation) H03. Unconditional; enforced even without `TimeContext` (§5.3.1 Notes).
- **Implementation:** `block::header::validate_block_header` — Z3-verified (spec_locked)

### HDR-004
- **Tier:** T1 (Mainnet Consensus)
- **Confidence:** high
- **Rule:** A block header timestamp MUST NOT exceed local wall-clock time plus 7,200 seconds ($T_{\text{future}}$).
- **Specification:** [§5.3.1](PROTOCOL.md#531-header-validation) H04, [§4.4](PROTOCOL.md#44-difficulty-constants) T_future. Requires `TimeContext`. Connect supplies that context, including during initial block download. A missing parent header above height 0 rejects the block (§5.3.1 Notes).
- **Implementation:** `block::header::validate_block_header` — Z3-verified (spec_locked)

### HDR-005
- **Tier:** T1 (Mainnet Consensus)
- **Confidence:** high
- **Rule:** A block header timestamp must be strictly later than the median time past of recent headers when a time context is available. Equality is invalid.
- **Specification:** [§5.3.1](PROTOCOL.md#531-header-validation) H05, **F_HeaderTimestampAfterMtp**, [§5.5](PROTOCOL.md#55-sequence-locks-bip68) GetMedianTimePast. Requires `TimeContext`. Connect supplies that context, including during initial block download. A missing parent header above height 0 rejects the block (§5.3.1 Notes).
- **Implementation:** `block::header::validate_block_header`, `bip113::get_median_time_past` — Z3-verified (F_HeaderTimestampAfterMtp)

### HDR-006
- **Tier:** T1 (Mainnet Consensus)
- **Confidence:** high
- **Rule:** A block header compact difficulty field (bits) MUST NOT be zero.
- **Specification:** [§5.3.1](PROTOCOL.md#531-header-validation) H06, **F_HeaderBitsFloor**. Unconditional; enforced even without `TimeContext` (§5.3.1 Notes).
- **Implementation:** `block::header::validate_block_header` — Z3-verified (F_HeaderBitsFloor)

### HDR-007
- **Tier:** T1 (Mainnet Consensus)
- **Confidence:** high
- **Rule:** A block header's compact bits MUST equal `next_required_bits` for that height, and double-SHA256(serialized header) MUST be less than or equal to ExpandTarget(those bits). Matching an ancestor's bits is not a substitute for the hash check. A header that meets an easier self-claimed target is invalid. Off a retarget boundary the required bits are the parent's, except where testnet, testnet4, or regtest allows the proof-of-work limit after a gap of more than two target spacings. Any other walks back to the nearest block that does not state the limit or stands at a retarget. At a retarget the allowance does not apply. On a boundary the required bits are the clamped retarget, capped at the proof-of-work limit. Regtest does not retarget. `connect_block_inner` compares bits when an ancestor callback is supplied, then checks the hash, and does both before BIP54.
- **Specification:** [§5.3.1](PROTOCOL.md#531-header-validation) H07, [§7.1](PROTOCOL.md#71-difficulty-adjustment) GetNextWorkRequired, [§7.2](PROTOCOL.md#72-block-validation) CheckProofOfWork
- **Implementation:** `pow::next_required_bits`, `pow::check_proof_of_work`, called from `block::connect::connect_block_inner` — Z3-verified predicate (Tier 1)

### HDR-008
- **Tier:** T1 (Mainnet Consensus)
- **Confidence:** high
- **Rule:** A block header prev_block_hash MUST equal the hash of the parent header (chain linkage).
- **Specification:** [§5.3.1](PROTOCOL.md#531-header-validation) H08
- **Implementation:** `block::validate_prev_block_hash`, `block::block_header_hash` — spec_locked [§5.3.1](PROTOCOL.md#531-header-validation)
- **Enforcement:** both — pure predicate in `blvm-consensus`; `blvm-node` calls it (or equivalent check) on sync/submitblock/IBD before `connect_block`

---

## 2. Block Structure

Rules governing block body composition and connection.

### BLK-001
- **Tier:** T1 (Mainnet Consensus)
- **Confidence:** high
- **Rule:** A valid block MUST contain at least one transaction. *(Derived early-rejection guard: implied by `BLK-002`, which requires the first transaction to be a coinbase; retained for ID stability.)*
- **Specification:** [§5.3](PROTOCOL.md#53-block-validation) ConnectBlock
- **Implementation:** `block::connect::connect_block_inner` ([§5.3.3](PROTOCOL.md#533-connectblock-pipeline) pipeline) — documented orchestration

### BLK-002
- **Tier:** T1 (Mainnet Consensus)
- **Confidence:** high
- **Rule:** The first transaction in a valid block MUST be a coinbase transaction, and no later transaction MAY be a coinbase.
- **Specification:** [§5.3](PROTOCOL.md#53-block-validation) ConnectBlock, **Theorem 6.4.1**
- **Implementation:** `block::connect::connect_block_inner` — Z3-verified via `transaction::is_coinbase`

### BLK-003
- **Tier:** T1 (Mainnet Consensus)
- **Confidence:** high
- **Rule:** Every transaction in a block MUST satisfy all structural transaction validity rules (`TX-*`) before the block is accepted.
- **Specification:** [§5.3](PROTOCOL.md#53-block-validation) ConnectBlock
- **Implementation:** `block::connect::connect_block_inner` → `transaction::check_transaction` — Z3-verified (spec_locked)

### BLK-004
- **Tier:** T1 (Mainnet Consensus)
- **Confidence:** high
- **Rule:** Every transaction in a block MUST pass CheckTxInputs against the evolving UTXO set at the connecting height.
- **Specification:** [§5.3](PROTOCOL.md#53-block-validation) ConnectBlock
- **Implementation:** `block::connect::connect_block_inner` → `transaction::check_tx_inputs` — Z3-verified (spec_locked)

### BLK-005
- **Tier:** T1 (Mainnet Consensus)
- **Confidence:** high
- **Rule:** Every transaction in a block MUST pass script verification (VerifyScript) against the evolving UTXO set. (Optional Tier 5 sync optimization: a node MAY skip VerifyScript for ancestors of an assumed-valid block under the best header with two weeks of work above it, while still counting sigop cost and falling back to full verification on any hash mismatch.)
- **Specification:** [§5.3](PROTOCOL.md#53-block-validation) ConnectBlock, [§5.2](PROTOCOL.md#52-script-execution) VerifyScript
- **Implementation:** `block::connect::connect_block_inner` calls `script::verify_script`. The node passes the burial flag as false, so the assumed-valid skip does not run ([D-12](SPEC_CORE_DELTA.md#d-12--assume-valid-script-skip)).

### BLK-006
- **Tier:** T1 (Mainnet Consensus)
- **Confidence:** high
- **Rule:** The coinbase output value MUST NOT exceed block subsidy plus the sum of non-coinbase transaction fees.
- **Specification:** [§5.3](PROTOCOL.md#53-block-validation) ConnectBlock, [§8.2.1](PROTOCOL.md#821-integration-properties) Economic Block Integration
- **Implementation:** `economic::check_coinbase_subsidy` — spec_locked [§5.3](PROTOCOL.md#53-block-validation)

### BLK-007
- **Tier:** T1 (Mainnet Consensus)
- **Confidence:** high
- **Rule:** Total block weight MUST NOT exceed W_max (4,000,000 weight units).
- **Specification:** [§11.1.1](PROTOCOL.md#1111-weight-and-size-calculations) CalculateBlockWeight, [§4.2](PROTOCOL.md#42-block-constants) W_max
- **Implementation:** `segwit::calculate_block_weight` — Z3-verified (spec_locked)

### BLK-008
- **Tier:** T1 (Mainnet Consensus)
- **Confidence:** high
- **Rule:** Total block signature-operation cost MUST NOT exceed S_max (80,000).
- **Specification:** [§5.2.2](PROTOCOL.md#522-signature-operation-counting) GetTransactionSigOpCost, [§4.2](PROTOCOL.md#42-block-constants) S_max
- **Implementation:** `sigop::get_transaction_sigop_cost` — Z3-verified (spec_locked)

### BLK-009
- **Tier:** T1 (Mainnet Consensus)
- **Confidence:** high
- **Rule:** The block transaction merkle root MUST match ComputeMerkleRoot over transaction txids.
- **Specification:** [§8.4.1](PROTOCOL.md#841-computemerkleroot) ComputeMerkleRoot, **Theorem 8.5**
- **Implementation:** `block::compute_block_tx_ids_spec`, `mining::calculate_merkle_root` — Z3-verified (Tier 1 for tx-id spec)

### BLK-010
- **Tier:** T1 (Mainnet Consensus)
- **Confidence:** high
- **Rule:** The merkle tree MUST reject blocks where identical adjacent hashes appear at any level (CVE-2012-2459).
- **Specification:** [§8.4.1](PROTOCOL.md#841-computemerkleroot) ComputeMerkleRoot, **Theorem 8.6**, **Corollary 8.1**
- **Implementation:** `mining::calculate_merkle_root` — Z3-verified (spec_locked)

### BLK-011
- **Tier:** T1 (Mainnet Consensus)
- **Confidence:** high
- **Rule:** SegWit blocks MUST validate witness commitment and weight limits when SegWit rules apply.
- **Specification:** [§11.1.7](PROTOCOL.md#1117-block-validation) ValidateSegWitBlock
- **Implementation:** `segwit::validate_segwit_block`, `segwit::validate_witness_commitment` — Z3-verified (spec_locked)

### BLK-012
- **Tier:** T4 (Proposed Soft Forks and Optional Extensions)
- **Confidence:** high
- **Rule:** After BIP54 activation, each non-coinbase transaction MUST have total sigops ≤ 2,500.
- **Specification:** [§5.4.9](PROTOCOL.md#549-bip54-consensus-cleanup) BIP54 per-tx sigops
- **Implementation:** `bip_validation::check_bip54_sigop_limit` — spec_locked [§5.4.9](PROTOCOL.md#549-bip54-consensus-cleanup)

### BLK-013
- **Tier:** T4 (Proposed Soft Forks and Optional Extensions)
- **Confidence:** high
- **Rule:** After BIP54 activation, non-coinbase transactions with witness-stripped size exactly 64 bytes MUST be invalid.
- **Specification:** [§5.4.9](PROTOCOL.md#549-bip54-consensus-cleanup) BIP54 64-byte tx rule
- **Implementation:** `bip_validation::check_bip54_tx_stripped_size` — spec_locked [§5.4.9](PROTOCOL.md#549-bip54-consensus-cleanup)

### BLK-014
- **Tier:** T4 (Proposed Soft Forks and Optional Extensions)
- **Confidence:** high
- **Rule:** After BIP54 activation, at difficulty period boundaries block timestamps MUST satisfy timewarp mitigation rules.
- **Specification:** [§5.4.9](PROTOCOL.md#549-bip54-consensus-cleanup) BIP54TimewarpCheck
- **Implementation:** `bip_validation::check_bip54_timewarp` — spec_locked [§5.4.9](PROTOCOL.md#549-bip54-consensus-cleanup)

---

## 3. Transaction Structure

Structural and local validation rules for transactions.

### TX-001
- **Tier:** T1 (Mainnet Consensus)
- **Confidence:** high
- **Rule:** A transaction MUST have at least one input and at least one output.
- **Specification:** [§5.1](PROTOCOL.md#51-transaction-validation) CheckTransaction
- **Implementation:** `transaction::check_transaction` — Z3-verified (spec_locked)

### TX-002
- **Tier:** T1 (Mainnet Consensus)
- **Confidence:** high
- **Rule:** Each transaction output value MUST be non-negative (`value ≥ 0`) and at most `M_max` (21,000,000 BTC). *(The upper bound `≤ M_max` is also implied by value conservation and issued supply < 21M BTC under exact integer arithmetic.)*
- **Specification:** [§5.1](PROTOCOL.md#51-transaction-validation) CheckTransaction, [§4.1](PROTOCOL.md#41-monetary-constants) M_max
- **Implementation:** `transaction::check_transaction` — Z3-verified (spec_locked)

### TX-003
- **Tier:** T1 (Mainnet Consensus)
- **Confidence:** high
- **Rule:** The sum of a transaction's output values (computed over exact non-negative integers) MUST NOT exceed `M_max`. *(Derived guard: implied by value conservation and issued supply < 21M BTC when arithmetic does not wrap.)*
- **Specification:** [§5.1](PROTOCOL.md#51-transaction-validation) CheckTransaction
- **Implementation:** `transaction::check_transaction` — Z3-verified (spec_locked)

### TX-004
- **Tier:** T1 (Mainnet Consensus)
- **Confidence:** high
- **Rule:** No two inputs of a transaction MAY reference the same outpoint. *(Derived early-rejection guard: implied by block-level double-spend prohibition; retained for ID stability.)*
- **Specification:** [§5.1](PROTOCOL.md#51-transaction-validation) CheckTransaction
- **Implementation:** `transaction::check_transaction` — Z3-verified (spec_locked)

### TX-005
- **Tier:** T1 (Mainnet Consensus)
- **Confidence:** high
- **Rule:** Every input of a non-coinbase transaction MUST have a non-null outpoint. *(Derived early-rejection guard: implied by `UTX-007`, since the null outpoint never exists as an unspent output; retained for ID stability.)*
- **Specification:** [§5.1](PROTOCOL.md#51-transaction-validation) CheckTransaction
- **Implementation:** `transaction::check_transaction` — Z3-verified (spec_locked)

### TX-006
- **Tier:** T1 (Mainnet Consensus)
- **Confidence:** high
- **Rule:** CheckTransaction MUST NOT impose a maximum input or output count. The per-transaction consensus bound is stripped size × 4 ≤ W_max (TX-007).
- **Specification:** [§5.1](PROTOCOL.md#51-transaction-validation) CheckTransaction (no $M_{max\_inputs}$ / $M_{max\_outputs}$)
- **Implementation:** `transaction::check_transaction` — Z3-verified (spec_locked)

### TX-007
- **Tier:** T1 (Mainnet Consensus)
- **Confidence:** high
- **Rule:** A transaction's witness-stripped serialized size multiplied by 4 MUST NOT exceed `W_max`. *(Derived early-rejection guard: implied by the block weight limit; retained for ID stability.)*
- **Specification:** [§5.1](PROTOCOL.md#51-transaction-validation) CheckTransaction, CalculateTransactionSize
- **Implementation:** `transaction::check_transaction`, `transaction::calculate_transaction_size` — Z3-verified (spec_locked)

### TX-008
- **Tier:** T1 (Mainnet Consensus)
- **Confidence:** high
- **Rule:** Transaction ID MUST be a 32-byte double-SHA256 hash of the legacy serialization.
- **Specification:** [§5.1](PROTOCOL.md#51-transaction-validation) CalculateTxId
- **Implementation:** `block::apply::calculate_tx_id`, `mempool::calculate_tx_id` — Z3-verified (spec_locked)

### TX-009
- **Tier:** T1 (Mainnet Consensus)
- **Confidence:** high
- **Rule:** Valid non-coinbase transactions MUST have input sum ≥ output sum; fee MUST be non-negative.
- **Specification:** [§5.1](PROTOCOL.md#51-transaction-validation) CheckTxInputs, **Theorem 6.5** (Fee Non-Negativity)
- **Implementation:** `transaction::check_tx_inputs` — Z3-verified (spec_locked)

### TX-010
- **Tier:** T1 (Mainnet Consensus)
- **Confidence:** high
- **Rule:** A coinbase transaction contributes zero transaction fee of its own; its output sum is bounded by the block subsidy plus the sum of fees from non-coinbase transactions in the block (see `BLK-006`).
- **Specification:** [§5.1](PROTOCOL.md#51-transaction-validation) CheckTxInputs
- **Implementation:** `transaction::check_tx_inputs` — Z3-verified (spec_locked)

### TX-011
- **Tier:** T1 (Mainnet Consensus)
- **Confidence:** high
- **Rule:** Legacy (SigVersion::Base) sighash MUST apply FindAndDelete to an exact signature push before hashing. A longer push that contains the signature bytes MUST stay.
- **Specification:** [§5.1.1](PROTOCOL.md#511-transaction-sighash-calculation) CalculateSighash, **Theorem 5.1.3**, **F_FindAndDelete**
- **Implementation:** `script::find_and_delete`, `transaction_hash::compute_legacy_sighash_*` — Z3-verified (spec_locked)

### TX-012
- **Tier:** T1 (Mainnet Consensus)
- **Confidence:** high
- **Rule:** WitnessV0 and Tapscript sighash MUST NOT apply FindAndDelete.
- **Specification:** [§5.1.1](PROTOCOL.md#511-transaction-sighash-calculation) SigVersion
- **Implementation:** `transaction_hash::calculate_bip143_sighash`, `taproot::compute_taproot_signature_hash` — Z3-verified (spec_locked)

### TX-013
- **Tier:** T1 (Mainnet Consensus)
- **Confidence:** high
- **Rule:** Legacy scriptCode MUST strip OP_CODESEPARATOR (0xab) at opcode positions only.
- **Specification:** [§5.1.1](PROTOCOL.md#511-transaction-sighash-calculation) SerializeScriptCode
- **Implementation:** `transaction_hash::serialize_script_code_for_legacy_sighash` — Z3-verified (spec_locked)

### TX-014
- **Tier:** T1 (Mainnet Consensus)
- **Confidence:** high
- **Rule:** A block MUST accept every sighash byte. The base type MUST be the low 5 bits (`byte` mod 32): 2 is NONE, 3 is SINGLE, and every other base has ALL behavior. ANYONECANPAY MUST be bit 7. The preimage MUST store the raw byte, including `0x00` at every height.
- **Specification:** [§5.1.1](PROTOCOL.md#511-transaction-sighash-calculation) SighashType, **F_SighashBase**, **Theorem 5.1.2**
- **Implementation:** `SighashType::base_type`, `SighashType::is_all`, `transaction_hash::build_bip143_preimage` — Z3 consensus-set `sighash_base`. Lean `sighashBase` locks **F_SighashBase**

### TX-015
- **Tier:** T1 (Mainnet Consensus)
- **Confidence:** high
- **Rule:** The sighash MUST use the script being run, from after the last executed OP_CODESEPARATOR. A signature checked inside a scriptSig covers that scriptSig.
- **Specification:** [§5.1.1](PROTOCOL.md#511-transaction-sighash-calculation) SighashScriptCode, **Theorem 5.1.1**
- **Implementation:** `script::eval_script_with_context_full_inner` — the subscript from the last executed OP_CODESEPARATOR

### TX-016
- **Tier:** T1 (Mainnet Consensus)
- **Confidence:** high
- **Rule:** BIP143 witness sighash MUST bind prevouts, sequences, outpoint, scriptCode, amount, outputs, locktime, and sighash type. hashSequence MUST be zero when ANYONECANPAY is set or the base type is NONE or SINGLE. hashOutputs MUST be zero for NONE, and for SINGLE when the input index has no output.
- **Specification:** [§11.1.9](PROTOCOL.md#1119-bip143-witness-sighash-computewitnesssignaturehash) ComputeWitnessSignatureHash, **Theorem 11.1.4**
- **Implementation:** `transaction_hash::build_bip143_preimage` — Z3 consensus-set `hash_sequence`

### TX-017
- **Tier:** T1 (Mainnet Consensus)
- **Confidence:** high
- **Rule:** P2WPKH BIP143 scriptCode MUST be the 25-byte P2PKH expansion, NOT the raw 22-byte witness program.
- **Specification:** [§11.1.9.1](PROTOCOL.md#11191-derivewitnessscriptcode-bip143-scriptcode) DeriveWitnessScriptCode, **Theorem 11.1.3**
- **Implementation:** `transaction_hash::derive_bip143_script_code_p2wpkh` — Z3-verified (spec_locked)

### TX-018
- **Tier:** T1 (Mainnet Consensus)
- **Confidence:** high
- **Rule:** P2WSH BIP143 scriptCode MUST start as the witness script. After an executed OP_CODESEPARATOR it MUST be the suffix that begins at the next byte. An OP_CODESEPARATOR in an unexecuted branch MUST NOT move that suffix.
- **Specification:** [§11.1.9.1](PROTOCOL.md#11191-derivewitnessscriptcode-bip143-scriptcode) DeriveWitnessScriptCode
- **Implementation:** `script::eval_script_with_context_full_inner` — Z3 consensus-set `script_code_suffix`. `transaction_hash::derive_bip143_script_code` returns the whole witness script, which is the suffix before any separator has executed.

---

## 4. Coinbase Rules

Rules specific to coinbase transaction structure and validation.

### CB-001
- **Tier:** T1 (Mainnet Consensus)
- **Confidence:** high
- **Rule:** A coinbase transaction MUST have exactly one input with null hash (0³²) and index 0xFFFFFFFF.
- **Specification:** [§6.4](PROTOCOL.md#64-coinbase-detection) IsCoinbase, **Theorem 6.4.1**
- **Implementation:** `transaction::is_coinbase` — Z3-verified (spec_locked)

### CB-002
- **Tier:** T1 (Mainnet Consensus)
- **Confidence:** high
- **Rule:** Coinbase scriptSig length MUST be between 2 and 100 bytes inclusive.
- **Specification:** [§5.1](PROTOCOL.md#51-transaction-validation) CheckTransaction, [§13.3.3](PROTOCOL.md#1333-resource-limit-enforcement) **F_CoinbaseScriptSigMin**, **F_CoinbaseScriptSigMax**
- **Implementation:** `transaction::check_transaction` — Z3-verified (F_* formulas)

### CB-003
- **Tier:** T1 (Mainnet Consensus)
- **Confidence:** high
- **Rule:** After BIP34 activation, the coinbase scriptSig must begin with the minimal script-number push of the block height. A non-minimal push of the same integer is invalid.
- **Specification:** [§5.4.2](PROTOCOL.md#542-bip34-block-height-in-coinbase) BIP34Check, **Theorem 5.4.2**
- **Implementation:** `bip_validation::check_bip34` — Z3-verified (spec_locked)

### CB-004
- **Tier:** T1 (Mainnet Consensus)
- **Confidence:** high
- **Rule:** Before BIP34 activation, height-in-coinbase check MUST pass regardless of scriptSig content.
- **Specification:** [§5.4.2](PROTOCOL.md#542-bip34-block-height-in-coinbase) **F_BIP34PreActivationPass**
- **Implementation:** `bip_validation::check_bip34` — Z3-verified (F_BIP34PreActivationPass)

### CB-005
- **Tier:** T1 (Mainnet Consensus)
- **Confidence:** high
- **Rule:** A transaction id that already has an unspent output is invalid at every height, except the two mainnet blocks in Table 3. The check does not turn off. After the known height-in-coinbase block the lookup may be skipped until height 1,983,702.
- **Specification:** [§5.4.1](PROTOCOL.md#541-bip30-duplicate-transaction-ids) BIP30Check, **Theorem 5.4.1**
- **Implementation:** `bip_validation::check_bip30` — Z3-verified (spec_locked)

### CB-006
- **Tier:** T1 (Mainnet Consensus)
- **Confidence:** high
- **Rule:** A duplicate transaction id that is not one of those two blocks MUST be rejected. The check does not turn off. After the known height-in-coinbase block the lookup may be skipped until height 1,983,702.
- **Specification:** [§5.4.1](PROTOCOL.md#541-bip30-duplicate-transaction-ids) **F_BIP30DuplicateRejected**
- **Implementation:** `bip_validation::check_bip30` — Z3-verified (F_BIP30DuplicateRejected)

### CB-007
- **Tier:** T4 (Proposed Soft Forks and Optional Extensions)
- **Confidence:** high
- **Rule:** After BIP54 activation, coinbase lockTime MUST equal height − 1 and first input sequence MUST NOT be 0xFFFFFFFF.
- **Specification:** [§5.4.9](PROTOCOL.md#549-bip54-consensus-cleanup) CheckBip54Coinbase
- **Implementation:** `bip_validation::check_bip54_coinbase` — Z3-verified (spec_locked)

### CB-008
- **Tier:** T1 (Mainnet Consensus)
- **Confidence:** high
- **Rule:** Coinbase outputs MUST NOT be spendable until COINBASE_MATURITY (100) blocks after creation.
- **Specification:** [§4.2](PROTOCOL.md#42-block-constants) R (coinbase maturity constant)
- **Implementation:** `transaction::check_coinbase_maturity` — spec_locked [§5.1](PROTOCOL.md#51-transaction-validation)

### CB-009
- **Tier:** T1 (Mainnet Consensus)
- **Confidence:** high
- **Rule:** When SegWit is active, if the coinbase contains a witness commitment output it MUST have a valid 32-byte coinbase witness reserved value and matching witness commitment hash (even if zero transactions carry witness data); if no commitment output is present, no input MAY carry any witness item (including one empty item).
- **Specification:** [§11.1.5](PROTOCOL.md#1115-witness-commitment-validation) ValidateWitnessCommitment
- **Implementation:** `segwit::validate_witness_commitment` — Z3-verified (spec_locked)

### CB-010
- **Tier:** T1 (Mainnet Consensus)
- **Confidence:** high
- **Rule:** Coinbase witness merkle leaf MUST be fixed to 0³².
- **Specification:** [§11.1.4](PROTOCOL.md#1114-witness-merkle-root) ComputeWitnessMerkleRoot
- **Implementation:** `segwit::compute_witness_merkle_root` — Z3-verified (spec_locked)

---

## 5. Script Validation

Script execution, flags, and signature-operation counting.

### SC-001
- **Tier:** T1 (Mainnet Consensus)
- **Confidence:** high
- **Rule:** Script execution succeeds if and only if it terminates without error with a non-empty stack whose top item evaluates to true. Legacy and P2SH scripts MAY leave more than one item on the stack; witness v0 and tapscript MUST leave exactly one true item on the stack.
- **Specification:** [§5.2](PROTOCOL.md#52-script-execution) EvalScript
- **Implementation:** `script::verify_script_with_context_full`, `script::eval_script_with_context_full_inner` — Z3 consensus-set `script_success`

### SC-002
- **Tier:** T1 (Mainnet Consensus)
- **Confidence:** high
- **Rule:** Script execution MUST fail if combined main and alt stack size exceeds L_stack (1,000). 1,000 combined items MUST pass; 1,001 MUST fail. The check is the combined size, not the main stack alone.
- **Specification:** [§5.2](PROTOCOL.md#52-script-execution) EvalScript, [§4.3](PROTOCOL.md#43-script-constants) L_stack, [§13.3.3](PROTOCOL.md#1333-resource-limit-enforcement) **F_StackSizeSafe**, **F_StackCombinedSafe**, **F_StackCombinedFail**
- **Implementation:** `script::eval_script` — Z3-verified (F_* formulas)

### SC-003
- **Tier:** T1 (Mainnet Consensus)
- **Confidence:** high
- **Rule:** Base and WitnessV0 scripts MUST NOT exceed L_script (10,000) bytes or L_ops (201) non-push opcodes.
- **Specification:** [§5.2](PROTOCOL.md#52-script-execution) EvalScript, [§8.3](PROTOCOL.md#83-cryptographic-security) ScriptSecure, **Theorem 8.4**
- **Implementation:** `script::eval_script` — Z3-verified (spec_locked)

### SC-004
- **Tier:** T1 (Mainnet Consensus)
- **Confidence:** high
- **Rule:** A pushed or witness stack item MUST NOT exceed `L_element` (520) bytes. In a P2WSH spend, every witness element except the final element (the witness script) MUST NOT exceed 520 bytes, and the witness script MUST NOT exceed `L_script` (10,000) bytes. *(For P2WPKH, any oversized key or signature also fails ECDSA verification.)*
- **Specification:** [§4.3](PROTOCOL.md#43-script-constants) L_element, [§11.1.2](PROTOCOL.md#1112-witness-structure-validation)
- **Implementation:** `script::verify_script_with_context_full` — Z3 consensus-set `witness_element_bound`. `witness::validate_segwit_witness_structure` checks every element, including the witness script, and is not the connect path.

### SC-005
- **Tier:** T1 (Mainnet Consensus)
- **Confidence:** high
- **Rule:** Once P2SH (BIP16) is active, any input spending a P2SH output script MUST have a push-only `scriptSig`.
- **Specification:** [§5.2](PROTOCOL.md#52-script-execution) VerifyScript, [§5.2.1](PROTOCOL.md#521-p2sh-push-only-validation) P2SHPushOnlyCheck, **Theorem 5.2.1**
- **Implementation:** `script::verify_script`, `script::p2sh_push_only_check` — Z3-verified (spec_locked)

### SC-006
- **Tier:** T1 (Mainnet Consensus)
- **Confidence:** high
- **Rule:** P2SH scriptPubKey MUST be exactly 23 bytes: OP_HASH160 PUSH20 … OP_EQUAL.
- **Specification:** [§5.2.1](PROTOCOL.md#521-p2sh-push-only-validation) IsP2SH
- **Implementation:** `sigop::is_pay_to_script_hash` — Z3-verified (spec_locked)

### SC-007
- **Tier:** T1 (Mainnet Consensus)
- **Confidence:** high
- **Rule:** OP_CHECKSIG/CHECKSIGVERIFY MUST count as 1 sigop; CHECKMULTISIG counts n (accurate) or 20 (legacy inaccurate). The count MUST walk opcodes, skip bytes inside a push, and read the previous opcode for an accurate multisig.
- **Specification:** [§5.2.2](PROTOCOL.md#522-signature-operation-counting) CountSigOpsInScript
- **Implementation:** `sigop::count_sigops_in_script` — Z3 consensus-set `sigop_walk`

### SC-008
- **Tier:** T1 (Mainnet Consensus)
- **Confidence:** high
- **Rule:** Coinbase transactions MUST contribute zero P2SH sigops.
- **Specification:** [§5.2.2](PROTOCOL.md#522-signature-operation-counting) GetP2SHSigOpCount
- **Implementation:** `sigop::get_p2sh_sigop_count` — Z3-verified (spec_locked)

### SC-009
- **Tier:** T1 (Mainnet Consensus)
- **Confidence:** high
- **Rule:** Witness v0 sigops MUST be counted; Taproot (v1) MUST contribute zero to CountWitnessSigOps.
- **Specification:** [§5.2.2](PROTOCOL.md#522-signature-operation-counting) CountWitnessSigOps, [§11.2.8](PROTOCOL.md#1128-tapscript-opcodes-and-sigop-counting-bip-342)
- **Implementation:** `sigop::count_witness_sigops`, `sigop::count_tapscript_sigops` — Z3-verified (spec_locked)

### SC-011
- **Tier:** T1 (Mainnet Consensus)
- **Confidence:** high
- **Rule:** Once BIP147 (NULLDUMMY) is active, the extra dummy stack element consumed by `OP_CHECKMULTISIG` or `OP_CHECKMULTISIGVERIFY` MUST be zero-length (empty byte string, as pushed by `OP_0`; a one-byte `0x00` MUST fail).
- **Specification:** [§5.4.5](PROTOCOL.md#545-bip147-nulldummy-enforcement) **Theorem 5.4.5**, **Theorem 5.4.5.1**
- **Implementation:** `script::execute_opcode_with_context_full` — Z3 consensus-set `checkmultisig_stack`. `bip_validation::check_bip147` inspects a bare scriptPubKey and is not the connect path.

### SC-012
- **Tier:** T1 (Mainnet Consensus)
- **Confidence:** high
- **Rule:** After BIP66 activation, an ECDSA signature that is checked against a key MUST be strictly DER-encoded. OP_CHECKMULTISIG does not look at a signature it never reaches.
- **Specification:** [§5.4.3](PROTOCOL.md#543-bip66-strict-der-signature-validation) BIP66Check, **Theorem 5.4.3**
- **Implementation:** `bip_validation::check_bip66` — Z3-verified (spec_locked)

### SC-013
- **Tier:** T1 (Mainnet Consensus)
- **Confidence:** high
- **Rule:** OP_VER MUST fail only when fExec=true; in false conditional branches it MUST be skipped without failure.
- **Specification:** [§5.2.4](PROTOCOL.md#524-conditional-opcode-execution) **Theorem 5.2.3**
- **Implementation:** `script::eval_script` — Z3-verified (spec_locked)

### SC-014
- **Tier:** T3b (Relay and Mempool Policy)
- **Confidence:** high
- **Rule:** Under SCRIPT_VERIFY_MINIMALIF, IF/NOTIF condition bytes MUST be empty or exactly 0x01.
- **Specification:** [§5.2.4](PROTOCOL.md#524-conditional-opcode-execution) IsMinimalIfCondition, **F_MinimalIfEmptyTrue**, **F_MinimalIfLongFalse**
- **Implementation:** `script::control_flow::is_minimal_if_condition` — Z3-verified (F_* formulas)

### SC-017
- **Tier:** T1 (Mainnet Consensus)
- **Confidence:** high
- **Rule:** The block script mask MUST start as `P2SH | WITNESS | TAPROOT` for every transaction in the block. A script-flag exception hash replaces that mask. An exception may replace it with a smaller set. `DERSIG`, `CHECKLOCKTIMEVERIFY`, `CHECKSEQUENCEVERIFY`, and `NULLDUMMY` are then OR'd at their activation heights. `SCRIPT_VERIFY_WITNESS` MUST NOT depend on a non-empty witness or on `IsSegWitTransaction`.
- **Specification:** [§5.2.5](PROTOCOL.md#525-script-verification-flags) block script mask, [§5.2.6](PROTOCOL.md#526-script-flag-exceptions) ScriptFlagExceptions
- **Implementation:** `block::script_cache::get_block_script_verify_flags_core` — the connect mask. `get_block_script_flags` is not the connect path.

### SC-018
- **Tier:** T1 (Mainnet Consensus)
- **Confidence:** high
- **Rule:** OP_CHECKLOCKTIMEVERIFY (BIP65) MUST reject when locktime types mismatch; MUST require tx.lockTime ≥ stack value when types match.
- **Specification:** [§5.4.7](PROTOCOL.md#547-bip65-op_checklocktimeverify-cltv) BIP65Check, **Theorem 5.4.7.3–5.4.7.4**, **F_BIP65Passes**, **F_BIP65PassesZeroZero**, **F_BIP65Rejects***
- **Implementation:** `locktime::check_bip65` — Z3-verified (F_* formulas)

### SC-019
- **Tier:** T1 (Mainnet Consensus)
- **Confidence:** high
- **Rule:** Locktime values below 500,000,000 MUST be block-height type; values ≥ 500,000,000 MUST be timestamp type.
- **Specification:** [§5.4.7](PROTOCOL.md#547-bip65-op_checklocktimeverify-cltv) GetLocktimeType, [§13.3.5](PROTOCOL.md#1335-integration-proofs) **F_LocktimeTypeIsHeight**, **F_LocktimeTypeIsTimestamp**
- **Implementation:** `locktime::get_locktime_type` — Z3-verified (F_* formulas)

### SC-020
- **Tier:** T4 (Proposed Soft Forks and Optional Extensions)
- **Confidence:** high
- **Rule:** OP_CHECKSIGFROMSTACK (BIP348) MUST execute only in Tapscript; zero-length pubkey MUST fail; empty sig MUST succeed.
- **Specification:** [§5.4.8](PROTOCOL.md#548-bip348-op_checksigfromstack-csfs) BIP348Check, **Theorem 5.4.8.2–5.4.8.5**, **F_CSFS***
- **Implementation:** `bip348::verify_signature_from_stack` — Z3-verified (F_* formulas)

### SC-021
- **Tier:** T4 (Proposed Soft Forks and Optional Extensions)
- **Confidence:** high
- **Rule:** OP_CHECKTEMPLATEVERIFY (BIP119) MUST succeed iff TemplateHash(tx,i) equals the stack hash (when deployed).
- **Specification:** [§5.4.6](PROTOCOL.md#546-bip119-op_checktemplateverify-ctv) BIP119Check, **Theorem 5.4.6.1–5.4.6.4**
- **Implementation:** `bip119::validate_template_hash` — Z3-verified (spec_locked; feature-gated)

### SC-022
- **Tier:** T1 (Mainnet Consensus)
- **Confidence:** high
- **Rule:** Script integer decoding (CScriptNum) MUST treat empty bytes as zero (including OP_CHECKMULTISIG m and n), enforce a 4-byte maximum for general numeric script opcodes ($L_{\text{num\_default}} = 4$), and allow up to 5-byte operands for OP_CHECKLOCKTIMEVERIFY and OP_CHECKSEQUENCEVERIFY ($L_{\text{num\_locktime}} = 5$).
- **Specification:** [§5.4.5.1](PROTOCOL.md#545-bip147-nulldummy-enforcement) **Theorem 5.4.5.1**, DecodeCScriptNum
- **Implementation:** `script::script_num_decode` — Z3-verified (spec_locked)

### SC-023
- **Tier:** T1 (Mainnet Consensus)
- **Confidence:** high
- **Rule:** When SCRIPT_VERIFY_P2SH is set and the scriptPubKey is the 23-byte HASH160 pattern, a true hash match MUST be followed by EvalScript of the last scriptSig push. OP_RESERVED in that redeem fails only when it runs. A branch not taken does not fail. The redeem runs after scriptPubKey and before the witness.
- **Specification:** [§5.2](PROTOCOL.md#52-script-execution) VerifyScript step 4
- **Implementation:** `script::verify_script` (`apply_p2sh_redeem`)

### SC-024
- **Tier:** T1 (Mainnet Consensus)
- **Confidence:** high
- **Rule:** OP_ELSE without a matching OP_IF or OP_NOTIF MUST fail. Each OP_ELSE in an open conditional inverts whether that branch executes, including a second OP_ELSE.
- **Specification:** [§5.2](PROTOCOL.md#52-script-execution) EvalScript
- **Implementation:** `script::eval_script`

---

## 6. UTXO Rules

UTXO set transitions and invariants.

### UTX-001
- **Tier:** T1 (Mainnet Consensus)
- **Confidence:** high
- **Rule:** Non-coinbase ApplyTransaction MUST remove all spent prevouts. An output joins the set unless its script begins with `OP_RETURN` or is longer than 10,000 bytes.
- **Specification:** [§5.3.2](PROTOCOL.md#532-transaction-application-equivalence) ApplyTransaction
- **Implementation:** the chain set the node reports. `block::apply::apply_transaction` inserts every output; [D-11](SPEC_CORE_DELTA.md#d-11--overlay-inserts-every-output) records that superset.

### UTX-002
- **Tier:** T1 (Mainnet Consensus)
- **Confidence:** high
- **Rule:** Coinbase ApplyTransaction adds outputs that join and removes no inputs. An output joins the set unless its script begins with `OP_RETURN` or is longer than 10,000 bytes.
- **Specification:** [§5.3.2](PROTOCOL.md#532-transaction-application-equivalence) ApplyTransaction
- **Implementation:** the chain set the node reports. `block::apply::apply_transaction` inserts every output; [D-11](SPEC_CORE_DELTA.md#d-11--overlay-inserts-every-output) records that superset.

### UTX-006
- **Tier:** T1 (Mainnet Consensus)
- **Confidence:** high
- **Rule:** Valid non-coinbase transactions MUST conserve value: input sum ≥ output sum.
- **Specification:** [§8.1](PROTOCOL.md#81-economic-security) Conservation of Value
- **Implementation:** `transaction::check_tx_inputs` — Z3-verified (spec_locked)

### UTX-007
- **Tier:** T1 (Mainnet Consensus)
- **Confidence:** high
- **Rule:** Spent prevouts MUST exist in the UTXO set before a non-coinbase transaction is accepted.
- **Specification:** [§5.1](PROTOCOL.md#51-transaction-validation) CheckTxInputs
- **Implementation:** `transaction::check_tx_inputs` — Z3-verified (spec_locked)

---

## 7. Contextual Validation

Height-dependent, time-dependent, and sequence-lock rules.

### CTX-001
- **Tier:** T1 (Mainnet Consensus)
- **Confidence:** high
- **Rule:** Sequence lock bit 31 set (0x80000000) MUST disable relative locktime for that input.
- **Specification:** [§5.5](PROTOCOL.md#55-sequence-locks-bip68) IsSequenceDisabled, **F_SequenceDisabledWhenBit31Set**
- **Implementation:** `locktime::is_sequence_disabled` — Z3-verified (F_* formulas)

### CTX-002
- **Tier:** T1 (Mainnet Consensus)
- **Confidence:** high
- **Rule:** Sequence lock bit 22 set (0x00400000) MUST mean time-based lock; clear MUST mean height-based.
- **Specification:** [§5.5](PROTOCOL.md#55-sequence-locks-bip68) ExtractSequenceTypeFlag, **F_SequenceTypeTimeWhenBit22Set**, **F_SequenceTypeHeightWhenBit22Clear**
- **Implementation:** `locktime::extract_sequence_type_flag` — Z3-verified (F_* formulas)

### CTX-003
- **Tier:** T1 (Mainnet Consensus)
- **Confidence:** high
- **Rule:** Extracted sequence locktime value MUST be in [0, 65535] (lower 16 bits).
- **Specification:** [§5.5](PROTOCOL.md#55-sequence-locks-bip68) **F_SequenceLockTimeMask**
- **Implementation:** `locktime::extract_sequence_locktime_value` — Z3-verified (F_* formulas)

### CTX-004
- **Tier:** T1 (Mainnet Consensus)
- **Confidence:** high
- **Rule:** Sequence locks MUST only be enforced when tx.version ≥ 2 and CSV script flag (0x400) is active.
- **Specification:** [§5.5](PROTOCOL.md#55-sequence-locks-bip68) CalculateSequenceLocks
- **Implementation:** `sequence_locks::calculate_sequence_locks` — Z3-verified (spec_locked)

### CTX-005
- **Tier:** T1 (Mainnet Consensus)
- **Confidence:** high
- **Rule:** Time-based sequence locks MUST use value × 512 seconds added to the median time of the block before the one that confirmed the coin, minus 1.
- **Specification:** [§5.5](PROTOCOL.md#55-sequence-locks-bip68) CalculateSequenceLocks, **F_SequenceTimeEncoding**
- **Implementation:** `sequence_locks::calculate_sequence_locks` — Z3-verified (F_* formulas)

### CTX-006
- **Tier:** T1 (Mainnet Consensus)
- **Confidence:** high
- **Rule:** Height-based sequence locks MUST use coin height + value − 1.
- **Specification:** [§5.5](PROTOCOL.md#55-sequence-locks-bip68) CalculateSequenceLocks, **F_SequenceLockHeightAdd**
- **Implementation:** `sequence_locks::calculate_sequence_locks` — Z3-verified (F_* formulas)

### CTX-007
- **Tier:** T1 (Mainnet Consensus)
- **Confidence:** high
- **Rule:** EvaluateSequenceLocks MUST return true iff block height > min_height (when set) AND the median time of the blocks before the block being judged > min_time (when set).
- **Specification:** [§5.5](PROTOCOL.md#55-sequence-locks-bip68) EvaluateSequenceLocks, **F_EvalSeqLocks***, **Theorem 5.5.2**
- **Implementation:** `sequence_locks::evaluate_sequence_locks` — Z3-verified (F_* formulas)

### CTX-008
- **Tier:** T1 (Mainnet Consensus)
- **Confidence:** high
- **Rule:** Median time past MUST be T[⌊|T|/2⌋] after sorting the last up-to-11 timestamps (BIP113). When |T| is even this is the upper middle element, not the mean of the two central values.
- **Specification:** [§5.5](PROTOCOL.md#55-sequence-locks-bip68) GetMedianTimePast, **F_MtpIndex**, **F_MtpIndexN4**, **F_MtpIndexN11**
- **Implementation:** `bip113::get_median_time_past` — Z3-verified (spec_locked + F_* formulas)

### CTX-009
- **Tier:** T3b (Relay and Mempool Policy)
- **Confidence:** high
- **Rule:** Mempool admission MUST require absolute and relative locktimes satisfied at chain tip.
- **Specification:** [§9.1.1](PROTOCOL.md#911-transaction-finality) CheckFinalTxAtTip
- **Implementation:** `mempool::is_final_tx` — Z3-verified (spec_locked)

### CTX-010
- **Tier:** T1 (Mainnet Consensus)
- **Confidence:** high
- **Rule:** Difficulty retarget timespan MUST be last−first over the completed D-block period (D−1 = 2015 intervals) and MUST be clamped to [T_expected/4, 4×T_expected] (factor-of-4 bound).
- **Specification:** [§7.1](PROTOCOL.md#71-difficulty-adjustment) GetNextWorkRequired, **Theorem 7.1**, **F_RetargetIntervalCount**
- **Implementation:** `pow::get_next_work_required` — Z3-verified (Tier 1 + F_* formulas)

### CTX-011
- **Tier:** T2 (Alternative-Network Consensus)
- **Confidence:** high
- **Rule:** When EnforceBIP94(n), first block of new difficulty period MUST have time ≥ prev.time − 600.
- **Specification:** [§7.1](PROTOCOL.md#71-difficulty-adjustment) BIP94 Timestamp Rule
- **Implementation:** `pow::get_next_work_required` — Z3-verified (spec_locked)

### CTX-012
- **Tier:** T1 (Mainnet Consensus)
- **Confidence:** high
- **Rule:** All consensus monetary sums and comparisons MUST be evaluated over exact non-negative integers without modular wrap-around, overflow, or underflow.
- **Specification:** [§13.3.1](PROTOCOL.md#1331-integer-arithmetic-overflowunderflow), **F_FeeArithmeticNonNeg**, **F_FeeArithmeticBounded**
- **Implementation:** `transaction::check_transaction`, `economic::calculate_fee` — Z3-verified (F_* formulas)

### CTX-013
- **Tier:** T1 (Mainnet Consensus)
- **Confidence:** high
- **Rule:** A relative-lock input whose prevout is missing MUST fail before that transaction's outputs are recorded.
- **Specification:** [§5.5](PROTOCOL.md#55-sequence-locks-bip68) CalculateSequenceLocks
- **Implementation:** `block::connect::enforce_relative_locks`

### CTX-014
- **Tier:** T1 (Mainnet Consensus)
- **Confidence:** high
- **Rule:** When the operand's bit 31 is clear and the transaction version is at least 2, OP_CHECKSEQUENCEVERIFY MUST fail when bit 31 of the input's own sequence is set, when the operand and the sequence are not the same kind, and when the operand's value is above the sequence's value.
- **Specification:** [§5.5](PROTOCOL.md#55-sequence-locks-bip68) OP_CHECKSEQUENCEVERIFY
- **Implementation:** `OP_CHECKSEQUENCEVERIFY` in `script` (`locktime::check_bip112` compares kind and value)

### CTX-015
- **Tier:** T1 (Mainnet Consensus)
- **Confidence:** high
- **Rule:** CheckFinalTx($tx$, height, time) is true when the lock time is zero, or is below the block's height or time according to LocktimeType, or every input's sequence is `0xffffffff`. From height 419,328 the time is the median time past. Below that height the time is the block's own time.
- **Specification:** [§5.3.2](PROTOCOL.md#532-transaction-application-equivalence) CheckFinalTx
- **Implementation:** `block::connect::enforce_tx_finality`
---

## 8. Activation Height Tables

Canonical activation and deactivation heights for this register (**not** Orange Paper [§8 Security Properties](PROTOCOL.md#8-security-properties)). Source: `blvm-primitives` constants (`BIP*_ACTIVATION_*`), `blvm-consensus::activation::ForkActivationTable`, Orange Paper [§5.4](PROTOCOL.md#54-bip-validation-rules) and [§5.2.5](PROTOCOL.md#525-script-verification-flags). Heights are **inclusive** (rule active when `height >= activation`). The duplicate-transaction check is active at every height and does not turn off. After the known height-in-coinbase block the lookup may be skipped until height 1,983,702.

### Table 1 — Soft fork activation heights

| Fork | BIP | Mainnet | Testnet | Regtest | Signet | Enforced by |
|------|-----|---------|---------|---------|--------|-------------|
| P2SH | 16 | baseline mask | 0 | 0 | 0 | `get_block_script_verify_flags_core`. Height 173,805 gates `CalculateScriptFlags` only |
| Height in coinbase | 34 | 227,931 | 21,111 | 1 | 1 | `BIP34Check`, `BIP90Check` (min version 2) |
| Strict DER | 66 | 363,725 | 330,776 | 1 | 1 | `BIP66Check`, `BIP90Check` (min version 3) |
| CLTV | 65 | 388,381 | 581,885 | 1 | 1 | `BIP65Check`, `BIP90Check` (min version 4) |
| CSV + sequence locks | 68/112 | 419,328 | 770,112 | 1 | 1 | `CalculateSequenceLocks`, `CalculateScriptFlags` |
| Median time past | 113 | 419,328 | 770,112 | 0 | 1 | H05 header floor whenever a time context is present. These heights are the BIP113 locktime cutoff in `enforce_tx_finality`, not a gate on the header check |
| SegWit v0 | 141 | 481,824 | 834,624 | 0 | 1 | `ValidateSegWitBlock` (witness data on the block and the commitment). Spending a witness program follows the mask |
| NULLDUMMY | 147 | 481,824 | 834,624 | 0 | 1 | `get_block_script_verify_flags_core` |
| Taproot | 341/342 | mask | mask | 0 | 1 | block script mask. `taproot_activation_height` is not the spending gate |
| CTV | 119 | — (disabled) | — (disabled) | 0 | — (disabled) | `BIP119Check` (feature-gated; `u64::MAX` = never) |
| CSFS | 348 | — (disabled) | — (disabled) | 0 | — (disabled) | `BIP348Check` (feature-gated) |
| Consensus cleanup | 54 | — (disabled) | — (disabled) | configurable | — (disabled) | `IsBip54ActiveAt`, version bits |

**Notes:**
- SegWit and BIP147 share mainnet height 481,824 (same deployment).
- BIP68 and BIP112 share activation height; CSV script flag and sequence-lock enforcement activate together.
- CTV/CSFS/BIP54 default to inactive on mainnet/testnet (`activation height = u64::MAX` or 0 = disabled per fork table builder).
- Regtest: BIP34, BIP66, BIP65, and CSV start at height 1, so the version-1 genesis is valid. SegWit, Taproot, and the other buried regtest forks stay at height 0.
- Signet: most soft forks active from height 1 (`ForkActivationTable`); Taproot activation helper returns 1; BIP54/CTV/CSFS default inactive (`u64::MAX`).

### Table 2 — BIP90 minimum block version (HDR-002)

| Condition (height h) | Minimum version |
|----------------------|-----------------|
| h < BIP34 activation | none (version 0 is valid) |
| BIP34 ≤ h < BIP66 | 2 |
| BIP66 ≤ h < BIP65 | 3 |
| h ≥ BIP65 activation | 4 |

Versions retired after activation (informative): BIP34 retires 0,1; BIP66 retires 2; BIP65 retires 3.

### Table 3 — BIP30 exempt blocks

The duplicate-transaction check is active on every network at every height. It does not turn off. Only these two mainnet blocks are exempt, and only when the block hash matches:

| Height | Block hash |
|--------|------------|
| 91,842 | `00000000000a4d0a398161ffc163c503763b1f4360639393e0e4c8e300e0caec` |
| 91,880 | `00000000000743f190a18c5577a3c2d2a1f610ae9601ac046a38084ccb7cd721` |

On a chain whose block at the height-in-coinbase activation is the known one, the lookup may be skipped after that block until height 1,983,702. From that height the lookup is mandatory again. Testnet, regtest, and signet have no exempt blocks. Regtest and signet never skip the lookup.

Enforced by `bip_validation::check_bip30`. `ForkId::Bip30` is active at every height (`height <= u64::MAX`).

### Table 4 — Consensus script verification flags at activation (mainnet)

| Flag | Value | Activation height | Always-on after activation? |
|------|-------|-------------------|----------------------------|
| SCRIPT_VERIFY_P2SH | 0x01 | baseline mask | Yes (every tx; exception hashes replace the mask) |
| SCRIPT_VERIFY_DERSIG | 0x04 | 363,725 | Yes (consensus block validation) |
| SCRIPT_VERIFY_CHECKLOCKTIMEVERIFY | 0x200 | 388,381 | Yes |
| SCRIPT_VERIFY_CHECKSEQUENCEVERIFY | 0x400 | 419,328 | Yes |
| SCRIPT_VERIFY_WITNESS | 0x800 | baseline mask | Yes (every tx; exception hashes replace the mask) |
| SCRIPT_VERIFY_NULLDUMMY | 0x10 | 481,824 | Yes |

`SCRIPT_VERIFY_WITNESS_PUBKEYTYPE` (0x8000) is standardness. The block mask does not set it. Height 173,805 is the BIP16 gate inside `CalculateScriptFlags`. It is not the connect mask.

Source: [§5.2.5](PROTOCOL.md#525-script-verification-flags) block script mask; implemented in `block::script_cache::get_block_script_verify_flags_core`.

---

## 9. Soft Fork Activation

BIP activation rule entries (refer to **[§8 of this register](#8-activation-height-tables)** for activation height tables). Individual SF-* rules state the MUST invariant; Table 1 is the canonical height register.

### SF-001
- **Tier:** T1 (Mainnet Consensus)
- **Confidence:** high
- **Rule:** The block script mask MUST include SCRIPT_VERIFY_P2SH at every height, except when a script-flag exception replaces the mask. Height 173,805 is the BIP16 gate inside CalculateScriptFlags, and that function is not the connect mask.
- **Specification:** [§5.2.5](PROTOCOL.md#525-script-verification-flags) block script mask
- **Implementation:** `block::script_cache::get_block_script_verify_flags_core` — Z3 consensus-set `block_script_mask`

### SF-002
- **Tier:** T1 (Mainnet Consensus)
- **Confidence:** high
- **Rule:** BIP34 (height in coinbase) MUST activate at mainnet height 227,931.
- **Specification:** [§5.4.2](PROTOCOL.md#542-bip34-block-height-in-coinbase) BIP34Check
- **Implementation:** `bip_validation::check_bip34` — Z3-verified (spec_locked)

### SF-003
- **Tier:** T1 (Mainnet Consensus)
- **Confidence:** high
- **Rule:** BIP66 (strict DER) MUST activate at mainnet height 363,725.
- **Specification:** [§5.4.3](PROTOCOL.md#543-bip66-strict-der-signature-validation) BIP66Check
- **Implementation:** `bip_validation::check_bip66` — Z3-verified (spec_locked)

### SF-004
- **Tier:** T1 (Mainnet Consensus)
- **Confidence:** high
- **Rule:** BIP65 (CLTV) MUST activate at mainnet height 388,381.
- **Specification:** [§5.4.7](PROTOCOL.md#547-bip65-op_checklocktimeverify-cltv) BIP65Check, [§5.2.5](PROTOCOL.md#525-script-verification-flags)
- **Implementation:** `block::script_cache::calculate_base_script_flags_for_block` — Z3-verified (spec_locked)

### SF-005
- **Tier:** T1 (Mainnet Consensus)
- **Confidence:** high
- **Rule:** BIP68/112 (CSV) MUST activate at mainnet height 419,328.
- **Specification:** [§5.5](PROTOCOL.md#55-sequence-locks-bip68), [§5.2.5](PROTOCOL.md#525-script-verification-flags)
- **Implementation:** `block::script_cache::calculate_base_script_flags_for_block` — Z3-verified (spec_locked)

### SF-006
- **Tier:** T1 (Mainnet Consensus)
- **Confidence:** high
- **Rule:** NULLDUMMY is added at mainnet height 481,824. Witness data on the block and the commitment use that height. Spending a witness program follows the mask.
- **Specification:** [§11.1](PROTOCOL.md#111-segregated-witness-segwit), [§5.4.5](PROTOCOL.md#545-bip147-nulldummy-enforcement) BIP147Check
- **Implementation:** `block::script_cache::calculate_base_script_flags_for_block` adds NULLDUMMY at that height. It does not set WITNESS and does not check witness data or the commitment.

### SF-008
- **Tier:** T2 (Alternative-Network Consensus)
- **Confidence:** high
- **Rule:** Taproot activation constants MUST be testnet height 2,011,968, regtest height 0, and signet height 1. Those constants are not the spending gate.
- **Specification:** [§11.2](PROTOCOL.md#112-taproot) **F_TaprootActivationTestnet**, **F_TaprootActivationRegtest**; signet uses height 1 per `ForkActivationTable`
- **Implementation:** `activation::taproot_activation_height` — Z3-verified (F_* formulas)

### SF-009
- **Tier:** T4 (Proposed Soft Forks and Optional Extensions)
- **Confidence:** high
- **Rule:** BIP54 version-bits signal MUST use bit 15 with start time 0.
- **Specification:** [§5.4.9](PROTOCOL.md#549-bip54-consensus-cleanup) **F_Bip54SignalBit**, **F_Bip54StartTimeZero**
- **Implementation:** `version_bits::bip54_deployment_for_network` — Z3-verified (F_* formulas)

### SF-010
- **Tier:** T4 (Proposed Soft Forks and Optional Extensions)
- **Confidence:** high
- **Rule:** IsBip54ActiveAt MUST return true at and after the configured activation threshold height.
- **Specification:** [§5.4.9](PROTOCOL.md#549-bip54-consensus-cleanup) **F_BIP54ActivationThreshold**, IsBip54ActiveAt
- **Implementation:** `bip_validation::is_bip54_active_at` — Z3-verified (F_* formulas)

### SF-011
- **Tier:** T1 (Mainnet Consensus)
- **Confidence:** high
- **Rule:** Before BIP66 activation, DER check MUST pass for any signature.
- **Specification:** [§5.4.3](PROTOCOL.md#543-bip66-strict-der-signature-validation) **F_BIP66ActivationBelow**, **F_BIP66ActivationAt**, **F_StrictDERSoundness**
- **Implementation:** `bip_validation::check_bip66`, `is_strict_der`

### SF-012
- **Tier:** T1 (Mainnet Consensus)
- **Confidence:** high
- **Rule:** Before BIP34, the version check MUST pass for every header version, including 0.
- **Specification:** [§5.4.4](PROTOCOL.md#544-bip90-block-version-enforcement) **F_BIP90PreActivationPass**
- **Implementation:** `bip_validation::check_bip90` — Z3-verified (F_BIP90PreActivationPass)

### SF-013
- **Tier:** T1 (Mainnet Consensus)
- **Confidence:** high
- **Rule:** Before BIP147 activation, the connect mask does not set SCRIPT_VERIFY_NULLDUMMY, so a non-empty CHECKMULTISIG dummy passes.
- **Specification:** [§5.4.5](PROTOCOL.md#545-bip147-nulldummy-enforcement)
- **Implementation:** `block::script_cache::get_block_script_verify_flags_core`. `bip_validation::check_bip147` returns success before the height and is not the connect path.

### SF-015
- **Tier:** T4 (Proposed Soft Forks and Optional Extensions)
- **Confidence:** high
- **Rule:** BIP54 activation height MUST be discoverable from version-bits lock-in on the header chain.
- **Specification:** [§5.4.9](PROTOCOL.md#549-bip54-consensus-cleanup) ActivationHeightFromVersionBits
- **Implementation:** `version_bits::activation_height_from_headers` — spec_locked [§5.4.9](PROTOCOL.md#549-bip54-consensus-cleanup)

---

## 10. Consensus Constants

Numeric limits referenced by consensus rules (Orange Paper [§4](PROTOCOL.md#4-consensus-constants)).

### CONST-001
- **Tier:** T1 (Mainnet Consensus)
- **Confidence:** high
- **Rule:** All monetary amounts MUST be denominated in satoshis; C = 10⁸ satoshis per BTC.
- **Specification:** [§4.1](PROTOCOL.md#41-monetary-constants) C
- **Implementation:** `blvm_primitives::constants::C` — Z3-verified (via economic functions)

### CONST-002
- **Tier:** T1 (Mainnet Consensus)
- **Confidence:** high
- **Rule:** No individual output value or sum of output values in a transaction MAY exceed `M_max = 21 × 10⁶ × C`. *(Upper bound also follows from value conservation and total issued supply < `M_max`.)*
- **Specification:** [§4.1](PROTOCOL.md#41-monetary-constants) M_max
- **Implementation:** `transaction::check_transaction` — Z3-verified (spec_locked)

### CONST-003
- **Tier:** T1 (Mainnet Consensus)
- **Confidence:** high
- **Rule:** Block subsidy MUST halve every 210,000 blocks on mainnet, testnet, testnet4, and signet. Regtest MUST halve every 150 blocks.
- **Specification:** [§4.1](PROTOCOL.md#41-monetary-constants) H
- **Implementation:** `economic::get_block_subsidy`, `economic::subsidy_halving_interval` — Z3-verified (Tier 1)

### CONST-004
- **Tier:** T1 (Mainnet Consensus)
- **Confidence:** high
- **Rule:** Block total weight MUST NOT exceed W_max = 4,000,000.
- **Specification:** [§4.2](PROTOCOL.md#42-block-constants) W_max
- **Implementation:** `segwit::calculate_block_weight` — Z3-verified (spec_locked)

### CONST-005
- **Tier:** T1 (Mainnet Consensus)
- **Confidence:** high
- **Rule:** Block total sigop cost MUST NOT exceed S_max = 80,000.
- **Specification:** [§4.2](PROTOCOL.md#42-block-constants) S_max
- **Implementation:** `sigop::get_transaction_sigop_cost` — Z3-verified (spec_locked)

### CONST-006
- **Tier:** T1 (Mainnet Consensus)
- **Confidence:** high
- **Rule:** Coinbase outputs MUST NOT be spendable until R = 100 blocks after creation.
- **Specification:** [§4.2](PROTOCOL.md#42-block-constants) R
- **Implementation:** `transaction::check_coinbase_maturity` — spec_locked [§5.1](PROTOCOL.md#51-transaction-validation)

### CONST-007
- **Tier:** T1 (Mainnet Consensus)
- **Confidence:** high
- **Rule:** Base and WitnessV0 scripts MUST respect L_script = 10,000 and L_ops = 201. A Tapscript is held to neither. Every script respects L_stack = 1,000 and L_element = 520.
- **Specification:** [§4.3](PROTOCOL.md#43-script-constants)
- **Implementation:** `script::eval_script`, `witness::validate_segwit_witness_structure` — Z3-verified (spec_locked)

### CONST-008
- **Tier:** T1 (Mainnet Consensus)
- **Confidence:** high
- **Rule:** On mainnet, testnet, testnet4, and signet, difficulty MUST adjust every 2,016 blocks with target spacing 600 seconds. Regtest MUST NOT retarget. Off a retarget, testnet, testnet4, and regtest MUST allow the proof-of-work limit when the header timestamp is more than two target spacings after the parent, and otherwise walk back to the nearest block that does not state the limit or stands at a retarget. At a retarget the allowance does not apply.
- **Specification:** [§4.4](PROTOCOL.md#44-difficulty-constants), [§7.1](PROTOCOL.md#71-difficulty-adjustment) GetNextWorkRequired
- **Implementation:** `pow::next_required_bits` — Z3-verified (Tier 1)

---

## 11. Economic Model

Subsidy, supply, and fee rules (Orange Paper [§6](PROTOCOL.md#6-economic-model)).

### ECO-001
- **Tier:** T1 (Mainnet Consensus)
- **Confidence:** high
- **Rule:** Block subsidy MUST equal INITIAL_SUBSIDY right-shifted by k = ⌊h/H⌋ (integer `>>`, not the real-valued form 50×C×2^(−k)). The result MUST be 0 for every height h ≥ 33×H. The k ≥ 64 arm MUST return 0 because a 64-bit right-shift is undefined.
- **Specification:** [§6.1](PROTOCOL.md#61-block-subsidy) GetBlockSubsidy, **Theorem 6.1.1**, **Theorem 6.1.2**, **F_SubsidyZeroAfter33**, **F_SubsidyZeroAfter64**, **F_SubsidyPiecewise**, **F_SubsidyFloorHalf**
- **Implementation:** `economic::get_block_subsidy` — Z3-verified (Tier 1 + F_* formulas)

### ECO-006
- **Tier:** T1 (Mainnet Consensus)
- **Confidence:** high
- **Rule:** Valid transaction fees MUST be ≥ 0 (inputs ≥ outputs).
- **Specification:** [§6.5](PROTOCOL.md#65-fee-market) CalculateFee, **F_FeeNonNeg**, **Theorem 6.5**
- **Implementation:** `economic::calculate_fee` — Z3-verified (F_* formulas)

---

## 12. Proof of Work

Difficulty encoding and validation (Orange Paper [§7](PROTOCOL.md#7-proof-of-work)).

### POW-001
- **Tier:** T1 (Mainnet Consensus)
- **Confidence:** high
- **Rule:** Compact difficulty bits MUST be > 0 for valid target expansion.
- **Specification:** [§7.1](PROTOCOL.md#71-difficulty-adjustment) **F_ExpandTargetDomain**
- **Implementation:** `pow::expand_target` — Z3-verified (Tier 1)

### POW-002
- **Tier:** T1 (Mainnet Consensus)
- **Confidence:** high
- **Rule:** A zero mantissa expands to zero. An exponent below 3 shifts the mantissa right. A larger exponent shifts it left, and the encoding overflows when that shift does not fit in 256 bits.
- **Specification:** [§7.1](PROTOCOL.md#71-difficulty-adjustment) **F_ExpandTargetZeroMantissa**, **F_ExpandTargetNonZeroMantissa**, **Theorem 7.1.1**
- **Implementation:** `pow::expand_target` — Z3-verified (F_* formulas)

### POW-003
- **Tier:** T1 (Mainnet Consensus)
- **Confidence:** high
- **Rule:** GetNextWorkRequired result MUST be ≤ MAX_TARGET. It may be 0.
- **Specification:** [§7.1](PROTOCOL.md#71-difficulty-adjustment) **Theorem 7.1.2**, **F_NextWorkClamped**
- **Implementation:** `pow::next_required_bits` — the connect path. `pow::get_next_work_required` still refuses 0 and is not that path.

### POW-004
- **Tier:** T1 (Mainnet Consensus)
- **Confidence:** high
- **Rule:** Write-then-read of CompressTarget keeps the three bytes. Read-then-write need not. ExpandTarget(CompressTarget(T)) ≤ T.
- **Specification:** [§7.1](PROTOCOL.md#71-difficulty-adjustment) GetNextWorkRequired (Compress step)
- **Implementation:** `pow::compress_target` — Z3-verified (Tier 1 + spec_locked)

---

## 13. SegWit

Segregated witness rules (Orange Paper [§11.1](PROTOCOL.md#111-segregated-witness-segwit)).

### SEG-001
- **Tier:** T1 (Mainnet Consensus)
- **Confidence:** high
- **Rule:** Transaction weight MUST equal 3 × baseSize + totalSize (BIP141), which MUST equal 4 × baseSize + witnessSize when totalSize = baseSize + witnessSize. The stripped size MUST include every script byte.
- **Specification:** [§11.1.1](PROTOCOL.md#1111-weight-and-size-calculations) CalculateTransactionWeight, **Theorem 11.1.1**, **F_WeightEquiv**, **F_StrippedSizeCountsScripts**
- **Implementation:** `segwit::calculate_transaction_weight`, `witness::calculate_transaction_weight_segwit` — Z3-verified (spec_locked + F_* formulas)

### SEG-002
- **Tier:** T3b (Relay and Mempool Policy)
- **Confidence:** high
- **Rule:** Virtual size MUST satisfy weight/4 ≤ vsize ≤ weight/4 + 1.
- **Specification:** [§11.1.1](PROTOCOL.md#1111-weight-and-size-calculations) **F_WeightToVSizeFloor**, **F_WeightToVSizeCeiling**
- **Implementation:** `witness::weight_to_vsize` — Z3-verified (F_* formulas)

### SEG-003
- **Tier:** T1 (Mainnet Consensus)
- **Confidence:** high
- **Rule:** SegWit v0 witness programs MUST be 20 or 32 bytes; invalid lengths MUST be rejected.
- **Specification:** [§11.1.3](PROTOCOL.md#1113-witness-program-extraction) **F_WitnessProgramLength20Valid**, **F_WitnessProgramLength32Valid**, **F_WitnessProgramLengthInvalid**
- **Implementation:** `witness::validate_witness_program_length` — Z3-verified (F_* formulas)

### SEG-005
- **Tier:** T1 (Mainnet Consensus)
- **Confidence:** high
- **Rule:** Witness commitment MUST be SHA256d(WitnessRoot ∥ witness_reserved_value), not root alone.
- **Specification:** [§11.1.5](PROTOCOL.md#1115-witness-commitment-validation) ValidateWitnessCommitment
- **Implementation:** `segwit::validate_witness_commitment` — Z3-verified (spec_locked)

### SEG-006
- **Tier:** T1 (Mainnet Consensus)
- **Confidence:** high
- **Rule:** Nested P2WPKH/P2WSH-in-P2SH MUST use SigVersion WitnessV0 and BIP143 sighash.
- **Specification:** [§11.1.8](PROTOCOL.md#1118-nested-segwit-p2wsh-in-p2sh-p2wpkh-in-p2sh) **Theorem 11.1.2**
- **Implementation:** `script::verify_script` — Z3-verified (spec_locked)

### SEG-008
- **Tier:** T1 (Mainnet Consensus)
- **Confidence:** high
- **Rule:** A witness version byte MUST be OP_0 or OP_1 through OP_16. OP_1NEGATE and OP_RESERVED are not witness versions.
- **Specification:** [§11.1.3](PROTOCOL.md#1113-witness-program-extraction) **F_WitnessVersionRejected**, **F_WitnessVersionAccepted**
- **Implementation:** `witness::is_upgradable_witness_program` — Z3-verified (F_WitnessVersionRejected, F_WitnessVersionAccepted)

### SEG-009
- **Tier:** T1 (Mainnet Consensus)
- **Confidence:** high
- **Rule:** A witness commitment script that continues after the 32-byte commitment still matches. The 36-byte push is the push, not a maximum.
- **Specification:** [§11.1.5](PROTOCOL.md#1115-witness-commitment-validation) OP_RETURN format
- **Implementation:** `segwit::extract_witness_commitment`

### SEG-010
- **Tier:** T1 (Mainnet Consensus)
- **Confidence:** high
- **Rule:** A witness item, including one empty item, on an input that does not spend a witness program MUST fail that spend.
- **Specification:** [§11.1.2](PROTOCOL.md#1112-witness-structure-validation)
- **Implementation:** `script::verify_script` (`witness::witness_stack_is_null`)

---

## 14. Taproot

Taproot spending rules (Orange Paper [§11.2](PROTOCOL.md#112-taproot)).

### TAP-001
- **Tier:** T1 (Mainnet Consensus)
- **Confidence:** high
- **Rule:** P2TR scriptPubKey MUST be 34 bytes: OP_1 (0x51) PUSH32 (0x20) + 32-byte x-only key.
- **Specification:** [§11.2.1](PROTOCOL.md#1121-taproot-script-validation) ValidateTaprootScript, **F_TaprootOutputScriptLengthInvalid**
- **Implementation:** `taproot::validate_taproot_script`, `taproot::is_taproot_output` — Z3-verified (F_* formulas)

### TAP-002
- **Tier:** T1 (Mainnet Consensus)
- **Confidence:** high
- **Rule:** Inputs spending any native witness program (including P2TR) MUST have an empty `scriptSig` (general BIP141 native-witness rule).
- **Specification:** [§11.2](PROTOCOL.md#112-taproot) **Theorem 11.2.1**
- **Implementation:** `taproot::validate_taproot_transaction` — Z3-verified (spec_locked)

### TAP-003
- **Tier:** T1 (Mainnet Consensus)
- **Confidence:** high
- **Rule:** Output key MUST equal internal_key + TapTweak(merkle_root) × G. The low bit of the control block's first byte is that output key's Y parity and is checked with the tweak. The rest of the byte is the leaf version.
- **Specification:** [§11.2.2](PROTOCOL.md#1122-taproot-key-operations) ValidateTaprootKeyAggregation
- **Implementation:** `taproot::validate_taproot_key_aggregation` — Z3-verified (spec_locked)

### TAP-004
- **Tier:** T1 (Mainnet Consensus)
- **Confidence:** high
- **Rule:** Script-path spend MUST prove the script is in the Taproot merkle tree via TapLeaf/TapBranch hashes.
- **Specification:** [§11.2.3](PROTOCOL.md#1123-taproot-script-path) ValidateTaprootScriptPath, **Theorem 11.2.2**
- **Implementation:** `taproot::validate_taproot_script_path`, `taproot::parse_taproot_script_path_witness`, `taproot::compute_script_merkle_root` — Z3-verified (spec_locked)

### TAP-005
- **Tier:** T1 (Mainnet Consensus)
- **Confidence:** high
- **Rule:** After stripping any optional annex (when ≥ 2 witness elements are present and the last begins with `0x50`), a witness stack of 0 elements is invalid, 1 element selects key-path spend, and ≥ 2 elements selects script-path spend. In a key-path spend, the single signature element MUST be 64 bytes or 65 bytes (with a valid non-`0x00` sighash byte) and verify under BIP340.
- **Specification:** [§11.2.4](PROTOCOL.md#1124-taproot-witness-structure) ValidateTaprootWitnessStructure
- **Implementation:** `witness::validate_taproot_witness_structure` — Z3-verified (spec_locked)

### TAP-006
- **Tier:** T1 (Mainnet Consensus)
- **Confidence:** high
- **Rule:** Optional annex (last element starting with 0x50) MUST be stripped before path validation and sighash.
- **Specification:** [§11.2.4](PROTOCOL.md#1124-taproot-witness-structure) StripTaprootAnnex
- **Implementation:** `taproot::strip_taproot_annex` — Z3-verified (spec_locked)

### TAP-007
- **Tier:** T1 (Mainnet Consensus)
- **Confidence:** high
- **Rule:** Key-path sighash MUST use TaggedHash("TapSighash", SigMsg) with optional annex hash.
- **Specification:** [§11.2.6](PROTOCOL.md#1126-taproot-signature-hash) ComputeTaprootSignatureHash
- **Implementation:** `taproot::compute_taproot_signature_hash` — Z3-verified (spec_locked)

### TAP-008
- **Tier:** T1 (Mainnet Consensus)
- **Confidence:** high
- **Rule:** Script-path sighash MUST bind tapleaf hash, codeseparator position, and key version.
- **Specification:** [§11.2.7](PROTOCOL.md#1127-tapscript-signature-hash-bip-342) ComputeTapscriptSignatureHash, **Theorem 11.2.3**
- **Implementation:** `taproot::compute_tapscript_signature_hash` — Z3-verified (spec_locked)

### TAP-009
- **Tier:** T1 (Mainnet Consensus)
- **Confidence:** high
- **Rule:** OP_CHECKMULTISIG and OP_CHECKMULTISIGVERIFY fail when they run in a tapscript. A branch not taken does not fail.
- **Specification:** [§11.2.8](PROTOCOL.md#1128-tapscript-opcodes-and-sigop-counting-bip-342) Tapscript Opcodes
- **Implementation:** `script::eval_script` — Z3-verified (spec_locked)

### TAP-010
- **Tier:** T1 (Mainnet Consensus)
- **Confidence:** high
- **Rule:** In tapscript, the OP_SUCCESS bytes MUST make the script succeed when present anywhere, including an unexecuted branch. 0x50, 0x62, 0x89, 0x8a, and bb–fe stay in that set. 0xcc stays in that set until CSFS is active. In a legacy or witness-v0 script, the fifteen disabled opcodes fail wherever they stand, and so do OP_VERIF and OP_VERNOTIF. OP_RESERVED, OP_VER, OP_RESERVED1, OP_RESERVED2, and bb–fe fail only when they run.
- **Specification:** [§5.2.1](PROTOCOL.md#521-p2sh-push-only-validation) opcode table
- **Implementation:** `script::is_op_success`, `script::eval_script_with_context_full_inner` — Z3 consensus-set `tapscript_op_success`

### TAP-011
- **Tier:** T1 (Mainnet Consensus)
- **Confidence:** high
- **Rule:** In a tapscript, `OP_CHECKSIG` and `OP_CHECKSIGVERIFY` take no numeric argument: an empty signature evaluates to false, an empty public key fails the script, a 32-byte key verifies via BIP340, and any non-empty public key of length other than 32 bytes succeeds for any non-empty signature (upgradable public key version in consensus).
- **Specification:** [§11.2.8](PROTOCOL.md#1128-tapscript-opcodes-and-sigop-counting-bip-342) tapscript OP_CHECKSIG
- **Implementation:** `script::eval_checksig_tapscript`

### TAP-012
- **Tier:** T1 (Mainnet Consensus)
- **Confidence:** high
- **Rule:** A leaf version other than 0xc0 passes once its place in the tree is shown, and its script is not run.
- **Specification:** [§11.2.3](PROTOCOL.md#1123-taproot-script-path) ValidateTaprootScriptPath
- **Implementation:** `taproot::parse_taproot_script_path_witness`

### TAP-013
- **Tier:** T1 (Mainnet Consensus)
- **Confidence:** high
- **Rule:** In a tapscript, OP_IF and OP_NOTIF accept only an empty condition or the byte 0x01, whether or not MINIMALIF is set.
- **Specification:** [§5.2.4](PROTOCOL.md#524-conditional-opcode-execution) IsMinimalIfCondition
- **Implementation:** `script::control_flow::is_minimal_if_condition`

---

## 15. Chain Reorganization

Reorg and chain-work rules (Orange Paper [§11.3](ARCHITECTURE.md#113-chain-reorganization), ARCHITECTURE.md).

### REORG-001
- **Tier:** T1 (Mainnet Consensus)
- **Confidence:** high
- **Rule:** ShouldReorganize MUST return true only when the candidate chain is valid and has strictly greater cumulative work than the active chain.
- **Specification:** [§11.3](ARCHITECTURE.md#113-chain-reorganization) ShouldReorganize
- **Implementation:** `reorganization::should_reorganize` — Z3-verified (Tier 1)

### REORG-002
- **Tier:** T1 (Mainnet Consensus)
- **Confidence:** high
- **Rule:** CalculateChainWork MUST sum GetBlockProof(header.bits). GetBlockProof is `(~target / (target + 1)) + 1`, where target is ExpandTarget(bits), and 0 when that target is 0. The sum of the targets is not chain work.
- **Specification:** [§11.3](ARCHITECTURE.md#113-chain-reorganization) CalculateChainWork
- **Implementation:** `reorganization::calculate_chain_work`, `pow::get_block_proof` — Z3-verified (Tier 1)

### REORG-004
- **Tier:** T1 (Mainnet Consensus)
- **Confidence:** high
- **Rule:** ReorganizeChain MUST disconnect blocks back to common ancestor then connect new chain blocks in order.
- **Specification:** [§11.3](ARCHITECTURE.md#113-chain-reorganization) ReorganizeChain
- **Implementation:** `reorganization::reorganize_chain` — Z3-verified (spec_locked)

### SIG-001
- **Tier:** T2 (Alternative-Network Consensus)
- **Confidence:** high
- **Rule:** On signet, the coinbase witness commitment MUST satisfy the network challenge script (BIP325).
- **Specification:** [§11.5](PROTOCOL.md#115-signet-bip325) CheckSignetBlockSolution
- **Implementation:** `signet::check_signet_block_solution` — spec_locked [§11.5](PROTOCOL.md#115-signet-bip325); wired in `connect_block_inner` when `Network::Signet`

---

## 16. Security Properties

Cross-cutting security invariants (Orange Paper [§8](PROTOCOL.md#8-security-properties)).

---

## 17. Engineering Invariants

Implementation safety properties (Orange Paper [§13.3](PROTOCOL.md#133-engineering-invariants)).

### ENG-001
- **Tier:** T1 (Mainnet Consensus)
- **Confidence:** high
- **Rule:** Serialize/deserialize MUST be inverse operations for transactions, SegWit transactions, and headers.
- **Specification:** [§13.3.2](PROTOCOL.md#1332-serializationdeserialization-correctness) **Theorem 13.3.2.1–13.3.2.2**, [§8.2.2](PROTOCOL.md#822-round-trip-properties) Round-Trip Properties
- **Implementation:** `blvm_primitives::serialization::*` — Z3-verified (property tests; blvm-primitives)

### ENG-002
- **Tier:** T1 (Mainnet Consensus)
- **Confidence:** high
- **Rule:** Malformed or truncated wire data MUST be rejected deterministically.
- **Specification:** [§13.3.4](PROTOCOL.md#1334-parser-determinism) Parser Determinism
- **Implementation:** `blvm_primitives::serialization::*` — Z3-verified (property tests)

---

## 18. Mempool Relay Policy

Relay and mempool rules (Orange Paper [§9](PROTOCOL.md#9-mempool-protocol)). These are **not block consensus** but are specified in the Orange Paper.

### MEM-001
- **Tier:** T3b (Relay and Mempool Policy)
- **Confidence:** high
- **Rule:** Coinbase transactions MUST NOT be accepted to the mempool.
- **Specification:** [§9.1](PROTOCOL.md#91-mempool-validation) AcceptToMemoryPool
- **Implementation:** `mempool::accept_to_memory_pool` — Z3-verified (spec_locked)

### MEM-002
- **Tier:** T3b (Relay and Mempool Policy)
- **Confidence:** high
- **Rule:** Mempool transactions MUST pass CheckTransaction and IsStandardTx.
- **Specification:** [§9.1](PROTOCOL.md#91-mempool-validation), [§9.2](PROTOCOL.md#92-standard-transaction-rules) IsStandardTx
- **Implementation:** `mempool::accept_to_memory_pool`, `mempool::is_standard_tx` — Z3-verified (spec_locked)

### MEM-003
- **Tier:** T3b (Relay and Mempool Policy)
- **Confidence:** high
- **Rule:** Non-witness serialized size MUST be ≥ 65 bytes for mempool acceptance.
- **Specification:** [§9.1](PROTOCOL.md#91-mempool-validation) AcceptToMemoryPool
- **Implementation:** `mempool::accept_to_memory_pool` — Z3-verified (spec_locked)

### MEM-004
- **Tier:** T3b (Relay and Mempool Policy)
- **Confidence:** high
- **Rule:** RBF replacement MUST require conflicting prevouts and a higher fee rate. Conservative mode also requires a signal (`nSequence < SEQUENCE_FINAL`). Standard mode does not.
- **Specification:** [§9.3](PROTOCOL.md#93-replace-by-fee-rbf) ReplacementChecks, [§8.2.1](PROTOCOL.md#821-integration-properties) RBF Conflict Requirement
- **Implementation:** `mempool::replacement_checks` — Z3-verified (spec_locked)

---

## 19. Rules by Purpose Index

Entries in this register keep stable component-based identifiers (`HDR-*`, `BLK-*`, `TX-*`, `CB-*`, `SC-*`, `UTX-*`, `CTX-*`, `SF-*`, `CONST-*`, `ECO-*`, `POW-*`, `SEG-*`, `TAP-*`). The table below indexes active mainnet consensus rules by purpose (checklists exclude inactive proposals such as BIP54 and omit non-protocol checkpoints):

| Purpose Class | Summary of Active Mainnet Consensus Rules |
|---|---|
| **Meaning: Header** | Proof-of-work hash meets required target (`HDR-006`, `HDR-007`, `POW-*`); timestamp strictly above MTP and ≤ 2 hours ahead (`HDR-004`, `HDR-005`); minimum header versions after BIP34/66/65 (`HDR-001`, `HDR-002`). |
| **Meaning: Block** | Coinbase claim ≤ subsidy + fees (`BLK-006`, `ECO-*`); BIP34 coinbase height (`CB-*`); BIP30 no duplicate of unspent txid (`CB-005`, `CB-006`); witness commitment structure (`CB-009`, `SEG-005`). |
| **Meaning: Transaction** | Non-empty inputs and outputs (`TX-001`); non-negative output values and exact conservation of value (`TX-002`, `CTX-012`); prevouts exist, unspent, and no double-spend (`UTX-007`); coinbase maturity (`CB-*`); absolute & relative locktimes (`CTX-*`); script and witness verification (`BLK-005`, `SC-*`, `SEG-*`, `TAP-*`). |
| **Denial-of-Service Bounds** | Block weight limit `W_max = 4,000,000` (`BLK-011`, `CONST-*`); block sigop cost limit `S_max = 80,000` and 20-key multisig bound (`SC-007`–`009`, `CONST-*`); tapscript signature validation budget (`TAP-*`). |
| **Historical Artifacts** | Strict block transaction order / no forward intra-block references; single coinbase in position 0 (`BLK-002`); coinbase scriptSig length 2–100 bytes; unspendable genesis coinbase; compact-target sign bit; script push (520 B), size (10,000 B), op-count (201), and stack-depth (1,000) limits; extra dummy stack element consumed by `OP_CHECKMULTISIG`. |
| **Derived / Early-Rejection Guards** | `HDR-003` (timestamp ≠ 0), `BLK-001` (≥ 1 tx), `TX-003` / `CONST-002` (output sum ≤ 21M BTC), `TX-004` (intra-tx duplicate prevout), `TX-005` (non-null non-coinbase prevout), `TX-007` (tx stripped size × 4 ≤ `W_max`). Retained for ID stability; removing any of them changes no block's validity once the rules above hold. |

> **Derived Theorems & Implementation Scaffolding (Tier 5):** All 24 Tier 5 entries (derived supply theorems, function-equivalence checks, undo-log invariants, and determinism/complexity proof obligations) have been moved to [VERIFICATION_APPENDIX.md](VERIFICATION_APPENDIX.md) with all IDs preserved verbatim.

---

## 20. Gaps Register

No open gaps as of 2026-06-18.

### Implemented outside `blvm-consensus` (not gaps)

| Specification | Location |
|---------------|----------|
| [§10.1.1](PROTOCOL.md#1011-message-header-parsing) ParseMessage / CalculateChecksum | `blvm-protocol::node_tcp` (`spec_locked` 10.1.1); `blvm-node::network::protocol` (feature `protocol-verification`) |
| [§10.2.1](PROTOCOL.md#1021-handshake-invariants) Handshake ordering | `blvm-node::network::wire_dispatch` |

### Feature-gated (documented, not UNIMPLEMENTED)

| Specification | Location |
|---------------|----------|
| [§11.4](PROTOCOL.md#114-utxo-commitments) UTXO commitments | `blvm-protocol::utxo_commitments` — `GenerateCommitment`, `find_consensus`, `VerifyConsensusCommitment` (`spec_locked` 11.4); feature `utxo-commitments` |

### Closed (gap-closure pass)

HDR-008 node wiring; UTX-005 `VerifyUtxoSupply`; BIP54 BLK-012–014; ConnectBlock [§5.3.3](PROTOCOL.md#533-connectblock-pipeline); overlay ≡ ApplyTransaction (`tests/overlay_apply_equivalence.rs`); script fast-path ≡ VerifyScript (`tests/script_fast_path_equivalence.rs`); Signet SIG-001 (`signet::check_signet_block_solution`). October 2026: HDR-007 on connect, SC-023 redeem execution, SC-024 second OP_ELSE, CTX-013 missing relative-lock prevout, REORG-003 IBD undo of a spent or replaced coin. November 2026: HDR-001 version 0 before BIP34, block script mask, chain work as GetBlockProof, second coinbase, regtest intervals, integer supply.

---

## Document Statistics

| Metric | Count |
|--------|------:|
| **Total rules** | **172** |
| **With Orange Paper backing** | **172** |
| **UNIMPLEMENTED gaps (all crates)** | **0** |
| **UNSPECIFIED / partial** | **0** |
| **Activation height tables** | **4** ([§8 of this register](#8-activation-height-tables)) |

**Tier 1 Z3 functions:** `get_block_subsidy`, `expand_target`, `compress_target`, `check_proof_of_work`, `get_next_work_required`, `compute_block_tx_ids_spec`, `calculate_chain_work`, `should_reorganize`

**F_* formula witnesses (Z3):** 73 functions in `spec_witnesses.rs` covering subsidy (including tight zero at 33H, exact issued supply, issued-below-cap, and one-step monotonicity), fees, headers, BIP pre-activation passes, CLTV (including `(0,0)` pass), CSV, SegWit, Taproot activation, MTP index (n=2/4/11), combined stack limits, sequence-lock height add, next-work clamp, and engineering invariants.

---

*This register is derived from [PROTOCOL.md](PROTOCOL.md) v1.0 and `blvm-consensus` as of the workspace checkout. HTML rendering will be derived from this document.*
