# Orange Paper Specification Tiers

This document defines the tier taxonomy used to separate Bitcoin mainnet consensus rules from non-mainnet rules, P2P networking, relay policy, inactive proposals, and BLVM-specific material across `PROTOCOL.md`, `ARCHITECTURE.md`, and `CONSENSUS_SPEC.md`.

## 1. Why Tagged Canonical Sources Plus Generated Views Beat Cutting `PROTOCOL.md`

Cutting `PROTOCOL.md` into standalone replacement files breaks the verification stack built on this repository:

1. **`blvm-spec-lock` hardcodes canonical filenames and anchors.** `blvm-spec-lock` resolves `PROTOCOL.md` and `ARCHITECTURE.md` directly and checks named anchors including `ARCHITECTURE.md#ChainWork`, `ARCHITECTURE.md#ShouldReorganize`, `PROTOCOL.md#Theorem:6.1.2`, `PROTOCOL.md#Theorem:7.1`, and `PROTOCOL.md#def:CoinbaseBound`.
2. **`lean/SpecLock/*.lean` binds Lean theorems to exact canonical anchors** (`@[spec_lock "PROTOCOL.md#def:CoinbaseBound"]`, `@[spec_lock "ARCHITECTURE.md#ChainWork"]`, etc.).
3. **`SPEC_META.json` hashes `PROTOCOL.md`, `ARCHITECTURE.md`, and `THE_ORANGE_PAPER.md` in order**, and 61 distinct `#[spec_locked("...")]` section IDs across `blvm-consensus`, `blvm-protocol`, and `blvm-node` resolve against those headings.
4. **Section numbers do not align cleanly with consensus boundaries.** Section 5.4 mixes active mainnet soft forks (5.4.1 through 5.4.5, 5.4.7) with inactive proposals (5.4.6 BIP119, 5.4.8 BIP348, 5.4.9 BIP54). Section 5.2.4 mixes Tapscript consensus minimal-IF with WitnessV0 policy `SCRIPT_VERIFY_MINIMALIF`. Section 11 mixes SegWit and Taproot consensus with Signet (11.5), inactive UTXO commitments (11.4), and mainnet fork choice hidden inside `ARCHITECTURE.md` (11.3). Keyword stripping also drops normative rules that mention `connect_block` or `blvm` in a note.

Instead, this branch keeps `PROTOCOL.md` and `ARCHITECTURE.md` intact (zero renumbering, zero broken anchors), tags every one of the 172 rules inline in `CONSENSUS_SPEC.md`, records every section and rule classification with confidence and evidence in `tier-manifest.json`, and generates clean outside-implementer views deterministically via `scripts/generate-tier-views.py`:

- `generated/BITCOIN_CONSENSUS_RULES.md`: Tier 1 mainnet consensus rule register (BLVM/Z3 lines removed, active mainnet activation table included, implementation-neutral wording throughout).
- `generated/BITCOIN_CONSENSUS_SPEC.md`: Tier 1 mathematical specification extracted from `PROTOCOL.md` plus `ARCHITECTURE.md` section 11.3, preserving original section numbers with a section mapping table.
- `generated/BITCOIN_INTEROP.md`: Tier 3a P2P wire interoperability and Tier 3b relay/mempool policy, clearly marked non-consensus.
- `generated/TIER_CLASSIFICATION_TABLE.md`: Full audit table covering all 110 numbered sections and all 172 rules.

## 2. Tier Definitions and Observable Assignment Tests

Each tier is assigned by a single observable equivalence test, not by heading name or keyword heuristics.

