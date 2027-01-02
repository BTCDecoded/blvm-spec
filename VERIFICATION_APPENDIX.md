# Verification Appendix — Tier 5 Derived Theorems and Implementation Scaffolding

This appendix holds all **24 Tier 5** entries moved out of [CONSENSUS_SPEC.md](CONSENSUS_SPEC.md) so the primary specification register stays focused on normative protocol rules while preserving every stable identifier and proof obligation verbatim.

An independent Bitcoin node implementation does **not** need to replicate internal function decompositions, undo-log layouts, or helper APIs listed here; conformance requires matching the observable block, transaction, and script validity outcomes defined in [CONSENSUS_SPEC.md](CONSENSUS_SPEC.md).

---

### SC-010
- **Tier:** T5 (Derived Theorems, Proofs, and Implementation Scaffolding)
- **Confidence:** high
- **Rule:** CountTapscriptSigOps MUST count opcodes 0xac, 0xad, and 0xba only at opcode positions, not inside pushes. That count is not the validation budget.
- **Specification:** [§11.2.8](PROTOCOL.md#1128-tapscript-opcodes-and-sigop-counting-bip-342) CountTapscriptSigOps, Tapscript validation budget
- **Implementation:** `sigop::count_tapscript_sigops` — Z3-verified (spec_locked). The budget is the execution-time check, not this function.

### SC-015
- **Tier:** T5 (Derived Theorems, Proofs, and Implementation Scaffolding)
- **Confidence:** high
- **Rule:** Script verification flags MUST be monotone in height (never removed once activated).
- **Specification:** [§5.2.5](PROTOCOL.md#525-script-verification-flags) CalculateScriptFlags
- **Implementation:** `block::script_cache::calculate_script_flags_for_block` — Z3-verified (spec_locked)

### SC-016
- **Tier:** T5 (Derived Theorems, Proofs, and Implementation Scaffolding)
- **Confidence:** high
- **Rule:** When a block hash is in ScriptFlagExceptions, override flags MUST be used instead of CalculateScriptFlags.
- **Specification:** [§5.2.6](PROTOCOL.md#526-script-flag-exceptions) ScriptFlagExceptions, GetBlockScriptFlags
- **Implementation:** `block::script_cache::get_block_script_flags` — Z3-verified (spec_locked)

### UTX-003
- **Tier:** T5 (Derived Theorems, Proofs, and Implementation Scaffolding)
- **Confidence:** high
- **Rule:** ApplyTransaction and ApplyTransactionWithId MUST produce identical UTXO results.
- **Specification:** [§5.3.2](PROTOCOL.md#532-transaction-application-equivalence) **Theorem 5.3.2**
- **Implementation:** `block::apply::apply_transaction`, `block::apply::apply_transaction_with_id`

### UTX-004
- **Tier:** T5 (Derived Theorems, Proofs, and Implementation Scaffolding)
- **Confidence:** high
- **Rule:** ApplyUndo after ConnectBlock MUST restore the prior UTXO set (disconnect idempotency).
- **Specification:** [§5.3.2](PROTOCOL.md#532-transaction-application-equivalence), [§8.2.1](PROTOCOL.md#821-integration-properties) ConnectBlock-DisconnectBlock Idempotency
- **Implementation:** `reorganization::disconnect_block` — Z3-verified (spec_locked)

### UTX-005
- **Tier:** T5 (Derived Theorems, Proofs, and Implementation Scaffolding)
- **Confidence:** high
- **Rule:** The sum of coin values at a height is at most the subsidies issued through that height. On the main chain it is less: the genesis coinbase is not a coin, two later coinbases overwrote earlier ones of the same id, a coinbase may claim less than `BLK-006` allows, and an output that can never be spent is not a coin.
- **Specification:** [§8.1](PROTOCOL.md#81-economic-security) **Theorem 8.1** (Coins and issued supply)
- **Implementation:** `economic::verify_utxo_supply` — spec_locked [§8.1](PROTOCOL.md#81-economic-security). Debug check only. Not a block rejection.

### SF-007
- **Tier:** T5 (Derived Theorems, Proofs, and Implementation Scaffolding)
- **Confidence:** high
- **Rule:** Taproot (BIP341/342) activation constant MUST be mainnet height 709,632. That constant is not the spending gate.
- **Specification:** [§11.2](PROTOCOL.md#112-taproot) **F_TaprootActivationMainnet**
- **Implementation:** `activation::taproot_activation_height` — Z3-verified (F_TaprootActivationMainnet)

### SF-014
- **Tier:** T5 (Derived Theorems, Proofs, and Implementation Scaffolding)
- **Confidence:** high
- **Rule:** All BIP rules MUST be enforced consistently after their activation heights.
- **Specification:** [§5.4](PROTOCOL.md#54-bip-validation-rules) **Corollary 5.4.1**
- **Implementation:** `block::connect::connect_block_inner` ([§5.3.3](PROTOCOL.md#533-connectblock-pipeline) pipeline + Corollary 5.4.1)

### ECO-002
- **Tier:** T5 (Derived Theorems, Proofs, and Implementation Scaffolding)
- **Confidence:** high
- **Rule:** TotalSupply(h) MUST equal the sum of GetBlockSubsidy(i) for i = 0..h.
- **Specification:** [§6.2](PROTOCOL.md#62-total-supply) TotalSupply
- **Implementation:** `economic::total_supply` — Z3-verified (spec_locked)

### ECO-003
- **Tier:** T5 (Derived Theorems, Proofs, and Implementation Scaffolding)
- **Confidence:** high
- **Rule:** TotalSupply MUST NOT exceed MAX_MONEY at any height. MAX_MONEY is the overflow-guard cap, not the issued supply.
- **Specification:** [§6.2](PROTOCOL.md#62-total-supply) **Theorem 6.2.2**, **F_TotalSupplyBound**, **F_IssuedSupplyBelowCap**
- **Implementation:** `economic::total_supply`, `economic::validate_supply_limit` — Z3-verified (F_* formulas)

### ECO-004
- **Tier:** T5 (Derived Theorems, Proofs, and Implementation Scaffolding)
- **Confidence:** high
- **Rule:** TotalSupply MUST be monotonically non-decreasing in height.
- **Specification:** [§6.2](PROTOCOL.md#62-total-supply) **Theorem 6.2.1**, **F_TotalSupplyNonNeg**, **F_TotalSupplyMonoStep**
- **Implementation:** `economic::total_supply` — Z3-verified (F_* formulas)

### ECO-005
- **Tier:** T5 (Derived Theorems, Proofs, and Implementation Scaffolding)
- **Confidence:** high
- **Rule:** ValidateSupplyLimit(h) MUST pass iff TotalSupply(h) ≤ MAX_MONEY.
- **Specification:** [§6.3](PROTOCOL.md#63-supply-limit-validation) **Theorem 6.3.1**, **F_TotalSupplyBound**, **F_TotalSupplyExact**, **F_IssuedSupplyBelowCap**
- **Implementation:** `economic::validate_supply_limit` — Z3-verified (spec_locked)

### ECO-007
- **Tier:** T5 (Derived Theorems, Proofs, and Implementation Scaffolding)
- **Confidence:** high
- **Rule:** For every height h ≥ 33×H, TotalSupply(h) MUST equal 2,099,999,997,690,000 satoshis.
- **Specification:** [§6.2](PROTOCOL.md#62-total-supply) **Theorem 6.2.3**, **F_TotalSupplyExact**
- **Implementation:** `economic::total_supply` — Z3-verified (F_TotalSupplyExact); production 64-epoch loop is body-locked

### POW-005
- **Tier:** T5 (Derived Theorems, Proofs, and Implementation Scaffolding)
- **Confidence:** high
- **Rule:** CheckProofOfWork MUST be deterministic for fixed header input.
- **Specification:** [§8.5](PROTOCOL.md#85-deterministic-properties) **Theorem 8.5.1**
- **Implementation:** `pow::check_proof_of_work` — Z3-verified (Tier 1)

### SEG-004
- **Tier:** T5 (Derived Theorems, Proofs, and Implementation Scaffolding)
- **Confidence:** high
- **Rule:** `IsSegWitTransaction` is true when the transaction creates a v0 output (22 or 34 bytes, OP_0 PUSH20 or PUSH32). That predicate MUST NOT reject a transaction that spends a witness program and creates none, and it MUST NOT gate `SCRIPT_VERIFY_WITNESS`.
- **Specification:** [§11.1.6](PROTOCOL.md#1116-segwit-transaction-detection) IsSegWitTransaction
- **Implementation:** `segwit::is_segwit_transaction` — Z3-verified (spec_locked)

### SEG-007
- **Tier:** T5 (Derived Theorems, Proofs, and Implementation Scaffolding)
- **Confidence:** high
- **Rule:** Empty witness stack (|w| = 0) MUST be considered empty by IsWitnessEmpty.
- **Specification:** [§11.1.2](PROTOCOL.md#1112-witness-structure-validation) **F_WitnessEmptyByLength**
- **Implementation:** `witness::is_witness_empty` — Z3-verified (F_* formulas)

### REORG-003
- **Tier:** T5 (Derived Theorems, Proofs, and Implementation Scaffolding)
- **Confidence:** high
- **Rule:** DisconnectBlock with undo log MUST perfectly invert ConnectBlock. The IBD undo log reads each spent coin from the view the block was checked against. A missing spent coin is an error. An output that replaces a coin already in that view records the replaced coin. An empty log is not a successful disconnect.
- **Specification:** [§11.3.1](ARCHITECTURE.md#1131-undo-log-pattern) DisconnectBlock, [§8.2.1](PROTOCOL.md#821-integration-properties) Idempotency Property
- **Implementation:** `reorganization::disconnect_block`, `block::script_cache::undo_log_from_overlay` — disconnect predicate Z3-verified (spec_locked)

### SEC-001
- **Tier:** T5 (Derived Theorems, Proofs, and Implementation Scaffolding)
- **Confidence:** high
- **Rule:** ComputeMerkleRoot MUST be deterministic for fixed input hash list.
- **Specification:** [§8.4.1](PROTOCOL.md#841-computemerkleroot) **F_MerkleMutationRejected**, **Theorem 8.4.1**
- **Implementation:** `mining::calculate_merkle_root` — Z3-verified (spec_locked)

### SEC-002
- **Tier:** T5 (Derived Theorems, Proofs, and Implementation Scaffolding)
- **Confidence:** high
- **Rule:** ConnectBlock MUST be deterministic for fixed block, UTXO set, and height.
- **Specification:** [§8.5](PROTOCOL.md#85-deterministic-properties) **Theorem 8.5.3**
- **Implementation:** `block::connect_block` — Z3-verified (spec_locked)

### SEC-003
- **Tier:** T5 (Derived Theorems, Proofs, and Implementation Scaffolding)
- **Confidence:** high
- **Rule:** ApplyTransaction MUST be deterministic and side-effect-free.
- **Specification:** [§8.5](PROTOCOL.md#85-deterministic-properties) **Theorem 8.5.2**, [§5.3.2](PROTOCOL.md#532-transaction-application-equivalence) **Corollary 5.3.2.1**
- **Implementation:** `block::apply::apply_transaction` — Z3-verified (spec_locked)

### SEC-004
- **Tier:** T5 (Derived Theorems, Proofs, and Implementation Scaffolding)
- **Confidence:** high
- **Rule:** For every height at or above `33 × 210,000`, total supply MUST equal 2,099,999,997,690,000 satoshis. The integer schedule does not reach 21 million BTC.
- **Specification:** [§8.1](PROTOCOL.md#81-economic-security) **Theorem 8.2**, [§6.2](PROTOCOL.md#62-total-supply) **Theorem 6.2.3**
- **Implementation:** `economic::total_supply` — Z3-verified (spec_locked)

### SEC-005
- **Tier:** T5 (Derived Theorems, Proofs, and Implementation Scaffolding)
- **Confidence:** high
- **Rule:** Script execution MUST be bounded in time and space O(L_ops).
- **Specification:** [§8.3](PROTOCOL.md#83-cryptographic-security) **Theorem 8.4**
- **Implementation:** `script::eval_script` — Z3-verified (spec_locked)

### ENG-003
- **Tier:** T5 (Derived Theorems, Proofs, and Implementation Scaffolding)
- **Confidence:** high
- **Rule:** The locktime type boundary at 500,000,000 is the CLTV rule only.
- **Specification:** [§13.3.5](PROTOCOL.md#1335-integration-proofs) **Theorem 13.3.5.1**
- **Implementation:** `locktime::get_locktime_type` — Z3-verified (F_* formulas)

### ENG-004
- **Tier:** T5 (Derived Theorems, Proofs, and Implementation Scaffolding)
- **Confidence:** high
- **Rule:** ConnectBlock MUST enforce subsidy, fees, and supply-limit economic invariants together.
- **Specification:** [§13.3.5](PROTOCOL.md#1335-integration-proofs) **Theorem 13.3.5.3**
- **Implementation:** `block::connect::connect_block_inner` + `economic::check_coinbase_subsidy` + `economic::verify_utxo_supply` ([§5.3.3](PROTOCOL.md#533-connectblock-pipeline))