| Tier | Name | Observable Assignment Test | Effect of Differing |
|------|------|----------------------------|---------------------|
| **T1** | Mainnet Consensus | **Chain-split test:** Given the same set of blocks on Bitcoin mainnet, could two honest nodes disagree on block validity or active chain tip if one obeys this rule and the other does not? Includes exact binary block/tx serialization needed to compute block hashes, txids, wtxids, and sighashes, plus canonical UTXO set parity. | Chain split on Bitcoin mainnet (or divergent canonical UTXO set hash). |
| **T2** | Alternative-Network Consensus | **Non-mainnet chain-split test:** Does differing cause a chain split only on `testnet3`, `testnet4`, `signet`, or `regtest`, with zero effect on Bitcoin mainnet? | Chain split on that test network only; mainnet unaffected. |
| **T3a** | P2P Wire Interoperability | **Wire-interop test:** Does differing never change block validity or fork choice on identical block bytes, yet prevent exchanging headers, blocks, or transactions with mainnet peers over Bitcoin P2P TCP? | No chain split; peers may disconnect or ignore messages. |
| **T3b** | Relay and Mempool Policy | **Policy test:** Does differing affect only local mempool admission, transaction standardness, RBF, or fee estimation without changing block validity or block sync? | No chain split; mempool contents and relay behavior may differ. |
| **T4** | Proposed Soft Forks and Optional Extensions | **Activation test:** Is this rule inactive on Bitcoin mainnet today (enforcing an unactivated soft fork early could itself cause a chain split) or an optional extension outside standard mainnet consensus? | No chain split when omitted; enforcing inactive soft forks early risks splitting from mainnet. |
| **T5** | Derived Theorems, Proofs, and Implementation Scaffolding | **Redundancy test:** Is this a mathematical consequence of T1 rules, an internal algorithm or API choice, or BLVM/spec-lock/Z3 verification scaffolding? | No external behavioral difference if T1 is implemented correctly. |

## 3. Consensus Audit Findings and Resolved Canonical Repairs

The audit verified every rule against mainnet behavior, BIPs, and the existing verification suite, and applied all resolved repairs directly on `feat/spec-tiers`:

1. **Fork choice (`ARCHITECTURE.md` 11.3, `REORG-001`):** Previously missing from `PROTOCOL.md`, said "longer chain" on line 83, and omitted validity. Fixed to require the **valid** chain with strictly greater cumulative work (`BestChain`, `ShouldReorganize`), cross-referenced from `PROTOCOL.md` 5.3, and locked with a new Lean proof (`lean/SpecLock/Chain.lean`).
2. **`ConnectBlock` completeness (`PROTOCOL.md` 5.3.2 and 5.3.3):** Updated the piecewise `ConnectBlock` formula in 5.3.2 to include non-empty block/single coinbase, merkle root and CVE-2012-2459 mutation check, block weight (`4,000,000`), block sigop cost (`80,000`), active BIP checks, relative sequence locks, and `ValidateBlockWitnessCommitment(b)`. Separated active mainnet BIPs from inactive BIP54 and marked assume-valid skipping and debug Theorem 8.1 as non-consensus in 5.3.3. Added Lean rejection proofs in `lean/SpecLock/Chain.lean`.
3. **Witness commitment on zero-witness blocks (`CB-009`, `PROTOCOL.md` 5.3.3 and 11.1.5):** Aligned `CB-009` and 5.3.3 with `F_WitnessCommitmentShape` in 11.1.5: whenever SegWit is active and a coinbase witness commitment output is present, validate the 32-byte witness reserved value and digest even when zero transactions carry witness data; when no commitment output is present, forbid any witness item. Added Lean proofs in `lean/SpecLock/Witness.lean`.
4. **WitnessV0 `SCRIPT_VERIFY_MINIMALIF` (`SC-014`):** Confirmed as **T3b** relay policy for WitnessV0 while Tapscript minimal-IF (`TAP-013`) remains **T1** consensus.
5. **UTXO commitment contradiction (`ARCHITECTURE.md` 13.4 vs `PROTOCOL.md` 11.4):** Rewrote `ARCHITECTURE.md` 13.4 line 278 so UTXO commitments are clearly marked optional (**T4**), matching `PROTOCOL.md` 11.4.
6. **Future block timestamp clock (`HDR-004`, `PROTOCOL.md` 5.3.1):** Updated to compare against local wall-clock time (`local_time + MAX_FUTURE_BLOCK_TIME`), not peer-adjusted time.
7. **Zero timestamp check (`HDR-003`, `PROTOCOL.md` 5.3.1):** Noted as redundant on mainnet at height >= 1 because `HDR-005` (`timestamp > MTP`) already implies `timestamp > 1,231,006,505 > 0` (proven in `lean/SpecLock/Chain.lean`).
8. **Script integer operand width limits (`PROTOCOL.md` 5.4.5, `SC-022`):** Added explicit consensus bounds `L_num_default = 4` bytes for general numeric opcodes and `L_num_locktime = 5` bytes for `OP_CHECKLOCKTIMEVERIFY` and `OP_CHECKSEQUENCEVERIFY`, and locked them in `lean/SpecLock/ScriptNum.lean`.
9. **Transaction 1,000,000-byte limit wording (`PROTOCOL.md` 13.3.3):** Clarified that the 1,000,000-byte limit applies to **non-witness (stripped)** transaction size (`strippedSize * 4 <= 4,000,000`), and proven at the exact boundary in `lean/SpecLock/Tx.lean`.
10. **Proposed soft forks (`5.4.6` BIP119, `5.4.8` BIP348, `5.4.9` BIP54):** Confirmed inactive on mainnet (**T4**). Labeled `PROTOCOL.md` 5.4.6 explicitly as an experimental draft whose preimage differs from published BIP119.
11. **Tier boundary decisions resolved:**
    - `UTX-001` and `UTX-002` (excluding provably unspendable `OP_RETURN` and `>10,000`-byte outputs from the UTXO set) remain in **T1** for canonical UTXO-set parity.
    - Non-connect/debug helpers (`SC-010`, `SC-015`, `SC-016`, `SEG-004`, `UTX-003`, `UTX-005`), non-gating historical constant `SF-007` (709,632), undo-log mechanics (`11.3.1`, `REORG-003`, `UTX-004`), assume-valid skipping (optional part of `BLK-005`), and mining interfaces (`12.2`, `12.4`) are confirmed in **T5**.
    - `PROTOCOL.md` 2.2.1 labels mainnet parameters as **T1** and non-mainnet parameters as **T2**.
12. **2027-01-01 spec-review pass:** `BLK-005` no longer carries assume-valid in the Tier 1 rule text. Identity failures reject bytes and do not permanently mark the header. `PROTOCOL.md` 11.6 through 11.6.6 are **T4**. BIP54 register text follows the BIP, including no invented mainnet deployment.

## 4. Short Note for Seth (Bitcoin Echo, `bitcoinecho.org`)

Use **`generated/BITCOIN_CONSENSUS_RULES.md`** (the 129 Tier 1 rules) together with **`generated/BITCOIN_CONSENSUS_SPEC.md`** (the Tier 1 mathematical specification).

- **Must implement (Tier 1, Mainnet Consensus):** Everything in `generated/BITCOIN_CONSENSUS_RULES.md` (129 rules). That covers header validation, difficulty retargeting and compact target arithmetic, PoW, block and transaction binary serialization, merkle root and CVE-2012-2459 rejection, transaction checks and checked 64-bit value math, legacy/BIP143/Taproot/Tapscript sighashes, script execution and opcodes (including 4-byte default and 5-byte CLTV/CSV script integer operand limits), the single block script flag mask (`P2SH | WITNESS | TAPROOT` baseline with mainnet exceptions at blocks 170,060 and 692,261, plus DERSIG/CLTV/CSV/NULLDUMMY at buried heights), BIP30 (exempting blocks 91,842 and 91,880, re-enabled at 1,983,702), BIP34, BIP65, BIP66, BIP68/112/113, BIP90, BIP141/147 (including witness commitment validation on zero-witness blocks when a commitment output is present), BIP341/342, UTXO state updates (excluding provably unspendable `OP_RETURN` and `>10,000`-byte outputs for canonical UTXO-set parity), and most-work valid chain fork choice (`ARCHITECTURE.md` 11.3).
- **Can safely ignore (T2, T4, T5):** Testnet3, Testnet4 (BIP94), Signet (BIP325), and Regtest rules (`T2`); inactive soft forks BIP54, BIP119, and BIP348, UTXO commitments (11.4 / 13.4), and Dandelion++ (`T4`); all derived supply theorems, `VerifyUtxoSupply`, `CalculateScriptFlags`, `CountTapscriptSigOps`, `IsSegWitTransaction`, `ApplyTransactionWithId`, historical constant `SF-007`, undo-log layout specifics (any reorg strategy yielding the same UTXO state is valid), mining templates (`12.x`), and `blvm-spec-lock` / Z3 / Lean artifacts (`T5`). Do **not** enforce BIP54, BIP119, or BIP348 on mainnet today.
- **Optional depending on Echo's scope (T3a, T3b, and optimizations):** Implement `generated/BITCOIN_INTEROP.md` Part 1 (`T3a`, P2P wire framing and header/block sync messages) if Echo syncs directly over Bitcoin P2P TCP. Implement Part 2 (`T3b`, mempool admission, `IsStandardTx`, WitnessV0 `SCRIPT_VERIFY_MINIMALIF`, dust, 65-byte min relay size, RBF) only if Echo adds a mempool and transaction relay. Skipping scripts on buried ancestors of an assumed-valid block (`BLK-005`) is optional; validating every script from genesis matches mainnet consensus identically.
