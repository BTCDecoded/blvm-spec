# The Orange Paper: Bitcoin Protocol Specification
## A Complete Mathematical Description of the Bitcoin Consensus System

**Version 1.0**  
**Consensus specification (implementation-agnostic)**  
**Authors: BTCDecoded.org, @secsovereign**
---

## Abstract

This paper presents a mathematical specification of the Bitcoin consensus protocol as observed on the live network and in widely deployed node software. Unlike informal descriptions, this work states rules, invariants, and state transitions in precise notation so independent implementations can be checked for equivalence. This “Orange Paper” is intended as a definitive reference for consensus rules, state transitions, and the imposed economic model.

## Table of Contents

1. [Introduction](#1-introduction)
   - 1.1 [Key Contributions](#11-key-contributions)
   - 1.2 [Document Structure](#12-document-structure)
2. [System Model](#2-system-model)
   - 2.1 [Participants](#21-participants)
   - 2.2 [Network Assumptions](#22-network-assumptions)
   - 2.2.1 [Networks and Parameters](#221-networks-and-parameters)
3. [Mathematical Foundations](#3-mathematical-foundations)
   - 3.1 [Basic Types](#31-basic-types)
   - 3.2 [Data Structures](#32-data-structures)
   - 3.3 [Script System](#33-script-system)
4. [Consensus Constants](#4-consensus-constants)
   - 4.1 [Monetary Constants](#41-monetary-constants)
   - 4.2 [Block Constants](#42-block-constants)
   - 4.3 [Script Constants](#43-script-constants)
   - 4.4 [Difficulty Constants](#44-difficulty-constants)
5. [State Transition Functions](#5-state-transition-functions)
   - 5.1 [Transaction Validation](#51-transaction-validation)
     - 5.1.1 [Transaction Sighash Calculation](#511-transaction-sighash-calculation)
   - 5.2 [Script Execution](#52-script-execution)
     - 5.2.1 [P2SH Push-Only Validation](#521-p2sh-push-only-validation)
     - 5.2.2 [Signature Operation Counting](#522-signature-operation-counting)
     - 5.2.3 [Stack Operations](#523-stack-operations)
     - 5.2.4 [Conditional Opcode Execution](#524-conditional-opcode-execution)
     - 5.2.5 [Script Verification Flags](#525-script-verification-flags)
     - 5.2.6 [Script Flag Exceptions](#526-script-flag-exceptions)
   - 5.3 [Block Validation](#53-block-validation)
     - 5.3.1 [Header Validation](#531-header-validation)
     - 5.3.2 [Transaction Application Equivalence](#532-transaction-application-equivalence)
     - 5.3.3 [ConnectBlock Pipeline](#533-connectblock-pipeline)
   - 5.4 [BIP Validation Rules](#54-bip-validation-rules)
     - 5.4.1 [BIP30: Duplicate transaction ids](#541-bip30-duplicate-transaction-ids)
     - 5.4.2 [BIP34: Block Height in Coinbase](#542-bip34-block-height-in-coinbase)
     - 5.4.3 [BIP66: Strict DER Signatures](#543-bip66-strict-der-signature-validation)
     - 5.4.4 [BIP90: Block Version Enforcement](#544-bip90-block-version-enforcement)
     - 5.4.5 [BIP147: NULLDUMMY Enforcement](#545-bip147-nulldummy-enforcement)
     - 5.4.6 [BIP119: OP_CHECKTEMPLATEVERIFY (CTV)](#546-bip119-op_checktemplateverify-ctv)
     - 5.4.7 [BIP65: OP_CHECKLOCKTIMEVERIFY (CLTV)](#547-bip65-op_checklocktimeverify-cltv)
     - 5.4.8 [BIP348: OP_CHECKSIGFROMSTACK (CSFS)](#548-bip348-op_checksigfromstack-csfs)
     - 5.4.9 [BIP54: Consensus Cleanup](#549-bip54-consensus-cleanup)
   - 5.5 [Sequence Locks (BIP68)](#55-sequence-locks-bip68)
6. [Economic Model](#6-economic-model)
   - 6.1 [Block Subsidy](#61-block-subsidy)
   - 6.2 [Total Supply](#62-total-supply)
   - 6.3 [Supply Limit Validation](#63-supply-limit-validation)
   - 6.4 [Coinbase Detection](#64-coinbase-detection)
   - 6.5 [Fee Market](#65-fee-market)
7. [Proof of Work](#7-proof-of-work)
   - 7.1 [Difficulty Adjustment](#71-difficulty-adjustment)
   - 7.2 [Block Validation](#72-block-validation)
8. [Security Properties](#8-security-properties)
   - 8.1 [Economic Security](#81-economic-security)
   - 8.2 [Integration and Round-Trip Properties](#82-integration-and-round-trip-properties)
     - 8.2.1 [Integration Properties](#821-integration-properties)
     - 8.2.2 [Round-Trip Properties](#822-round-trip-properties)
   - 8.3 [Cryptographic Security](#83-cryptographic-security)
   - 8.4 [Merkle Tree Security](#84-merkle-tree-security)
     - 8.4.1 [ComputeMerkleRoot](#841-computemerkleroot)
   - 8.5 [Deterministic Properties](#85-deterministic-properties)
9. [Mempool Protocol](#9-mempool-protocol)
   - 9.1 [Mempool Validation](#91-mempool-validation)
     - 9.1.1 [Transaction Finality](#911-transaction-finality)
   - 9.2 [Standard Transaction Rules](#92-standard-transaction-rules)
   - 9.3 [Replace-By-Fee (RBF)](#93-replace-by-fee-rbf)
10. [Network Protocol](#10-network-protocol)
    - 10.1 [Message Types](#101-message-types)
      - 10.1.1 [Message Header Parsing](#1011-message-header-parsing)
    - 10.2 [Connection Management](#102-connection-management)
      - 10.2.1 [Handshake Invariants](#1021-handshake-invariants)
    - 10.3 [Peer Discovery](./ARCHITECTURE.md#103-peer-discovery)
    - 10.4 [Block Synchronization](#104-block-synchronization)
    - 10.5 [Transaction Relay](#105-transaction-relay)
    - 10.6 [Dandelion++ k-Anonymity](./ARCHITECTURE.md#106-dandelion-k-anonymity)
11. [Advanced Features](#11-advanced-features)
    - 11.1 [Segregated Witness (SegWit)](#111-segregated-witness-segwit)
      - 11.1.1 [Weight and Size Calculations](#1111-weight-and-size-calculations)
      - 11.1.2 [Witness Structure Validation](#1112-witness-structure-validation)
      - 11.1.3 [Witness Program Extraction](#1113-witness-program-extraction)
      - 11.1.4 [Witness Merkle Root](#1114-witness-merkle-root)
      - 11.1.5 [Witness Commitment Validation](#1115-witness-commitment-validation)
      - 11.1.6 [SegWit Transaction Detection](#1116-segwit-transaction-detection)
      - 11.1.7 [Block Validation](#1117-block-validation)
      - 11.1.8 [Nested SegWit (P2WSH-in-P2SH, P2WPKH-in-P2SH)](#1118-nested-segwit-p2wsh-in-p2sh-p2wpkh-in-p2sh)
      - 11.1.9 [BIP143 Witness Sighash (ComputeWitnessSignatureHash)](#1119-bip143-witness-sighash-computewitnesssignaturehash)
      - 11.1.9.1 [DeriveWitnessScriptCode (BIP143 scriptCode)](#11191-derivewitnessscriptcode-bip143-scriptcode)
    - 11.2 [Taproot](#112-taproot)
      - 11.2.1 [Taproot Script Validation](#1121-taproot-script-validation)
      - 11.2.2 [Taproot Key Operations](#1122-taproot-key-operations)
      - 11.2.3 [Taproot Script Path](#1123-taproot-script-path)
      - 11.2.4 [Taproot Witness Structure](#1124-taproot-witness-structure)
      - 11.2.5 [Taproot Transaction Validation](#1125-taproot-transaction-validation)
      - 11.2.6 [Taproot Signature Hash](#1126-taproot-signature-hash)
      - 11.2.7 [Tapscript Signature Hash (BIP 342)](#1127-tapscript-signature-hash-bip-342)
      - 11.2.8 [Tapscript Opcodes and SigOp Counting (BIP 342)](#1128-tapscript-opcodes-and-sigop-counting-bip-342)
    - 11.3 [Chain Reorganization](./ARCHITECTURE.md#113-chain-reorganization)
      - 11.3.1 [Undo Log Pattern](./ARCHITECTURE.md#1131-undo-log-pattern)
    - 11.4 [UTXO Commitments](#114-utxo-commitments)
    - 11.5 [Signet (BIP325)](#115-signet-bip325)
    - 11.6 [Post-Quantum Extensions: P2MR (BIP 360), Hashcover (SHRINCS), Hashstone (P-521), and PANIC (CHECKSIGMUX)](#116-post-quantum-extensions-p2mr-bip-360-hashcover-shrincs-hashstone-p-521-and-panic-checksigmux)
12. [Mining Protocol](#12-mining-protocol)
    - 12.1 [Block Template Generation](./ARCHITECTURE.md#121-block-template-generation)
    - 12.2 [Coinbase Transaction](#122-coinbase-transaction)
    - 12.3 [Mining Process](./ARCHITECTURE.md#123-mining-process)
    - 12.4 [Block Template Interface](#124-block-template-interface)
13. [Engineering-Specific Edge Cases](#13-engineering-specific-edge-cases)
    - 13.1 [Performance](./ARCHITECTURE.md#131-performance)
    - 13.2 [Security](./ARCHITECTURE.md#132-security)
    - 13.3 [Engineering Invariants](#133-engineering-invariants)
      - 13.3.1 [Integer Arithmetic Overflow/Underflow](#1331-integer-arithmetic-overflowunderflow)
      - 13.3.2 [Serialization/Deserialization Correctness](#1332-serializationdeserialization-correctness)
      - 13.3.3 [Resource Limit Enforcement](#1333-resource-limit-enforcement)
      - 13.3.4 [Parser Determinism](#1334-parser-determinism)
      - 13.3.5 [Integration Proofs](#1335-integration-proofs)
      - 13.3.6 [Spec-lock Formula Anchor Witness](#1336-spec-lock-formula-anchor-witness)
    - 13.4 [Peer Consensus Protocol](./ARCHITECTURE.md#134-peer-consensus-protocol)

## 1. Introduction

Bitcoin is a distributed consensus system that maintains a shared ledger of transactions without requiring trusted intermediaries. The system achieves consensus through proof-of-work and enforces economic rules through cryptographic validation. This paper is the mathematical description of those consensus rules. Mempool policy, peer lifecycle, and reorganization live in [`ARCHITECTURE.md`](./ARCHITECTURE.md) under the same section numbers.

### 1.1 Key Contributions

- **Complete State Machine**: Formal specification of Bitcoin's state transitions
- **Economic Model**: Mathematical description of the monetary system
- **Validation Rules**: Precise definition of all consensus-critical checks
- **Security Properties**: Formal statements of Bitcoin's security guarantees

### 1.2 Document Structure

This specification is organized into five main parts:

1. **Foundations** ([§2](#2-system-model)–[§4](#4-consensus-constants)): Mathematical foundations, data structures, and constants
2. **Consensus protocol** ([§5](#5-state-transition-functions)–[§8](#8-security-properties)): State transitions, economic model, proof-of-work, and security
3. **Network Layer** ([§9](#9-mempool-protocol)–[§11](#11-advanced-features)): Mempool, P2P protocol, and advanced features
4. **Mining Protocol** ([§12](#12-mining-protocol)): Block creation and mining process ([§12.1](./ARCHITECTURE.md#121-block-template-generation) and [§12.3](./ARCHITECTURE.md#123-mining-process) are in `ARCHITECTURE.md`; [§12.2](#122-coinbase-transaction) and [§12.4](#124-block-template-interface) are in this file)
5. **Engineering invariants** ([§13](#13-engineering-specific-edge-cases)): Overflow, serialization, resource limits, and the spec-lock witness ([§13.3](#133-engineering-invariants)). [§13.1](./ARCHITECTURE.md#131-performance), [§13.2](./ARCHITECTURE.md#132-security), and [§13.4](./ARCHITECTURE.md#134-peer-consensus-protocol) are in `ARCHITECTURE.md`

Each section builds upon previous sections, with cross-references to maintain consistency.

**Companion file:** [`ARCHITECTURE.md`](./ARCHITECTURE.md) shares the same section numbering for implementation-oriented material. `cargo-spec-lock verify` merges both files. [§10.2](#102-connection-management) (connection types) and [§10.2.1](#1021-handshake-invariants) are in this file; headings that exist only in the companion file include, for example: [§10.3](./ARCHITECTURE.md#103-peer-discovery), [§10.6](./ARCHITECTURE.md#106-dandelion-k-anonymity), [§11.3](./ARCHITECTURE.md#113-chain-reorganization), [§12.1](./ARCHITECTURE.md#121-block-template-generation), [§12.3](./ARCHITECTURE.md#123-mining-process), [§13.1](./ARCHITECTURE.md#131-performance), [§13.2](./ARCHITECTURE.md#132-security), [§13.4](./ARCHITECTURE.md#134-peer-consensus-protocol). In this file only (among §13): [§13.3](#133-engineering-invariants) and [§13.3.1](#1331-integer-arithmetic-overflowunderflow)–[§13.3.6](#1336-spec-lock-formula-anchor-witness).

## 2. System Model

### 2.1 Participants

- **Miners**: Create blocks and compete for block rewards
- **Nodes**: Validate transactions and maintain the blockchain
- **Users**: Create transactions to transfer value

### 2.2 Network Assumptions

- **Asynchronous Network**: Messages may be delayed or reordered
- **Byzantine Fault Tolerance**: Some participants may behave maliciously
- **Economic Rationality**: Participants act to maximize their utility

#### 2.2.1 Networks and Parameters

Consensus rules are identical across networks. Only parameters differ. Mainnet parameters below are **Tier 1 (Mainnet Consensus)**; parameters for `testnet`, `testnet4`, `signet`, and `regtest` are **Tier 2 (Alternative-Network Consensus)** and may be omitted by a mainnet-only implementation.

**Network set**: $\text{Network} = \{\text{mainnet}, \text{testnet}, \text{testnet4}, \text{signet}, \text{regtest}\}$

For each $n \in \text{Network}$, the following parameters may differ:

| Parameter | mainnet (Tier 1) | testnet (Tier 2) | testnet4 (Tier 2) | signet (Tier 2) | regtest (Tier 2) |
|-----------|------------------|------------------|-------------------|-----------------|------------------|
| $\text{EnforceBIP94}(n)$ | false | false | true | false | configurable |
| $\text{SignetChallenge}(n)$ | $\emptyset$ | $\emptyset$ | $\emptyset$ | script | $\emptyset$ |
| $\text{ScriptFlagExceptions}(n)$ | 2 blocks | 1 block | 0 | 0 | 0 |
| Genesis, difficulty, retarget | distinct per $n$ | distinct | distinct | distinct | minimal |

**References:** BIP94 (timewarp mitigation), BIP325 (signet), [§5.2.5](#525-script-verification-flags) (script flags), [§7.1](#71-difficulty-adjustment) (difficulty).

## 3. Mathematical Foundations

### 3.1 Basic Types

**Hash Values**: $\mathbb{H} = \{0,1\}^{256}$ - Set of [256-bit hashes](https://en.wikipedia.org/wiki/SHA-2)  
**Byte Strings**: $\mathbb{S} = \{0,1\}^*$ - Set of [byte strings](https://en.wikipedia.org/wiki/Bit_string)  
**Natural Numbers**: $\mathbb{N} = \{0, 1, 2, \ldots\}$ - Set of [natural numbers](https://en.wikipedia.org/wiki/Natural_number)  
**Integers**: $\mathbb{Z} = \{\ldots, -2, -1, 0, 1, 2, \ldots\}$ - Set of [integers](https://en.wikipedia.org/wiki/Integer)  
**Rational Numbers**: $\mathbb{Q}$ - Set of [rational numbers](https://en.wikipedia.org/wiki/Rational_number)

**Notation**: Throughout this document, we use:
- $h \in \mathbb{N}$ for block height
- $tx \in \mathcal{TX}$ for transactions  
- $us \in \mathcal{US}$ for UTXO sets
- $b \in \mathcal{B}$ for blocks
- $x \parallel y$ for **byte-string concatenation** (when written in formulas; see also Taproot tagged-hash definitions in [§11.2](#112-taproot))

**Reading.** Three layers, in the order they appear. A **Formula** block is a checked case: its display line is the prover's postcondition, and the viewer draws it as a card. The unmarked paragraph is the rule. A blockquote that starts with `Lock.` names the witness for that case. A blockquote that starts with `Binding.` names the code that witness reads. The blockquotes are not part of the rule.

**Implicit conventions** (omitted from individual Properties sections):  
Four invariants are universal across this specification and never restated per-function:

1. **Boolean codomain**: every $\mathbb{B}$-valued function satisfies $result \in \{\text{true}, \text{false}\}$ — definition of $\mathbb{B}$, not a proof obligation.
2. **Non-negative naturals**: every $\mathbb{N}$-valued (unsigned) function satisfies $result \geq 0$ — unsigned integers cannot be negative.
3. **Determinism**: every function in this spec is **pure** — for all inputs $\vec{a}$, $f(\vec{a}_1) = f(\vec{a}_2) \iff \vec{a}_1 = \vec{a}_2$. This is the definition of a mathematical function and is not restated per-function. The only Deterministic bullets that appear are for **non-trivial** equivalences, e.g. where the output depends on fewer inputs than the full argument list.
4. **Input index bounds**: any function $f(tx, i, \ldots)$ implicitly requires $0 \leq i < |tx.\text{inputs}|$. This precondition is not restated per-function.

`blvm-spec-lock` infers (1) and (2) from the Rust return type via `auto_type_contracts`. All `F_*` formula bodies are mechanically verified by `blvm-spec-lock` unless marked *unverified*. Properties sections state only mathematically non-trivial constraints beyond these four.

### 3.2 Data Structures

**OutPoint**: $\mathcal{O} = \mathbb{H} \times \mathbb{N}$ (see [§3.2](#32-data-structures), [Cartesian product](https://en.wikipedia.org/wiki/Cartesian_product))  
**Transaction Input**: $\mathcal{I} = \mathcal{O} \times \mathbb{S} \times \mathbb{N}$ (see [§3.3](#33-script-system))  
**Transaction Output**: $\mathcal{T} = \mathbb{Z} \times \mathbb{S}$ (see [§4.1](#41-monetary-constants))  
**Transaction**: $\mathcal{TX} = \mathbb{N} \times \mathcal{I}^* \times \mathcal{T}^* \times \mathbb{N}$ (see [Transaction Validation](#51-transaction-validation), [Kleene star](https://en.wikipedia.org/wiki/Kleene_star))  
**Block Header**: $\mathcal{H} = \mathbb{Z} \times \mathbb{H} \times \mathbb{H} \times \mathbb{N} \times \mathbb{N} \times \mathbb{N}$ (see [Block Validation](#53-block-validation))  
**Block**: $\mathcal{B} = \mathcal{H} \times \mathcal{TX}^*$ (see [Block Validation](#53-block-validation))  
**UTXO**: $\mathcal{U} = \mathbb{Z} \times \mathbb{S} \times \mathbb{N}$ (see [Theorem 8.1](#81-economic-security))  
**UTXO Set**: $\mathcal{US} = \mathcal{O} \rightarrow \mathcal{U}$ (see [State Transition Functions](#5-state-transition-functions), [function type](https://en.wikipedia.org/wiki/Function_type))

### 3.3 Script System

**Script**: $\mathcal{SC} = \mathbb{S}$ (sequence of [opcodes](https://en.bitcoin.it/wiki/Script))  
**Witness**: $\mathcal{W} = \mathbb{S}^*$ (stack of byte strings)  
**Stack**: $\mathcal{ST} = \mathbb{S}^*$ (execution stack of byte strings, see [Script Execution](#52-script-execution)). A stack item is a byte string. Numeric opcodes interpret that byte string as a script number. The stack itself is not a stack of integers.

## 4. Consensus Constants

### 4.1 Monetary Constants

$C = 10^8$ (satoshis per BTC, see [Economic Model](#6-economic-model))  
$M_{max} = 21 \times 10^6 \times C$ (overflow-guard cap on output values and value sums, see [§6.2](#62-total-supply) and [§6.3](#63-supply-limit-validation); not the issued supply)  
$H = 210,000$ (halving interval on mainnet, testnet, testnet4, and signet, see [Block Subsidy](#61-block-subsidy)). Regtest halves every 150 blocks.

**Remark (Constant Dependency).** The three monetary constants in §4.1 have only
two degrees of freedom. $M_{\max}$ is not independently chosen: it equals
$H \times \text{INITIAL\_SUBSIDY} \times 2$ exactly, which is the limit of the
geometric series $H \times \text{INITIAL\_SUBSIDY} \times \sum_{k=0}^{\infty} 2^{-k}$.
Changing either $H$ or $\text{INITIAL\_SUBSIDY}$ changes $M_{\max}$.

### 4.2 Block Constants

$W_{max} = 4 \times 10^6$ (maximum block weight, see [Block Validation](#53-block-validation))  
$S_{max} = 80,000$ (maximum sigops per block, see [Script Execution](#52-script-execution))  
$R = 100$ (coinbase maturity requirement, see [Transaction Validation](#51-transaction-validation))

**Remark (Implicit Sigop Price).** The ratio of block constants $W_{\max} / S_{\max}
= 4{,}000{,}000 / 80{,}000 = 50$ weight units per permitted sigop is a derived
quantity not stated elsewhere in this specification. It is the implicit block-space
price of one signature operation. Additionally, the sigop density is scale-invariant
under the SegWit weight change: $S_{\max}$ was not increased when $W_{\max}$ grew
from the legacy 1 MB limit (4,000,000 weight units), so sigops per unit capacity
are unchanged from the pre-SegWit regime.

### 4.3 Script Constants

$L_{script} = 10,000$ (maximum script length, see [§8.3](#83-cryptographic-security))  
$L_{stack} = 1,000$ (maximum stack size, see [Theorem 8.4](#83-cryptographic-security))  
$L_{ops} = 201$ (maximum operations per script, see [Theorem 8.4](#83-cryptographic-security))  
$L_{element} = 520$ (maximum element size, see [Script Execution](#52-script-execution))

### 4.4 Difficulty Constants

$D_{interval} = 2016$ (blocks per difficulty adjustment period on mainnet, testnet, testnet4, and signet, see [Difficulty Adjustment](#71-difficulty-adjustment)). Regtest does not retarget.  
$T_{block} = 600$ (target block time in seconds, 10 minutes)  
$T_{future} = 7200$ (maximum allowed block time in future, 2 hours, see [Block Validation](#53-block-validation))

Off a retarget, testnet, testnet4, and regtest accept the proof-of-work limit as the required bits when the header timestamp is more than $2 \times T_{block}$ after the parent, and otherwise walk back to the nearest block that does not state the limit or stands at a retarget. At a retarget the allowance does not apply.

## 5. State Transition Functions

### 5.1 Transaction Validation

*Intuition.* Validating a transaction is not one monolithic predicate. Consensus first enforces **syntax and local bounds** (non-empty inputs and outputs, sensible values, no duplicate spends *within* the same transaction, and coinbase vs non-coinbase shape). Only then does it relate the transaction to the **current UTXO set** and **chain height**: non-coinbase inputs must spend coins that exist and cover the outputs (the fee is the remainder), and **script execution** (see [§5.2](#52-script-execution)) finally authorizes each spend. Failures at an earlier layer short-circuit later checks. The same bytecode can be valid or invalid depending on flags, height, and sighash mode; the formal presentation below factors that into named functions so implementations can match the reference ordering.

**CheckTransaction**: $\mathcal{TX} \rightarrow \{\text{valid}, \text{invalid}\}$

**Properties**:
- Boolean result: $result \in \{\text{true}, \text{false}\}$

A transaction $tx = (v, ins, outs, lt)$ is valid if and only if:

1. $|ins| > 0 \land |outs| > 0$
2. $\forall o \in outs: 0 \leq o.value \leq M_{max}$
3. $\sum_{o \in outs} o.value \leq M_{max}$
4. $\forall i,j \in ins: i \neq j \Rightarrow i.prevout \neq j.prevout$
5. If $tx$ is coinbase: $2 \leq |ins[0].scriptSig| \leq 100$
6. If $tx$ is not coinbase: $\forall i \in ins: \neg i.prevout.IsNull()$

```mermaid
flowchart TD
    A[Transaction Input] --> B{CheckTransaction}
    B --> C{Inputs/Outputs Empty?}
    C -->|Yes| D[❌ Invalid: Empty]
    C -->|No| E{Value Range Check}
    E -->|Invalid| F[❌ Invalid: Value]
    E -->|Valid| G{Duplicate Inputs?}
    G -->|Yes| H[❌ Invalid: Duplicates]
    G -->|No| I{Coinbase Check}
    I -->|Invalid| J[❌ Invalid: Coinbase]
    I -->|Valid| K[✅ Valid Transaction]
    
    K --> L[CheckTxInputs]
    L --> M{UTXO Available?}
    M -->|No| N[❌ Invalid: UTXO]
    M -->|Yes| O{Sufficient Value?}
    O -->|No| P[❌ Invalid: Insufficient]
    O -->|Yes| Q[VerifyScript]
    Q --> R{Script Valid?}
    R -->|No| S[❌ Invalid: Script]
    R -->|Yes| T[✅ Valid & Executable]
    
    style A fill:#e1f5fe
    style T fill:#c8e6c9
    style D fill:#ffcdd2
    style F fill:#ffcdd2
    style H fill:#ffcdd2
    style J fill:#ffcdd2
    style N fill:#ffcdd2
    style P fill:#ffcdd2
    style S fill:#ffcdd2
```

**Properties**:
- Structure validation: $result = \text{valid} \implies |tx.\text{inputs}| > 0 \land |tx.\text{outputs}| > 0$
- Empty rejection: $|tx.\text{inputs}| = 0 \lor |tx.\text{outputs}| = 0 \implies \text{CheckTransaction}(tx) \neq \text{valid}$
- Output value bounds: $result = \text{valid} \implies \forall o \in tx.\text{outputs}: 0 \leq o.\text{value} \leq M_{\text{max}}$
- Total output sum: $result = \text{valid} \implies \sum_{o \in tx.\text{outputs}} o.\text{value} \leq M_{\text{max}}$
- Stripped-size weight (consensus): $result = \text{valid} \implies 4 \cdot \text{CalculateTransactionSize}(tx) \leq W_{\max}$ (same $W_{\max}$ as block weight cap, §11.1.1; see **CalculateTransactionSize** below)
- No duplicate prevouts: $result = \text{valid} \implies \forall i,j \in tx.\text{inputs}: i \neq j \implies i.\text{prevout} \neq j.\text{prevout}$

**Formula** (**F_NoDuplicateInputs**):
$$result == 0$$

When two inputs share a prevout (txid and vout), CheckTransaction rejects. `result == 0` is that rejection. A match on txid alone is not a duplicate.

- Coinbase scriptSig length: $result = \text{valid} \land \text{IsCoinbase}(tx) \implies 2 \leq |tx.\text{inputs}[0].\text{scriptSig}| \leq 100$
**Note**: For non-coinbase transactions, all inputs have non-null prevouts: $\neg \text{IsCoinbase}(tx) \implies \forall i \in tx.\text{inputs}: \neg i.\text{prevout}.\text{IsNull}()$

**CheckCoinbaseMaturity**: $\mathbb{N} \times \mathbb{N} \times \{\text{true}, \text{false}\} \rightarrow \{\text{true}, \text{false}\}$

Spend of a coinbase output at height $h$ is valid iff $h \geq \text{creation\_height} + R$ where $R = 100$ (coinbase maturity).

**CheckTxInputs**: $\mathcal{TX} \times \mathcal{US} \times \mathbb{N} \rightarrow \{\text{valid}, \text{invalid}\} \times \mathbb{Z}$

**Properties**:
- Coinbase fee: $result = \text{true} \implies \text{CheckTxInputs}(tx, us, h) = (\text{valid}, 0)$
- Value conservation: $result = (\text{valid}, fee) \land \neg \text{IsCoinbase}(tx) \implies \sum_{i \in tx.\text{inputs}} us(i.\text{prevout}).\text{value} = \sum_{o \in tx.\text{outputs}} o.\text{value} + fee$
- Fee calculation: $result = (\text{valid}, fee) \land \neg \text{IsCoinbase}(tx) \implies fee = \sum_{i \in tx.\text{inputs}} us(i.\text{prevout}).\text{value} - \sum_{o \in tx.\text{outputs}} o.\text{value}$
- Non-negative fee: $result = (\text{valid}, fee) \implies fee \geq 0$
- Insufficient funds: $result = (\text{invalid}, 0) \land \neg \text{IsCoinbase}(tx) \implies \sum_{i \in tx.\text{inputs}} us(i.\text{prevout}).\text{value} < \sum_{o \in tx.\text{outputs}} o.\text{value}$
- Result type: $result \in \{(\text{valid}, \mathbb{Z}), (\text{invalid}, 0)\}$

$$\text{CheckTxInputs}(tx, us, h) = \begin{cases}
(\text{valid}, 0) & \text{if } \text{IsCoinbase}(tx) \\
(\text{invalid}, 0) & \text{if } \neg\text{IsCoinbase}(tx) \land \sum_{i \in tx.\text{inputs}} us(i.\text{prevout}).\text{value} < \sum_{o \in tx.\text{outputs}} o.\text{value} \\
(\text{valid}, \text{fee}) & \text{otherwise}
\end{cases}$$

$$\text{where} \quad \text{fee} := \sum_{i \in tx.\text{inputs}} us(i.\text{prevout}).\text{value} - \sum_{o \in tx.\text{outputs}} o.\text{value}$$

**Formula** (**F_InputSumWithinMaxMoney**):
$$result == 0$$

Each input value is already in range. The running sum is checked after every addition and must stay in $[0, M_{\text{max}}]$. A sum above $M_{\text{max}}$ makes CheckTxInputs return $(\text{invalid}, 0)$. One input of exactly $M_{\text{max}}$ is still in range.

> Lock. `_verify_f_input_sum_within_max_money`.

**CalculateTransactionSize**: $\mathcal{TX} \rightarrow \mathbb{N}$

**Properties**:
- Non-negative: $result \geq 0$

**Note**: Stripped bytes: $result = |\text{SerializeNoWitness}(tx)|$. Consensus weight bound: $4 \cdot \text{CalculateTransactionSize}(tx) \leq W_{\max}$ for any transaction accepted as valid.

**CalculateTxId**: $\mathcal{TX} \rightarrow \mathbb{H}$

**Note**: Hash length invariant: $|result| = 32$ (32-byte SHA256d hash).

#### 5.1.1 Transaction Sighash Calculation

**CalculateSighash**: $\mathcal{TX} \times \mathbb{N} \times \mathcal{US} \times \text{SighashType} \times \mathbb{N} \rightarrow \mathbb{H}$

**Note**: Hash length: the result is always a 32-byte double-SHA256 hash.

For transaction $tx$, input index $i$, UTXO set $us$, sighash type $st$, and height $h$:

$$\text{CalculateSighash}(tx, i, us, st, h) = \text{SHA256}(\text{SHA256}(\text{SighashPreimage}(tx, i, us, st, h)))$$

**Legacy SIGHASH_SINGLE exception**: When the sighash type is single (base type `0x03`) and the input index is greater than or equal to the number of outputs, CalculateSighash does not hash a preimage. The 32-byte result has byte 0 equal to `0x01` and the other 31 bytes equal to `0`. This is the historical consensus encoding. It does not apply to BIP143 witness sighash (§11.1.9).

**SighashScriptCode**: $\mathcal{TX} \times \mathbb{N} \times \mathcal{US} \rightarrow \mathbb{S}$

**Properties**:
- Executing subscript: the result is the script being run, from after the last executed $\text{OP\_CODESEPARATOR}$. A signature checked inside a scriptSig covers that scriptSig.
- UTXO existence: $\text{SighashScriptCode}(tx, i, us)$ requires $tx.\text{inputs}[i].\text{prevout} \in us$ (UTXO must exist)
- Codomain: $result \in \mathbb{S}$

For transaction $tx$, input index $i$, and UTXO set $us$:

$$\text{SighashScriptCode}(tx, i, us) = \text{the script being run, from after the last executed OP\_CODESEPARATOR}$$

A signature checked inside a scriptSig covers that scriptSig. Unexecuted conditional branches do not move the start.

**FindAndDelete**: $\mathbb{S} \times \mathbb{S} \rightarrow \mathbb{S}$

**Note**: The result is the input script with all occurrences of $pattern$ removed; $|result| \leq |script|$. Empty pattern: $|pattern| = 0 \implies result = script$ (no-op). Pattern longer than script: $|pattern| > |script| \implies result = script$. Opcode boundaries are preserved.

For script $script \in \mathbb{S}$ and pattern $pattern \in \mathbb{S}$:

$$\text{FindAndDelete}(script, pattern) = \begin{cases}
script & \text{if } |pattern| = 0 \lor |pattern| > |script| \\
\text{RemoveAll}(script, pattern) & \text{otherwise}
\end{cases}$$

Where $\text{RemoveAll}(script, pattern)$ removes all occurrences of $pattern$ from $script$ while preserving opcode boundaries. A match is the bytes at the opcode cursor, equal to $pattern$. A longer push whose payload contains those bytes is not a match.

**Formula** (**F_FindAndDelete**):

$$\text{FindAndDelete}(script, \text{SerializePush}(sig)) == \text{RemoveExactPush}(script, \text{SerializePush}(sig))$$

$\text{RemoveExactPush}(script, pattern)$ removes a push only when that push's encoding equals $pattern$. $\text{SerializePush}(sig)$ is the minimal push of $sig$. A longer push that merely contains $sig$ stays. Deleting it would change the legacy sighash.

> Lock. `find_and_delete_keeps_a_push_that_contains_the_signature`.

A canonical pay-to-pubkey script is one key push and `OP_CHECKSIG` (`0xac`). The push opcode is `0x21` or `0x41`. $\text{SerializePush}$ of a DER signature begins with the signature length and then `0x30`. Those encodings differ, so FindAndDelete leaves that script unchanged, including when the signature push is shorter than the script.

> Lock. `canonical_p2pk_find_and_delete_leaves_the_script`. A spend of that script is locked by `p2pk_spend_matches_libbitcoinconsensus`. When that script is the redeem inside pay-to-script-hash, the legacy script code is the redeem, and FindAndDelete is still the identity. That spend is locked by `p2sh_p2pk_spend_matches_libbitcoinconsensus`. A pay-to-pubkey-hash script is 25 bytes. Its only data push is 21 bytes, `0x14` and the 20-byte hash. A DER signature push has a different length, so FindAndDelete leaves that script unchanged. When it is the pay-to-script-hash redeem, the script code is the redeem. Locked by `p2pkh_find_and_delete_leaves_the_script` and `p2sh_p2pkh_spend_matches_libbitcoinconsensus`. A bare pay-to-pubkey-hash spend uses that same script as the script code. Locked by `p2pkh_spend_matches_libbitcoinconsensus`. `OP_CHECKMULTISIG` leaves a longer push that contains the signature. The sighash subscript starts at the last executed `OP_CODESEPARATOR`. Locked by `checkmultisig_keeps_a_push_that_contains_the_signature`. An exact copy of the signature push in that subscript is removed before the sighash. A signature over the cleaned subscript verifies. A signature over the subscript that still contains the push does not. Locked by `checkmultisig_removes_an_exact_signature_push`.

**SerializeScriptCode**: $\mathbb{S} \rightarrow \mathbb{S}$

**Note**: The result removes OP_CODESEPARATOR (0xab) at opcode positions only; $|result| \leq |script|$. Bytes inside push-data payloads are preserved.

$$\text{SerializeScriptCode}(script) = \text{RemoveOpcode}(script, 0xab)$$

Where $\text{RemoveOpcode}$ deletes bytes at OP_CODESEPARATOR **opcode positions only** (bytes inside push-data payloads are preserved). Legacy sighash preimages use $\text{varint}(|\text{SerializeScriptCode}(code)|) \parallel \text{SerializeScriptCode}(code)$.

**SighashScriptCodeWithSigVersion**: $\mathcal{TX} \times \mathbb{N} \times \mathcal{US} \times \text{SigVersion} \times \mathbb{S} \rightarrow \mathbb{S}$

(Extends the three-argument **SighashScriptCode** above with signature version `sv` and executing signature push `sig` for Find-and-delete semantics in `SigVersion::Base`.)

**Properties** (Updated):
- Executing subscript: the result is the script being run, from after the last executed $\text{OP\_CODESEPARATOR}$. A signature checked inside a scriptSig covers that scriptSig.
- FindAndDelete application: $\text{SigVersion} = \text{Base} \land \text{IsSignatureOpcode}(opcode) \implies \text{SighashScriptCode}(tx, i, us, sv, sig) = \text{FindAndDelete}(\text{BaseScriptCode}(tx, i, us), \text{SerializePush}(sig))$
**Note**: For SegWit signature versions (WitnessV0, Tapscript), FindAndDelete is not applied; script code is used as-is.
- UTXO existence: $\text{SighashScriptCode}(tx, i, us, sv, sig)$ requires $tx.\text{inputs}[i].\text{prevout} \in us$ (UTXO must exist)

For transaction $tx$, input index $i$, UTXO set $us$, signature version $sv$, and signature $sig$:

$$\text{SighashScriptCode}(tx, i, us, sv, sig) = \begin{cases}
\text{FindAndDelete}(\text{BaseScriptCode}(tx, i, us), \text{SerializePush}(sig)) & \text{if } sv = \text{Base} \land \text{IsSignatureOpcode}(opcode) \\
\text{BaseScriptCode}(tx, i, us) & \text{otherwise}
\end{cases}$$

Where:
- $result$ is the script being run, from after the last executed $\text{OP\_CODESEPARATOR}$. A signature checked inside a scriptSig covers that scriptSig.
- $result$ is the serialized push operation for signature $sig$
- $result \iff op \in \{0x\text{ac}, 0x\text{ad}, 0x\text{ae}, 0x\text{af}\}$ (OP_CHECKSIG, OP_CHECKSIGVERIFY, OP_CHECKMULTISIG, OP_CHECKMULTISIGVERIFY)

**SighashType**: $\mathbb{N}_{8} \rightarrow \text{SighashType}$

**Properties**:
- Base type: $\text{base}(byte) = byte \bmod 32$, the low 5 bits. $2$ is NONE, $3$ is SINGLE, and every other base has ALL behavior.
- ANYONECANPAY: bit 7, $byte \mathbin{\&} 128 \neq 0$.
- Raw byte: the preimage stores $byte$. That includes $0x00$ and every byte outside $\{0x00, 0x01, 0x02, 0x03, 0x81, 0x82, 0x83\}$.
- STRICTENC ($0x02$) rejects an undefined type at relay. The block script mask does not set it. BIP66 adds DERSIG, not STRICTENC.

**Formula** (**F_SighashBase**):

$$\forall byte: \text{SighashBase}(byte) = byte \% 32$$

The base type is the low five bits. For a byte, $byte \bmod 32 = byte \mathbin{\&} 31$.

> Binding. Lean definition `sighashBase`. The consensus-set row `sighash_base` reads `SighashType::base_type`, `SighashType::is_all`, and the BIP143 preimage trailer.

**Theorem 5.1.1** (Executing script code): The sighash uses the script being run, from after the last executed $\text{OP\_CODESEPARATOR}$. A signature checked inside a scriptSig covers that scriptSig.

*Proof*: $\text{BaseScriptCode}$ is that subscript. $\text{SighashScriptCode}$ is the same subscript. Unexecuted conditional branches do not move the start.

**Theorem 5.1.2** (Sighash byte 0x00): Sighash byte $0x00$ has ALL behavior at every height, and the preimage stores $0x00$.

*Proof*: The base type of $0x00$ is $0$, which is neither NONE ($2$) nor SINGLE ($3$), so the byte has ALL behavior. BIP66 requires a strict DER encoding. It does not reject this sighash byte. Blocks before height 363,725 contain spends that use $0x00$.

**Theorem 5.1.3** (FindAndDelete Sighash Requirement): For legacy scripts, FindAndDelete must be applied to scriptCode before sighash computation.

$$\forall tx \in \mathcal{TX}, i \in \mathbb{N}, sig \in \mathbb{S}, sv = \text{Base}: \text{IsSignatureOpcode}(opcode) \implies \text{CalculateSighash}(tx, i, us, st, h) \text{ uses } \text{FindAndDelete}(\text{BaseScriptCode}(tx, i, us), \text{SerializePush}(sig))$$

*Proof*: From the definition of $\text{SighashScriptCode}$, FindAndDelete is applied to remove signature patterns from scriptCode before computing sighash for legacy signature opcodes (OP_CHECKSIG, OP_CHECKSIGVERIFY, OP_CHECKMULTISIG, OP_CHECKMULTISIGVERIFY). This ensures that signatures appearing in the redeem script (e.g., P2SH multisig edge cases where signatures appear as "pubkeys") do not affect the sighash computation. For SegWit (BIP143), FindAndDelete is explicitly omitted, so this only applies to SigVersion::Base. The piecewise definition above requires FindAndDelete for legacy scripts when signature opcodes are used.

**SigVersion**: $\text{SigVersion} \in \{\text{Base}, \text{WitnessV0}, \text{Tapscript}\}$

Signature verification and sighash dispatch depend on the active signature version:
- **Base**: legacy $\text{CalculateSighash}$ with $\text{SerializeScriptCode}$ and FindAndDelete as above.
- **WitnessV0**: BIP143 $\text{ComputeWitnessSignatureHash}$ (§11.1.9); FindAndDelete is not applied.
- **Tapscript**: BIP341/BIP342 tapscript sighash (§11.2.7); distinct from legacy and BIP143.

**BaseScriptCode**: $\mathcal{TX} \times \mathbb{N} \times \mathcal{US} \rightarrow \mathbb{S}$

For legacy sighash, the script code is the subscript of the currently executing script from the last **executed** OP_CODESEPARATOR (0xab) to the end. Unexecuted conditional branches do not contribute. Legacy sighash uses $\text{SerializeScriptCode}$ (§5.1.1).

**Theorem 5.1.4** (CHECKMULTISIG Sighash Dispatch): OP_CHECKMULTISIG sighash depends on SigVersion.

$$\forall sv = \text{WitnessV0}: \text{CHECKMULTISIG sighash} = \text{ComputeWitnessSignatureHash}(tx, i, \text{suffix}, amount, type)$$

$$\forall sv = \text{Base}: \text{CHECKMULTISIG removes all signature pushes from BaseScriptCode before any sighash computation, then applies SerializeScriptCode and CalculateSighash}$$

*Proof*: Witness sighash ([§11.1.9](#1119-bip143-witness-sighash-computewitnesssignaturehash)) does not apply FindAndDelete. Legacy CHECKMULTISIG removes each signature push from scriptCode before computing any input's sighash. WitnessV0 CHECKMULTISIG uses the suffix after the last executed $\text{OP\_CODESEPARATOR}$ ([§11.1.9.1](#11191-derivewitnessscriptcode-bip143-scriptcode)). The suffix is the whole witness script only when none has executed.

### 5.2 Script Execution

Bitcoin uses a stack-based scripting language for transaction validation. Scripts are executed to determine whether a transaction output can be spent.

**EvalScript**: $\mathcal{SC} \times \mathcal{ST} \times \mathbb{N} \rightarrow \{\text{true}, \text{false}\}$

**Properties**:
- Boolean result: $result \in \{\text{true}, \text{false}\}$

$\text{EvalScript}(script, S_0, f) = \text{true}$ iff execution terminates without failure, $S_f$ is non-empty, and its top element is non-zero. When $f$ includes $\text{SCRIPT\_VERIFY\_CLEANSTACK}$, the final stack must also satisfy $|S_f| = 1$.

Execution fails (yielding $\text{false}$) iff at any step:
- $|stack| + |altstack| > L_{stack}$, or
- operation count $c > L_{ops}$, or
- a data push of more than $L_{element}$ bytes is read, in a branch that is executed or in one that is not, or
- execution of $op$ on stack $S$ fails.

Formally: $\text{EvalScript}(script, S_0, f, sv) = \text{false} \iff \text{Execute}(script, S_0, f, sv) \downarrow \land (\text{Overflow} \lor \text{OverOps} \lor \text{OverPush} \lor \text{OpFail})$, where $\downarrow$ indicates termination and the disjunction holds at some step.

**Resource limits by SigVersion**:
- **Base** and **WitnessV0**: $|script| \leq L_{script} = 10{,}000$; non-push opcode count $c \leq L_{ops} = 201$.
- **Tapscript**: neither the 10,000-byte script-size limit nor the 201-opcode limit applies. Signature opcodes are counted by $\text{CountTapscriptSigOps}$, and a non-empty signature spends the validation budget, both in [§11.2.8](#1128-tapscript-opcodes-and-sigop-counting-bip-342).

**Formula** (**F_CheckMultisigCountsPubkeys**):
$$result == 0$$

When `OP_CHECKMULTISIG` or `OP_CHECKMULTISIGVERIFY` actually runs, outside tapscript, and the pubkey count $n$ decodes in $0..20$, $n$ is added to the opcode count. The opcode itself is already counted. A total above 201 fails the script. A count outside that range is not added, and it fails the script ([§5.4.5](#545-bip147-nulldummy-enforcement)). An unexecuted branch does not add $n$.

> Lock. `_verify_f_checkmultisig_counts_pubkeys`.

**Formula** (**F_FalseResultEmpty**):
$$result == 0$$

A false result from `OP_EQUAL`, `OP_CHECKSIG`, or `OP_CHECKMULTISIG` is the empty vector. A true result is the single byte `0x01`.

> Lock. `_verify_f_false_result_empty`.

```mermaid
sequenceDiagram
    participant S as Script
    participant VM as Virtual Machine
    participant ST as Stack
    participant O as Opcodes
    
    Note over S,ST: Script Execution Process
    
    S->>VM: Load Script
    VM->>ST: Initialize Empty Stack
    
    loop For each opcode
        VM->>O: Execute Opcode
        O->>ST: Push/Pop/Modify Stack
        
        alt Stack Overflow
            ST-->>VM: |S| + |AltStack| > 1000
            VM-->>S: ❌ Return false
        else Operation Limit
            O-->>VM: Count > 201
            VM-->>S: ❌ Return false
        else Execution Error
            O-->>VM: Opcode fails
            VM-->>S: ❌ Return false
        end
    end
    
    VM->>ST: Check Final State
    alt Valid Result
        ST-->>VM: S ≠ ∅ ∧ top ≠ 0
        VM-->>S: ✅ Return true
    else Invalid Result
        ST-->>VM: S = ∅ ∨ top = 0
        VM-->>S: ❌ Return false
    end
```

**Properties**:
- Script verification correctness: $result = \text{true} \iff$ execution succeeds, the stack is non-empty, and its top item is true. Witness v0 and tapscript also require exactly one item. CLEANSTACK is that one-item requirement when the flag is set. The block script mask does not set it.
- P2SH validation: $(f \land 0x01) \neq 0 \land \text{IsP2SH}(spk) \implies \text{P2SHPushOnlyCheck}(ss) = \text{valid}$
- Execution order: $result$ executes $ss$ first, then $spk$, then $w$ if present
- Stack initialization: $result$ starts with empty stack for $ss$ execution
- Final stack condition: $result = \text{true} \implies$ the stack is non-empty and its top item is non-zero. Exactly one item is required for witness v0, tapscript, and CLEANSTACK.
- $\text{OP\_ELSE}$ inverts the open conditional's execution flag, including a second $\text{OP\_ELSE}$ in that conditional. $\text{OP\_ELSE}$ with an empty control stack fails. $\text{OP\_ENDIF}$ closes the innermost open conditional, and with an empty control stack it fails. A script that ends with a conditional still open fails. Each script is run with a control stack of its own, so a conditional opened in the scriptSig is not closed by the scriptPubKey. A tapscript that succeeds by an OP_SUCCESS opcode ([§5.2.1](#521-p2sh-push-only-validation)) is not run, so these failures do not arise in it.

**VerifyScript**: $\mathcal{SC} \times \mathcal{SC} \times \mathcal{W} \times \mathbb{N} \rightarrow \{\text{true}, \text{false}\}$

**Implementation Note**: Production builds may use fast-path shortcuts (`try_verify_p2pk_fast_path`, `try_verify_p2pkh_fast_path`, `try_verify_p2tr_unexec_if_fast_path`, etc.) that MUST be observably equivalent to full `VerifyScript` evaluation. Additional production templates must stay observably equivalent. Differential harness: `blvm-consensus/tests/script_fast_path_equivalence.rs` (toggle via `disable_fast_paths`).

**Properties**:
- Boolean result: $result \in \{\text{true}, \text{false}\}$

**Note**: Stack depth bound: $result = \text{true} \implies \text{stack.len}() \leq \text{MAX\_STACK\_SIZE}$. P2SH precondition: $(f \land 0x01) \neq 0 \land \text{IsP2SH}(spk) \implies \text{P2SHPushOnlyCheck}(ss) = \text{valid}$.

For scriptSig $ss$, scriptPubKey $spk$, witness $w$, and flags $f$:

1. **P2SH Push-Only Validation**: If $(f \land 0x01) \neq 0$ (SCRIPT_VERIFY_P2SH) and $\text{IsP2SH}(spk)$, then $\text{P2SHPushOnlyCheck}(ss)$ must be valid
2. Execute $ss$ on empty stack
3. Execute $spk$ on resulting stack
4. **P2SH redeem**: If $(f \land 0x01) \neq 0$ and $\text{IsP2SH}(spk)$ and the stack top is true, pop that value and $\text{EvalScript}$ the last push of $ss$. A hash match alone is not success. $\text{OP\_RESERVED}$ in the redeem fails.
5. If witness present: execute $w$ on stack
6. Return success when the stack is non-empty and its top item is true. Witness v0, tapscript, and CLEANSTACK also require exactly one item. The block script mask does not set CLEANSTACK.

#### 5.2.1 P2SH Push-Only Validation

**P2SHPushOnlyCheck**: $\mathbb{S} \rightarrow \{\text{valid}, \text{invalid}\}$

**Properties**:
- Push-only validation: $\text{P2SHPushOnlyCheck}(ss) = \text{valid} \iff \forall op \in ss : \text{IsPushOpcode}(op)$
- Boolean result: $\text{P2SHPushOnlyCheck}(ss) \in \{\text{valid}, \text{invalid}\}$
- Empty script: $\text{P2SHPushOnlyCheck}(\emptyset) = \text{valid}$ (empty script is valid push-only)
- Non-push opcode: If $\exists op \in ss : \neg \text{IsPushOpcode}(op)$, then $\text{P2SHPushOnlyCheck}(ss) = \text{invalid}$

For P2SH scriptSig $ss$:

$$\text{P2SHPushOnlyCheck}(ss) = \begin{cases}
\text{valid} & \text{if } \forall op \in ss : \text{IsPushOpcode}(op) \\
\text{invalid} & \text{otherwise}
\end{cases}$$

Where $\text{IsPushOpcode}(op) \iff op \in \text{PushOpcode}$, and $\text{PushOpcode}$ is the set of valid push encodings:
- Direct push: $0x01 \leq op \leq 0x4b$ (push 1-75 bytes)
- OP_PUSHDATA1: $op = 0x4c$ (followed by 1-byte length)
- OP_PUSHDATA2: $op = 0x4d$ (followed by 2-byte length)
- OP_PUSHDATA4: $op = 0x4e$ (followed by 4-byte length)
- OP_0: $op = 0x00$ (push empty array)
- OP_1NEGATE: $op = 0x4f$
- OP_RESERVED: $op = 0x50$
- OP_1 through OP_16: $0x51 \leq op \leq 0x60$

In tapscript, an opcode is an immediate success when it occurs anywhere in the script, including an unexecuted branch, and it equals $0x50$ or $0x62$, or lies in $0x7e \leq op \leq 0x81$, $0x83 \leq op \leq 0x86$, $0x89 \leq op \leq 0x8a$, $0x8d \leq op \leq 0x8e$, $0x95 \leq op \leq 0x99$, or $0xbb \leq op \leq 0xfe$. $0xcc$ stays in that set until CSFS is active. The block mask does not set `DISCOURAGE_OP_SUCCESS`. In a legacy or witness-v0 script, the fifteen disabled opcodes fail wherever they stand, and so do `OP_VERIF` and `OP_VERNOTIF`. Those fifteen are `OP_CAT` through `OP_RIGHT`, `OP_INVERT` through `OP_XOR`, `OP_2MUL`, `OP_2DIV`, `OP_MUL`, `OP_DIV`, `OP_MOD`, `OP_LSHIFT`, and `OP_RSHIFT`. `OP_RESERVED`, `OP_VER`, `OP_RESERVED1`, `OP_RESERVED2`, `OP_RETURN`, $0xba$, and the bytes $0xbb$ through $0xff$ fail only when they run. $0xba$ is `OP_CHECKSIGADD` only in tapscript. `OP_VERIF` and `OP_VERNOTIF` are not in the success set.

**Opcode table** (name, byte, minimum stack, operation word):

| opcode | byte | stack | operation |
|---|---|---|---|
| OP_0 | 0x00 | 0 | push |
| OP_FALSE | 0x00 | 0 | push |
| OP_PUSHDATA1 | 0x4c | 0 | push |
| OP_PUSHDATA2 | 0x4d | 0 | push |
| OP_PUSHDATA4 | 0x4e | 0 | push |
| OP_1NEGATE | 0x4f | 0 | pushneg |
| OP_RESERVED | 0x50 | 0 | when-run |
| OP_1 | 0x51 | 0 | pushn |
| OP_TRUE | 0x51 | 0 | pushn |
| OP_2 | 0x52 | 0 | pushn |
| OP_3 | 0x53 | 0 | pushn |
| OP_4 | 0x54 | 0 | pushn |
| OP_5 | 0x55 | 0 | pushn |
| OP_6 | 0x56 | 0 | pushn |
| OP_7 | 0x57 | 0 | pushn |
| OP_8 | 0x58 | 0 | pushn |
| OP_9 | 0x59 | 0 | pushn |
| OP_10 | 0x5a | 0 | pushn |
| OP_11 | 0x5b | 0 | pushn |
| OP_12 | 0x5c | 0 | pushn |
| OP_13 | 0x5d | 0 | pushn |
| OP_14 | 0x5e | 0 | pushn |
| OP_15 | 0x5f | 0 | pushn |
| OP_16 | 0x60 | 0 | pushn |
| OP_NOP | 0x61 | 0 | nop |
| OP_VER | 0x62 | 0 | when-run |
| OP_IF | 0x63 | 1 | control |
| OP_NOTIF | 0x64 | 1 | control |
| OP_VERIF | 0x65 | 0 | disabled |
| OP_VERNOTIF | 0x66 | 0 | disabled |
| OP_ELSE | 0x67 | 0 | control |
| OP_ENDIF | 0x68 | 0 | control |
| OP_VERIFY | 0x69 | 1 | verify |
| OP_RETURN | 0x6a | 0 | when-run |
| OP_TOALTSTACK | 0x6b | 1 | altstack |
| OP_FROMALTSTACK | 0x6c | 0 | altstack |
| OP_2DROP | 0x6d | 2 | drop |
| OP_2DUP | 0x6e | 2 | 2dup |
| OP_3DUP | 0x6f | 3 | 3dup |
| OP_2OVER | 0x70 | 4 | 2over |
| OP_2ROT | 0x71 | 6 | 2rot |
| OP_2SWAP | 0x72 | 4 | 2swap |
| OP_IFDUP | 0x73 | 1 | dup |
| OP_DEPTH | 0x74 | 0 | depth |
| OP_DROP | 0x75 | 1 | drop |
| OP_DUP | 0x76 | 1 | dup |
| OP_NIP | 0x77 | 2 | nip |
| OP_OVER | 0x78 | 2 | over |
| OP_PICK | 0x79 | 1 | pick |
| OP_ROLL | 0x7a | 1 | roll |
| OP_ROT | 0x7b | 3 | rot |
| OP_SWAP | 0x7c | 2 | swap |
| OP_TUCK | 0x7d | 2 | tuck |
| OP_CAT | 0x7e | 0 | disabled |
| OP_SUBSTR | 0x7f | 0 | disabled |
| OP_LEFT | 0x80 | 0 | disabled |
| OP_RIGHT | 0x81 | 0 | disabled |
| OP_SIZE | 0x82 | 1 | size |
| OP_INVERT | 0x83 | 0 | disabled |
| OP_AND | 0x84 | 0 | disabled |
| OP_OR | 0x85 | 0 | disabled |
| OP_XOR | 0x86 | 0 | disabled |
| OP_EQUAL | 0x87 | 2 | equal |
| OP_EQUALVERIFY | 0x88 | 2 | equalverify |
| OP_RESERVED1 | 0x89 | 0 | when-run |
| OP_RESERVED2 | 0x8a | 0 | when-run |
| OP_1ADD | 0x8b | 1 | add1 |
| OP_1SUB | 0x8c | 1 | sub1 |
| OP_2MUL | 0x8d | 0 | disabled |
| OP_2DIV | 0x8e | 0 | disabled |
| OP_NEGATE | 0x8f | 1 | neg |
| OP_ABS | 0x90 | 1 | abs |
| OP_NOT | 0x91 | 1 | not |
| OP_0NOTEQUAL | 0x92 | 1 | nz |
| OP_ADD | 0x93 | 2 | add |
| OP_SUB | 0x94 | 2 | sub |
| OP_MUL | 0x95 | 0 | disabled |
| OP_DIV | 0x96 | 0 | disabled |
| OP_MOD | 0x97 | 0 | disabled |
| OP_LSHIFT | 0x98 | 0 | disabled |
| OP_RSHIFT | 0x99 | 0 | disabled |
| OP_BOOLAND | 0x9a | 2 | and |
| OP_BOOLOR | 0x9b | 2 | or |
| OP_NUMEQUAL | 0x9c | 2 | equal |
| OP_NUMEQUALVERIFY | 0x9d | 2 | equal |
| OP_NUMNOTEQUAL | 0x9e | 2 | notequal |
| OP_LESSTHAN | 0x9f | 2 | less |
| OP_GREATERTHAN | 0xa0 | 2 | greater |
| OP_LESSTHANOREQUAL | 0xa1 | 2 | le |
| OP_GREATERTHANOREQUAL | 0xa2 | 2 | ge |
| OP_MIN | 0xa3 | 2 | min |
| OP_MAX | 0xa4 | 2 | max |
| OP_WITHIN | 0xa5 | 3 | within |
| OP_RIPEMD160 | 0xa6 | 1 | ripemd160 |
| OP_SHA1 | 0xa7 | 1 | sha1 |
| OP_SHA256 | 0xa8 | 1 | sha256 |
| OP_HASH160 | 0xa9 | 1 | hash160 |
| OP_HASH256 | 0xaa | 1 | hash256 |
| OP_CODESEPARATOR | 0xab | 0 | codesep |
| OP_CHECKSIG | 0xac | 2 | checksig |
| OP_CHECKSIGVERIFY | 0xad | 2 | checksig |
| OP_CHECKMULTISIG | 0xae | 3 | checksig |
| OP_CHECKMULTISIGVERIFY | 0xaf | 3 | checksig |
| OP_NOP1 | 0xb0 | 0 | nop |
| OP_CHECKLOCKTIMEVERIFY | 0xb1 | 1 | bip65 |
| OP_NOP2 | 0xb1 | 0 | nop |
| OP_CHECKSEQUENCEVERIFY | 0xb2 | 1 | csv |
| OP_NOP3 | 0xb2 | 0 | nop |
| OP_CHECKTEMPLATEVERIFY | 0xb3 | 0 | nop |
| OP_NOP4 | 0xb3 | 0 | nop |
| OP_NOP5 | 0xb4 | 0 | nop |
| OP_NOP6 | 0xb5 | 0 | nop |
| OP_NOP7 | 0xb6 | 0 | nop |
| OP_NOP8 | 0xb7 | 0 | nop |
| OP_NOP9 | 0xb8 | 0 | nop |
| OP_NOP10 | 0xb9 | 0 | nop |
| OP_CHECKSIGADD | 0xba | 3 | sigadd in tapscript; reserved otherwise |
| OP_CHECKSIGFROMSTACK | 0xcc | 0 | success until CSFS is active |
| OP_INVALIDOPCODE | 0xff | 0 | when-run |

**P2SH Detection**: $\text{IsP2SH}(spk) = (|spk| = 23) \land (spk[0] = 0xa9) \land (spk[1] = 0x14) \land (spk[22] = 0x87)$

Where:
- $0xa9$ is OP_HASH160
- $0x14$ is push 20 bytes
- $0x87$ is OP_EQUAL

**Security Property**: P2SH push-only validation prevents script injection attacks:

$$\forall ss, spk \in \mathbb{S}, f \in \mathbb{N}_{32} : (f \land 0x01) \neq 0 \land \text{IsP2SH}(spk) \land \neg \text{P2SHPushOnlyCheck}(ss) \implies \text{VerifyScript}(ss, spk, w, f) = \text{false}$$

**Theorem 5.2.1** (P2SH Push-Only Security): P2SH scriptSig must contain only push operations to prevent script injection.

*Proof*: By construction, if a P2SH scriptSig $ss$ contains any non-push opcode, then $\text{P2SHPushOnlyCheck}(ss) = \text{invalid}$, causing $\text{VerifyScript}(ss, spk, w, f) = \text{false}$ before script execution. This prevents malicious opcodes from being executed, ensuring that only data (the redeem script) is pushed onto the stack.

**Activation**: Block 173,805 (mainnet) is the BIP16 deployment height used by `CalculateScriptFlags`. The connect mask includes P2SH at every height except a script-flag exception.

---

#### 5.2.2 Signature Operation Counting

Signature operations (sigops) are counted to enforce the `MAX_BLOCK_SIGOPS_COST` limit (80,000) per block. Sigops include OP_CHECKSIG, OP_CHECKSIGVERIFY, OP_CHECKMULTISIG, and OP_CHECKMULTISIGVERIFY operations.

**CountSigOpsInScript**: $\mathbb{S} \times \{\text{true}, \text{false}\} \rightarrow \mathbb{N}$

**Properties**:
- Non-negative: $result \geq 0$

**Note**: Sigop count is zero for empty scripts ($|s| = 0 \implies result = 0$).

For script $s$ and accurate flag $a$, walk opcodes. A push is one opcode: the bytes of its payload are skipped and are not counted. The previous opcode, not the previous byte, decides an accurate multisig count.

$\text{SigOpCount}(op, prev, a)$ returns:
- $1$ if $op \in \{0xac, 0xad\}$ (OP_CHECKSIG, OP_CHECKSIGVERIFY)
- $n$ if $op \in \{0xae, 0xaf\}$ (OP_CHECKMULTISIG, OP_CHECKMULTISIGVERIFY) where:
  - If $a = \text{true}$ and $prev \in [0x51, 0x60]$ (OP_1 to OP_16), then $n = prev - 0x50$
  - Otherwise, $n = 20$ (MAX_PUBKEYS_PER_MULTISIG)
- $0$ otherwise

A sum over every byte is not this count. For `01 52 ae`, that sum treats `0x52` as the previous byte and yields 2. The opcode walk sees a 1-byte push and then CHECKMULTISIG with no previous opcode, and yields 20.

**GetLegacySigOpCount**: $\mathcal{TX} \rightarrow \mathbb{N}$

**Properties**:
- Non-negative: $result \geq 0$

**Note**: Coinbase inputs may contain opcodes that contribute to the signature operation count.

For transaction $tx$:

$$\text{GetLegacySigOpCount}(tx) = \sum_{i \in tx.\text{inputs}} \text{CountSigOpsInScript}(i.\text{scriptSig}, \text{false}) + \sum_{o \in tx.\text{outputs}} \text{CountSigOpsInScript}(o.\text{scriptPubkey}, \text{false})$$

**GetP2SHSigOpCount**: $\mathcal{TX} \times \mathcal{US} \rightarrow \mathbb{N}$

**Properties**:
- Non-negative: $result \geq 0$

**Note**: Coinbase transactions contribute zero P2SH sigops. P2SH-attributed sigops only arise when at least one input spends a P2SH output: $\text{GetP2SHSigOpCount}(tx, us) > 0 \implies \exists i \in tx.\text{inputs}: \text{IsP2SH}(us(i.\text{prevout}).\text{scriptPubkey})$

**ExtractRedeemScript**: $\mathbb{S} \rightarrow \mathbb{S}^?$

Walk `scriptSig` one instruction at a time. A truncated push, or any opcode above `OP_16` ($0x60$), yields none, and that input contributes 0 P2SH sigops. Otherwise the result is the immediate data of the last instruction: the pushed bytes when the opcode is at most `OP_PUSHDATA4` ($0x4e$), and the empty string when the opcode is `OP_1NEGATE` ($0x4f$), `OP_RESERVED` ($0x50$), or `OP_1` through `OP_16`. The same extraction supplies the redeem script when `CountWitnessSigOps` scores a P2SH-wrapped version-0 program.

**Formula** (**F_SigopCountPushOpcode**):
$$(op \leq 96) == result$$

An opcode is a push for this extraction exactly when it is at most `OP_16` (96). `OP_1NEGATE` and `OP_RESERVED` are pushes. An opcode above that bound makes the predicate false.

> Lock. `_verify_f_sigop_count_push_opcode`.

For transaction $tx$ and UTXO set $us$:

$$\text{GetP2SHSigOpCount}(tx, us) = \begin{cases}
0 & \text{if } \text{IsCoinbase}(tx) \\
\sum_{i \in tx.\text{inputs}} \text{P2SHSigOps}(i, us) & \text{otherwise}
\end{cases}$$

Where $\text{P2SHSigOps}(i, us) = \begin{cases}
\text{CountSigOpsInScript}(r, \text{true}) & \text{if } \text{IsP2SH}(us(i.\text{prevout}).\text{scriptPubkey}) \land \text{ExtractRedeemScript}(i.\text{scriptSig}) = r \\
0 & \text{otherwise}
\end{cases}$

**GetTransactionSigOpCost**: $\mathcal{TX} \times \mathcal{US} \times \mathcal{W}^? \times \mathbb{N}_{32} \rightarrow \mathbb{N}$

**Properties**:
- Non-negative: $result \geq 0$

**Note**: Cost formula: $result = \text{GetLegacySigOpCount}(tx) \times 4 + \text{GetP2SHSigOpCount}(tx, us) \times 4 \times \text{IsP2SHEnabled}(f) + \text{CountWitnessSigOps}(tx, w, us, f)$. Block limit: $\sum_{tx \in block.transactions} \text{GetTransactionSigOpCost}(tx, us, w, f) \leq M_{\text{max\_block\_sigops}}$ for valid blocks.

For transaction $tx$, UTXO set $us$, witness $w$, and flags $f$:

$$\text{GetTransactionSigOpCost}(tx, us, w, f) = \text{GetLegacySigOpCount}(tx) \times 4 + \text{GetP2SHSigOpCount}(tx, us) \times 4 \times \text{IsP2SHEnabled}(f) + \text{CountWitnessSigOps}(tx, w, us, f)$$

Where:
- $\text{IsP2SHEnabled}(f) = (f \land 0x01) \neq 0$
- $\text{CountWitnessSigOps}(tx, w, us, f)$ adds witness sigop cost **only for witness outputs of version 0** (P2WPKH and P2WSH). For each such input, P2WPKH contributes **1**; P2WSH uses $\text{CountSigOpsInScript}$ on the witness stack’s last push (the witness script), with accurate multisig counting. **Witness version 1 (P2TR / Taproot) contributes 0** to this term. During script execution, taproot signature limits are the tapscript validation budget in [§11.2.8](#1128-tapscript-opcodes-and-sigop-counting-bip-342), not an addition of tapscript sigops into $\text{GetTransactionSigOpCost}$. Implementations must not fold $\text{CountTapscriptSigOps}$ into $\text{CountWitnessSigOps}$ or they will over-count and reject valid mainnet blocks.

**Block SigOps Limit**: For block $b$:

$$\sum_{tx \in b.\text{transactions}} \text{GetTransactionSigOpCost}(tx, us, w_{tx}, f) \leq S_{max}$$

Where $S_{max} = 80,000$ (MAX_BLOCK_SIGOPS_COST).

---

#### 5.2.3 Stack Operations

**AltStack**: $\mathcal{ST}_{alt} = \mathbb{S}^*$ (alternate stack for temporary storage)

**Combined Stack Size Limit**: $|stack| + |altstack| \leq L_{stack}$ (combined size must not exceed maximum)

**OP_TOALTSTACK** (opcode 0x6b):
- **Stack Input**: $[item]$ where $item \in \mathbb{S}$
- **Stack Output**: $\emptyset$ (item moved to altstack)
- **AltStack Output**: $[item]$ (item added to altstack)
- **Validation**: $|stack| > 0 \land |stack| + |altstack| \leq L_{stack} \implies \text{OP_TOALTSTACK}(stack, altstack) = (stack', altstack')$ where $stack' = stack[1..]$ and $altstack' = altstack \cup [stack[0]]$ (the move preserves the combined count)
- **Error**: $|stack| = 0 \implies \text{OP_TOALTSTACK}(stack, altstack) = \text{error}$ (empty stack)

**OP_FROMALTSTACK** (opcode 0x6c):
- **Stack Input**: $\emptyset$
- **Stack Output**: $[item]$ where $item \in \mathbb{S}$ (item moved from altstack)
- **AltStack Input**: $[item]$ where $item \in \mathbb{S}$
- **AltStack Output**: $\emptyset$ (item removed from altstack)
- **Validation**: $|altstack| > 0 \land |stack| + |altstack| \leq L_{stack} \implies \text{OP_FROMALTSTACK}(stack, altstack) = (stack', altstack')$ where $stack' = stack \cup [altstack[0]]$ and $altstack' = altstack[1..]$
- **Error**: $|altstack| = 0 \implies \text{OP_FROMALTSTACK}(stack, altstack) = \text{error}$ (empty altstack)

**Properties**:
- Stack preservation: $\text{OP_TOALTSTACK}(stack, altstack) = (stack', altstack') \implies |stack| + |altstack| = |stack'| + |altstack'|$ (total items preserved)
- Combined size limit: $\text{OP_TOALTSTACK}(stack, altstack) = (stack', altstack') \implies |stack'| + |altstack'| \leq L_{stack}$
- Round-trip: $\text{OP_FROMALTSTACK}(\text{OP_TOALTSTACK}(stack, altstack)) = (stack, altstack)$ (if no errors)

**OP_DEPTH** (opcode 0x74):
- **Stack Input**: $\emptyset$
- **Stack Output**: $[\text{EncodeCScriptNum}(|stack|)]$ where $|stack|$ is the current stack depth
- **Validation**: $\text{OP_DEPTH}(stack) = stack \cup [\text{EncodeCScriptNum}(|stack|)]$
- **Byte-string encoding**: The stack holds byte strings. Depth is pushed as the minimal little-endian script-number encoding of that count.

**Properties**:
- Depth accuracy: $\text{OP_DEPTH}(stack) = stack' \implies \text{DecodeCScriptNum}(stack'[|stack'|-1]) = |stack|$ (pushed value equals stack depth before OP_DEPTH)
- Stack growth: $\text{OP_DEPTH}(stack) = stack' \implies |stack'| = |stack| + 1$ (adds one element)
- Deterministic: $\text{OP_DEPTH}(stack_1) = \text{OP_DEPTH}(stack_2) \iff |stack_1| = |stack_2|$

#### 5.2.4 Conditional Opcode Execution

**Execution State**: $fExec \in \{\text{true}, \text{false}\}$ (current execution state)

**OP_VER** (opcode 0x62):
- **Stack Input**: $\emptyset$
- **Stack Output**: $\emptyset$ (opcode fails if executing)
- **Validation**: 
  - If $fExec = \text{true}$: $\text{OP_VER}(stack, fExec) = \text{error}$ (disabled opcode, fails when executing)
  - If $fExec = \text{false}$: $\text{OP_VER}(stack, fExec) = \text{skip}$ (skipped in non-executing branch)
- **Special Behavior**: OP_VER differs from truly disabled opcodes (OP_CAT, OP_MUL, etc.) which always fail

**Properties**:
- Conditional failure: $\text{OP_VER}(stack, \text{true}) = \text{error}$ (fails when executing)
- False branch skip: $\text{OP_VER}(stack, \text{false}) = \text{skip}$ (skipped in false branch)
- Distinction from disabled: Truly disabled opcodes fail regardless of $fExec$, but OP_VER only fails when $fExec = \text{true}$

**Theorem 5.2.3** (OP_VER Conditional Behavior): OP_VER fails only when executing, not in false branches.

$$\forall stack \in \mathcal{ST}: \text{OP_VER}(stack, fExec) = \begin{cases}
\text{error} & \text{if } fExec = \text{true} \\
\text{skip} & \text{if } fExec = \text{false}
\end{cases}$$

*Proof*: From the piecewise definition, OP_VER yields error only when $fExec = \text{true}$. In non-executing branches ($fExec = \text{false}$), it yields skip and advances the instruction pointer. Truly disabled opcodes fail unconditionally; OP_VER is conditional.

**Instruction Pointer Advancement**: For conditional opcodes in false branches, the instruction pointer must advance:

$$\forall opcode \in \{\text{OP_IF}, \text{OP_NOTIF}\}, script \in \mathcal{SC}, i \in \mathbb{N}, fExec = \text{false}: \text{ExecuteConditional}(opcode, script, i, fExec) \implies i' = i + 1$$

Where $i'$ is the new instruction pointer position after handling the conditional in a false branch.

**Properties**:
- False branch advancement: In false branches, instruction pointer must increment before continuing to prevent infinite loops
- OP_IF and OP_NOTIF: Both opcodes must advance instruction pointer in false branches: $i' = i + 1$
- Loop prevention: Without instruction pointer advancement, the same opcode would be processed repeatedly, causing infinite loops

**Implementation Note**: This is an implementation detail that ensures correct script execution. The mathematical specification focuses on the observable behavior (script execution succeeds or fails), but implementations must ensure instruction pointer advancement to prevent infinite loops.

**IsMinimalIfCondition**: $\mathbb{B}^* \rightarrow \{\text{true}, \text{false}\}$

Returns true iff the byte string is empty or exactly the byte `0x01`. A tapscript requires that of `OP_IF` and `OP_NOTIF` whether or not `MINIMALIF` is set. Witness v0 requires it when the flag is set.

**Properties**:
- Empty is minimal: $|bytes| = 0 \implies result = \text{true}$ (covered by **F_MinimalIfEmptyTrue**)
- Long is not minimal: $|bytes| > 1 \implies result = \text{false}$ (covered by **F_MinimalIfLongFalse**)

**Formula** (**F_MinimalIfEmptyTrue**):
$$result == true$$

When the byte string is empty ($|bytes| = 0$), IsMinimalIfCondition always returns true. An empty stack element is the minimal encoding of false.

**Formula** (**F_MinimalIfLongFalse**):
$$result == false$$

When the byte string has more than one byte ($|bytes| > 1$), IsMinimalIfCondition always returns false. Multi-byte encodings are not minimal for a boolean condition.

#### 5.2.5 Script Verification Flags

**CalculateScriptFlags**: $\mathcal{TX} \times \mathcal{W}^? \times \mathbb{N} \times \text{Network} \rightarrow \mathbb{N}_{32}$

**Properties**:
- Flag activation: $result = f \implies \forall flag \in f: h \geq H_{flag}(n)$
- Connect uses one mask per block. `CalculateScriptFlags` can still differ per transaction; that result is not the block mask.
- Non-negative bitmask: $result \geq 0$ (flags are a $32$-bit unsigned mask; consensus uses only defined bits)

**Note**: Flag sets are monotone in height — flags are never removed once activated: for $h_1 \leq h_2$, $\text{CalculateScriptFlags}(tx, w, h_1, n) \subseteq \text{CalculateScriptFlags}(tx, w, h_2, n)$. This is a set-containment property not directly modelable in Z3's integer arithmetic.

For transaction $tx$, witness $w$, height $h$, and network $n$:

$$\text{CalculateScriptFlags}(tx, w, h, n) = \bigcup_{flag \in \text{ActiveFlags}(tx, w, h, n)} flag$$

Where $\text{ActiveFlags}(tx, w, h, n) \subseteq \text{AllFlags}$ is the set of flags active for $(tx, w)$ at height $h$ on network $n$:

$$\text{ActiveFlags}(tx, w, h, n) = \{f : f \in \text{AllFlags} \land \text{IsFlagActive}(f, tx, w, h, n)\}$$

**Flag Activation**: $\text{IsFlagActive}(f, tx, w, h, n) = (h \geq H_f(n)) \land \text{FlagCondition}(f, tx, w)$

Where:
- $H_f(n)$ is the activation height for flag $f$ on network $n$
- $result$ is the transaction-specific condition for flag $f$

**Consensus vs relay**: Many nodes apply **SCRIPT_VERIFY_STRICTENC** and **SCRIPT_VERIFY_LOW_S** only as **mempool / relay (standardness)** rules. For **block connection**, the consensus script flags OR in **SCRIPT_VERIFY_DERSIG** at BIP66 height, not `STRICTENC` or `LOW_S`. Mainnet may therefore contain **post-BIP66** confirmed transactions whose ECDSA signatures are strictly DER (required by **DERSIG**) but are not low-$S$; consensus still accepts them. This specification states **consensus** behavior; **relay** policy remains implementation-defined (including $\text{AcceptToMemoryPool}$-class admission rules).

**Flag Definitions**:
- **SCRIPT_VERIFY_P2SH** ($f = 0x01$): BIP16 deployment height $H_f(\text{mainnet}) = 173{,}805$ gates `CalculateScriptFlags`. The connect mask includes this bit at every height except a script-flag exception.
- **SCRIPT_VERIFY_STRICTENC** ($f = 0x02$): **Relay / standardness** (not added by consensus block script-flag height gating at BIP66). $\text{FlagCondition}$ and activation for blocks: **not applicable** to $\text{ConnectBlock}$ parity.
- **SCRIPT_VERIFY_DERSIG** ($f = 0x04$): $H_f(\text{mainnet}) = 363,725$ (BIP66), $\text{FlagCondition} = \text{true}$. **Consensus** base flag after activation (strict DER encodings for ECDSA signatures in executed scripts).
- **SCRIPT_VERIFY_LOW_S** ($f = 0x08$): **Relay / standardness** (not added by consensus block script-flag height gating at BIP66). $\text{FlagCondition}$ for blocks: **not applicable** to $\text{ConnectBlock}$ parity.
- **SCRIPT_VERIFY_NULLDUMMY** ($f = 0x10$): $H_f(\text{mainnet}) = 481,824$ (BIP147), $\text{FlagCondition} = \text{true}$
- **SCRIPT_VERIFY_CHECKLOCKTIMEVERIFY** ($f = 0x200$): $H_f(\text{mainnet}) = 388,381$ (BIP65), $\text{FlagCondition} = \text{true}$
- **SCRIPT_VERIFY_CHECKSEQUENCEVERIFY** ($f = 0x400$): $H_f(\text{mainnet}) = 419,328$ (BIP112 / BIP9 `csv` deployment on mainnet), $\text{FlagCondition} = \text{true}$
- **SCRIPT_VERIFY_WITNESS** ($f = 0x800$): part of the block script mask for every transaction. It is not gated on a non-empty witness or on `IsSegWitTransaction`.
- **SCRIPT_VERIFY_WITNESS_PUBKEYTYPE** ($f = 0x8000$): **Relay / standardness**. The block script mask does not set this bit. An uncompressed witness public key is valid in a block.

**P2TR Detection**: $\text{IsP2TR}(spk) = (|spk| = 34) \land (spk[0] = 0x51) \land (spk[1] = 0x20)$

Where:
- $0x51$ is OP_1
- $0x20$ is push 32 bytes

**Block script mask.** `connect_block` uses one mask for every transaction in the block. The mask starts as `SCRIPT_VERIFY_P2SH | SCRIPT_VERIFY_WITNESS | SCRIPT_VERIFY_TAPROOT`. A script-flag exception hash replaces that word. `DERSIG`, `CHECKLOCKTIMEVERIFY`, `CHECKSEQUENCEVERIFY`, and `NULLDUMMY` are then OR'd at their activation heights. `CalculateScriptFlags` still has a per-transaction witness gate; that function is not the connect mask.

**Theorem 5.2.2** (Block script mask): Every transaction in a block is checked under the same consensus script flags, except when a script-flag exception hash replaces the mask for that block.

*Proof*: `get_block_script_verify_flags_core` takes the block hash, the height, and the network. It does not take the transaction. The two mainnet exception hashes and the one testnet exception hash are the only replacements.

**Activation Heights** (Mainnet, consensus **block** flags):
- P2SH, WITNESS, and TAPROOT: baseline mask, replaced only for a script-flag exception hash
- BIP66 (consensus **DERSIG**): Block 363,725
- BIP65 (CLTV): Block 388,381
- BIP112 (CHECKSEQUENCEVERIFY): Block 419,328
- NULLDUMMY / BIP147: Block 481,824
- `WITNESS_PUBKEYTYPE`: not a block flag

#### 5.2.6 Script Flag Exceptions

Some blocks use different script verification flags than the default (historical BIP16 and Taproot activation exceptions).

**ScriptFlagExceptions**: $\text{Network} \rightarrow (\mathbb{H} \rightharpoonup \mathbb{N}_{32})$

**Properties**:
- Non-negative: $result \geq 0$

**Note**: Override masks: if $f = \text{ScriptFlagExceptions}(n)(h_b)$ is defined, then $f \geq 0$ (consensus uses 32-bit unsigned script flag words).

For each network $n$, $\text{ScriptFlagExceptions}(n)$ is a partial map from block hash to override flags. Connect replaces the block script mask when $\text{hash}(b)$ is in that map. The per-transaction `GetBlockScriptFlags` below is not the connect path.

**GetBlockScriptFlags**: $\mathbb{H} \times \mathcal{TX} \times \mathcal{W}^? \times \mathbb{N} \times \text{Network} \rightarrow \mathbb{N}_{32}$

**Properties**:
- Non-negative: $result \geq 0$

**Note**: Exception dispatch: if $h_b \in \text{dom}(\text{ScriptFlagExceptions}(n))$ then $result = \text{ScriptFlagExceptions}(n)(h_b)$.

$$\text{GetBlockScriptFlags}(h_b, tx, w, h, n) = \begin{cases}
\text{ScriptFlagExceptions}(n)(h_b) & \text{if } h_b \in \text{dom}(\text{ScriptFlagExceptions}(n)) \\
\text{CalculateScriptFlags}(tx, w, h, n) & \text{otherwise}
\end{cases}$$

Where $h_b = \text{hash}(b)$ is the block hash. Mainnet has 2 exceptions (BIP16, Taproot); testnet has 1 (BIP16). See [§2.2.1](#221-networks-and-parameters).

### 5.3 Block Validation

*Intuition.* A block is accepted only if its **header** satisfies proof-of-work, version, and time rules relative to chain context ([§5.3.1](#531-header-validation), detailed with PoW in [§7](#7-proof-of-work)) and its **body** applies cleanly to the UTXO set at the connecting height. Concretely, transactions are checked in order: each must pass structural checks and input/value rules against the **evolving** UTXO set after prior transactions in the same block; the **first** transaction is the coinbase, whose outputs are capped by block subsidy plus the fees aggregated from non-coinbase transactions. Separating header checks from Merkle/consensus transaction checks reflects what nodes can validate locally versus what binds the ordered tx list to `merkle_root` (enforced inside connect logic rather than inside the header predicate alone).

**Fork Choice (Mainnet Consensus, Tier 1):** Across competing valid chains, nodes MUST select the valid chain with the greatest cumulative proof-of-work (`BestChain`, `ShouldReorganize`, `CalculateChainWork`); see [§11.3](./ARCHITECTURE.md#113-chain-reorganization) in `ARCHITECTURE.md` for the formal definitions.

**ConnectBlock**: $\mathcal{B} \times \mathcal{US} \times \mathbb{N} \rightarrow \{\text{valid}, \text{invalid}\} \times \mathcal{US}$

Public entry points: `connect_block`, `connect_block_ibd`, `connect_block_ibd_with_undo` — same semantics, different performance paths (undo log, IBD batching).

**CheckCoinbaseSubsidy**: $\mathcal{TX} \times \mathbb{Z} \times \mathbb{Z} \rightarrow \{\text{true}, \text{false}\}$

$$\text{sum}(\text{coinbase.outputs}) \leq \text{GetBlockSubsidy}(height) + \text{total\_fees}$$

**Properties**:
- Boolean result: $result \in \{\text{true}, \text{false}\}$

**Note**: Block structure: $result = \text{valid} \implies |b.transactions| > 0$. Coinbase requirement: $result = \text{valid} \implies \text{IsCoinbase}(b.transactions[0]) = \text{true}$, and $\forall i > 0: \neg\text{IsCoinbase}(b.transactions[i])$. On success, $us'$ reflects all transactions in $b$; every transaction passes `CheckTransaction` and `CheckTxInputs`.

For block $b = (h, txs)$ with UTXO set $us$ at height $height$:

#### 5.3.1 Header Validation

**ValidBlockHeader**: $\mathcal{H} \times \mathbb{N} \times \mathcal{C} \rightarrow \{\text{true}, \text{false}\}$

`ValidBlockHeader(h, height, ctx)` is the conjunction of the following rules. The `ConnectBlock` formula above writes it as `ValidBlockHeader(h)` for brevity; in practice the block height and time context are always available.

| Rule | Condition | Implementation |
|------|-----------|----------------|
| H01 — Version before BIP34 | no minimum; version 0 is valid | `check_bip90` (§5.4.4) |
| H02 — Height-dependent version (BIP90) | $h.\text{version} \geq \text{MinVersion}(height)$ | `check_bip90` (§5.4.4) |
| H03 — Non-zero timestamp | $h.\text{timestamp} \neq 0$ (redundant on mainnet at height $\geq 1$, where H05 implies $h.\text{timestamp} > 1{,}231{,}006{,}505 > 0$; not a separate Tier 1 rule) | `validate_block_header` |
| H04 — Timestamp within window | $h.\text{timestamp} \leq ctx.\text{local\_time} + \text{MAX\_FUTURE\_BLOCK\_TIME}$ (compared against the node's local wall-clock time, not peer-adjusted time) | `validate_block_header` |
| H05 — Timestamp after MTP | $h.\text{timestamp} > \text{MedianTimePast}(\text{recent headers})$ | `validate_block_header` |
| H06 — Non-zero bits | $h.\text{bits} \neq 0$ | `validate_block_header` |
| H07 — Proof of work | $h.\text{bits} = \text{NextRequiredBits}$, and $\text{SHA256}(\text{SHA256}(\text{serialize}(h))) \leq \text{ExpandTarget}(h.\text{bits})$. The compact target is not negative, zero, or an overflow. The chain limit is that bits comparison. `check_proof_of_work` does not repeat it | `next_required_bits`, `check_proof_of_work` (§7.1, §7.2) |
| H08 — Parent hash | $h.\text{prev\_block\_hash} = \text{BlockHeaderHash}(\text{parent})$ | `ValidatePrevBlockHash` (§5.3.1); node calls before connect |

**BlockHeaderHash**: $\mathcal{H} \rightarrow \mathbb{H}$

Double-SHA256 of the 80-byte serialized block header (Bitcoin block id).

**ValidatePrevBlockHash**: $\mathcal{H} \times \mathcal{H} \rightarrow \{\text{true}, \text{false}\}$

$$\text{ValidatePrevBlockHash}(child, parent) = (child.\text{prev\_block\_hash} = \text{BlockHeaderHash}(parent))$$

Pure predicate in `blvm-consensus`; the node layer supplies the parent header and rejects blocks that fail H08 before `connect_block`.

$$\text{MinVersion}(height) = \begin{cases} 4 & \text{if BIP65 active at } height \\ 3 & \text{if BIP66 active at } height \\ 2 & \text{if BIP34 active at } height \\ \text{none} & \text{otherwise} \end{cases}$$

**Properties**:
- Boolean result: $result \in \{\text{true}, \text{false}\}$

**Note**: Non-zero bits: $result = \text{true} \implies h.\text{bits} \neq 0$. PoW necessary: $result = \text{true} \implies \text{CheckProofOfWork}(h) = \text{true}$ and $h.\text{bits}$ equals the required work. Non-zero timestamp ($h.\text{timestamp} \neq 0$, H03) is redundant on mainnet at height $\geq 1$ because H05 already requires $h.\text{timestamp} > \text{MTP} \geq 1{,}231{,}006{,}505 > 0$ (Tier 5 scaffolding; checked only when `validate_block_header` is invoked without a time context).

**Notes:**

H01 and H02 are the same check. Before BIP34 there is no version floor, so version 0 is valid. BIP34 requires version ≥ 2, BIP66 requires version ≥ 3, and BIP65 requires version ≥ 4.

H08 is **ValidatePrevBlockHash**. The node calls it when the parent header is available, before `connect_block`. Inside `connect_block`, `validate_block_header` applies H03 and H06, and H04 and H05 when a time context is supplied; `check_bip90` applies H01 and H02; `check_proof_of_work` applies the hash half of H07; `next_required_bits` applies the required-work half of H07 when ancestor headers are supplied.

Merkle root correctness is *not* part of `ValidBlockHeader`. The `bits` field check (H06) rejects an all-zero `bits` as a structural sanity check; cryptographic verification of the merkle root against the block's transaction list happens inside `connect_block` itself after header validation passes.

H04 and H05 run when a time context is supplied (network time, and the median of the previous headers). Connect supplies that context, including during initial block download. The median window is the headers before this block, at most 11, ending at the parent. A block at height 0 has no parents, so the median is 0. A missing header in that window above height 0 rejects the block. When the caller supplies no time context, H04 and H05 are not applied and only H03 and H06 are enforced. Version is not checked in that function.

**Remark (Timestamp Window Asymmetry).** The valid timestamp range for a block
header is $(\text{MTP},\, \text{network\_time} + T_{\text{future}}]$. The upper
bound allows $T_{\text{future}} = 7{,}200$ seconds (2 hours) of future drift.
The lower bound is exclusive: the timestamp must be strictly later than MTP
(median of the last 11 timestamps), not a fixed lag behind wall-clock time.
Under on-time blocks the median sits about six intervals back, and slow blocks
can lag further. The window is therefore asymmetric (an open MTP bound versus
a hard $+2$ hour cap). This is a description of the two bounds, not a theorem
that MTP lags real time by $11 \times T_{\text{block}}$.

**Formula** (**F_HeaderTimestampAfterMtp**):
$$(timestamp > mtp) == result$$

When a time context is present, H05 holds exactly when the header timestamp is strictly greater than the median time past. A timestamp equal to that median is invalid.

**Formula** (**F_HeaderVersionFloor**):
$$result = 1$$

When BIP34 is inactive and `block_version` is 0, the version check passes.

> Lock. `_verify_f_header_version_floor`.

**Formula** (**F_HeaderBitsFloor**):
$$result = 0$$

When the compact bits word is zero (`bits == 0`), header validation always returns false (H06 rejected). A zero bits field encodes an invalid difficulty target: $\text{ValidBlockHeader}(h, \ldots) = \text{false}$ when $h.\text{bits} = 0$.

#### 5.3.2 Transaction Application Equivalence

**Theorem 5.3.2** (ApplyTransaction Equivalence): The functions `apply_transaction` and `apply_transaction_with_id` produce identical results:

$$\forall tx \in \mathcal{TX}, us \in \mathcal{US}, h \in \mathbb{N}:$$
$$\text{ApplyTransaction}(tx, us, h) = \text{ApplyTransactionWithId}(tx, \text{CalculateTxId}(tx), us, h)$$

*Proof*: Both functions apply identical UTXO set transformations. The sole difference is the source of the transaction identifier: $\text{ApplyTransaction}$ computes $\text{CalculateTxId}(tx)$ internally, while $\text{ApplyTransactionWithId}$ accepts it as argument. The outputs are identical by structural induction on the transaction application steps.

**Corollary 5.3.2.1**: Transaction application is deterministic and side-effect-free, regardless of which function is used.

**Property (overlay equivalence)**: For all $tx, us$, `apply_transaction_to_overlay` on the UTXO overlay layer produces the same final UTXO set as **ApplyTransaction**($tx, us$).

**CheckFinalTx**($tx$, height, time) is true when the lock time is zero, or is below the block's height or time according to $\text{LocktimeType}$, or every input's sequence is `0xffffffff`. From height 419,328 the time is the median time past. Below that height the time is the block's own time.

$$\text{ConnectBlock}(b = (h, txs), us, \text{height}) = \begin{cases}
(\text{invalid}, us) & \text{if } |txs| = 0 \lor \neg\text{IsCoinbase}(txs[0]) \lor \exists i > 0 : \text{IsCoinbase}(txs[i]) \\
(\text{invalid}, us) & \text{if } \neg\text{ValidBlockHeader}(h) \lor \text{ComputeMerkleRoot}(txs) \neq h.\text{merkle\_root} \lor \text{MerkleMutated}(txs) \\
(\text{invalid}, us) & \text{if } \text{CalculateBlockWeight}(b) > W_{max} \lor \text{BlockSigOpCost}(b, us) > S_{max} \\
(\text{invalid}, us) & \text{if } \exists tx \in txs : \neg\text{CheckFinalTx}(tx, \text{height}, \text{time}) \\
(\text{invalid}, us) & \text{if } \neg\text{ActiveBIPChecks}(b, us, \text{height}) \lor \neg\text{EvaluateSequenceLocks}(b, us, \text{height}) \\
(\text{invalid}, us) & \text{if SegWit active and } \neg\text{ValidateBlockWitnessCommitment}(b) \\
(\text{invalid}, us) & \text{if } \exists tx \in txs : \text{CheckTransaction}(tx) \neq \text{valid} \\
(\text{invalid}, us) & \text{if } \exists tx \in txs : \text{CheckTxInputs}(tx, us, \text{height}) = (\text{invalid}, \cdot) \\
(\text{invalid}, us) & \text{if } \exists tx \in txs : \neg\text{VerifyScripts}(tx, us, \text{height}) \\
(\text{invalid}, us) & \text{if } \text{coinbase output} > \sum_{tx \in txs} \text{fee}(tx) + \text{GetBlockSubsidy}(\text{height}) \\
(\text{valid}, us') & \text{otherwise}
\end{cases}$$

Where $us' = \text{ApplyTransactions}(txs, us)$ in the final case, and $\text{ActiveBIPChecks}$ enforces active mainnet consensus rules (BIP30 duplicate-txid prevention, BIP34 coinbase height, BIP90 header version) at their respective activation heights.

```mermaid
flowchart TD
    A[Block Input] --> B[Validate Block Header]
    B --> C{Header Valid?}
    C -->|No| D[❌ Invalid Block]
    C -->|Yes| E[Initialize Validation]
    
    E --> F[For each Transaction]
    F --> G[CheckTransaction]
    G --> H{Transaction Valid?}
    H -->|No| I[❌ Invalid Transaction]
    H -->|Yes| J[CheckTxInputs]
    J --> K{UTXO Available?}
    K -->|No| L[❌ Invalid UTXO]
    K -->|Yes| M[VerifyScript]
    M --> N{Script Valid?}
    N -->|No| O[❌ Invalid Script]
    N -->|Yes| P{More Transactions?}
    P -->|Yes| F
    P -->|No| Q[Calculate Fees & Subsidy]
    
    Q --> R{Coinbase Valid?}
    R -->|No| S[❌ Invalid Coinbase]
    R -->|Yes| T[Apply Transactions to UTXO]
    T --> U[✅ Valid Block]
    
    style A fill:#e1f5fe
    style U fill:#c8e6c9
    style D fill:#ffcdd2
    style I fill:#ffcdd2
    style L fill:#ffcdd2
    style O fill:#ffcdd2
    style S fill:#ffcdd2
```

**ApplyTransaction**: $\mathcal{TX} \times \mathcal{US} \rightarrow \mathcal{US}$

**Note**: Undo entries match inputs: $result = (us', ul) \implies |ul| = |tx.inputs|$. Coinbase has no undo entries: $\text{IsCoinbase}(tx) \implies ul = \emptyset$.
- UTXO consistency: $result = (us', ul) \implies$ UTXO set $us'$ reflects transaction $tx$ applied to $us$
- Spent inputs removed: $result = (us', ul) \land \neg \text{IsCoinbase}(tx) \implies \forall i \in tx.inputs : i.prevout \notin us'$ (spent inputs removed)
- Outputs that join: an output joins the set unless its script begins with `OP_RETURN` or is longer than 10,000 bytes.
- UTXO set size: $result = (us', ul) \land \neg \text{IsCoinbase}(tx) \implies |us'| = |us| - |tx.inputs| + |\{outputs that join\}|$
- Coinbase UTXO set size: $result = (us', ul) \land \text{IsCoinbase}(tx) \implies |us'| = |us| + |\{outputs that join\}|$
- Idempotency with undo: $result = (us', ul) \implies \text{ApplyUndo}(us', ul) = us$ where $ul$ is undo log from ConnectBlock

$$\text{ApplyTransaction}(tx, us, h) = \begin{cases}
us \cup \{(tx.\text{id}, i) \mapsto tx.\text{outputs}[i] : \text{output } i \text{ joins}\} & \text{if } \text{IsCoinbase}(tx) \\
(us \setminus \{i.\text{prevout} : i \in tx.\text{inputs}\}) \cup \{(tx.\text{id}, i) \mapsto tx.\text{outputs}[i] : \text{output } i \text{ joins}\} & \text{otherwise}
\end{cases}$$

```mermaid
stateDiagram-v2
    [*] --> UTXO_Set
    
    state UTXO_Set {
        [*] --> Input_Validation
        Input_Validation --> Remove_Spent_UTXOs
        Remove_Spent_UTXOs --> Add_New_UTXOs
        Add_New_UTXOs --> [*]
    }
    
    UTXO_Set --> Transaction_Application : ApplyTransaction(tx, us)
    
    state Transaction_Application {
        [*] --> Check_Type
        Check_Type --> Coinbase_Transaction : isCoinbase(tx)
        Check_Type --> Regular_Transaction : !isCoinbase(tx)
        
        Coinbase_Transaction --> Add_Outputs : outputs that join
        Regular_Transaction --> Remove_Inputs : us - {spent inputs}
        Remove_Inputs --> Add_Outputs : outputs that join
        Add_Outputs --> [*]
    }
    
    Transaction_Application --> Updated_UTXO_Set : Return us'
    Updated_UTXO_Set --> UTXO_Set : Next transaction
    
    note right of UTXO_Set
        UTXO Set maintains:
        - Unspent transaction outputs
        - Coin sum at most the issued subsidies (Theorem 8.1)
        - No double spending
    end note
```

#### 5.3.3 ConnectBlock Pipeline

Implementation contract for **ConnectBlock** (`connect_block_inner` in `blvm-consensus`; normative block rules are in [§5.3.2](#532-transaction-application-equivalence)):

1. CheckFinalTx($tx$, height, time) for every transaction (a non-final transaction is invalid before later checks)
2. Header checks inside connect: H03-H06 (`validate_block_header`; H04 and H05 only with a time context), H01 and H02 (`check_bip90`), and H07 (`check_proof_of_work`, plus `next_required_bits` when ancestors are supplied). H08 runs before connect
3. Active mainnet BIP checks (BIP30, BIP34) gated by activation; inactive proposed soft forks (such as BIP54, Tier 4) are not enforced on mainnet
4. Transaction loop: CheckTransaction, CheckTxInputs, VerifyScript, sigop limit ($S_{max} = 80{,}000$), and the consensus weight cap ($W_{max} = 4{,}000{,}000$). Skipping VerifyScript for an ancestor of an assumed-valid block under the best header with two weeks of work above it is an optional local sync optimization (Tier 5), not a consensus rule; signature-operation cost is still counted. Before that loop, `enforce_relative_locks` calls `EvaluateSequenceLocks`.
5. CheckCoinbaseSubsidy (coinbase output $\leq$ subsidy + fees) and SegWit witness commitment validation: when SegWit is active and a coinbase witness commitment output is present, validate the 32-byte coinbase witness reserved value and commitment hash even if no transaction carries witness data; when no commitment output is present, reject any witness item (including one empty item), matching `F_WitnessCommitmentShape` ([§11.1.5](#1115-witness-commitment-validation))
6. ApplyTransaction to UTXO set (provably unspendable outputs beginning with `OP_RETURN` or longer than 10,000 bytes are excluded from the canonical UTXO set); optional debug check of Theorem 8.1 is non-consensus (not a block rejection)

### 5.4 BIP Validation Rules

This section states the checks named for these proposals. Mainnet consensus uses BIP30, BIP34, BIP66, BIP65, BIP90, and BIP147 as each subsection states. BIP54 is the same kind of check and stays inactive until its activation height is set. BIP119 and BIP348 are specified here and are not consensus-active. Sequence locks (BIP68) are [§5.5](#55-sequence-locks-bip68). Subsection order is not activation order.

#### 5.4.1 BIP30: Duplicate transaction ids

**BIP30Check**: $\mathcal{B} \times \mathcal{US} \times \mathbb{N} \times \text{Network} \rightarrow \{\text{valid}, \text{invalid}\}$

**Properties**:
- Boolean result: $result \in \{\text{true}, \text{false}\}$

**Note**: A block is invalid when any of its transaction ids already has an unspent output. Two mainnet blocks are exempt, and only when the block hash is the one listed below. There is no height at which the check turns off.

For block $b$ with UTXO set $us$, height $h$, and block hash $id$:

$$\text{BIP30Check}(b, us, h, id) = \begin{cases}
\text{valid} & \text{if } (h, id) \in \text{BIP30Repeat} \\
\text{invalid} & \text{if } \exists tx \in txs : \text{txid}(tx) \text{ still has an unspent output in } us \\
\text{valid} & \text{otherwise}
\end{cases}$$

$\text{BIP30Repeat}$ contains exactly two mainnet blocks:

| Height | Block hash |
|--------|------------|
| 91,842 | `00000000000a4d0a398161ffc163c503763b1f4360639393e0e4c8e300e0caec` |
| 91,880 | `00000000000743f190a18c5577a3c2d2a1f610ae9601ac046a38084ccb7cd721` |

Testnet, regtest, and signet have an empty exception set. A different block at either height is not exempt.

**Theorem 5.4.1** (BIP30 Uniqueness): Except for those two blocks, a transaction whose id still has an unspent output is not a valid block.

*Proof*: If $\text{txid}(tx)$ still has an unspent output in $us$ and $(h, id) \notin \text{BIP30Repeat}$, then $\text{BIP30Check} = \text{invalid}$.

*Provenance note (implementation optimization):* After BIP34 activation on a chain whose block at height 227,931 carries the known mainnet hash, no new coinbase can collide with an earlier coinbase until a pre-activation coinbase's scriptSig encodes height 1,983,702 or greater. Skipping the unspent-output lookup inside that window is an implementation optimization and does not change which blocks are valid. The rule itself never deactivates.

**Activation**: Block 0. The rule does not deactivate.

**Formula** (**F_BIP30DuplicateRejected**):
$$result == 0$$

When `duplicate == 1` and `exception == 0`, the check result is invalid (`0`). The two blocks in $\text{BIP30Repeat}$ are the only `exception == 1` cases.

**Formula** (**F_Bip30RepeatRetiresPriorOutputs**):
$$result == 0$$

On those two blocks the earlier coinbase outputs with the same txid are removed before the new coinbase outputs are inserted. The bip30 index then counts only the new outputs.

> Lock. `_verify_f_bip30_repeat_retires_prior_outputs`.

---

#### 5.4.2 BIP34: Block Height in Coinbase

**BIP34Check**: $\mathcal{B} \times \mathbb{N} \rightarrow \{\text{valid}, \text{invalid}\}$

**Properties**:
- Pre-activation pass: $h < H_{34} \implies \text{result} = \text{true}$
- Height requirement: $\text{BIP34Check}(b, h) = \text{valid} \implies h < H_{34} \lor (\forall tx \in b.transactions : \text{IsCoinbase}(tx) \implies \text{ExtractHeight}(tx) = h)$
- Coinbase height: $\text{BIP34Check}(b, h) = \text{invalid} \implies h \geq H_{34} \land \exists tx \in b.transactions : \text{IsCoinbase}(tx) \land \text{ExtractHeight}(tx) \neq h$
- Validation correctness: $\text{BIP34Check}(b, h)$ ensures coinbase contains correct block height after activation

For block $b = (h, txs)$ at height $h$:

$$\text{BIP34Check}(b, h) = \begin{cases}
\text{invalid} & \text{if } h \geq H_{34} \land \exists tx \in txs : \text{IsCoinbase}(tx) \land \text{ExtractHeight}(tx) \neq h \\
\text{valid} & \text{otherwise}
\end{cases}$$

Where:
- $H_{34}$ is the BIP34 activation height (mainnet: 227,931; testnet: 21,111; regtest: 1)
- $result$ extracts the block height from coinbase scriptSig using CScriptNum encoding

**Height Encoding**: After activation, the coinbase scriptSig must begin with the minimal script-number encoding of $h$. Height 0 is the single byte `OP_0`. Heights 1 through 16 are the single opcodes `OP_1` through `OP_16`. A taller height is one length byte followed by the little-endian magnitude. When the high bit of the last magnitude byte is set, one extra `0x00` byte follows so the number stays non-negative. Bytes after that prefix are ignored. `OP_PUSHDATA` and extra zero bytes are not that prefix, even when they decode to the same integer.

**Mathematical Property**: BIP34 ensures coinbase height consistency:

$$\forall b = (h, txs) \in \mathcal{B}, h \geq H_{34} : \text{IsCoinbase}(tx) \implies \text{ExtractHeight}(tx) = h$$

**Theorem 5.4.2** (BIP34 Height Consistency): BIP34 ensures that coinbase transactions encode the correct block height.

*Proof*: For any block $b$ at height $h \geq H_{34}$, if the coinbase transaction $tx$ does not encode height $h$ in its scriptSig, then $\text{BIP34Check}(b, h) = \text{invalid}$, preventing block acceptance. This ensures that all blocks after activation height have consistent height encoding.

**Formula** (**F_BIP34PreActivationPass**):
$$result == 1$$

When `bip34_active == 0` (fork inactive), the coinbase-height check always passes (returns 1). The full property $\forall b, n : h < H_{34}(n) \implies \text{BIP34Check}(b, h) = \text{valid}$ is stated in prose; the Z3-verifiable guard is the postcondition under `requires(bip34_active == 0)`.

**Formula** (**F_BIP34SmallHeightOpcode**):
$$result == 80 + height$$

Heights 1 through 16 are one opcode. `OP_1` is `0x51` and `OP_16` is `0x60`, which is `0x50 + height`.

> Lock. `_verify_f_bip34_small_height_opcode`.

**Formula** (**F_BIP34HeightZero**):
$$result == 0$$

Height 0 is the single byte `OP_0`, not `0x50`.

> Lock. `_verify_f_bip34_height_zero`.

**Formula** (**F_BIP34HeightSeventeen**):
$$result == 1$$

Height 17 is a one-byte push, so its first byte is the length `1`, not the opcode `0x50 + 17`.

> Lock. `_verify_f_bip34_height_seventeen`.

---

#### 5.4.3 BIP66: Strict DER Signature Validation

**BIP66Check**: $\mathbb{S} \times \mathbb{N} \rightarrow \{\text{valid}, \text{invalid}\}$

**Properties**:
- Strict DER requirement: $\text{BIP66Check}(sig, h) = \text{valid} \implies h < H_{66} \lor \text{IsStrictDER}(sig)$
- DER validation: $\text{BIP66Check}(sig, h) = \text{invalid} \implies h \geq H_{66} \land \neg \text{IsStrictDER}(sig)$
- Validation correctness: $\text{BIP66Check}(sig, h)$ enforces strict DER encoding after activation height

For signature $sig \in \mathbb{S}$ at block height $h$:

$$\text{BIP66Check}(sig, h) = \begin{cases}
\text{invalid} & \text{if } h \geq H_{66} \land \neg \text{IsStrictDER}(sig) \\
\text{valid} & \text{otherwise}
\end{cases}$$

Where:
- $H_{66}$ is the BIP66 activation height (mainnet: 363,725; testnet: 330,776; regtest: 1)
- $\text{IsStrictDER}(sig)$ is the byte predicate below. [X.690](https://www.itu.int/rec/T-REC-X.690/) is background for DER, not this predicate.

**IsStrictDER** (Bitcoin `IsValidSignatureEncoding`; the sighash byte sits outside the DER body):

Let $n = |sig|$. $\text{IsStrictDER}(sig)$ holds only when all of the following hold:

1. $9 \leq n \leq 73$
2. $sig[0] = \mathtt{0x30}$
3. $sig[1] = n - 3$ (the length byte covers the DER body and excludes the final sighash byte)
4. $sig[2] = \mathtt{0x02}$, $R_\ell = sig[3]$, $R_\ell \neq 0$, and $5 + R_\ell < n$
5. $sig[R_\ell + 4] = \mathtt{0x02}$, $S_\ell = sig[5 + R_\ell]$, $S_\ell \neq 0$, and $R_\ell + S_\ell + 7 = n$
6. $R$ begins at $sig[4]$ and $S$ begins at $sig[R_\ell + 6]$. Neither integer has its high bit set ($sig[4] \mathbin{\&} \mathtt{0x80} = 0$ and $sig[R_\ell + 6] \mathbin{\&} \mathtt{0x80} = 0$), so a negative encoding is rejected.
7. No unnecessary leading zero: if $R_\ell > 1$ and $sig[4] = \mathtt{0x00}$, then $sig[5] \mathbin{\&} \mathtt{0x80} \neq 0$. The same rule applies to $S$ at $sig[R_\ell + 6]$ and $sig[R_\ell + 7]$.

**Mathematical Property**: BIP66 enforces strict DER signature encoding:

$$\forall sig \in \mathbb{S}, h \geq H_{66} : \text{BIP66Check}(sig, h) = \text{valid} \implies \text{IsStrictDER}(sig)$$

**Theorem 5.4.3** (BIP66 Strict DER Enforcement): A signature that is checked against a key after activation height is strictly DER-encoded. `OP_CHECKMULTISIG` does not look at a signature it never reaches.

*Proof*: For a signature that is checked against a key at height $h \geq H_{66}$, if $\neg \text{IsStrictDER}(sig)$, then $\text{BIP66Check}(sig, h) = \text{invalid}$ and the script fails. A signature the check never reaches is not part of that rule.

**Formula** (**F_BIP66ActivationBelow**):
$$result == 1$$

Below height 363,725, `check_bip66_network` returns true for every signature.

**Formula** (**F_BIP66ActivationAt**):
$$result == strict_der$$

At height 363,725 and above, `check_bip66_network(sig)` equals `is_strict_der(sig)`.

**Formula** (**F_StrictDERSoundness**):
$$result == 0$$

`is_strict_der` is true only when every clause holds: length in 9..=73, `s[0] == 0x30`, `s[1] == len - 3`, both integer tags are `0x02`, neither integer's first byte has the high bit set, neither integer has an unnecessary leading zero, and the lengths sum to `n`. A failed clause makes the result 0.

**Formula** (**F_NonDerAbortsScript**):
$$result == 0$$

After activation, a non-empty signature that fails `IsStrictDER` aborts the script. An empty signature does not: it pushes the empty vector and execution continues. A signature that is strict DER and simply does not verify also continues.

> Lock. `_verify_f_non_der_aborts_script`.

---

#### 5.4.4 BIP90: Block Version Enforcement

**BIP90Check**: $\mathcal{H} \times \mathbb{N} \rightarrow \{\text{valid}, \text{invalid}\}$

**Properties**:
- Version requirement: $\text{BIP90Check}(h, height) = \text{valid} \implies height < H_{34} \lor h.version \geq 2$
- Version enforcement: $\text{BIP90Check}(h, height) = \text{invalid} \implies height \geq H_{34} \land h.version < 2$
- Validation correctness: $\text{BIP90Check}(h, height)$ enforces minimum block version after BIP34 activation

For block header $h = (version, \ldots)$ at height $height$:

$$\text{BIP90Check}(h, height) = \begin{cases}
\text{invalid} & \text{if } height \geq H_{34} \land version < 2 \\
\text{invalid} & \text{if } height \geq H_{66} \land version < 3 \\
\text{invalid} & \text{if } height \geq H_{65} \land version < 4 \\
\text{valid} & \text{otherwise}
\end{cases}$$

Where:
- $H_{34}$ is BIP34 activation height (mainnet: 227,931)
- $H_{66}$ is BIP66 activation height (mainnet: 363,725)
- $H_{65}$ is BIP65 activation height (mainnet: 388,381)

**Mathematical Property**: BIP90 enforces minimum block versions:

When BIP34, BIP66, or BIP65 is active, a valid header's version is at least the number in $\text{MinVersion}(height)$. Below BIP34 that function does not require a version.

Where $\text{MinVersion}(height)$ is the minimum required block version at height $height$:

$$\text{MinVersion}(height) = \begin{cases}
4 & \text{if } height \geq H_{65} \\
3 & \text{if } height \geq H_{66} \\
2 & \text{if } height \geq H_{34} \\
\text{none} & \text{otherwise}
\end{cases}$$

Below BIP34 there is no version floor. Version 0 is valid.

**Theorem 5.4.4** (BIP90 Version Enforcement): BIP90 ensures blocks use appropriate versions based on activation heights.

*Proof*: For any block header $h$ at height $height$, if $version < \text{MinVersion}(height)$, then $\text{BIP90Check}(h, height) = \text{invalid}$, preventing block acceptance. This ensures that blocks after each BIP activation use the correct minimum version, simplifying activation logic.

**Formula** (**F_BIP90PreActivationPass**):
$$result == 1$$

Before BIP90 activation (fork not yet active), all blocks pass the version enforcement check regardless of version number.

---

#### 5.4.5 BIP147: NULLDUMMY Enforcement

**BIP147Check**: $\mathbb{S} \times \mathbb{S} \times \mathbb{N} \rightarrow \{\text{valid}, \text{invalid}\}$

**Properties**:
- Arguments are the scriptSig, the scriptPubKey, and the height
- Before height $H_{147}$ the check returns valid
- At and after $H_{147}$, a scriptPubKey that contains `OP_CHECKMULTISIG` requires the first push of the scriptSig to be empty
- Connect does not call `check_bip147`

The connect rule is the executing opcode, not this scan. A P2SH scriptPubKey does not contain `OP_CHECKMULTISIG`, and a P2WSH dummy is a witness item. When `SCRIPT_VERIFY_NULLDUMMY` is set, the extra stack element under the signatures is zero-length. A one-byte `0x00` has length 1 and fails. `OP_0` pushes the empty element that passes. The check runs in the script being executed, including a P2SH redeem script and a P2WSH witness script.

$$\text{NULLDUMMY}(flag, dummy) = \text{invalid} \iff flag \land |dummy| \neq 0$$

Where:
- $H_{147}$ is the BIP147 activation height (mainnet: 481,824; testnet: 834,624; regtest: 0). The connect mask ORs `SCRIPT_VERIFY_NULLDUMMY` at that height
- $dummy$ is the stack element under the $m$ signatures
- `check_bip147` still inspects a bare scriptPubKey and its scriptSig. Connect does not call it

**DecodeCScriptNum**: $\mathbb{S} \rightarrow \mathbb{Z}$

This function interprets a stack byte string as a script number. It does not change the stack type: stack items remain byte strings.

**Properties**:
- Empty byte array: $|bytes| = 0 \implies \text{DecodeCScriptNum}(bytes) = 0$ (empty array decodes to 0)
- Minimal encoding: $result$ interprets bytes as minimal little-endian signed integer
- Range: $result \in \mathbb{Z}$ (can be negative or positive)

For byte string $bytes \in \mathbb{S}$:

$$\text{DecodeCScriptNum}(bytes) = \begin{cases}
0 & \text{if } |bytes| = 0 \\
\text{DecodeLittleEndian}(bytes) & \text{otherwise}
\end{cases}$$

Where $\text{DecodeLittleEndian}(bytes)$ decodes bytes as a minimal little-endian signed integer.

**Script Integer Operand Width Limits (Consensus, Tier 1):**
- **Default script numeric opcodes** (`OP_ADD`, `OP_SUB`, `OP_PICK`, `OP_CHECKMULTISIG`, etc.): maximum 4 bytes ($L_{\text{num\_default}} = 4$, signed range $[-2^{31}+1, 2^{31}-1]$). Operands longer than 4 bytes fail script execution.
- **Locktime opcodes** (`OP_CHECKLOCKTIMEVERIFY` and `OP_CHECKSEQUENCEVERIFY`): maximum 5 bytes ($L_{\text{num\_locktime}} = 5$, allowing unsigned 32-bit locktime and sequence values up to $2^{32}-1$ without sign-bit overflow). Operands longer than 5 bytes fail script execution.

**OP_CHECKMULTISIG Stack Consumption**: OP_CHECKMULTISIG consumes $m + n + 3$ stack elements where:
1. $m$ signatures
2. $n$ public keys
3. $n = \text{DecodeCScriptNum}(stack[|stack|-1])$ (public key count: the top stack item is a byte string, interpreted as a script number)
4. $m = \text{DecodeCScriptNum}(stack[|stack| - n - 2])$ (signature threshold: the item under the $n$ public keys is a byte string, interpreted as a script number)
5. **Dummy element** (must be empty with BIP147)

**Properties**:
- Script-number decoding: $m = \text{DecodeCScriptNum}(m_{bytes})$ and $n = \text{DecodeCScriptNum}(n_{bytes})$ where $m_{bytes}$ and $n_{bytes}$ are the byte strings on the stack
- Empty array handling: $|m_{bytes}| = 0 \implies m = 0$ (empty array decodes to 0)
- Minimal encoding of $m_{bytes}$ and $n_{bytes}$ is `MINIMALDATA`. The block mask does not set that flag.
- Count ranges: the script fails unless $0 \leq n \leq 20$ and $0 \leq m \leq n$. A negative count is not read as zero. `OP_CHECKMULTISIGVERIFY` is the same check.

**Theorem 5.4.5** (BIP147 NULLDUMMY Enforcement): When `SCRIPT_VERIFY_NULLDUMMY` is set, the extra stack element under the `OP_CHECKMULTISIG` or `OP_CHECKMULTISIGVERIFY` signatures is zero-length. The opcode is the same check.

*Proof*: The interpreter pops $n$, the $n$ keys, $m$, and the $m$ signatures, then requires the next element to be empty. The flag is off before BIP147, so a non-empty dummy passes. The same check applies to a redeem script and a witness script.

**Formula** (**F_BIP147PreActivationPass**):
$$result == 1$$

Before BIP147 activation (fork not yet active), all CHECKMULTISIG operations pass the null-dummy check regardless of the dummy element's content.

**Theorem 5.4.5.1** (OP_CHECKMULTISIG script-number operands): OP_CHECKMULTISIG reads $m$ and $n$ as script numbers decoded from the byte strings on the stack.

$$\forall stack \in \mathcal{ST}: \text{OP_CHECKMULTISIG}(stack) \text{ uses } n = \text{DecodeCScriptNum}(stack[|stack|-1]) \land m = \text{DecodeCScriptNum}(stack[|stack| - n - 2])$$

*Proof*: The stack holds byte strings. OP_CHECKMULTISIG interprets the count items with $\text{DecodeCScriptNum}$. An empty byte string decodes to 0, which is required for certain edge cases (e.g., block 299,917). Treating those items as raw integers would reject empty arrays.

---

#### 5.4.6 BIP119: OP_CHECKTEMPLATEVERIFY (CTV)

**BIP119Check**: $\mathcal{TX} \times \mathbb{N} \times \mathbb{H} \rightarrow \{\text{valid}, \text{invalid}\}$

**Properties**:
- Template hash validation: $\text{BIP119Check}(tx, i, h) = \text{valid} \iff \text{TemplateHash}(tx, i) = h$
- Validation correctness: $\text{BIP119Check}(tx, i, h)$ validates template hash matches expected value

For transaction $tx$, input index $i$, and template hash $h$:

$$\text{BIP119Check}(tx, i, h) = \begin{cases}
\text{valid} & \text{if } \text{TemplateHash}(tx, i) = h \\
\text{invalid} & \text{otherwise}
\end{cases}$$

**Template Hash Calculation**:

$$\text{TemplateHash}(tx, i) = \text{SHA256}(\text{SHA256}(\text{TemplatePreimage}(tx, i)))$$

Where $\text{TemplatePreimage}(tx, i)$ is the serialized template structure:

$$\text{TemplatePreimage}(tx, i) = \text{Version}(tx) || \text{Inputs}(tx) || \text{Outputs}(tx) || \text{Locktime}(tx) || i$$

**Template Preimage Serialization**:

1. **Transaction Version** (4 bytes, little-endian):
   $$\text{Version}(tx) = \text{LE32}(tx.\text{version})$$

2. **Input Count** (varint):
   $$\text{InputCount}(tx) = \text{VarInt}(|tx.\text{inputs}|)$$

3. **Input Serialization** (for each input $in \in tx.\text{inputs}$):
   - Previous output hash (32 bytes): $in.\text{prevout}.\text{hash}$
   - Previous output index (4 bytes, little-endian): $\text{LE32}(in.\text{prevout}.\text{index})$
   - Sequence (4 bytes, little-endian): $\text{LE32}(in.\text{sequence})$
   - **Note**: $\text{scriptSig}$ is **NOT** included in template (key difference from sighash)

4. **Output Count** (varint):
   $$\text{OutputCount}(tx) = \text{VarInt}(|tx.\text{outputs}|)$$

5. **Output Serialization** (for each output $out \in tx.\text{outputs}$):
   - Value (8 bytes, little-endian): $\text{LE64}(out.\text{value})$
   - Script length (varint): $result$
   - Script bytes: $out.\text{scriptPubkey}$

6. **Locktime** (4 bytes, little-endian):
   $$\text{Locktime}(tx) = \text{LE32}(tx.\text{lockTime})$$

7. **Input Index** (4 bytes, little-endian):
   $$i = \text{LE32}(i)$$

**Mathematical Properties**:

**Theorem 5.4.6.1** (CTV Determinism): Template hash is deterministic:

$$\forall tx \in \mathcal{TX}, i \in \mathbb{N} : \text{TemplateHash}(tx, i) \text{ is unique and deterministic}$$

*Proof*: By construction, $\text{TemplateHash}$ uses SHA256, which is a deterministic cryptographic hash function. Given the same transaction structure and input index, the template preimage is identical, producing the same hash.

**Theorem 5.4.6.2** (CTV Uniqueness): Different transactions produce different template hashes with overwhelming probability:

$$\forall tx_1, tx_2 \in \mathcal{TX}, tx_1 \neq tx_2 : P(\text{TemplateHash}(tx_1, i) = \text{TemplateHash}(tx_2, i)) \approx 2^{-256}$$

*Proof*: SHA256 is a cryptographic hash function with collision resistance. The probability of two different transactions producing the same template hash is approximately $2^{-256}$, which is negligible.

**Theorem 5.4.6.3** (CTV Input-Specific): Template hash depends on input index:

$$\forall tx \in \mathcal{TX}, i_1, i_2 \in \mathbb{N}, i_1 \neq i_2 : \text{TemplateHash}(tx, i_1) \neq \text{TemplateHash}(tx, i_2)$$

*Proof*: The input index $i$ is included in the template preimage. Since $i_1 \neq i_2$, the preimages differ, and by the collision resistance of SHA256, the hashes must differ.

**Theorem 5.4.6.4** (CTV ScriptSig Independence): Template hash does not depend on scriptSig:

$$\forall tx_1, tx_2 \in \mathcal{TX}, i \in \mathbb{N} : (\text{Structure}(tx_1) = \text{Structure}(tx_2) \land tx_1.\text{inputs}[i].\text{scriptSig} \neq tx_2.\text{inputs}[i].\text{scriptSig}) \implies \text{TemplateHash}(tx_1, i) = \text{TemplateHash}(tx_2, i)$$

Where $\text{Structure}(tx)$ includes all fields except scriptSig.

*Proof*: By construction, scriptSig is not included in the template preimage. Therefore, changes to scriptSig do not affect the template hash, allowing the same template to be satisfied by different scriptSigs.

**Remark (Commitment Separation).** Theorem 5.4.6.4 establishes that the CTV
template hash does not depend on scriptSig. This separates two concerns that
legacy sighash conflates. The template hash answers: what does this transaction do?
(which outputs it creates, which inputs it references, in what order, with what
locktime and sequence values). The witness and scriptSig answer: who is authorized
to do it? In legacy sighash (§5.1.1), both questions are mixed into one preimage
via scriptCode and FindAndDelete. CTV encodes them in two distinct commitments
computed independently, making authorization separable from structure.

**Opcode Behavior**:

OP_CHECKTEMPLATEVERIFY (opcode 0xb3, OP_NOP4):
- **Stack Input**: $[h]$ where $h \in \mathbb{H}$ is a 32-byte template hash
- **Stack Output**: Nothing (opcode fails if template doesn't match)
- **Validation**: $\text{BIP119Check}(tx, i, h) = \text{valid}$
- **Soft Fork**: Uses OP_NOP4 (0xb3) as upgrade path

**Use Cases**:

1. **Congestion Control**: Transaction batching with predefined templates
2. **Vault Contracts**: Time-locked withdrawals with specific output structures
3. **Payment Channels**: State updates with committed transaction structures
4. **Smart Contracts**: Covenants and state machines with transaction templates

**Activation heights (Bitcoin chain consensus)**:

- **Mainnet**: Not consensus-active. BIP119 has **no** deployed soft fork on the canonical Bitcoin mainnet chain (through the documented chain tip); on chain, opcode **0xb3** remains **OP_NOP4** for consensus purposes. This section specifies the rules **if and when** a deployment activates them; BLVM may implement them behind a feature flag for testing.
- **Public test networks** (default `testnet` / `testnet4` parameters): Same as mainnet under default parameters (no consensus activation unless a future network explicitly deploys BIP119).
- **Regtest**: Height **0** when the local node enables the proposal for development (implementation-defined feature gate).

**Formula** (**F_CtvTestnet4Inactive**):
$$(height >= 0) == result$$

`result` is the inactive bit. It is true for every non-negative height, so on testnet4 the opcode stays `OP_NOP4`.

> Lock. `_verify_f_ctv_testnet4_inactive`.

**Implementation Notes (Experimental Tier 4 Draft):**

- **Experimental preimage warning**: This section is a Tier 4 experimental BLVM draft and is not consensus-active on mainnet. $\text{TemplateHash}(tx, i)$ below is the double SHA256 of the $\text{TemplatePreimage}$ defined above. That preimage is what $\text{BIP119Check}$ compares.
- The published BIP119 $\text{DefaultCheckTemplateVerifyHash}$ is a different byte string: one SHA256 of version, locktime, a scriptSig hash only when any scriptSig is non-empty, a 4-byte input count, a sequences hash, a 4-byte output count, an outputs hash, and the input index. $\text{BIP119Check}$ does not use that byte string.
- Input index must be within bounds: $0 \leq i < |tx.\text{inputs}|$
- Transaction must have at least one input and one output
- Template hash is 32 bytes (SHA256 output)
- Opcode requires full transaction context (cannot be used in basic script execution)

---

#### 5.4.7 BIP65: OP_CHECKLOCKTIMEVERIFY (CLTV)

**BIP65Check**: $\mathcal{TX} \times \mathbb{N} \times \mathbb{N} \times \mathbb{H} \rightarrow \{\text{valid}, \text{invalid}\}$

**Properties**:
- Boolean result: $result \in \{\text{true}, \text{false}\}$
- Type consistency: $\text{BIP65Check}(tx, i, lt, h) = \text{valid} \implies \text{LocktimeType}(tx.\text{lockTime}) = \text{LocktimeType}(lt)$ (types must match)
- Locktime ordering (BIP65): $\text{BIP65Check}(tx, i, lt, h) = \text{valid} \implies tx.\text{lockTime} \geq lt$ (transaction locktime must be **≥** stack locktime; stack value greater than `tx.lockTime` fails)
- Zero locktime: $(tx.\text{lockTime}, lt) = (0, 0)$ with matching types **may** be valid when the spending input's sequence is not `0xffffffff` (mainnet block 659901); BIP65 does **not** unconditionally reject `tx.lockTime = 0`
- Two-argument form: $\text{LocktimeType}(a) = \text{LocktimeType}(b) \land a \geq b \implies \text{valid}$ for the locktime clause alone
- Two-argument result: the locktime clause is $((tx_locktime < 500000000) == (stack_locktime < 500000000) && tx_locktime >= stack_locktime)$. The check is also invalid when input $i$'s sequence is `0xffffffff`

For transaction $tx$, input index $i$, locktime value $lt$, and block header $h$:

$$\text{BIP65Check}(tx, i, lt, h) = \begin{cases}
\text{invalid} & \text{if } tx.\text{inputs}[i].\text{sequence} = \text{0xffffffff} \\
\text{invalid} & \text{if } \text{LocktimeType}(tx.\text{lockTime}) \neq \text{LocktimeType}(lt) \\
\text{invalid} & \text{if } tx.\text{lockTime} < lt \\
\text{valid} & \text{otherwise}
\end{cases}$$

Where $\text{LocktimeType}(x) = \begin{cases} \text{BlockHeight} & x < 5\times10^8 \\ \text{Timestamp} & \text{otherwise} \end{cases}$.

**OP_CHECKLOCKTIMEVERIFY (opcode 0xb1)**:
- **Stack Input**: $[lt]$ where $lt$ is a locktime value (encoded as minimal byte string)
- **Stack Output**: The operand stays.
- **Validation**: $\text{BIP65Check}(tx, i, \text{DecodeLocktime}(lt), h) = \text{valid}$

**Locktime Type Determination**: 

$$\text{LocktimeType}(lt) = \begin{cases}
\text{BlockHeight} & \text{if } lt < 500000000 \\
\text{Timestamp} & \text{otherwise}
\end{cases}$$

**Locktime Encoding/Decoding**: Locktime values are encoded as minimal little-endian byte strings (max 5 bytes) on the script stack.

**Theorem 5.4.7.1** (Locktime Encoding Round-Trip): Locktime encoding and decoding are inverse operations:

$$\forall lt \in \mathbb{N}_{32}: \text{DecodeLocktime}(\text{EncodeLocktime}(lt)) = lt$$

*Proof*: By construction, the encoding uses minimal little-endian representation and decoding reconstructs the value from the byte string. Byte-string encode/decode is not a Z3 arithmetic obligation.

**Theorem 5.4.7.2** (Locktime Type Determination Correctness): Locktime type determination is correct:

$$\forall lt \in \mathbb{N}_{32}: \text{LocktimeType}(lt) = \begin{cases}
\text{BlockHeight} & \text{if } lt < 500000000 \\
\text{Timestamp} & \text{otherwise}
\end{cases}$$

*Proof*: The threshold $500000000$ separates block heights from timestamps. This is proven by blvm-spec-lock formal verification of **F_LocktimeTypeIsHeight** and **F_LocktimeTypeIsTimestamp**.

> Lock. `_verify_f_locktime_type_is_height`, `_verify_f_locktime_type_is_timestamp`.

**Theorem 5.4.7.3** (CLTV Type Matching Requirement): CLTV requires matching locktime types:

$$\forall tx \in \mathcal{TX}, lt \in \mathbb{N}_{32}: \text{BIP65Check}(tx, i, lt, h) = \text{valid} \implies \text{LocktimeType}(tx.\text{lockTime}) = \text{LocktimeType}(lt)$$

*Proof*: If the types do not match, $\text{BIP65Check}$ returns $\text{invalid}$. This is proven by blvm-spec-lock formal verification of **F_BIP65RejectsTypeMismatch** and **F_BIP65RejectsTypeMismatchReverse**.

**Theorem 5.4.7.4** (CLTV locktime ordering): Valid CLTV requires transaction locktime at least the stack value.

$$\forall tx \in \mathcal{TX}, lt \in \mathbb{N}_{32}: \text{BIP65Check}(tx, i, lt, h) = \text{valid} \implies tx.\text{lockTime} \geq lt$$

*Proof*: Matches BIP65: the script fails when the stack locktime exceeds `tx.lockTime`.

**Formula** (**F_BIP65Passes**):
$$result == true$$

When both locktimes are block heights ($tx\_locktime < 500{,}000{,}000$ and $stack\_locktime < 500{,}000{,}000$), so their types match, and transaction locktime meets the script minimum ($tx\_locktime \geq stack\_locktime$), CLTV validation passes. $(tx\_locktime, stack\_locktime) = (0, 0)$ with matching types is valid on mainnet (block 659901).

**Formula** (**F_BIP65PassesTimestamp**):
$$result == true$$

Symmetric to F_BIP65Passes for the timestamp domain: when transaction locktime is a timestamp ($tx\_locktime \geq 500{,}000{,}000$), stack locktime is also a timestamp ($stack\_locktime \geq 500{,}000{,}000$), and $tx\_locktime \geq stack\_locktime$ — CLTV validation passes. Both locktimes share the same type, satisfying the type-match guard; the value comparison passes by the `requires`.

**Formula** (**F_BIP65PassesZeroZero**):
$$result == true$$

$(tx\_locktime, stack\_locktime) = (0, 0)$: types match (both height) and
$0 \geq 0$. BIP65Check passes. Mainnet block 659901. There is no `tx.lockTime != 0` guard.

> Lock. `_verify_f_bip65_passes_zero_zero`.

**Formula** (**F_BIP65RejectsTypeMismatch**):
$$result == false$$

When the transaction uses a block-height-type locktime ($tx\_locktime < 500{,}000{,}000$) but the script requires a timestamp-type locktime ($stack\_locktime \geq 500{,}000{,}000$), the type-match guard `tx_is_height == sk_is_height` is `true == false = false` and CLTV validation rejects. Proves the cross-type incompatibility invariant.

**Formula** (**F_BIP65RejectsTypeMismatchReverse**):
$$result == false$$

When the transaction uses a timestamp-type locktime ($tx\_locktime \geq 500{,}000{,}000$) but the script requires a block-height-type locktime ($stack\_locktime < 500{,}000{,}000$), the type-match guard fails and CLTV validation rejects. Symmetric to F_BIP65RejectsTypeMismatch.

**Formula** (**F_BIP65RejectsValueTooLow**):
$$result == false$$

When both locktimes are block heights ($tx\_locktime < 500{,}000{,}000$ and $stack\_locktime < 500{,}000{,}000$) but the transaction locktime does not meet the script minimum ($tx\_locktime < stack\_locktime$), CLTV validation rejects. The value-comparison term `tx_locktime >= stack_locktime` is false under this precondition.

**Formula** (**F_BIP65RejectsTimestampValueTooLow**):
$$result == false$$

When both locktimes are timestamps ($tx\_locktime \geq 500{,}000{,}000$ and $stack\_locktime \geq 500{,}000{,}000$) but the transaction locktime does not meet the script minimum ($tx\_locktime < stack\_locktime$), CLTV validation rejects. Symmetric to F_BIP65RejectsValueTooLow in the timestamp domain. Together all rejection and acceptance cases form a complete case analysis of BIP65 correctness.

CLTV and CSV read the stack element as a script number of at most 5 bytes. The high bit of the last byte is the sign. A negative value fails the opcode. Negative zero (the sign bit set and every magnitude bit clear, including the single byte `0x80`) is 0. A non-negative CLTV value above $2^{32}-1$ fails the comparison. CSV, after rejecting a negative value, uses the low 32 bits.

**Formula** (**F_DecodeLocktimeNegativeZero**):
$$result == 0$$

A one-byte stack element `0x80` is negative zero and decodes to 0.

> Lock. `_verify_f_decode_locktime_negative_zero`.

**Formula** (**F_DecodeLocktimeNegativeOne**):
$$result == -1$$

A one-byte stack element `0x81` has its sign bit set and magnitude 1, so it decodes to $-1$.

> Lock. `_verify_f_decode_locktime_negative_one`.

**Formula** (**F_CltvRejectsNegative**):
$$result == false$$

A negative script number fails CLTV before the transaction locktime is compared.

> Lock. `_verify_f_cltv_rejects_negative`.

**Formula** (**F_CltvRejectsAboveU32**):
$$result == false$$

A non-negative script number greater than $2^{32}-1$ cannot satisfy CLTV.

> Lock. `_verify_f_cltv_rejects_above_u32`.

---

#### 5.4.8 BIP348: OP_CHECKSIGFROMSTACK (CSFS)

**BIP348Check**: $\mathbb{S} \times \mathbb{S} \times \mathbb{S} \times \mathbb{N} \rightarrow \{\text{valid}, \text{invalid}\}$

**Properties**:
- Boolean result: $result \in \{\text{true}, \text{false}\}$

**Note**: Tapscript-only. Zero pubkey → invalid. Empty sig → valid (pushes empty). Unknown pubkey type ($|pk| \neq 32 \land |pk| > 0$) → valid. Valid Schnorr sig → valid and push `[0x01]`. Invalid Schnorr sig → invalid.

For message $msg \in \mathbb{S}$, public key $pk \in \mathbb{S}$, signature $sig \in \mathbb{S}$, and block height $h$:

$$\text{BIP348Check}(msg, pk, sig, h) = \begin{cases}
\text{invalid} & \text{if } |pk| = 0 \\
\text{invalid} & \text{if } \text{SigVersion} \neq \text{Tapscript} \\
\text{valid} & \text{if } |sig| = 0 \text{ (push empty vector)} \\
\text{valid} & \text{if } |pk| = 32 \land \text{VerifySchnorr}(msg, pk, sig) = \text{true} \text{ (push [0x01])} \\
\text{invalid} & \text{if } |pk| = 32 \land \text{VerifySchnorr}(msg, pk, sig) = \text{false} \\
\text{valid} & \text{if } |pk| \neq 32 \land |pk| > 0 \text{ (unknown type, succeeds)}
\end{cases}$$

**BIP 340 Schnorr Signature Verification**:

$$\text{VerifySchnorr}(msg, pk, sig) = \begin{cases}
\text{true} & \text{if } |pk| = 32 \land |sig| = 64 \land \text{SchnorrVerify}(\text{SHA256}(msg), pk, sig) = \text{true} \\
\text{false} & \text{otherwise}
\end{cases}$$

Where:
- $pk$ is a 32-byte x-only public key
- $sig$ is a 64-byte signature
- $\text{SchnorrVerify}$ takes $\text{SHA256}(msg)$, that key, and that signature

**Stack Operation**:

OP_CHECKSIGFROMSTACK (opcode 0xcc, replaces OP_SUCCESS204):
- **Stack Input**: $[pk, msg, sig]$ where:
  - $pk \in \mathbb{S}$ is the public key (top of stack)
  - $msg \in \mathbb{S}$ is the message (second from top)
  - $sig \in \mathbb{S}$ is the signature (third from top)
- **Stack Output**: 
  - Empty vector $\emptyset$ if $|sig| = 0$
  - $[0x01]$ (single byte) if signature is valid
  - Script fails if signature is invalid
- **Validation**: $\text{BIP348Check}(msg, pk, sig, h) = \text{valid}$
- **Context**: Tapscript only (leaf version 0xc0)
- **Sigops**: opcode $0xcc$ is not in $\text{CountTapscriptSigOps}$ ([§11.2.8](#1128-tapscript-opcodes-and-sigop-counting-bip-342)), and this opcode does not subtract from the tapscript validation budget

**Mathematical Properties**:

**Theorem 5.4.8.1** (CSFS Tapscript Restriction): CSFS is only available in Tapscript:

$$\forall msg, pk, sig \in \mathbb{S}, h \in \mathbb{N}: \text{BIP348Check}(msg, pk, sig, h) = \text{valid} \implies \text{SigVersion} = \text{Tapscript}$$

*Proof*: By construction, CSFS opcode handler checks that $\text{SigVersion} = \text{Tapscript}$ before processing. This ensures CSFS is only used in the Tapscript execution context, maintaining security boundaries.

**Theorem 5.4.8.2** (CSFS Zero Pubkey Rejection): Zero-length pubkeys always fail:

$$\forall msg, sig \in \mathbb{S}, h \in \mathbb{N}: |pk| = 0 \implies \text{BIP348Check}(msg, pk, sig, h) = \text{invalid}$$

*Proof*: By construction, if $|pk| = 0$, the check immediately returns $\text{invalid}$ regardless of message or signature. This prevents degenerate cases and ensures proper key validation.

**Theorem 5.4.8.3** (CSFS Empty Signature Handling): Empty signatures push empty vector and continue:

$$\forall msg, pk \in \mathbb{S}, h \in \mathbb{N}: |sig| = 0 \implies \text{BIP348Check}(msg, pk, sig, h) = \text{valid} \land \text{StackPush}(\emptyset)$$

*Proof*: By construction, if $|sig| = 0$, the check returns $\text{valid}$ and pushes an empty vector to the stack. This matches OP_CHECKSIG behavior and allows scripts to handle optional signatures.

**Theorem 5.4.8.4** (CSFS BIP 340 Verification): CSFS uses BIP 340 Schnorr signature verification:

$$\forall msg, pk, sig \in \mathbb{S}, h \in \mathbb{N}: \text{BIP348Check}(msg, pk, sig, h) = \text{valid} \land |pk| = 32 \land |sig| = 64 \implies \text{VerifySchnorr}(msg, pk, sig) = \text{true}$$

*Proof*: From the definition of $\text{BIP348Check}$, a 32-byte public key and a 64-byte signature are valid only when $\text{VerifySchnorr}(msg, pk, sig)$ is true. $\text{VerifySchnorr}$ requires those lengths and $\text{SchnorrVerify}(\text{SHA256}(msg), pk, sig)$.

**Theorem 5.4.8.5** (CSFS Unknown Pubkey Type): Unknown pubkey types (non-32-byte) succeed:

$$\forall msg, sig \in \mathbb{S}, pk \in \mathbb{S}, h \in \mathbb{N}: |pk| \neq 32 \land |pk| > 0 \implies \text{BIP348Check}(msg, pk, sig, h) = \text{valid}$$

*Proof*: By construction, if $|pk| \neq 32$ and $|pk| > 0$, the check returns $\text{valid}$ without verification. This allows future extensions while maintaining backward compatibility.

**Formula** (**F_CSFSZeroPubkeyInvalid**):
$$result == false$$

When the public key has zero length ($|pk| = 0$), CSFS always returns invalid. The zero-pubkey check fires before any signature check.

**Formula** (**F_CSFSUnknownPubkeyValid**):
$$result == true$$

When the public key length is neither 0 nor 32 ($|pk| > 0 \land |pk| \neq 32$), $\text{BIP348Check}$ returns valid and does not verify a signature.

**Formula** (**F_CSFSEmptySigValid**):
$$result == true$$

When the signature is empty ($|sig| = 0$) and the pubkey is non-zero ($|pk| > 0$), CSFS always returns valid and pushes an empty vector. This matches OP_CHECKSIG behavior for scripts with optional signatures.

**Use Cases**:

1. **UTXO Amount Introspection**: Verify signatures on UTXO amounts to enable CTV with amount verification
2. **Covenant Proofs**: Verify signatures on transaction data to prove covenant compliance
3. **Cross-Input Verification**: Verify signatures across different transaction inputs
4. **Arbitrary Message Signing**: Verify signatures on any data, not just transaction hashes

**Activation heights (Bitcoin chain consensus)**:

- **Mainnet**: Not consensus-active. BIP348 has **no** deployed soft fork on the canonical Bitcoin mainnet chain (through the documented chain tip); **OP_SUCCESS204** remains unconsumed for standard consensus on chain. This section specifies the rules **if and when** a deployment activates them; BLVM may implement them behind a feature flag for testing.
- **Public test networks** (default `testnet` / `testnet4` parameters): Same as mainnet under default parameters (no consensus activation unless a future network explicitly deploys BIP348).
- **Regtest**: Height **0** when the local node enables the proposal for development (implementation-defined feature gate).

**Formula** (**F_CsfsTestnet4Inactive**):
$$(height >= 0) == result$$

`result` is the inactive bit. It is true for every non-negative height, so on testnet4 the opcode stays inactive.

> Lock. `_verify_f_csfs_testnet4_inactive`.

**Implementation Notes**:

- CSFS is only available in Tapscript (leaf version 0xc0)
- The message is hashed with SHA256. Verification uses that 32-byte digest, a 32-byte x-only key, and a 64-byte signature
- Only a 32-byte public key is verified
- An empty signature pushes an empty vector and continues
- A valid signature pushes $[0x01]$ (one byte, not the number 1)
- An invalid signature fails the script
- A public key whose length is neither 0 nor 32 succeeds without verification
- Opcode $0xcc$ is not in $\text{CountTapscriptSigOps}$ ([§11.2.8](#1128-tapscript-opcodes-and-sigop-counting-bip-342)) and does not subtract from the tapscript validation budget

**Relationship to CTV**:

CSFS complements CTV by enabling UTXO amount introspection. CTV commits to transaction structure but cannot verify UTXO amounts. CSFS allows scripts to verify signatures on arbitrary data, including UTXO amounts, enabling complete covenant functionality.

---

**Corollary 5.4.1** (BIP Activation Consistency): All BIP validation rules are enforced consistently across the network after their respective activation heights, ensuring consensus compatibility.

*Proof*: Each BIP validation rule $P$ has an activation height $H_P$ such that for all blocks $b$ at height $h \geq H_P$, $P(b) = \text{valid}$ is required. Since all nodes enforce the same activation heights, consensus is maintained.

---

#### 5.4.9 BIP54: Consensus Cleanup

BIP54 bundles several consensus fixes (timewarp mitigation, per-tx sigop limit, 64-byte tx invalidity, coinbase nLockTime/nSequence). All are gated by a single activation height $H_{54}$.

**BIP54TimewarpCheck**: $\mathcal{H} \times \mathbb{N} \times \mathbb{N} \times \mathbb{N} \times \text{Network} \rightarrow \{\text{valid}, \text{invalid}\}$

At difficulty period boundaries, block timestamps are constrained to prevent timewarp attacks:
- Last block of period ($height \bmod 2016 = 2015$): $T_N \geq T_{N-2015}$ (current block timestamp must be $\geq$ first block of period).
- First block of period ($height \bmod 2016 = 0$): $T_N \geq T_{N-1} - 7200$ (2-hour grace).

Where $T_N$ is the block header timestamp at height $N$; $T_{N-1}$, $T_{N-2015}$ are timestamps of the previous block and the first block of the previous period. If BIP54 is active and $height \bmod 2016 \in \{0, 2015\}$, the caller must supply boundary timestamps and the check is applied; otherwise the check is skipped.

**Note (BIP54 vs retarget interval count).** BIP54TimewarpCheck prevents miners
from setting the last block of a difficulty period earlier than the first block
of that period (and applies a 2-hour grace on the first block of the next
period). That is independent of the forward timing bias in Theorem 7.1.4, which
arises from measuring 2,015 intervals across a 2,016-block window and is present
regardless of timestamp manipulation. BIP54 addresses intentional backward
manipulation; Theorem 7.1.4 describes an unintentional forward drift in the
retarget formula. BIP94 (testnet4, $\text{MAX\_TIMEWARP} = 600$ on the first
block of a period) is a different rule; see §7.1.

**BIP54CoinbaseCheck**: $\mathcal{TX} \times \mathbb{N} \rightarrow \{\text{valid}, \text{invalid}\}$

After BIP54 activation, the coinbase transaction must have $\text{lockTime} = height - 1$ and the first input's $\text{sequence} \neq 0xffffffff$.

**BIP54 64-byte tx**: Any transaction whose witness-stripped serialized size equals 64 bytes is invalid (Merkle tree ambiguity).

**CheckBip54TxStrippedSize**: $\mathcal{TX} \rightarrow \{\text{true}, \text{false}\}$ — valid iff $|SerializeNoWitness(tx)| \neq 64$.

**BIP54 per-tx sigop limit**: For each non-coinbase transaction, count signature operations in each input's scriptSig, the spent output's scriptPubKey, and any P2SH redeemScript, with accurate CHECKMULTISIG counting. Witness sigops are not counted. The total must be $\leq 2500$.

**CheckBip54SigOpLimit**: per-tx sigop cap when BIP54 active (implementation: `check_bip54_sigop_limit`).

**ActivationHeightFromVersionBits**: $[\mathcal{H}] \times \text{Deployment} \times \mathbb{N} \times \mathbb{N} \rightarrow \mathbb{N} \cup \{\bot\}$ — BIP9 lock-in scan for activation height discovery.

**Activation**: Network-specific (e.g. regtest: 0; mainnet/testnet: configurable or $u64::\text{MAX}$ until set).

**Bip9Deployment for BIP54**: BIP54 does not assign a version bit, start time, or timeout. Until a deployment is published, mainnet activation stays unset. A local test default is not a consensus parameter.

**Formula** (**F_BIP54ActivationThreshold**):
$$result == \text{true}$$

Under precondition $height \geq threshold$: `IsBip54ActiveAt` returns `true`. Proven in `spec_witnesses` with `#[requires(height >= threshold)]` and `#[ensures(result == true)]`.

**IsBip54ActiveAt**: $\mathbb{N} \times \text{Network} \times \mathbb{N}^? \rightarrow \{\text{true}, \text{false}\}$

Returns `true` iff block at `height` is at or past the BIP54 activation threshold, taking an optional caller-supplied override (e.g. from version-bits signalling) over the per-network constant.

**Properties**:
- Boolean result: $result \in \{\text{true}, \text{false}\}$

**Note**: Monotone: $h_1 \leq h_2 \implies \text{IsBip54ActiveAt}(h_1, n, ovr) = \text{true} \implies \text{IsBip54ActiveAt}(h_2, n, ovr) = \text{true}$. Activation at threshold with override: $\text{IsBip54ActiveAt}(height, n, \text{Some}(a)) = \text{true} \iff height \geq a$.

**IsBip54Active**: $\mathbb{N} \times \text{Network} \rightarrow \{\text{true}, \text{false}\}$

Convenience wrapper over `IsBip54ActiveAt` with no override (uses per-network constant).

**Properties**:
- Boolean result: $result \in \{\text{true}, \text{false}\}$

**Note**: Equivalent to $\text{IsBip54ActiveAt}(height, n, \text{None})$; the override parameter defaults to `None`.

**CheckBip54Coinbase**: $\mathcal{TX} \times \mathbb{N} \rightarrow \{\text{true}, \text{false}\}$

After BIP54 activation, the coinbase transaction must satisfy both the nLockTime and nSequence constraints.

**Properties**:
- Boolean result: $result \in \{\text{true}, \text{false}\}$

**Note**: LockTime necessary: $result = \text{true} \implies coinbase.\text{lockTime} = height - 1$. Sequence necessary: $result = \text{true} \implies coinbase.\text{inputs}[0].\text{sequence} \neq 0\text{xffffffff}$. Non-empty inputs: $result = \text{true} \implies |coinbase.\text{inputs}| > 0$.

**Formula** (**F_Bip54CoinbaseLocktime**):
$$result == height - 1$$

The coinbase lock time is the previous height.

> Lock. `_verify_f_bip54_coinbase_locktime`.

**Formula** (**F_Bip54CoinbaseSequence**):
$$(sequence != 4294967295) == result$$

The coinbase sequence is not `0xffffffff`.

> Lock. `_verify_f_bip54_coinbase_sequence`.

---

### 5.5 Sequence Locks (BIP68)

Sequence locks enforce relative locktime constraints using transaction input sequence numbers. Unlike absolute locktime (nLockTime), sequence locks are relative to when the input was confirmed. An input whose prevout is not in the view fails before that transaction's outputs are recorded.

**Sequence Number Encoding**: $nSequence \in \mathbb{N}_{32}$ (32-bit unsigned integer)

The sequence number encodes:
- **Bit 31** (0x80000000): Disable flag - if set, sequence is not treated as relative locktime
- **Bit 22** (0x00400000): Type flag - if set, locktime is time-based; otherwise block-based
- **Bits 0-15** (0x0000ffff): Locktime value

**ExtractSequenceLocktimeValue**: $\mathbb{N}_{32} \rightarrow \mathbb{N}_{16}$

**Properties**:
- Mask result: $\text{result} = (seq \land \text{0x0000FFFF})$
- Value extraction: $result = seq \land 0x0000ffff$ (bits 0-15)
- Value range: $0 \leq \text{ExtractSequenceLocktimeValue}(seq) \leq 65535$ for all $seq \in \mathbb{N}_{32}$
- Bit masking: $result$ extracts lower 16 bits

$$\text{ExtractSequenceLocktimeValue}(seq) = seq \land 0x0000ffff$$

**ExtractSequenceTypeFlag**: $\mathbb{N}_{32} \rightarrow \{\text{true}, \text{false}\}$

**Properties**:
- Bitflag check: $\text{result} = ((seq \land \text{0x00400000}) \neq 0)$
- Type flag extraction: $result = \text{true} \iff (seq \land 0x00400000) \neq 0$
- Bit 22: $result$ extracts bit 22 (type flag)

$$\text{ExtractSequenceTypeFlag}(seq) = (seq \land 0x00400000) \neq 0$$

**IsSequenceDisabled**: $\mathbb{N}_{32} \rightarrow \{\text{true}, \text{false}\}$

**Properties**:
- Bitflag check: $\text{result} = ((seq \land \text{0x80000000}) \neq 0)$
- Disabled flag extraction: $result = \text{true} \iff (seq \land 0x80000000) \neq 0$
- Bit 31: $result$ extracts bit 31 (disable flag)

$$\text{IsSequenceDisabled}(seq) = (seq \land 0x80000000) \neq 0$$

**Formula** (**F_SequenceLockTimeMask**):
$$result <= 65535$$

Extraction is bounded to the lower 16 bits: $0 \leq \text{result} \leq 65535$ for all $seq \in \mathbb{N}_{32}$. The exact definition is $\text{result} = seq \mathbin{\&} \text{0x0000FFFF}$.

**Formula** (**F_SequenceTypeTimeWhenBit22Set**):
$$result == true$$

When bit 22 of the sequence number is set ($(seq \mathbin{\&} \text{0x00400000}) \neq 0$), ExtractSequenceTypeFlag returns true (time-based relative locktime). The body evaluates to the same bitwise expression, which is nonzero under the precondition.

**Formula** (**F_SequenceTypeHeightWhenBit22Clear**):
$$result == false$$

When bit 22 of the sequence number is clear ($(seq \mathbin{\&} \text{0x00400000}) = 0$), ExtractSequenceTypeFlag returns false (block-height relative locktime). The body evaluates to the same bitwise expression, which is zero under the precondition.

**Formula** (**F_SequenceDisabledWhenBit31Set**):
$$result == true$$

When bit 31 of the sequence number is set ($(seq \mathbin{\&} \text{0x80000000}) \neq 0$), IsSequenceDisabled returns true (relative locktime disabled). The body evaluates to the same bitwise expression, which is nonzero under the precondition.

**Formula** (**F_SequenceEnabledWhenBit31Clear**):
$$result == false$$

When bit 31 of the sequence number is clear ($(seq \mathbin{\&} \text{0x80000000}) = 0$), IsSequenceDisabled returns false (relative locktime enabled). The body evaluates to the same bitwise expression, which is zero under the precondition.

**Formula** (**F_EvalSeqLocksDisabled**):
$$result == true$$

When both minimum height and minimum time are $-1$ (no constraints active), EvaluateSequenceLocks always returns true. This is the base case: $-1 < 0$ satisfies both guard conditions trivially.

**Formula** (**F_EvalSeqLocksHeightNotMet**):
$$result = 0$$

When a minimum block height constraint is active ($\text{min\_height} \geq 0$) and the current block height does not exceed it ($\text{block\_height} \leq \text{min\_height}$), EvaluateSequenceLocks returns false (locks not satisfied). The height guard `block_height > min_height` is false, short-circuiting the conjunction to false.

**Formula** (**F_EvalSeqLocksHeightMet**):
$$result == true$$

When a minimum block height constraint is active ($\text{min\_height} \geq 0$) and the block height strictly exceeds it ($\text{block\_height} > \text{min\_height}$), and there is no time constraint ($\text{min\_time} < 0$), EvaluateSequenceLocks returns true (height locks satisfied).

**Formula** (**F_EvalSeqLocksTimeNotMet**):
$$result = 0$$

When a minimum timestamp constraint is active ($\text{min\_time} \geq 0$) and the median time of the blocks before the block being judged does not exceed it ($\text{time} \leq \text{min\_time}$), EvaluateSequenceLocks returns false (time locks not satisfied). The time guard `time > min_time` is false, short-circuiting the conjunction to false. Symmetric to F_EvalSeqLocksHeightNotMet. The parameter $\text{time}$ is that median.

**Formula** (**F_EvalSeqLocksTimeMet**):
$$result == true$$

When a minimum timestamp constraint is active ($\text{min\_time} \geq 0$) and the median time of the blocks before the block being judged strictly exceeds it ($\text{time} > \text{min\_time}$), and there is no height constraint ($\text{min\_height} < 0$), EvaluateSequenceLocks returns true (time locks satisfied). Symmetric to F_EvalSeqLocksHeightMet. The parameter $\text{time}$ is that median.

**Formula** (**F_EvalSeqLocksBothMet**):
$$result == true$$

When both a height constraint and a timestamp constraint are active and both are satisfied ($\text{block\_height} > \text{min\_height}$ and $\text{time} > \text{min\_time}$, with $min\_height \geq 0$ and $min\_time \geq 0$), EvaluateSequenceLocks returns true. Both guard clauses evaluate to true, so their conjunction holds.

**Formula** (**F_SequenceTimeEncoding**):
$$result \leq 33553920$$

The time-based sequence locktime value (in seconds) is bounded by $65535 \times 512 = 33{,}553{,}920$ seconds. Under $0 \leq value \leq 65535$ (from the 16-bit mask), $result = value \times 512 \leq 33{,}553{,}920$.

**Formula** (**F_SequenceLockHeightAdd**):
$$result \geq -1$$

Height-based BIP68 lock: $required = ph + lock - 1$ with $ph \geq 0$ and
$0 \leq lock \leq 65535$ (**F_SequenceLockTimeMask**). The $-1$ is last-invalid
semantics.

> Lock. `_verify_f_sequence_lock_height_add`.

**GetMedianTimePast**: $[\mathcal{H}] \rightarrow \mathbb{N}$

**Properties**:
- Codomain: $result \geq 0$

For block headers $headers \in [\mathcal{H}]$:

$$\text{GetMedianTimePast}(headers) = \begin{cases}
0 & \text{if } |headers| = 0 \\
\text{median}(\{h.\text{timestamp} : h \in headers[\max(0, |headers| - 11):]\}) & \text{otherwise}
\end{cases}$$

Let $T$ be those timestamps sorted in non-decreasing order. Then
$\text{median}(T) = T[\lfloor |T|/2 \rfloor]$ (0-based), for both odd and even
$|T|$. This is the upper middle element when $|T|$ is even — not the mean of
the two central values. With 11 headers the window is always odd; the even
case occurs only when fewer than 11 headers are available.

**Formula** (**F_MtpIndex**):
$$result == t1$$

Even $|T| = 2$, already sorted $t_0 \leq t_1$: the upper middle is $T[1] = t_1$,
not $(t_0 + t_1)/2$.

> Lock. `_verify_f_mtp_index` under `requires(t0 <= t1)`.

**Formula** (**F_MtpIndexN4**):
$$result == t2$$

Even $|T| = 4$, already sorted $t_0 \leq t_1 \leq t_2 \leq t_3$: the upper
middle is $T[2] = t_2$, not the mean of the two central values.

> Lock. `_verify_f_mtp_index_n4`.

**Formula** (**F_MtpIndexN11**):
$$result == t5$$

The BIP113 window: $|T| = 11$, already sorted. $\lfloor 11/2 \rfloor = 5$,
so the median is $T[5] = t_5$.
Even $n$ is only for a short chain; after 11 headers this is the live case.

> Lock. `_verify_f_mtp_index_n11`.

$\text{GetMedianTimePast}$ is the median defined above: the middle timestamp of at most the last 11 headers, and 0 when the header list is empty.

**CalculateSequenceLocks**: $\mathcal{TX} \times \mathbb{N} \times [\mathbb{N}] \times [\mathcal{H}]^? \rightarrow (\mathbb{Z}, \mathbb{Z})$

**Properties**:
- Heights match inputs: $result = (min\_h, min\_t) \implies |ph| = |tx.inputs|$ (heights must match input count)
- Lock calculation: $result$ calculates minimum height and time locks from sequence numbers
- Negative locks: $result = (min\_h, min\_t) \implies min\_h \geq -1 \land min\_t \geq -1$ (locks can be -1 if disabled)

For transaction $tx$, flags $f$, previous heights $ph \in [\mathbb{N}]$, and recent headers $rh \in [\mathcal{H}]^?$:

$$\text{CalculateSequenceLocks}(tx, f, ph, rh) = (\text{min\_height}, \text{min\_time})$$

Where:
- BIP68 is only enforced if the low 32 bits of $tx.\text{version}$, read as an unsigned integer, are at least 2 and $(f \land 0x01) \neq 0$. Here $f$ is the locktime flag word, and its bit $0x01$ is `LOCKTIME_VERIFY_SEQUENCE`. It is not the script flag word of [§5.2.5](#525-script-verification-flags), where $0x01$ is `SCRIPT_VERIFY_P2SH`. Block connection sets `LOCKTIME_VERIFY_SEQUENCE` from the `csv` deployment height (mainnet: 419,328) and not below it. Wire `0xffffffff` is $2^{32}-1$ and enables the lock. Wire `0x80000000` is $2^{31}$ and enables the lock.
- For each input $i \in tx.\text{inputs}$:
  - If $\text{IsSequenceDisabled}(i.\text{sequence})$: skip input
  - If $\text{ExtractSequenceTypeFlag}(i.\text{sequence})$ (time-based):
    - $locktime\_value = \text{ExtractSequenceLocktimeValue}(i.\text{sequence})$
    - $locktime\_seconds = locktime\_value \times 512 = locktime\_value \ll 9$
    - $coin\_time = \text{GetMedianTimePast}(H_i)$ where $H_i$ is the last-up-to-11
      headers ending at the block before the one that confirmed input $i$ (height $ph[i] - 1$)
    - $required\_time = coin\_time + locktime\_seconds - 1$
    - $\text{min\_time} = \max(\text{min\_time}, required\_time)$
  - Else (block-based):
    - $locktime\_value = \text{ExtractSequenceLocktimeValue}(i.\text{sequence})$
    - $required\_height = ph[i] + locktime\_value - 1$
    - $\text{min\_height} = \max(\text{min\_height}, required\_height)$

**EvaluateSequenceLocks**: $\mathbb{N} \times \mathbb{N} \times (\mathbb{Z}, \mathbb{Z}) \rightarrow \{\text{true}, \text{false}\}$

**Properties**:
- Lock evaluation: $result = \text{true} \iff (min\_h < 0 \lor height > min\_h) \land (min\_t < 0 \lor time > min\_t)$
- Disabled locks: $result = \text{true}$ when both $min\_h < 0$ and $min\_t < 0$ (disabled locks always pass)

$$\text{EvaluateSequenceLocks}(height, time, (min\_h, min\_t)) = \begin{cases}
\text{true} & \text{if } (min\_h < 0 \lor height > min\_h) \land (min\_t < 0 \lor time > min\_t) \\
\text{false} & \text{otherwise}
\end{cases}$$

Where:
- $min\_h < 0$ (typically $-1$) indicates no height constraint
- $min\_t < 0$ indicates no time constraint
- The comparison uses $>$ (strictly greater) because sequence locks use "last invalid" semantics (like nLockTime)

**Theorem 5.5.1** (Sequence Lock Arithmetic Safety): Sequence lock calculations never overflow for valid inputs:

$$\forall tx \in \mathcal{TX}, ph \in [\mathbb{N}], seq \in \mathbb{N}_{32}:$$
$$\text{CalculateSequenceLocks}(tx, f, ph, rh) \text{ does not overflow}$$

*Proof*: The locktime value is 16 bits (**F_SequenceLockTimeMask**). Time scaling is **F_SequenceTimeEncoding**. Height addition $ph + lock - 1$ for a single height-based input is proven by blvm-spec-lock formal verification of **F_SequenceLockHeightAdd**.

**Theorem 5.5.2** (Sequence Lock Correctness): Sequence locks correctly enforce relative locktime:

$$\forall tx \in \mathcal{TX}, ph \in [\mathbb{N}]:$$
$$\text{EvaluateSequenceLocks}(h, t, \text{CalculateSequenceLocks}(tx, f, ph, rh)) = \text{true}$$
$$\iff$$
$$\forall i \in tx.\text{inputs}: \text{IsSequenceDisabled}(i.\text{sequence}) \lor \text{LocktimeSatisfied}(i, ph[i], h, t)$$

Where $\text{LocktimeSatisfied}$ checks if the relative locktime constraint is met.

*Proof*: $\text{EvaluateSequenceLocks}$ is the case analysis of disabled / height / time guards. This is proven by blvm-spec-lock formal verification of **F_EvalSeqLocksDisabled**, **F_EvalSeqLocksHeightNotMet**, **F_EvalSeqLocksHeightMet**, **F_EvalSeqLocksTimeNotMet**, **F_EvalSeqLocksTimeMet**, and **F_EvalSeqLocksBothMet**.

**OP_CHECKSEQUENCEVERIFY** (opcode `0xb2`), when the CSV flag is set, reads the same 5-byte signed script number as CLTV. If bit 31 of that non-negative value is set, the opcode succeeds on every transaction version and does not compare input sequences. Otherwise the transaction version is the unsigned 32-bit wire word and must be at least 2. Wire `0xffffffff` and wire `0x80000000` enable CSV. A version below 2 fails the opcode. When that bit is clear and the version is at least 2, the opcode fails when bit 31 of the input's own sequence is set, when the operand and the sequence are not the same kind, and when the operand's value is above the sequence's value.

**Formula** (**F_CsvVersionBelowTwoFails**):
$$result == false$$

When the stack disable bit is clear and the transaction version is less than 2, CSV fails.

> Lock. `_verify_f_csv_version_below_two_fails`.

**Formula** (**F_RelativeLockUnsignedVersion**):
$$result == (version \geq 2)$$

For a version word in $0 \ldots 2^{32}-1$, BIP68 and CSV are enabled exactly when that unsigned word is at least 2. Wire `0xffffffff` and wire `0x80000000` both enable them. A signed compare of those words would treat them as negative and would not.

> Lock. `_verify_f_relative_lock_unsigned_version`.

**Formula** (**F_CsvDisableBitSkipsVersion**):
$$result == true$$

When the stack disable bit is set, CSV succeeds even if the transaction version is less than 2.

> Lock. `_verify_f_csv_disable_bit_skips_version`.

## 6. Economic Model

### 6.1 Block Subsidy

**GetBlockSubsidy**: $\mathbb{N} \rightarrow \mathbb{Z}$

$$\text{GetBlockSubsidy}(h) = \begin{cases}
0 & \text{if } \lfloor h/H \rfloor \geq 64 \\
\text{INITIAL\_SUBSIDY} \gg \lfloor h/H \rfloor & \text{otherwise}
\end{cases}$$

Where $\lfloor h/H \rfloor$ is the halving index $k$, $\text{INITIAL\_SUBSIDY} = 50 \times C = 5{,}000{,}000{,}000$, and $\gg$ is integer right-shift (equivalently $\lfloor \text{INITIAL\_SUBSIDY} / 2^{k} \rfloor$). The $k \geq 64$ arm exists because a 64-bit right-shift is undefined. For $33 \leq k < 64$ the shift is already $0$ (Theorem 6.1.2). The real-valued form $50 \times C \times 2^{-k}$ is not the protocol.

```mermaid
xychart-beta
    title "Block Subsidy Schedule (First 4 Halvings)"
    x-axis [0, 210000, 420000, 630000, 840000]
    y-axis "Subsidy (BTC)" 0 --> 50
    bar [50, 25, 12.5, 6.25, 3.125]
```

**Halving Schedule**:
- **Blocks 0-209,999**: 50 BTC per block
- **Blocks 210,000-419,999**: 25 BTC per block  
- **Blocks 420,000-629,999**: 12.5 BTC per block
- **Blocks 630,000-839,999**: 6.25 BTC per block
- **Blocks 840,000+**: 3.125 BTC per block
- **Blocks 6,930,000+**: 0 BTC per block (integer right-shift exhausts $\text{INITIAL\_SUBSIDY}$ at halving 33)
- **Blocks 13,440,000+**: still 0 (the $64 \times H$ guard in $\text{GetBlockSubsidy}$ and **F_SubsidyZeroAfter64**; needed because $x \gg 64$ is undefined for 64-bit values)

**Note**: Upper bound: $result \leq 50 \times C$ for all $h$. Genesis: $result = 50 \times C$.
F\_SubsidyZeroAfter64 is the $k \geq 64$ undefined-shift guard. The tight zero is
Theorem 6.1.2 and **F_SubsidyZeroAfter33**. The $k \geq 64$ guard (**F_SubsidyZeroAfter64**), the tight zero, the full piecewise formula (**F_SubsidyPiecewise**), and floor-half by $\gg 1$ (**F_SubsidyFloorHalf**) are proven by blvm-spec-lock formal verification of GetBlockSubsidy.

**Theorem 6.1.1** (Halving Schedule): For $k < 32$:
$$\text{GetBlockSubsidy}(k \times H + H) =
\left\lfloor \frac{\text{GetBlockSubsidy}(k \times H)}{2} \right\rfloor$$

The equality $\text{GetBlockSubsidy}(h + H) = \text{GetBlockSubsidy}(h) / 2$
holds exactly only when the subsidy at halving $k$ is even. It fails at halvings
$k \in \{9, 12, 13, 14, 15, 16, 18, 25, 27, 29, 32\}$ where truncation discards
a fractional satoshi.

*Proof*: $\text{GetBlockSubsidy}$ uses integer right-shift, so
$\text{GetBlockSubsidy}((k+1) \times H) = \text{INITIAL\_SUBSIDY} \gg (k+1)
= \lfloor (\text{INITIAL\_SUBSIDY} \gg k) / 2 \rfloor$.
When $\text{INITIAL\_SUBSIDY} \gg k$ is odd, floor division discards 0.5 satoshis.

**Theorem 6.1.2** (Tight Subsidy Zero):
$$\forall h \geq 33 \times H: \text{GetBlockSubsidy}(h) = 0$$

*Proof*: Let $k = \lfloor h/H \rfloor$. Then $h \geq 33 \times H$ implies $k \geq 33$.
$\lfloor 5{,}000{,}000{,}000 / 2^{33} \rfloor = 0$, so
$\text{INITIAL\_SUBSIDY} \gg k = 0$ for every $k \geq 33$. The $k \geq 64$
arm of the definition (and **F_SubsidyZeroAfter64**) is a valid but non-tight
guard for undefined 64-bit shifts.

**Formula** (**F_SubsidyZeroAfter64**):

$$\text{result} = 0$$

Post-condition holds under `requires(height >= HALVING_INTERVAL * 64)`. Full claim: ∀ h ≥ HALVING_INTERVAL × 64, GetBlockSubsidy(h) = 0.

> Lock. `_verify_f_subsidy_zero_after_64`. The body uses integer division and comparison, with no shifts.

**Formula** (**F_SubsidyZeroAfter33**):

$$\text{result} = 0$$

Tight zero: post-condition holds under `requires(height >= HALVING_INTERVAL * 33)`. Arms $k \geq 33$ are $0$. This is not the $k \geq 64$ undefined-shift guard.

> Lock. `_verify_f_subsidy_zero_after_33`. The witness unrolls the same 64-arm literal-shift match as **F_SubsidyPiecewise**.

**Formula** (**F_SubsidyPiecewise**):

$$result \geq 0 \land result \leq INITIAL\_SUBSIDY$$

Full piecewise formula: result = INITIAL_SUBSIDY >> floor(h / HALVING_INTERVAL) for k < 64, else 0. The full formula on the real $\text{GetBlockSubsidy}$ body, for symbolic height, including $0$ when $\lfloor h/H \rfloor \geq 64$, is proven by blvm-spec-lock formal verification of **F_SubsidyPiecewise**.

> Lock. Identity on production `get_block_subsidy` (symbolic height).

**Formula** (**F_SubsidyFloorHalf**):

$$\text{result} = 0$$

Integer floor-half for all heights: $\text{GetBlockSubsidy}(h + H) = \text{GetBlockSubsidy}(h) \gg 1$. The checked relation is $\gg 1$, which equals $\lfloor \cdot / 2 \rfloor$ because the subsidy is non-negative. The odd-$k$ set stays a remark. This is proven by blvm-spec-lock formal verification of **F_SubsidyFloorHalf**.

> Lock. Identity on production `get_block_subsidy` (symbolic height; two evaluations at $h$ and $h+H$).

### 6.2 Total Supply

**TotalSupply**: $\mathbb{N} \rightarrow \mathbb{Z}$

**Note**: At genesis ($h = 0$), $\text{TotalSupply}(0) = \text{GetBlockSubsidy}(0) = 50 \times C = \text{INITIAL\_SUBSIDY}$.
- Supply limit: $result \leq \text{MAX\_MONEY}$ (overflow guard; issued supply is strictly below this cap)
- Monotonicity: $\text{TotalSupply}(h_1) \leq \text{TotalSupply}(h_2)$ for all $h_1 \leq h_2$ (monotonically increasing)
- Supply convergence: $\lim_{h \to \infty} \text{TotalSupply}(h) =
  2{,}099{,}999{,}997{,}690{,}000$ satoshis $= 20{,}999{,}999.9769$ BTC
- After 33 halvings: $\text{TotalSupply}(h)$ is constant for
  $h \geq \text{HALVING\_INTERVAL} \times 33$ (block 6,930,000).
  TotalSupply is also constant for all $h \geq \text{HALVING\_INTERVAL} \times 64$
  (the F\_TotalSupplyBound bound), but that bound is not tight — supply stops
  increasing 31 halvings earlier.

**Formula** (**F_TotalSupplyNonNeg**):

$$result \geq 0$$

Non-negativity invariant: the total supply is always non-negative.

> Lock. `_verify_f_total_supply_non_neg`.

**Formula** (**F_TotalSupplyMonoStep**):

$$result \geq supply$$

One-step monotonicity: $supply + subsidy \geq supply$ when $supply \geq 0$,
$subsidy \geq 0$, $supply \leq M_{max}$, and $subsidy \leq M_{max}$. The $\forall$ over
heights is this step plus **F_SubsidyPiecewise** ($subsidy \geq 0$).

> Lock. `_verify_f_total_supply_mono_step`.

**Formula** (**F_TotalSupplyBound**):

$$result \leq \text{MAX\_MONEY}$$

Overflow-guard invariant: $result \leq \text{MAX\_MONEY}$. Issued supply is strictly below this cap (Theorems 6.2.3 and 6.1.2).

> Lock. `_verify_f_total_supply_bound`.

**Formula** (**F_TotalSupplyExact**):

$$result == 2099999997690000$$

Issued supply after 33 halvings:
$H \sum_{k=0}^{32} (\text{INITIAL\_SUBSIDY} \gg k) = 2{,}099{,}999{,}997{,}690{,}000$.
**F_TotalSupplyBound** remains the first-epoch overflow guard.
**F_IssuedSupplyBelowCap** is the closed-form $result \leq \text{MAX\_MONEY}$
for the same unrolled sum (all epochs; no induction).

> Lock. `_verify_f_total_supply_exact` computes that product of literal shifts; it does not return the constant and does not call production `total_supply`.

**Formula** (**F_IssuedSupplyBelowCap**):

$$result \leq MAX\_MONEY$$

Same unrolled sum as **F_TotalSupplyExact**. Issued supply is
$2{,}310{,}000$ sat below the overflow cap. Does not rewrite **F_TotalSupplyBound**.

> Lock. `_verify_f_issued_supply_below_cap`.

$$\text{TotalSupply}(h) = \sum_{i=0}^{h} \text{GetBlockSubsidy}(i)$$

**Theorem 6.2.1** (Total Supply Monotonicity): Total supply is monotonically increasing:

$$\forall h_1, h_2 \in \mathbb{N}, h_1 \leq h_2: \text{TotalSupply}(h_1) \leq \text{TotalSupply}(h_2)$$

*Proof*: $\text{GetBlockSubsidy}(i) \geq 0$ (**F_SubsidyPiecewise**), so each added term cannot decrease the sum. This is proven by blvm-spec-lock formal verification of **F_TotalSupplyMonoStep**.

**Theorem 6.2.2** (Total Supply Bounded): Total supply never exceeds MAX_MONEY:

$$\forall h \in \mathbb{N}: \text{TotalSupply}(h) \leq \text{MAX\_MONEY}$$

Where $\text{MAX\_MONEY} = 21 \times 10^6 \times C$ is the overflow-guard cap, not the issued supply.

*Proof*: Every subsidy is non-negative and the integer schedule sums to
$2{,}099{,}999{,}997{,}690{,}000$ satoshis (Theorem 6.2.3), which is
$2{,}310{,}000$ satoshis below $\text{MAX\_MONEY}$. Checked arithmetic
prevents overflow. This is proven by blvm-spec-lock formal verification of
**F_TotalSupplyExact**, **F_IssuedSupplyBelowCap**, and first-epoch
**F_TotalSupplyBound**.

**Theorem 6.2.3** (Supply Convergence): $\text{TotalSupply}(h)$ is constant for
all $h \geq 33 \times H$ and equals exactly $2{,}099{,}999{,}997{,}690{,}000$
satoshis.

*Proof*: $\text{GetBlockSubsidy}$ uses integer right-shift:
$\text{INITIAL\_SUBSIDY} \gg \lfloor h/H \rfloor$ where
$\text{INITIAL\_SUBSIDY} = 5{,}000{,}000{,}000$ satoshis.
At $k = 33$, $\lfloor 5{,}000{,}000{,}000 / 2^{33} \rfloor = 0$, so all halvings
$k \geq 33$ contribute zero subsidy. The finite integer sum is:

$$\text{TotalSupply}(\infty) = H \sum_{k=0}^{32} \left\lfloor
\frac{\text{INITIAL\_SUBSIDY}}{2^k} \right\rfloor = 2{,}099{,}999{,}997{,}690{,}000
\text{ sat}$$

This is $2{,}310{,}000$ satoshis short of $\text{MAX\_MONEY}$, arising from
accumulated floor truncation across 33 halvings. The real-valued series
$H \times \text{INITIAL\_SUBSIDY} \times 2 = \text{MAX\_MONEY}$ is the
theoretical limit without integer truncation; the actual integer protocol
produces a supply that approaches but does not reach that limit.

### 6.3 Supply Limit Validation

**ValidateSupplyLimit**: $\mathbb{N} \rightarrow \{\text{valid}, \text{invalid}\}$

$$\text{ValidateSupplyLimit}(h) = \begin{cases}
\text{valid} & \text{if } \text{TotalSupply}(h) \leq \text{MAX\_MONEY} \\
\text{invalid} & \text{otherwise}
\end{cases}$$

Validates that the total supply at height $h$ does not exceed the overflow-guard cap $M_{\max}$. Issued supply is strictly below this cap (Theorem 6.2.3).

**Properties**:
- Supply bound: $\text{result} = (\text{TotalSupply}(h) \leq \text{MAX\_MONEY})$
- Validation correctness: $result = \text{valid} \iff \text{TotalSupply}(h) \leq \text{MAX\_MONEY}$
- Supply limit invariant: $result = \text{valid}$ for all $h \in \mathbb{N}$ (critical security property)
- Boolean result: $result \in \{\text{valid}, \text{invalid}\}$
- Always valid: Since $result \leq \text{MAX\_MONEY}$ for all $h$, $\text{ValidateSupplyLimit}(h) = \text{valid}$ for all $h$

**Theorem 6.3.1** (Supply Limit Correctness): The supply limit validation is correct:

$$\forall h \in \mathbb{N}: \text{ValidateSupplyLimit}(h) = \text{valid} \iff \text{TotalSupply}(h) \leq \text{MAX\_MONEY}$$

*Proof*: $\text{ValidateSupplyLimit}$ is defined as that biconditional. The
right-hand side holds by blvm-spec-lock formal verification of
**F_IssuedSupplyBelowCap**, **F_TotalSupplyExact**, and **F_TotalSupplyBound**.

**Note (MAX\_MONEY Roles).** $M_{\max}$ serves two structurally distinct roles.
In §5.1 and §13.3.1 it is an overflow guard: output values and their sums are
checked against $M_{\max}$ to prevent integer overflow in monetary arithmetic.
In $\text{ValidateSupplyLimit}$ it is a supply bound. In this second role it is
a non-binding invariant: the true total issuance ($2{,}099{,}999{,}997{,}690{,}000$
satoshis) is $2{,}310{,}000$ satoshis below $M_{\max}$, so
$\text{ValidateSupplyLimit}(h) = \text{valid}$ for all $h$ unconditionally.
The effective supply ceiling is enforced implicitly by the halving schedule
geometry, not by this predicate.

### 6.4 Coinbase Detection

**IsCoinbase**: $\mathcal{TX} \rightarrow \{\text{true}, \text{false}\}$

**Properties**:
- Boolean result: $result \in \{\text{true}, \text{false}\}$

A transaction $tx = (v, ins, outs, lt)$ is a coinbase transaction if and only if:

$$\text{IsCoinbase}(tx) = \begin{cases}
\text{true} & \text{if } |ins| = 1 \land ins[0].\text{prevout}.\text{hash} = 0^{32} \land ins[0].\text{prevout}.\text{index} = 2^{32} - 1 \\
\text{false} & \text{otherwise}
\end{cases}$$

Where:
- $0^{32}$ is the 32-byte zero hash (all zeros)
- $2^{32} - 1$ is the maximum 32-bit unsigned integer (0xFFFFFFFF)

**Properties**:
- Input count: $result = \text{true} \implies |tx.\text{inputs}| = 1$
- Max index: $result = \text{true} \implies tx.\text{inputs}[0].\text{prevout}.\text{index} = 2^{32} - 1$ ($\text{0xFFFFFFFF}$)
- Zero hash: $result = \text{true} \implies tx.\text{inputs}[0].\text{prevout}.\text{hash} = 0^{32}$ (null hash)
- Definition correctness: $result = \text{true} \iff |tx.\text{inputs}| = 1 \land tx.\text{inputs}[0].\text{prevout}.\text{hash} = 0^{32} \land tx.\text{inputs}[0].\text{prevout}.\text{index} = 2^{32} - 1$
- Coinbase uniqueness: In any valid block $b$, exactly one transaction satisfies $\text{IsCoinbase}(tx) = \text{true}$ (Theorem 6.4.1)
**Note**: The coinbase transaction is always the first transaction in a valid block (enforced by `ConnectBlock`).
- ScriptSig length: $result = \text{true} \land \text{CheckTransaction}(tx) = \text{valid} \implies 2 \leq |tx.\text{inputs}[0].\text{scriptSig}| \leq 100$

**Theorem 6.4.1** (Coinbase Uniqueness): Each block contains exactly one coinbase transaction:

$$\forall b = (h, txs) \in \mathcal{B}: \sum_{tx \in txs} \text{IsCoinbase}(tx) = 1$$

*Proof*: A valid block's first transaction is the unique coinbase; every later transaction fails $\text{IsCoinbase}$. Block structure is not a Z3 arithmetic obligation.

### 6.5 Fee Market

**CalculateFee**: $\mathcal{TX} \times \mathcal{US} \rightarrow \mathbb{Z}$

The fee is the difference between total input value and total output value. Coinbase transactions have fee zero by definition.

**Properties**:
- Fee formula: $result = \sum_{i \in tx.\text{inputs}} us(i.\text{prevout}).\text{value} - \sum_{o \in tx.\text{outputs}} o.\text{value}$
- Coinbase fee: $\text{IsCoinbase}(tx) \implies result = 0$
- Non-negative fee: $result \geq 0$ for valid transactions (inputs ≥ outputs)

**Formula** (**F_FeeNonNeg**):

$$result \geq 0$$

Non-negativity of transaction fees for valid transactions when $total\_in \geq total\_out \geq 0$ and $total\_in \leq M_{max}$: total input value must be at least total output value, so the fee difference is always non-negative.

$$\text{Fee}(tx, us) = \sum_{i \in tx.inputs} us(i.prevout).value - \sum_{o \in tx.outputs} o.value$$

**Fee Rate**: $\mathcal{TX} \times \mathcal{US} \rightarrow \mathbb{Q}$

**Properties**:
- Fee rate formula: $\text{result} = \frac{\text{Fee}(tx, us)}{\text{Weight}(tx)}$
- Non-negative rate: $\text{result} \geq 0$ for valid transactions
- Zero fee rate: $result = \text{true} \implies \text{result} = 0$

$$\text{FeeRate}(tx, us) = \frac{\text{Fee}(tx, us)}{\text{Weight}(tx)}$$

**Theorem 6.5** (Fee Non-Negativity): Transaction fees are always non-negative for valid transactions:

$$\forall tx \in \mathcal{TX}, us \in \mathcal{US}: \text{Fee}(tx, us) \geq 0$$

*Proof*: $\text{Fee}(tx, us) = \sum_{i \in tx.inputs} us(i.prevout).value - \sum_{o \in tx.outputs} o.value$. For a valid transaction, inputs cover outputs. This is proven by blvm-spec-lock formal verification of **F_FeeNonNeg**.

```mermaid
flowchart TD
    A[Transaction Inputs] --> B[Sum Input Values]
    C[Transaction Outputs] --> D[Sum Output Values]
    
    B --> E[Total Input Value]
    D --> F[Total Output Value]
    
    E --> G[Calculate Fee]
    F --> G
    
    G --> H{Fee ≥ 0?}
    H -->|No| I[❌ Invalid: Negative Fee]
    H -->|Yes| J[Calculate Weight]
    
    J --> K[Calculate Fee Rate]
    G --> K
    
    K --> L[Fee Rate = Fee / Weight]
    L --> M[✅ Valid Fee]
    
    style A fill:#e1f5fe
    style C fill:#e1f5fe
    style M fill:#c8e6c9
    style I fill:#ffcdd2
```

## 7. Proof of Work

### 7.1 Difficulty Adjustment

**ExpandTarget**: $\mathbb{N} \rightarrow \mathbb{U256}$

**Properties**:
- Zero word: a compact word of zero expands to $0$ and is not proof of work
- Target expansion: $result$ expands compact difficulty representation to full 256-bit target
- Formula correctness: $result = \text{mantissa} \times 2^{8 \times (\text{exponent} - 3)}$ where exponent and mantissa extracted from bits
- Exponent: every exponent byte has a shifted value. The shift overflows when the mantissa does not fit in 256 bits

$$\text{ExpandTarget}(bits) = \text{mantissa} \times 2^{8 \times (\text{exponent} - 3)}$$

**Formula** (**F_ExpandTargetDomain**):

$$\text{requires}(bits > 0)$$

A compact word of zero expands to zero. It is not proof of work.

Where:
- $\text{exponent} = (bits \gg 24) \land 0xff$
- $\text{mantissa} = bits \land 0x007fffff$ (23-bit mantissa; bit `0x00800000` of the compact word lies outside this field)

- **Domain (compact exponent):** Let $e = \text{exponent}$ and $m = \text{mantissa}$. $m = 0$ expands to $0$. For $e \le 3$ the mantissa shifts right by $8(3-e)$ bits. For $e > 3$ it shifts left by $8(e-3)$ bits. The encoding overflows when $m \neq 0$ and ($e > 34$, or $m > 255$ and $e > 33$, or $m > 65535$ and $e > 32$).

*Proof*: Compact encoding is one exponent byte ($e$) and a 23-bit mantissa $m$. The shift and overflow cases are Theorem 7.1.1.

**Formula** (**F_ExpandTargetZeroMantissa**):
$$result = 0$$

When the 23-bit mantissa of the compact bits word is zero ($bits \mathbin{\&} \text{0x007FFFFF} = 0$), the expanded target is zero.

**Formula** (**F_ExpandTargetNonZeroMantissa**):
$$result \neq 0$$

A nonzero mantissa field has a nonzero sentinel. The expanded target is a separate value. It is zero when the right shift $8(3-e)$ drops every bit: every exponent $0$, exponent $1$ with mantissa below $2^{16}$, and exponent $2$ with mantissa below $256$. A nonzero mantissa otherwise expands to a nonzero target when the encoding does not overflow.

**Formula** (**F_ExpandTargetExponent**):
$$result \leq 255$$

The exponent byte extracted from compact bits ($\text{exponent} = (bits \gg 24) \mathbin{\&} \text{0xFF}$) is always in the range $[0, 255]$. The bitwise AND with $\text{0xFF}$ masks to exactly 8 bits, bounding the result to at most 255.

**Formula** (**F_RetargetIntervalCount**):

$$result == 2015$$

A $D = 2016$-block window measures $D-1 = 2015$ inter-block intervals
(`prev_last.time - prev_first.time`).
This is the lockable integer claim. It does not lock a real-valued fixed point.

> Lock. `_verify_f_retarget_interval_count`.

**Formula** (**F_NextWorkClamped**):

$$result \leq 486604799$$

$\text{GetNextWorkRequired}$ clamps compact bits to
$\text{MAX\_TARGET} = \text{0x1d00ffff} = 486604799$. It does not reject $0$.

> Lock. `_verify_f_next_work_clamped`.

**CompressTarget**: $\mathbb{U}_{256} \rightarrow \mathbb{N}$

Encodes a full 256-bit PoW target as a compact `bits` word. Write-then-read keeps the three bytes. Read-then-write need not. For valid targets, $\text{ExpandTarget}(\text{CompressTarget}(T)) \leq T$ with significant bits preserved (round-trip property).

**GetNextWorkRequired**: $\mathcal{H} \times \mathcal{H}^* \times \text{Network} \rightarrow \mathbb{N}$

Let $prev_{\text{last}}$ denote the last block of the difficulty period and $prev_{\text{first}}$ the first. Let $T_{\text{expected}} = 14 \times 24 \times 60 \times 60$ (2 weeks in seconds). The timespan and bits base use only the completed period; the new block $h$ does not affect the result (timewarp safety).

$$\text{timeSpan} = \text{ClampTime}(prev_{\text{last}}.\text{time} - prev_{\text{first}}.\text{time}), \quad \text{ClampTime}(t) := \max(T_{\text{expected}}/4, \min(4 T_{\text{expected}}, t))$$

Let $\text{bitsBase}(prev, n) := prev_{\text{first}}.\text{bits}$ if $\text{EnforceBIP94}(n)$, else $prev_{\text{last}}.\text{bits}$.

Let $b = \text{bitsBase}(prev, n)$, $T = \text{ExpandTarget}(b)$, and $\tau = \text{timeSpan}$. Let $\pi : \mathbb{U}_{256} \to \mathbb{N}$ embed targets as unsigned integers. The product keeps the low 256 bits: $\pi(T \otimes \tau) = (\pi(T) \cdot \tau) \bmod 2^{256}$. An inverted period has a negative raw timespan, and $\text{ClampTime}$ raises it to $T_{\text{expected}}/4$.

Let $T_{\mathrm{adj}} := \left\lfloor \pi(T \otimes \tau) / T_{\text{expected}} \right\rfloor$. Let $c := \text{Compress}(T_{\mathrm{adj}})$ be the compact $n$Bits encoding of the full 256-bit target $T_{\mathrm{adj}}$, using the usual compact encoding (including mantissa normalization: while the provisional significand has bit `0x00800000` set, shift it right by one byte and increase the exponent size field accordingly until it fits the 23-bit mantissa). Let $\text{MAX\_TARGET} \in \mathbb{N}$ denote the compact encoding of the network’s maximum target (minimum difficulty ceiling).

$$\text{GetNextWorkRequired}(h, prev, n) = \begin{cases}
\text{initialDifficulty} & \text{if } |prev| < 2 \\
\min_{\mathbb{N}}(c,\, \text{MAX\_TARGET}) & \text{if } |prev| \ge 2
\end{cases}$$

where $\min_{\mathbb{N}}$ is the usual total order on $\mathbb{N}$, applied to the two compact encodings as unsigned integers.

**BIP94 Timestamp Rule** (when $\text{EnforceBIP94}(n)$): For the first block of a new difficulty period, $\text{block}.\text{time} \geq \text{prev}.\text{time} - 600$ (MAX_TIMEWARP). Violation yields invalid block.

Off a difficulty boundary the required compact bits are the parent header's bits, unless the network allows the proof-of-work limit. Testnet, testnet4, and regtest use that limit when the header timestamp is more than two target spacings after the parent, and otherwise walk back over minimum-difficulty headers to the last non-limit bits in the period. On a boundary the required bits are the clamped retarget, capped at the proof-of-work limit. Regtest does not run that retarget and keeps the parent bits, still subject to the minimum-difficulty exception. A header whose bits differ from this result is invalid even when its hash meets ExpandTarget of its own bits.

**Formula** (**F_Bip94BitsFromFirst**):
$$result == first_bits$$

When BIP94 is enforced, the retarget base is the first block of the period.

> Lock. `_verify_f_bip94_bits_from_first`.

**Formula** (**F_Bip94BitsFromLast**):
$$result == last_bits$$

When BIP94 is not enforced, the retarget base is the last block of the period.

> Lock. `_verify_f_bip94_bits_from_last`.

**Formula** (**F_Bip94Timewarp**):
$$(timestamp + 600 >= parent_time) == result$$

For a parent at least 600 seconds old, the addition form is the same bound as $\text{parent}.\text{time} - 600$.

> Lock. `_verify_f_bip94_timewarp`.

**Formula** (**F_Bip94TimewarpOffBoundary**):
$$result == true$$

The 600-second check applies on a difficulty-period boundary. Off that boundary the check does not reject.

> Lock. `_verify_f_bip94_timewarp_off_boundary`.

**Formula** (**F_OffBoundaryParentBits**):
Off a difficulty boundary, testnet, testnet4, and regtest use the proof-of-work limit when the header timestamp is more than two target spacings after the parent, and otherwise walk back over minimum-difficulty headers to the last non-limit bits in the period. At a retarget the allowance does not apply. A network that does not allow the limit keeps the parent bits.

> Lock. `_verify_f_off_boundary_parent_bits`.

**Formula** (**F_HeaderBitsMatchRequired**):
$$(header_bits == required_bits) == result$$

> Lock. `_verify_f_header_bits_match_required`.

```mermaid
flowchart TD
    A[New Block Header] --> B{Enough Blocks?}
    B -->|No| C[Return Initial Difficulty]
    B -->|Yes| D[Calculate Time Span]
    
    D --> E[Time Span = Current - Previous]
    E --> F[Expected Time = 2 weeks]
    F --> G[Calculate Adjustment]
    
    G --> H[Adjustment = Time Span / Expected]
    H --> I{Adjustment Bounds Check}
    
    I -->|Too Low| J[Clamp to 1/4]
    I -->|Too High| K[Clamp to 4x]
    I -->|Valid| L[Use Calculated Adjustment]
    
    J --> M[Calculate New Target]
    K --> M
    L --> M
    
    M --> N[New Target = Old × Adjustment]
    N --> O{Target > Max?}
    O -->|Yes| P[Clamp to Max Target]
    O -->|No| Q[Use Calculated Target]
    
    P --> R[✅ Return New Difficulty]
    Q --> R
    
    style A fill:#e1f5fe
    style R fill:#c8e6c9
    style C fill:#fff3e0
```

**Theorem 7.1** (Difficulty Adjustment Bounds): The difficulty adjustment is bounded by a factor of 4 in either direction.

*Proof*: Write $\tau_{\mathrm{raw}} = prev_{\text{last}}.\text{time} - prev_{\text{first}}.\text{time}$ and $\tau = \text{ClampTime}(\tau_{\mathrm{raw}})$. By definition of $\text{ClampTime}$, $\tau \in [T_{\text{expected}}/4,\, 4\,T_{\text{expected}}]$. The adjustment ratio $\tau / T_{\text{expected}}$ therefore lies in $[\frac{1}{4},\,4]$, which bounds multiplicative difficulty change across a retarget period.

**Corollary 7.1**: The difficulty can change by at most a factor of 4 between any two difficulty adjustment periods.

**Theorem 7.1.1** (Target expansion): Let $bits \in \mathbb{N}$, $e = (bits \gg 24) \land 0xff$, $m = bits \land 0x007fffff$. $m = 0$ expands to $0$. Otherwise the mantissa shifts right by $8(3-e)$ when $e \le 3$ and left by $8(e-3)$ when $e > 3$. The value overflows when $m \neq 0$ and ($e > 34$, or $m > 255$ and $e > 33$, or $m > 65535$ and $e > 32$).

*Proof*: If $m = 0$ the expansion is $0$. If $e \le 3$ the mantissa shifts right by $8(3-e)$ and the result fits in $\mathbb{U}_{256}$. If $m \neq 0$ and ($e > 34$, or $m > 255$ and $e > 33$, or $m > 65535$ and $e > 32$) the left shift does not fit. Otherwise the mantissa shifts left by $8(e-3)$. That shift is at most $248$ bits, and the overflow cases excluded above leave the value inside $\mathbb{U}_{256}$.

**Theorem 7.1.2** (Difficulty Adjustment Bounds Enforcement): Difficulty adjustment respects maximum and minimum bounds:

$$\forall h \in \mathcal{H}, prev \in \mathcal{H}^*, n \in \text{Network}:$$
$$\text{GetNextWorkRequired}(h, prev, n) \leq \text{MAX\_TARGET}$$

*Proof*: The algorithm clamps compact bits to $\text{MAX\_TARGET}$. It does not reject $0$. This is proven by blvm-spec-lock formal verification of **F_NextWorkClamped**.

**Theorem 7.1.3** (Halving-Difficulty Grand Cycle). The halving interval $H$ and
the difficulty adjustment interval $D$ are commensurable with ratio $H/D = 625/6$.
Their least common multiple is:

$$\text{lcm}(H, D) = 1{,}260{,}000 \text{ blocks} = 6 \text{ halvings}
= 625 \text{ difficulty epochs}$$

Within each grand cycle, each halving lands exactly $H \bmod D = 336$ blocks
deeper into its difficulty epoch than the previous one, stepping through offsets:

$$\{0,\; 336,\; 672,\; 1{,}008,\; 1{,}344,\; 1{,}680\}$$

and returning to offset 0 at the sixth halving. The mid-epoch displacement of
each halving is therefore not random drift but a deterministic six-phase rotation.

*Proof*: $\gcd(H, D) = \gcd(210{,}000, 2{,}016) = 336$, so
$\text{lcm}(H, D) = H \times D / 336 = 1{,}260{,}000$. The offset of halving $k$
into its difficulty epoch is $(k \times H) \bmod D = (k \times 336) \bmod 2{,}016$,
which cycles with period 6 since $6 \times 336 = 2{,}016 = D$.

**Theorem 7.1.4** (Retarget Convergence Target). Under constant hash rate,
$\text{GetNextWorkRequired}$ converges to a mean block interval of
$T_{\text{block}} \times D/(D-1) = 600 \times 2016/2015 \approx 600.2978$
seconds, not $T_{\text{block}} = 600$ seconds.

*Proof*: $\text{timeSpan}$ in §7.1 is
$\text{prev\_last}.\text{time} - \text{prev\_first}.\text{time}$ across a
$D$-block window, so it spans $D-1 = 2{,}015$ inter-block intervals
(**F_RetargetIntervalCount**). $T_{\text{expected}} = D \times T_{\text{block}}
= 2{,}016 \times 600$. The adjustment is
$\text{new\_target} = \text{old\_target} \times \text{timeSpan} /
T_{\text{expected}}$. At equilibrium the target is constant, so
$\text{timeSpan} = T_{\text{expected}}$:

$$(D-1) \cdot T = D \cdot T_{\text{block}}
\implies T = 600 \times 2016/2015 \approx 600.2978\,\text{s}.$$

If blocks are exactly $600$ seconds, $\text{timeSpan}/\text{T\_expected}
= 2015/2016 < 1$: the target decreases, difficulty increases, and the
next period is slower. The ratio $600 \times 2015/2016 \approx 599.7024$
is $\text{timeSpan}/D$ at $600$ seconds per block, not the fixed point.
The equilibrium offset from $T_{\text{block}}$ is

$$\Delta t_{\text{halving}} = H \times T_{\text{block}} / (D-1)
= 210{,}000 \times 600 / 2{,}015 \approx 62{,}531 \text{ seconds}
\approx 17.37 \text{ hours}$$

per halving period, and approximately $23.88$ days over the 33-halving
issuance schedule to block $6{,}930{,}000$. This identity is not an
$F_*$ (Z3 is integer).

**Note (BIP94 Scope).** The BIP94 timewarp constraint (testnet4 / $\text{EnforceBIP94}$)
prevents the first block of a new difficulty period from being more than
$\text{MAX\_TIMEWARP} = 600$ seconds earlier than the last block of the previous
period. That is independent of the $D-1$ interval bias in Theorem 7.1.4.
BIP94 addresses intentional backward manipulation of the period-start timestamp;
Theorem 7.1.4 describes the unintentional pull toward intervals slightly
longer than $T_{\text{block}}$. BIP54 (§5.4.9) is the related mainnet-cleanup
rule on period boundaries.

**Theorem 7.2** (Difficulty Convergence): Under constant hash rate, difficulty
converges to the fixed point of Theorem 7.1.4
($T_{\text{block}} \times D/(D-1) = 600 \times 2016/2015$), not to
$T_{\text{block}} = 600$.

*Proof*: Immediate from Theorem 7.1.4.

### 7.2 Block Validation

**CheckProofOfWork**: $\mathcal{H} \rightarrow \{\text{true}, \text{false}\}$

$$\text{CheckProofOfWork}(h) = \text{SHA256}(\text{SHA256}(h)) \leq \text{ExpandTarget}(h.bits)$$

Where [SHA256](https://en.wikipedia.org/wiki/SHA-2) is the [Secure Hash Algorithm](https://nvlpubs.nist.gov/nistpubs/FIPS/NIST.FIPS.180-4.pdf) and $\text{ExpandTarget}$ converts the compact difficulty representation to a full 256-bit target. A compact word with the sign bit `0x00800000` set, a target that expands to zero, or an overflow is not proof of work. The chain limit is the comparison with the bits required. This check does not repeat that limit.

**Properties**:
- Boolean result: $result \in \{\text{true}, \text{false}\}$

**Note**: PoW correctness: $result = \text{true} \iff \text{SHA256}(\text{SHA256}(h)) \leq \text{ExpandTarget}(h.bits)$, the compact sign bit is clear, the expanded target is not zero, and the compact word does not overflow. The chain limit is the comparison with the bits required. This check does not repeat that limit.

**Formula** (**F_ProofNegativeCompactRejected**):
$$result == false$$

Compact bit `0x00800000` makes CheckProofOfWork false before the hash is compared.

> Lock. `_verify_f_proof_negative_compact_rejected`.

**Formula** (**F_ProofEqualHashAccepted**):
$$result == true$$

A header hash equal to a positive expanded target meets the proof-of-work check. A hash one unit above that target does not.

> Lock. `_verify_f_proof_equal_hash_accepted`.

## 8. Security Properties

### 8.1 Economic Security

**Conservation of Value**: For any valid transaction $tx$:
$$\sum_{i \in tx.inputs} us(i.prevout).value \geq \sum_{o \in tx.outputs} o.value$$

**Theorem 8.1** (Coins and issued supply): At height $h$ the sum of coin values is at most $\text{TotalSupply}(h)$. On the main chain it is less. The genesis coinbase is not a coin. Two later coinbases overwrote earlier ones of the same id. A coinbase may claim less than the subsidy plus fees (`BLK-006`). An output that can never be spent is not a coin.

**VerifyUtxoSupply**: $\mathcal{US} \times \mathbb{N} \rightarrow \{\text{true}, \text{false}\}$

$$\text{VerifyUtxoSupply}(us, h) = \text{true} \iff \text{TotalSupply}(h) \in [0, \text{MAX\_MONEY}] \land (\forall utxo \in us:\ utxo.\text{value} \in [0, \text{MAX\_MONEY}]) \land \sum_{utxo \in us} utxo.\text{value} \leq \text{TotalSupply}(h)$$

The sum uses a checked addition. Overflow is false. This is a debug check. It does not reject a block.

*Proof*: The equality with $\text{TotalSupply}(h)$ is not the claim.

**Base case**: At height 0 the genesis coinbase is not a coin, so the sum of coins is not $\text{TotalSupply}(0)$.

**Inductive step**: Assume the sum of coins at height $h-1$ is at most $\text{TotalSupply}(h-1)$.

1. **Non-coinbase transactions**: The fee is the difference between the inputs and the outputs. That difference was already in the set. It is not a new issue of supply.

2. **Coinbase transaction**: The coinbase adds at most the subsidy plus those fees (`BLK-006`). The fees were already in the previous sum, so the net addition is at most $\text{GetBlockSubsidy}(h)$.

The main chain is short of $\text{TotalSupply}(h)$ for the four reasons in the theorem. The fees are not added a second time.

**Supply Limit** (Theorem 6.2.2): For any height $h$:
$$\text{TotalSupply}(h) \leq \text{MAX\_MONEY} = 21 \times 10^6 \times C$$
Issued supply is strictly below this cap (Theorems 6.2.3 and 8.2).

**Theorem 8.2** (Issued Supply After Halving 33): The total supply is constant for all
$h \geq 33 \times H$ (block 6,930,000) and equals exactly
$2{,}099{,}999{,}997{,}690{,}000$ satoshis ($20{,}999{,}999.9769$ BTC).

*Proof*: From Theorem 6.2.3. The integer right-shift semantics of
$\text{GetBlockSubsidy}$ cause the subsidy to reach zero at halving 33, not
halving 64. The real-valued approximation
$100 \times C \times (1 - 2^{-64})$ overstates the supply and describes a
hypothetical non-integer protocol; it does not describe Bitcoin.
The shortfall of $2{,}310{,}000$ satoshis from $\text{MAX\_MONEY}$ is permanent
and cannot be recovered.

### 8.2 Integration and Round-Trip Properties

#### 8.2.1 Integration Properties

Integration properties verify that multiple functions work together correctly in multi-function workflows.

**Property** (Economic Block Integration): For valid blocks, economic rules are consistently enforced:

$$\forall b \in \mathcal{B}, h \in \mathbb{N}: \text{ConnectBlock}(b, us, h) = \text{valid} \implies$$
$$\text{GetBlockSubsidy}(h) + \sum_{tx \in b.transactions} \text{Fee}(tx, us) \geq \sum_{o \in b.transactions[0].outputs} o.value$$

Where $b.transactions[0]$ is the coinbase transaction.

**Property** (ConnectBlock-DisconnectBlock Idempotency): Connect and disconnect operations are perfect inverses:

$$\forall b \in \mathcal{B}, us \in \mathcal{US}, h \in \mathbb{N}, ul \in \mathcal{UL}:$$
$$\text{ConnectBlock}(b, us, h) = (\text{valid}, us') \implies$$
$$\text{DisconnectBlock}(b, ul, us') = us$$

Where $ul$ is the undo log created during $\text{ConnectBlock}$.

**Property** (BIP65 + BIP112 Locktime Consistency): Locktime encoding/decoding is consistent across BIPs:

$$\forall lt \in \mathbb{N}_{32}: \text{DecodeLocktime}(\text{EncodeLocktime}(lt)) = lt$$

**Property** (RBF Conflict Requirement): RBF replacement requires transaction conflict:

$$\forall tx_1, tx_2 \in \mathcal{TX}:$$
$$\text{ReplacementChecks}(tx_1, tx_2) = \text{true} \implies$$
$$\exists i \in tx_1.inputs, j \in tx_2.inputs: i.prevout = j.prevout$$

#### 8.2.2 Round-Trip Properties

Round-trip properties ensure that encoding/decoding and serialization/deserialization operations are inverse operations.

**Property** (Transaction Serialization Round-Trip): Transaction serialization and deserialization are inverse operations:

$$\forall tx \in \mathcal{TX}: \text{DeserializeTransaction}(\text{SerializeTransaction}(tx)) = tx$$

**Property** (SegWit Transaction Serialization Round-Trip): SegWit transaction serialization and deserialization are inverse operations, where $\mathcal{W}$ denotes witness stack (see [§11.1 Segregated Witness (SegWit)](#111-segregated-witness-segwit)):

$$\forall (tx, w) \in \mathcal{TX} \times \mathcal{W}^{*}: |w| = |tx.\text{inputs}| \implies \text{DeserializeTransactionWithWitness}(\text{SerializeTransactionWithWitness}(tx, w)) = (tx, w)$$

**Property** (Block Header Serialization Round-Trip): Block header serialization and deserialization are inverse operations:

$$\forall h \in \mathcal{H}: \text{DeserializeHeader}(\text{SerializeHeader}(h)) = h$$

**Property** (Serialization Determinism): Serialization is deterministic:

$$\forall tx_1, tx_2 \in \mathcal{TX}: tx_1 = tx_2 \iff \text{SerializeTransaction}(tx_1) = \text{SerializeTransaction}(tx_2)$$

**Property** (Locktime Encoding Round-Trip): Locktime encoding and decoding are inverse operations:

$$\forall lt \in \mathbb{N}_{32}: \text{DecodeLocktime}(\text{EncodeLocktime}(lt)) = lt$$

### 8.3 Cryptographic Security

**Signature Verification**: For public key $pk$, signature $sig$, and message hash $m$:
$$\text{VerifySignature}(pk, sig, m) = \text{secp256k1\_verify}(pk, sig, m)$$

Where [secp256k1](https://en.bitcoin.it/wiki/Secp256k1) is the [elliptic curve](https://en.wikipedia.org/wiki/Elliptic_curve) used by Bitcoin and [ECDSA](https://en.wikipedia.org/wiki/Elliptic_Curve_Digital_Signature_Algorithm) is the signature algorithm.

**Theorem 8.3** (Signature Security): Assuming the [discrete logarithm problem](https://en.wikipedia.org/wiki/Discrete_logarithm) is hard in the secp256k1 group, signature forgery is computationally infeasible.

*Proof*: This follows directly from the security of [ECDSA](https://tools.ietf.org/html/rfc6979) with [secp256k1](https://www.secg.org/sec2-v2.pdf). Any successful signature forgery would imply a solution to the discrete logarithm problem in the secp256k1 group, which is believed to be computationally infeasible.

**Script Security**: For a Base or WitnessV0 script $s$ and flags $f$, $\text{ScriptSecure}(s, f) = |s| \leq L_{script} \land \text{OpCount}(s) \leq L_{ops}$. A Tapscript is held to neither limit.

**Theorem 8.4** (Script Execution Bounds): Script execution is bounded in time and space.

*Proof*: From the script limits:
- Maximum script size: $L_{script} = 10,000$ bytes for Base and WitnessV0. A Tapscript is not held to this limit.
- Maximum operations: $L_{ops} = 201$ for Base and WitnessV0. A Tapscript is not held to this cap.
- Maximum combined stack and altstack size: $L_{stack} = 1,000$ (where $|stack| + |altstack| \leq L_{stack}$)

For Base and WitnessV0, each operation takes constant time and the combined stack and altstack size is bounded, so script execution is [$O(L_{ops}) = O(1)$](https://en.wikipedia.org/wiki/Big_O_notation) in the worst case.

**Remark (Script Stack Amplification).** Theorem 8.4 establishes $O(L_{\text{ops}})$
execution time. The constant factor concealed by this bound is non-trivial.
A single script of maximum size $L_{\text{script}} = 10{,}000$ bytes can materialize
up to $L_{\text{stack}} \times L_{\text{element}} = 1{,}000 \times 520 = 520{,}000$
bytes of combined stack state, a 52-fold amplification of wire bytes into in-memory
state. At P2WSH witness pricing (1 weight unit per witness byte), approximately 400
maximum-length scripts fit within $W_{\max}$, yielding up to 208 MB of aggregate
materializable stack per block against a 4 MB wire limit. This is the product of
the published limits, not a constructed script (a 10{,}000-byte script cannot
actually fill 1{,}000 elements of 520 bytes). Block weight prices bytes on the
wire; it makes no direct statement about the stack bytes those wire bytes
are entitled to produce.

### 8.4 Merkle Tree Security

#### 8.4.1 ComputeMerkleRoot

**ComputeMerkleRoot**: $\mathcal{H}^+ \rightarrow \mathbb{H}$ (non-empty sequence of 32-byte hashes to 32-byte root hash)

**Properties**:
- Deterministic: $result(H) = result(H)$ for all $H$ (same inputs always produce same root)
- Single element: $|H| = 1 \implies result = H[0]$
- Collision resistance: $result(H_1) = result(H_2) \implies H_1 = H_2$ (assuming SHA-256 collision resistance)

**Formula** (**F_MerkleMutationRejected**):
$$result == 0$$

If any adjacent pair on an unpadded level is equal, the merkle function reports the mutation. The copy appended for an odd level is not a mutation: when no unpadded pair is equal, the result is not the mutation error.

A block whose first transaction is not a coinbase, and that contains any transaction whose witness-stripped size is exactly 64 bytes, is also classified as mutated. That block is already invalid because the first transaction is not a coinbase. The classification rejects the received bytes. It does not permanently mark the header hash invalid.

**Definition** (Bitcoin standard, double SHA-256):
1. Let $L_0 = H$ (leaf level).
2. While $|L_i| > 1$:
   - **CVE-2012-2459**: On the unpadded level, if any adjacent pair $(L_i[2j], L_i[2j+1])$ already present in $L_i$ has $L_i[2j] = L_i[2j+1]$, the block is invalid (mutation detected).
   - **Odd-duplicate rule**: If $|L_i|$ is odd, append a copy of $L_i[|L_i|-1]$. That padded copy is not a mutation.
   - **Pair-and-hash**: $L_{i+1}[j] = \text{SHA256d}(L_i[2j] \parallel L_i[2j+1])$ for $j \in [0, |L_i|/2)$.
   - Set $L_i = L_{i+1}$.
3. $\text{ComputeMerkleRoot}(H) = L_{\text{final}}[0]$.

Where $\text{SHA256d}(x) = \text{SHA256}(\text{SHA256}(x))$ (Bitcoin's standard hash).

**Theorem 8.4.1** (ComputeMerkleRoot Uniqueness): For fixed input $H$, $\text{ComputeMerkleRoot}(H)$ is uniquely determined.

*Proof*: Each step is deterministic; the algorithm terminates when $|L_i| = 1$.

**Theorem 8.5** (Merkle Tree Integrity): The [merkle root](https://en.wikipedia.org/wiki/Merkle_tree) commits to all transactions in the block.

*Proof*: The merkle root is computed as:
$$\text{MerkleRoot}(txs) = \text{ComputeMerkleRoot}(\{\text{Hash}(tx) : tx \in txs\})$$

Any change to any transaction would result in a different merkle root, assuming [SHA-256](https://en.wikipedia.org/wiki/SHA-2) is [collision-resistant](https://en.wikipedia.org/wiki/Collision_resistance).

**Theorem 8.6** (Merkle Tree Malleability): Bitcoin's merkle tree implementation is vulnerable to [CVE-2012-2459](https://cve.mitre.org/cgi-bin/cvename.cgi?name=CVE-2012-2459).

*Proof*: The vulnerability occurs when the number of hashes at a given level is odd, causing the last hash to be duplicated. This can result in different transaction lists producing the same merkle root. The implementation mitigates this by detecting when identical hashes are hashed together and treating such blocks as invalid.

**Corollary 8.1**: The merkle tree provides cryptographic commitment to transaction inclusion but requires additional validation to prevent malleability attacks.

### 8.5 Deterministic Properties

Theorems 8.5 and 8.6 are the merkle statements in [§8.4.1](#841-computemerkleroot). The determinism statements in this section are 8.5.1–8.5.3. Many consensus functions must be deterministic to ensure all nodes reach the same results.

**Theorem 8.5.1** (Proof of Work Determinism): Proof of work validation is deterministic:

$$\forall h \in \mathcal{H}: \text{CheckProofOfWork}(h) \text{ is deterministic}$$

*Proof*: The function uses only the block header and SHA256. Same header, same digest. Hash determinism is not a Z3 arithmetic obligation.

**Theorem 8.5.2** (Transaction Application Determinism): Transaction application is deterministic:

$$\forall tx \in \mathcal{TX}, us \in \mathcal{US}, h \in \mathbb{N}:$$
$$\text{ApplyTransaction}(tx, us, h) \text{ is deterministic}$$

*Proof*: Transaction application uses only the transaction, UTXO set, and height. UTXO insert/remove is not a Z3 arithmetic obligation.

**Theorem 8.5.3** (Block Connection Determinism): Block connection is deterministic:

$$\forall b \in \mathcal{B}, us \in \mathcal{US}, h \in \mathbb{N}:$$
$$\text{ConnectBlock}(b, us, h) \text{ is deterministic}$$

*Proof*: Block connection applies transactions deterministically and performs deterministic validation checks. This ensures all nodes reach the same consensus state.

## 9. Mempool Protocol

### 9.1 Mempool Validation

**AcceptToMemoryPool**: $\mathcal{TX} \times \mathcal{US} \rightarrow \{\text{accepted}, \text{rejected}\}$

**Properties**:
- Boolean result: $result \in \{\text{true}, \text{false}\}$

**Note**: Acceptance correctness: $result = \text{accepted} \implies \text{CheckTransaction}(tx) = \text{valid} \land \neg \text{IsCoinbase}(tx)$. Coinbase is always rejected.

#### 9.1.1 Transaction Finality

$\text{CheckFinalTxAtTip}(tx)$ requires that absolute lock time ($nLockTime$) and input sequence locks (BIP68/BIP112) are satisfied at the current chain tip so the transaction is not treated as non-final for relay.

**CheckFinalTxAtTip**: $\mathcal{TX} \times \mathbb{N} \times \mathbb{N} \rightarrow \{\text{true}, \text{false}\}$

Let $h$ be the current chain height and $t$ the median time past of the tip (BIP113 clock for timestamp locktimes).

**Properties**:
- Boolean result: $result \in \{\text{true}, \text{false}\}$

A transaction $tx$ is accepted to the mempool if and only if:

1. **Basic Validation**: $tx$ passes [CheckTransaction](#51-transaction-validation)
2. **Non-Coinbase**: $\neg \text{IsCoinBase}(tx)$
3. **Standard Transaction**: $\text{IsStandardTx}(tx)$ (see [§9.2](#92-standard-transaction-rules))
4. **Size Limits**: $|\text{Serialize}(tx)| \geq 65$ bytes (minimum non-witness size)
5. **Finality**: $\text{CheckFinalTxAtTip}(tx)$ (see [§9.1.1](#911-transaction-finality))
6. **Fee Requirements**: $\text{FeeRate}(tx) \geq \text{minRelayFeeRate}$
7. **SigOps Limit**: $\text{SigOpsCount}(tx) \leq \text{MAX\_STANDARD\_TX\_SIGOPS\_COST}$

### 9.2 Standard Transaction Rules

**IsStandardTx**: $\mathcal{TX} \rightarrow \{\text{true}, \text{false}\}$

**Properties**:
- Boolean result: $result \in \{\text{true}, \text{false}\}$

**Note**: Standard version: $result = \text{true} \implies tx.version \in \{1, 2\}$. Standard transaction subset: $result = \text{true} \implies \text{CheckTransaction}(tx) = \text{valid}$. A standard transaction also requires all outputs to use standard script types.

A transaction is standard if:

1. **Version**: $tx.version \in \{1, 2\}$
2. **Script Types**: All outputs use standard script types:
   - P2PKH: `OP_DUP OP_HASH160 <20-byte-hash> OP_EQUALVERIFY OP_CHECKSIG`
   - P2SH: `OP_HASH160 <20-byte-hash> OP_EQUAL`
   - P2WPKH: `OP_0 <20-byte-hash>`
   - P2WSH: `OP_0 <32-byte-hash>`
   - P2TR: `OP_1 <32-byte-hash>`
3. **Data Carrier**: a standard OP_RETURN script may be MAX_STANDARD_TX_WEIGHT / 4 bytes, which is 100,000
4. **Dust Threshold**: All outputs $\geq$ dust threshold
5. **Multisig**: $\leq$ 3 keys for bare multisig

### 9.3 Replace-By-Fee (RBF)

**ReplacementChecks**: $\mathcal{TX} \times \mathcal{TX} \rightarrow \{\text{true}, \text{false}\}$

**Properties**:
- Conservative RBF requirement: $result = \text{true} \implies \exists i \in tx_1.inputs : i.sequence < \text{SEQUENCE\_FINAL}$. Standard mode may replace an original that does not signal.
- Fee bump requirement: $result = \text{true} \implies \text{FeeRate}(tx_2) > \text{FeeRate}(tx_1)$ (higher fee rate required)
- Deterministic: $\text{ReplacementChecks}(tx_{1a}, tx_{2a}) = \text{ReplacementChecks}(tx_{1b}, tx_{2b}) \iff tx_{1a} = tx_{1b} \land tx_{2a} = tx_{2b}$
**Note**: Replacement requires $tx_1$ and $tx_2$ to conflict (share at least one input).
- Same transaction ID: $result = \text{true} \implies tx_1.id \neq tx_2.id$ (different transactions)

Transaction $tx_2$ can replace $tx_1$ if:

1. **RBF Signaling**: Conservative mode requires $tx_1$ to have an input with $nSequence < \text{SEQUENCE\_FINAL}$. Standard mode does not. `0xfffffffe` is below `SEQUENCE_FINAL`, so it is a signal.
2. **Fee Bump**: $\text{FeeRate}(tx_2) > \text{FeeRate}(tx_1)$
3. **Absolute Fee**: $\text{Fee}(tx_2) > \text{Fee}(tx_1) + \text{minRelayFee}$
4. **Conflicts**: $tx_2$ spends at least one input from $tx_1$
5. **No New Unconfirmed**: All inputs of $tx_2$ are confirmed or from $tx_1$

## 10. Network Protocol

The Bitcoin network protocol enables nodes to synchronize the blockchain and relay transactions. The protocol operates over TCP connections and uses a message-based communication system.

### 10.1 Message Types

**NetworkMessage**: $\mathcal{M} = \{\text{version}, \text{verack}, \text{addr}, \text{inv}, \text{getdata}, \text{tx}, \text{block}, \text{headers}, \text{getheaders}, \text{ping}, \text{pong}\}$

**Message Flow**:
1. **Connection**: Nodes establish TCP connections
2. **Handshake**: Exchange `version` and `verack` messages
3. **Synchronization**: Request and receive blocks/headers
4. **Transaction Relay**: Broadcast new transactions
5. **Maintenance**: Periodic `ping`/`pong` to maintain connections

```mermaid
sequenceDiagram
    participant A as Node A
    participant B as Node B
    
    Note over A,B: Connection Establishment
    A->>B: TCP Connection
    B-->>A: Connection Accepted
    
    Note over A,B: Handshake
    A->>B: version
    B->>A: version
    A->>B: verack
    B->>A: verack
    
    Note over A,B: Peer Discovery
    A->>B: getaddr
    B->>A: addr
    
    Note over A,B: Block Synchronization
    A->>B: getheaders
    B->>A: headers
    A->>B: getdata (blocks)
    B->>A: block
    
    Note over A,B: Transaction Relay
    A->>B: tx
    B->>A: inv
    A->>B: getdata (tx)
    B->>A: tx
    
    Note over A,B: Maintenance
    loop Every 2 minutes
        A->>B: ping
        B->>A: pong
    end
```

#### 10.1.1 Message Header Parsing

**MessageHeader**: 24 bytes = magic (4) ‖ command (12) ‖ payload_length (4) ‖ checksum (4)

**ParseMessage**: $\mathbb{S} \rightarrow \mathcal{M} \cup \{\text{error}\}$

Parses raw bytes into a protocol message. Rejects messages that are too short, too long, have invalid magic, unknown command, invalid checksum, or incomplete payload.

**Properties**:
- Size minimum: $|data| < 24 \implies \text{ParseMessage}(data) = \text{error}$
- Size maximum: a payload longer than 4,000,000 bytes is rejected (`MAX_PROTOCOL_PAYLOAD`)
- Checksum rejection: Invalid checksum yields error

**CalculateChecksum**: $\mathbb{S} \rightarrow [0,1]^{32}$ (first 4 bytes of double SHA256)

**Properties**:
- Checksum length: $|\text{CalculateChecksum}(payload)| = 4$

**Theorem 10.1.1** (Message Size Bounds): Valid messages satisfy $24 \leq |data|$ and a payload of at most 4,000,000 bytes.

**Theorem 10.1.2** (Checksum Rejection): $\text{checksum} \neq \text{CalculateChecksum}(\text{payload}) \implies \text{ParseMessage}(data) = \text{error}$

**Implementation Invariants**:
1. **Checksum length**: $|\text{CalculateChecksum}(payload)| = 4$
2. **Payload bounds**: $\text{payload\_length} \leq 4,000,000$

### 10.2 Connection Management

**Connection Types**:
- **Outbound**: Active connections to other nodes
- **Inbound**: Passive connections from other nodes
- **Feeler**: Short-lived connections for peer discovery
- **Block-Relay**: Connections that only relay blocks

Further P2P lifecycle and dispatch details appear with [§10.3](./ARCHITECTURE.md#103-peer-discovery) and [§10.6](./ARCHITECTURE.md#106-dandelion-k-anonymity) in [`ARCHITECTURE.md`](./ARCHITECTURE.md).

#### 10.2.1 Handshake Invariants

**HandleVersionReceived**: On receipt of `version` message, node must send `verack` only after processing. VerAck is never sent before Version.

**Note**: Version-before-VerAck ordering: $\text{VerAckSent} \implies \text{VersionReceived}$ — VerAck is only sent after Version is received and processed. This is a temporal state-machine property on protocol session state variables, not a function postcondition expressible as a Z3 arithmetic constraint.

**Theorem 10.2.1** (Handshake Ordering): Version must be received before VerAck can be sent. This ensures proper connection establishment and prevents protocol violations.

### 10.4 Block Synchronization

**GetHeaders**: Request block headers from a specific point
**Headers**: Response containing block headers
**GetBlocks**: Request block inventory (deprecated)
**Inv**: Inventory message listing available objects
**GetData**: Request specific objects (blocks, transactions)
**Block**: Full block data
**MerkleBlock**: Block with merkle proof for filtered nodes

### 10.5 Transaction Relay

**Tx**: Broadcast transaction to peers
**MemPool**: Request mempool contents
**FeeFilter**: Set minimum fee rate for transaction relay

## 11. Advanced Features

### 11.1 Segregated Witness (SegWit)

*Intuition.* SegWit changes **what counts toward block limits** without breaking old serialization for `txid`. Signature and witness material is pulled into a parallel **witness** attachment; **`txid`** still hashes the legacy-encoded body (so layered systems that depended on stable `txid` keep working), while **`wtxid`** includes the witness and drives the witness Merkle tree. **Weight** replaces naive byte size so large witnesses pay more under the limit, but the legacy 1 MB “block size” framing is superseded by the weight cap. Consensus also requires a **coinbase witness commitment** linking the block’s witness transaction Merkle root to the header-derived chain structure, so miners cannot silently omit or swap witness data compatible with the same `txid` set.

**Witness Data**: $\mathcal{W} = \mathbb{S}^*$ (stack of witness elements)

**Witness Merkle (BIP141)**: The commitment uses the **witness transaction id (wtxid)** merkle tree (not a hash of raw witness stacks). Let $\text{wtxid}(tx)$ be this 32-byte hash: the coinbase wtxid is $0^{32}$; for any other transaction, $\text{wtxid}(tx) = \text{txid}(tx)$ only when no input has a witness item at all, and $\text{wtxid}(tx) = \text{SHA256d}(\text{SerializeWithWitness}(tx))$ when any input has a witness item, including one empty item.

$$\text{WitnessRoot} = \text{ComputeMerkleRoot}(\{\text{wtxid}(tx_i) : i \in [0, |block.transactions|)\})$$

**Witness commitment output (BIP141)**: The 32-byte value in the coinbase OP_RETURN is $\text{SHA256d}(\text{WitnessRoot} \,\parallel\, \text{WitnessReservedValue})$, where $\text{WitnessReservedValue}$ is the 32-byte item in the coinbase input’s witness stack, not the raw $\text{WitnessRoot}$ alone. A commitment whose coinbase witness does not contain that one 32-byte item is invalid. The missing item is not replaced by $0^{32}$.

**Weight Calculation** (BIP141):  
$$\text{Weight}(tx) = 3 \times |\text{Serialize}(tx \setminus witness)| + |\text{Serialize}(tx)|$$

**HashWitness**: $\mathcal{W} \rightarrow \mathbb{H}$

Hashes witness data to a 32-byte digest for inclusion in the witness Merkle tree.

**Properties**:
- Hash output: produces 32-byte hash for comparison

**CountWitnessSigOps**: $\mathcal{TX} \times \mathcal{W}^* \times \mathcal{US} \times \mathbb{N} \rightarrow \mathbb{N}$

Counts witness signature operations for the cost term in [§5.2.2](#522-signature-operation-counting). A coinbase contributes 0. A 20-byte version-0 program contributes 1. A 32-byte version-0 program contributes $\text{CountSigOpsInScript}$ of its last witness item, with accurate multisig counting, or 0 when the witness is empty. Version 1 contributes 0.

**Properties**:
- Coinbase zero: $\text{IsCoinbase}(tx) \implies result = 0$

#### 11.1.1 Weight and Size Calculations

**CalculateTransactionWeight**: $\mathcal{TX} \times \mathcal{W}^? \rightarrow \mathbb{N}$

**Properties**:
- Non-negative: $result \geq 0$

**Note**: Weight formula: $result = 3 \times \text{BaseSize}(tx) + \text{TotalSize}(tx, w)$ (BIP141). Weight bounds: $result \leq W_{\text{max\_tx\_weight}}$ for valid transactions. Witness increases weight.

For transaction $tx$ and witness $w$:

$$\text{CalculateTransactionWeight}(tx, w) = 3 \times \text{BaseSize}(tx) + \text{TotalSize}(tx, w)$$

**Theorem 11.1.1** (Weight Formula Equivalence):
$$3 \times |\text{non-witness}| + |\text{total}|
= 4 \times |\text{non-witness}| + |\text{witness}|$$

*Proof*: $|\text{total}| = |\text{non-witness}| + |\text{witness}|$, so
$3B + (B+W) = 4B + W$. The first form is how a legacy block of $n$ bytes
maps to the weight cap ($4n$). The second states the pricing: non-witness
bytes cost 4 weight units, witness bytes cost 1.

**Formula** (**F_WeightEquiv**):
$$result == 4 * base + wit$$

Under $total = base + wit$, when $0 \leq base \leq W_{max}$ and $0 \leq wit \leq W_{max}$, $3 \times base + total = 4 \times base + wit$. **F_WeightToVSizeFloor** / **F_WeightToVSizeCeiling**
are a different claim.

> Lock. `_verify_f_weight_equiv`.

**Formula** (**F_StrippedSizeCountsScripts**):
$$result \geq script_sig + script_pubkey$$

The stripped size counts every byte of `script_sig` and `script_pubkey`. A one-byte length placeholder with the script bytes omitted is not the stripped size, so a block of large scripts stays under the weight limit only when those bytes are actually absent.

> Lock. `_verify_f_stripped_size_counts_scripts`.

Where:
- $result = |\text{Serialize}(tx \setminus witness)|$ (transaction size without witness data)
- $result = |\text{Serialize}(tx)|$ (transaction size with witness data)

**WeightToVSize**: $\mathbb{N} \rightarrow \mathbb{N}$

**Properties**:
- Ceiling division: $result = \lceil weight / 4 \rceil = (weight + 3) / 4$
- Lower bound: $result \geq weight / 4$
- Upper bound: $result \leq (weight / 4) + 1$
- Zero weight: $weight = 0 \implies result = 0$
- Exact division: $weight \bmod 4 = 0 \implies result = weight / 4$

For weight $weight$:

$$\text{WeightToVSize}(weight) = \lceil weight / 4 \rceil$$

Implemented as: $\text{WeightToVSize}(weight) = (weight + 3) / 4$ (integer ceiling division).

**CalculateBlockWeight**: $\mathcal{B} \times \mathcal{W}^* \rightarrow \mathbb{N}$

For block $b$ and witnesses $w_1, \ldots, w_n$:

$$\text{CalculateBlockWeight}(b, w_1, \ldots, w_n) = 4 \times \bigl(80 + |\text{CompactSize}(|b.\text{transactions}|)|\bigr) + \sum_{i=1}^{|b.\text{transactions}|} \text{CalculateTransactionWeight}(b.\text{transactions}[i], w_i)$$

The header is 80 bytes. The transaction count is a CompactSize. Both are non-witness bytes, so each contributes four times its length. $|\text{CompactSize}(n)|$ is 1 when $n < 253$, 3 when $n \le 65{,}535$, 5 when $n \le 2^{32}-1$, and 9 otherwise. One transaction adds $4 \times (80 + 1) = 324$ before its own weight.

**Block Weight Limit**: For block $b$:

$$\text{CalculateBlockWeight}(b, w_1, \ldots, w_n) \leq W_{max}$$

Where $W_{max} = 4,000,000$ (MAX_BLOCK_WEIGHT).

**Formula** (**F_WeightToVSizeFloor**):
$$result \geq weight / 4$$

The virtual size (vsize) is at least the floor of weight divided by 4: $\text{vsize} = \lceil weight/4 \rceil \geq \lfloor weight/4 \rfloor$. Ceiling division is always ≥ floor division.

**Formula** (**F_WeightToVSizeCeiling**):
$$result \leq weight / 4 + 1$$

The virtual size is at most one more than the floor of weight divided by 4: $\lceil weight/4 \rceil \leq \lfloor weight/4 \rfloor + 1$. This bounds the ceiling to within 1 of the floor. Together with F_WeightToVSizeFloor, this characterizes ceiling division exactly.

#### 11.1.2 Witness Structure Validation

**ValidateSegWitWitnessStructure**: $\mathcal{W} \rightarrow \{\text{true}, \text{false}\}$

**Properties**:
- Boolean result: $result \in \{\text{true}, \text{false}\}$

**Note**: Element size bounds: $result = \text{true} \iff \forall e \in w : |e| \leq 520$. Empty witness: $|w| = 0 \implies result = \text{true}$. This predicate is not the P2WSH spend rule. It rejects a witness script longer than 520 bytes. Connect and `ValidateSegWitBlock` do not call it. A P2WSH spend applies 520 bytes to every witness element except the last. The last element is the witness script and is limited by the 10,000-byte script size. P2WPKH applies 520 bytes to both elements.

For witness $w$:

$$\text{ValidateSegWitWitnessStructure}(w) = \forall e \in w : |e| \leq 520$$

Where 520 is the maximum length of a witness element this predicate accepts.

**IsWitnessEmpty**: $\mathcal{W} \rightarrow \{\text{true}, \text{false}\}$

**Properties**:
- Empty definition: $result = \text{true} \iff |w| = 0$

For witness $w$:

$$\text{IsWitnessEmpty}(w) = (|w| = 0)$$

**Formula** (**F_WitnessEmptyByLength**):
$$result == true$$

When the witness stack has zero elements ($|w| = 0$), IsWitnessEmpty always returns true. The outer emptiness check `is_empty()` returns true immediately.

**Formula** (**F_WitnessStackNullByLength**):
$$(len == 0) == result$$

A witness stack is absent exactly when it has no items. One empty item is still present.

> Lock. `_verify_f_witness_stack_null_by_length`.

A witness item, including one empty item, on an input that does not spend a witness program fails that spend.

An input that spends a witness program directly, not through P2SH, has an empty scriptSig when `SCRIPT_VERIFY_WITNESS` is set. One byte of scriptSig fails that spend, whatever the program's version. A nested spend is the other case: its scriptSig is the canonical push of the redeem script ([§11.1.8](#1118-nested-segwit-p2wsh-in-p2sh-p2wpkh-in-p2sh)).

#### 11.1.3 Witness Program Extraction

**ExtractWitnessVersion**: $\mathbb{S} \rightarrow \{\text{None}, \text{SegWitV0}, \text{TaprootV1}\}$

**Note**: A canonical program has $|s| \ge 4$, a direct push $s[1] \in \{0x02,\ldots,0x28\}$ (length 2 through 40), and $|s| = 2 + s[1]$. `00 14` is not canonical. SegWitV0: $s[0] = 0x00$. TaprootV1: $s[0] = 0x51$. Any other version byte is None.

For script $s$:

$$\text{ExtractWitnessVersion}(s) = \begin{cases}
\text{SegWitV0} & \text{if } s \text{ is canonical} \land s[0] = 0x00 \\
\text{TaprootV1} & \text{if } s \text{ is canonical} \land s[0] = 0x51 \\
\text{None} & \text{otherwise}
\end{cases}$$

**ExtractWitnessProgram**: $\mathbb{S} \times \{\text{SegWitV0}, \text{TaprootV1}\} \rightarrow \mathbb{S}^?$

**Note**: $result = \text{Some}(p)$ exactly when $s$ is a canonical program, and then $p = s[2..|s|]$ with $2 \le |p| \le 40$. The version argument does not select the bytes. A 20-byte or 32-byte push is one case of that range. Defined-program lengths are `ValidateWitnessProgramLength`.

For script $s$ and version $v$:

$$\text{ExtractWitnessProgram}(s, v) = \begin{cases}
s[2..|s|] & \text{if } s \text{ is canonical} \\
\text{None} & \text{otherwise}
\end{cases}$$

**ValidateWitnessProgramLength**: $\mathbb{S} \times \{\text{SegWitV0}, \text{TaprootV1}\} \rightarrow \{\text{true}, \text{false}\}$

**Properties**:
- Valid program length: $result = \text{true} \implies |p| > 0$
- SegWit length: $result = \text{true} \iff |p| = 20 \lor |p| = 32$
- Taproot length: $result = \text{true} \iff |p| = 32$

For program $p$ and version $v$:

$$\text{ValidateWitnessProgramLength}(p, v) = \begin{cases}
|p| = 20 \lor |p| = 32 & \text{if } v = \text{SegWitV0} \\
|p| = 32 & \text{if } v = \text{TaprootV1} \\
\text{false} & \text{otherwise}
\end{cases}$$

**Formula** (**F_WitnessProgramLength20Valid**):
$$result == true$$

When the witness program length is exactly 20 bytes, ValidateWitnessProgramLength returns true (P2WPKH).

**Formula** (**F_WitnessProgramLength32Valid**):
$$result == true$$

When the witness program length is exactly 32 bytes, ValidateWitnessProgramLength returns true (P2WSH or P2TR).

**Formula** (**F_WitnessProgramLengthInvalid**):
$$result == false$$

When the witness program length is neither 20 nor 32 bytes, ValidateWitnessProgramLength returns false (invalid length).

A witness program version byte is `OP_0` ($0$) or `OP_1` through `OP_16` ($81$ through $96$). `OP_1NEGATE` ($79$) and `OP_RESERVED` ($80$) are ordinary opcodes. A native version-1 32-byte program is spent under the block script mask, including before height 709,632. That height is not the spending gate.

**Formula** (**F_WitnessVersionRejected**):
$$result == false$$

When `op` is 79 (`OP_1NEGATE`) or 80 (`OP_RESERVED`), the opcode is not a witness version.

> Lock. `_verify_f_witness_version_rejected`.

**Formula** (**F_WitnessVersionAccepted**):
$$result == true$$

When `op` is 0 (`OP_0`), 81 (`OP_1`), or 96 (`OP_16`), the opcode is a witness version.

> Lock. `_verify_f_witness_version_accepted`.

**Formula** (**F_WitnessPayloadByte**):
$$result == (byte * (byte - 128) != 0)$$

A one-byte payload, $0 \leq byte < 2^{8}$, is a true program exactly when that byte is neither `0x00` nor `0x80`.

> Lock. `_verify_f_witness_payload_byte`.

**Formula** (**F_WitnessPayloadEmpty**):
$$result = 0$$

An empty payload is not a true program.

> Lock. `_verify_f_witness_payload_empty`.

`prefix_nonzero` is nonzero when any byte before the last is nonzero. The payload is a true program exactly when its length is at least one and either that prefix is nonzero or the last byte is neither 0 nor 128. That covers an empty payload, a zero payload of any length, and a negative zero of any length. An upgradable witness program also requires an empty scriptSig, the witness flag, and a clear discourage flag.

**Formula** (**F_CastToBoolSummary**):
$$result == (len >= 1 && (prefix_nonzero != 0 || (last != 0 && last != 128)))$$

> Lock. `_verify_f_cast_to_bool_summary`.

**Formula** (**F_UpgradableProgramShape**):
$$result == (script_sig_len == 0 && witness_flag != 0 && discourage == 0 && len >= 1 && (prefix_nonzero != 0 || (last != 0 && last != 128)))$$

The program accepts exactly when those gates are open and the payload summary is true.

> Lock. `_verify_f_upgradable_program_shape`.

#### 11.1.4 Witness Merkle Root

**ComputeWitnessMerkleRoot**: $\mathcal{B} \times \mathcal{W}^* \rightarrow \mathbb{H}$

**Definition** (BIP141 wtxid tree): For each transaction index $i$, define the leaf hash $L_i$:

- $L_0 = 0^{32}$ (coinbase wtxid is fixed to zero).
- For $i > 0$: let $w^{(i)}$ be the witness stacks for transaction $i$. The leaf is the txid, using **legacy** serialization, only when no input has a witness item at all. Otherwise $L_i = \text{SHA256d}(\text{SerializeWithWitness}(b.\text{transactions}[i], w^{(i)}))$. One empty item is still a witness item.

$$\text{ComputeWitnessMerkleRoot}(b, w_1, \ldots, w_n) = \text{ComputeMerkleRoot}(\{L_0, L_1, \ldots, L_{|b.\text{transactions}|-1}\})$$

**Properties**:
- Hash output: produces 32-byte hash for comparison
- Non-empty block: $|b.\text{transactions}| > 0$ (requires at least one transaction)
- CVE-2012-2459 guard: validates template hash matches expected value (odd-duplicate rejection per §8.4.1)

#### 11.1.5 Witness Commitment Validation

**ValidateWitnessCommitment**: $\mathcal{TX} \times \mathbb{H} \times \mathcal{W}^* \rightarrow \{\text{true}, \text{false}\}$

**Properties**:
- Boolean result: $result \in \{\text{true}, \text{false}\}$

**Inputs**: coinbase transaction $tx$, computed witness merkle root $r$, and the coinbase transaction’s witness stacks (to obtain the **witness reserved value**).

Let $n$ be the coinbase witness reserved value. It is present only when the coinbase witness is exactly one stack of one 32-byte item. A missing stack, an empty stack, or any other shape is not $0^{32}$.

Let $c = \text{SHA256d}(r \,\parallel\, n)$ (64-byte preimage) when $n$ is present. A valid witness commitment output stores $c$ (not $r$ alone).

**OP_RETURN format** (BIP141): `OP_RETURN` `0x24` `0xaa21a9ed` $\parallel\, c$. The push is 36 bytes (4-byte magic + 32-byte $c$). That length is the push, not a maximum. Bytes after the 32-byte commitment still match.

Consensus invokes $\text{ValidateWitnessCommitment}$ on the block’s coinbase ($b.\text{transactions}[0]$) after coinbase structure rules pass; the helper itself does not re-check $\text{IsCoinbase}$. With no commitment output the helper returns true. Block connection then rejects a witness item, including one empty item. With a commitment output, the helper returns true only when $n$ is present and the last matching output stores $c$.

The digest is `implied_hash(root, nonce)`. Both the witness root and the reserved nonce are inputs. The compression function stays uninterpreted, so two different preimages are not claimed to have different digests.

Block connection accepts a missing commitment output only when no input has a witness item. One empty item is still a witness item. It accepts a commitment output only when the reserved item is 32 bytes and the stored word equals that digest.

**Formula** (**F_WitnessCommitmentShape**):
$$result == ((has_commitment == 0 && any_witness == 0) || (has_commitment != 0 && reserved_len == 32 && stored == implied_hash(root, nonce)))$$

> Lock. `_verify_f_witness_commitment_shape`.

$$\text{ValidateWitnessCommitment}(tx, r, w_{cb}) = \text{true} \iff \neg \exists \text{ commitment output} \lor (n \text{ is one 32-byte item} \land \text{ExtractCommitment}(o_{\text{last}}) = c)$$

Where $\text{ExtractCommitment}(spk)$ returns the 32-byte hash after the BIP141 magic prefix when $spk$ matches the standard witness commitment pattern; otherwise undefined.

#### 11.1.6 SegWit Transaction Detection

**IsSegWitTransaction**: $\mathcal{TX} \rightarrow \{\text{true}, \text{false}\}$

**Properties**:
- Boolean result: $result \in \{\text{true}, \text{false}\}$

**Note**: Output detection: $result = \text{true} \iff \exists o \in tx.\text{outputs} : \text{IsSegWitOutput}(o.\text{scriptPubkey})$. This predicate does not reject a transaction that spends a witness program and creates no v0 output, and it does not gate `SCRIPT_VERIFY_WITNESS`.

For transaction $tx$:

$$\text{IsSegWitTransaction}(tx) = \exists o \in tx.\text{outputs} : \text{IsSegWitOutput}(o.\text{scriptPubkey})$$

Where $\text{IsSegWitOutput}(spk) = (|spk| \in \{22, 34\}) \land (spk[0] = 0x00) \land ((spk[1] = 0x14) \lor (spk[1] = 0x20))$

#### 11.1.7 Block Validation

**ValidateSegWitBlock**: $\mathcal{B} \times \mathcal{W}^* \times \mathbb{N} \rightarrow \{\text{valid}, \text{invalid}\}$

(Parameters: block $b$, per-transaction witness data $w_1,\ldots,w_n$, maximum block weight $W_{\text{max}}$.)

**Properties**:
- Boolean result: $result \in \{\text{true}, \text{false}\}$

**Note**: Witness commitment (when present) must satisfy §11.1.5. Block weight must not exceed $W_{\text{max}}$.

$$\text{ValidateSegWitBlock}(b, w_1, \ldots, w_n, W_{\text{max}}) = \begin{cases}
\text{valid} & \text{if } \text{CalculateBlockWeight}(\ldots) \leq W_{\text{max}} \land \text{ValidateWitnessCommitment}(b.\text{transactions}[0], r, w_1) \\
\text{invalid} & \text{otherwise}
\end{cases}$$

After SegWit activation, a witness item on any input, including one empty item, requires a coinbase commitment output, and that output requires one 32-byte reserved value. Witness bytes before activation are rejected. With no witness item and no commitment output, [§11.1.5](#1115-witness-commitment-validation) returns true.

#### 11.1.8 Nested SegWit (P2WSH-in-P2SH, P2WPKH-in-P2SH)

**Nested SegWit**: SegWit outputs can be wrapped in P2SH, creating nested SegWit transactions.

**P2WPKH-in-P2SH**: Pay-to-Witness-Public-Key-Hash wrapped in P2SH

For P2WPKH-in-P2SH:
- **Redeem Script Format**: $[0x00, 0x14, h_{20}]$ where $h_{20} \in \{0,1\}^{160}$
  - $0x00$ is OP_0
  - $0x14$ is push 20 bytes
  - $h_{20}$ is the 20-byte pubkey hash
- **Witness**: Contains signature and public key (2 elements)
- **Validation**: Witness program is 20 bytes, witness contains signature + pubkey

**P2WSH-in-P2SH**: Pay-to-Witness-Script-Hash wrapped in P2SH

For P2WSH-in-P2SH:
- **Redeem Script Format**: $[0x00, 0x20, h_{32}]$ where $h_{32} \in \{0,1\}^{256}$
  - $0x00$ is OP_0
  - $0x20$ is push 32 bytes
  - $h_{32}$ is the 32-byte script hash
- **Witness**: Contains witness script as last element
- **Validation**: Witness program is 32 bytes, witness script (last witness element) must hash to program

**Nested SegWit Detection**: $\text{IsNestedSegWit}(redeem) = (|redeem| = 2 + redeem[1]) \land (redeem[0] = 0x00) \land ((redeem[1] = 0x14) \lor (redeem[1] = 0x20))$. The script is 22 bytes when the second byte is $0x14$, and 34 bytes when it is $0x20$.

**Theorem 11.1.2** (Nested SegWit SigVersion): P2WSH-in-P2SH and P2WPKH-in-P2SH witness validation uses $\text{SigVersion} = \text{WitnessV0}$ and BIP143 sighash. $\text{SCRIPT\_VERIFY\_WITNESS\_PUBKEYTYPE}$ ($0x8000$) is the policy rule that a v0 witness public key be compressed. It is not a block flag, and it does **not** select Tapscript semantics for nested SegWit v0 spends.

*Proof*: Witness program validation dispatches v0 programs to WitnessV0 regardless of WITNESS_PUBKEYTYPE; Tapscript applies only to v1 P2TR witness programs (BIP341).

**Formula** (**F_NestedRedeemPushCanonical**):
$$result == false$$

The scriptSig of a nested witness spend is the canonical push of the redeem script and nothing else. A 22-byte or 34-byte redeem uses a direct push. `OP_PUSHDATA1` of that redeem fails.

> Lock. `_verify_f_nested_redeem_push_canonical`.

**Formula** (**F_P2shUnknownWitnessSucceeds**):
$$result == true$$

A P2SH redeem that is a witness program, but not a 20-byte or 32-byte version-0 program, is not taproot. With the discourage-upgradable flag clear and a canonical redeem push, the spend succeeds and the witness bytes are ignored. An invalid version-0 length still fails.

> Lock. `_verify_f_p2sh_unknown_witness_succeeds`.

**Activation**: Witness data on the block, the witness commitment, and `NULLDUMMY` use block 481,824 (mainnet). Spending a witness program follows the block script mask.

#### 11.1.9 BIP143 Witness Sighash (ComputeWitnessSignatureHash)

**ComputeWitnessSignatureHash**: $\mathcal{TX} \times \mathbb{N} \times \mathbb{S} \times \mathbb{Z} \times \mathbb{N}_{8} \rightarrow \mathbb{H}$

Computes the signature hash for a SegWit v0 input (P2WPKH, P2WSH). The preimage below is the hash input. It omits $\text{scriptSig}$ and includes the amount of the spent output.

**Preimage structure** (BIP 143 byte layout):
$$\text{Preimage} = \text{nVersion}\_{32} \parallel \text{hashPrevouts}\_{256} \parallel \text{hashSequence}\_{256} \parallel \text{outpoint}\_{288} \parallel \text{varint}(|\text{scriptCode}|) \parallel \text{scriptCode} \parallel \text{amount}\_{64} \parallel \text{nSequence}\_{32} \parallel \text{hashOutputs}\_{256} \parallel \text{nLockTime}\_{32} \parallel \text{sighashType}\_{32}$$

**Precomputed hashes**:
- $\text{hashPrevouts} = \text{SHA256d}(\text{concat}(\text{prevout}_i : i \in \text{inputs}))$ (or $0^{256}$ if ANYONECANPAY)
- $\text{hashSequence} = \text{SHA256d}(\text{concat}(\text{sequence}_i : i \in \text{inputs}))$, or $0^{256}$ if ANYONECANPAY is set or the base type is NONE or SINGLE
- $\text{hashOutputs} = \text{SHA256d}(\text{concat}(\text{output}_j : j \in \text{included outputs}))$. NONE uses $0^{256}$. SINGLE uses the output at the input index, or $0^{256}$ when that output does not exist.

**Sighash type handling**:
- SIGHASH_ALL (0x01): all outputs included
- SIGHASH_NONE (0x02): no outputs; hashOutputs = $0^{256}$; hashSequence = $0^{256}$
- SIGHASH_SINGLE (0x03): output at the input index, or $0^{256}$ when that output does not exist; hashSequence = $0^{256}$
- ANYONECANPAY (0x80): only the signing input; hashPrevouts and hashSequence are $0^{256}$

**Definition**:
$$\text{ComputeWitnessSignatureHash}(tx, i, scriptCode, amount, type) = \text{SHA256d}(\text{Preimage})$$

**Note**: Hash length: $|\text{ComputeWitnessSignatureHash}(\ldots)| = 32$. Amount binding: signature commits to UTXO value (replay protection across outputs).

**Theorem 11.1.4** (BIP143 Sighash Determinism): For fixed $(tx, i, scriptCode, amount, type)$, $\text{ComputeWitnessSignatureHash}$ is uniquely determined.

*Proof*: Preimage is deterministic from inputs; SHA256d is deterministic. Thus the hash is unique.

#### 11.1.9.1 DeriveWitnessScriptCode (BIP143 scriptCode)

**DeriveWitnessScriptCode**: $\mathbb{S} \times \mathbb{S}^? \rightarrow \mathbb{S}$

**Properties**:
- P2WPKH length: $|result| = 25$ when $|program| = 22$

Derives the $\text{scriptCode}$ argument of $\text{ComputeWitnessSignatureHash}$ for SegWit v0 inputs. It is not the witness program on the output. It is the script committed in that preimage.

**P2WPKH** (native or nested in P2SH): witness program is `OP_0 PUSH_20 <20-byte-pubkey-hash>` (22 bytes). The scriptCode is the P2PKH expansion:

$$\text{DeriveWitnessScriptCode}(program, \_) = \texttt{OP\_DUP OP\_HASH160} \parallel \texttt{0x14} \parallel h_{20} \parallel \texttt{OP\_EQUALVERIFY OP\_CHECKSIG}$$

(25 bytes total; $h_{20}$ is the 20-byte pubkey hash from the program.)

**P2WSH** (native or nested in P2SH): witness program is `OP_0 PUSH_32 <32-byte-hash>` (34 bytes). The derived script is the **witness script** (last element of the input witness stack). While that script executes, the preimage scriptCode is the suffix that starts after the last executed OP_CODESEPARATOR. If none has executed, the suffix is the whole witness script. An OP_CODESEPARATOR in an unexecuted branch does not move the suffix.

$$\text{DeriveWitnessScriptCode}(program, witnessScript) = \text{the suffix of } witnessScript \text{ after the last executed OP\_CODESEPARATOR}$$

**Properties**:
- P2WPKH length: $|result| = 25$ when $|program| = 22$ and $program[0] = 0x00$, $program[1] = 0x14$
- P2WSH: $result$ is the suffix after the last executed $\text{OP\_CODESEPARATOR}$ when $|program| = 34$ and $program[0] = 0x00$, $program[1] = 0x20$. The suffix is the whole witness script only when none has executed.
- Distinct from program: for P2WPKH, $|result| \neq |program|$ ($25 \neq 22$)

**Theorem 11.1.3** (P2WPKH scriptCode): Using the raw 22-byte witness program as BIP143 scriptCode for P2WPKH is incorrect; implementations must expand to the P2PKH script above.

*Proof*: For a 22-byte program, $\text{DeriveWitnessScriptCode}$ is the 25-byte script above, not the program. $\text{ComputeWitnessSignatureHash}$ commits to that $\text{scriptCode}$.

### 11.2 Taproot

**Taproot Output**: P2TR script `OP_1 <32-byte-hash>`

**P2TR Script Format**: $\text{P2TR} = [0x51, 0x20, h_{32}]$ where $h_{32} \in \{0,1\}^{256}$

**P2TR Detection**: $\text{IsP2TR}(spk) = (|spk| = 34) \land (spk[0] = 0x51) \land (spk[1] = 0x20)$

**Empty ScriptSig Requirement**: For Taproot transactions, scriptSig must be empty:

$$\forall tx \in \mathcal{TX}, i \in \mathbb{N} : \text{IsP2TR}(tx.\text{outputs}[j].\text{scriptPubkey}) \land tx.\text{inputs}[i].\text{prevout} = (txid, j) \implies tx.\text{inputs}[i].\text{scriptSig} = \emptyset$$

**Key Aggregation**: 
$$\text{OutputKey} = \text{InternalPubKey} + \text{TaprootTweak}(\text{MerkleRoot}) \times G$$

**TaprootActivationHeight**: $\text{Network} \rightarrow \mathbb{N}$

Returns the block height at which Taproot (BIP341) activated on each network.

**Formula** (**F_TaprootActivationMainnet**):
$$result == 709632$$

On mainnet ($\text{network} = 0$), TaprootActivationHeight returns 709,632 exactly.

**Formula** (**F_TaprootActivationTestnet**):
$$result == 2011968$$

On testnet ($\text{network} = 1$), TaprootActivationHeight returns 2,011,968 exactly.

**Formula** (**F_TaprootActivationRegtest**):
$$result == 0$$

On regtest ($\text{network} = 2$), TaprootActivationHeight returns 0 (immediate activation).

**Script Path**: Alternative spending path using merkle proof

**ValidateTaprootWitnessStructure**: $\mathcal{W} \times \{\text{true}, \text{false}\} \rightarrow \{\text{true}, \text{false}\}$

Checks that a Taproot spend's witness stack is well-formed: a key-path spend is one element of 64 or 65 bytes, and a 65-byte element must not end in `0x00`; a script-path spend requires at least a script and a control block.

**Properties**:
- Boolean result: $result \in \{\text{true}, \text{false}\}$

**Note**: Empty witness fails: $|w| = 0 \implies result = \text{false}$.

#### 11.2.1 Taproot Script Validation

**ValidateTaprootScript**: $\mathbb{S} \rightarrow \{\text{true}, \text{false}\}$

For script $s$:

$$\text{ValidateTaprootScript}(s) = (|s| = 34) \land (s[0] = 0x51) \land (s[1] = 0x20)$$

**Properties**:
- Boolean result: $result \in \{\text{true}, \text{false}\}$

**Note**: $result = \text{true} \iff |s| = 34 \land s[0] = 0x51 \land s[1] = 0x20$. Scripts of other lengths are always invalid.

**ExtractTaprootOutputKey**: $\mathbb{S} \rightarrow \{[0,1]^{256}\}^?$

**Note**: Key extraction: $result = \text{Some}(k) \implies \text{ValidateTaprootScript}(s) = \text{true}$ and $|k| = 32$.

For script $s$:

$$\text{ExtractTaprootOutputKey}(s) = \begin{cases}
s[2..34] & \text{if } \text{ValidateTaprootScript}(s) \\
\text{None} & \text{otherwise}
\end{cases}$$

**IsTaprootOutput**: $\mathcal{T} \rightarrow \{\text{true}, \text{false}\}$

**Properties**:
- Output detection: $result = \text{true} \iff \text{ValidateTaprootScript}(o.scriptPubkey) = \text{true}$
- Script validation: $result = \text{true} \implies |o.scriptPubkey| = 34 \land o.scriptPubkey[0] = 0x51$

For transaction output $o$:

$$\text{IsTaprootOutput}(o) = \text{ValidateTaprootScript}(o.\text{scriptPubkey})$$

**Theorem 11.2.1** (Taproot Empty ScriptSig): Taproot transactions require empty scriptSig for all inputs spending P2TR outputs.

*Proof*: Taproot validation happens entirely through witness data (key path or script path). The scriptPubKey `OP_1 <32-byte-hash>` is not executable as a script, so scriptSig must be empty. If scriptSig is non-empty, validation fails before witness processing. The same output is spent under the block script mask. Height 709,632 is not that gate.

**Formula** (**F_TaprootOutputScriptLengthInvalid**):
$$result == false$$

When the scriptPubKey is not exactly 34 bytes, IsTaprootOutput always returns false. The P2TR format requires $|spk| = 34$ (1 byte OP_1 + 1 byte push + 32 bytes key).

#### 11.2.2 Taproot Key Operations

**ComputeTaprootTweak**: $[0,1]^{256} \times \mathbb{H} \rightarrow [0,1]^{256}$

**Properties**:
- Tweak length: $result = t \implies |t| = 32$ (32-byte tweak)
- Hash property: $result$ uses tagged hash for domain separation

For internal public key $pk$ and merkle root $root$:

$$\text{ComputeTaprootTweak}(pk, root) = \text{TaggedHash}(\text{"TapTweak"}, pk, root)$$

Where $\text{TaggedHash}(\text{tag}, \text{data}) = \text{SHA256}(\text{SHA256}(\text{tag}) \parallel \text{SHA256}(\text{tag}) \parallel \text{data})$.

**ValidateTaprootKeyAggregation**: $[0,1]^{256} \times [0,1]^{256} \times \mathbb{H} \rightarrow \{\text{true}, \text{false}\}$

**Properties**:
- Key aggregation correctness: $result = \text{true} \iff out = pk + \text{ComputeTaprootTweak}(pk, root) \times G$
- Elliptic curve operation: $result$ validates elliptic curve point addition

For internal public key $pk$, output key $out$, and merkle root $root$:

$$\text{ValidateTaprootKeyAggregation}(pk, out, root) = (out = pk + \text{ComputeTaprootTweak}(pk, root) \times G)$$

The low bit of the control block's first byte is the output key's Y parity, and it is checked with this tweak. The rest of that byte is the leaf version.

#### 11.2.3 Taproot Script Path

**ValidateTaprootScriptPath**: $\mathbb{S} \times [\mathbb{H}]^* \times [0,1]^{256} \rightarrow \{\text{true}, \text{false}\}$

**Properties**:
- Merkle proof validation: $result = \text{true} \iff \text{ComputeScriptMerkleRoot}(s, proof, v) = root$
- Script path correctness: $result$ validates script is in Taproot merkle tree

For script $s$, merkle proof $proof$, and expected merkle root $root$:

$$\text{ValidateTaprootScriptPath}(s, proof, root) = \begin{cases}
\text{true} & \text{if } \text{ComputeScriptMerkleRoot}(s, proof, v) = root \\
\text{false} & \text{otherwise}
\end{cases}$$

where $v$ is the leaf version. Tapscript uses $v = \texttt{0xc0}$. A leaf version other than $\texttt{0xc0}$ passes once its place in the tree is shown, and its script is not run.

**ComputeScriptMerkleRoot**: $\mathbb{S} \times [\mathbb{H}]^* \times \mathbb{N}_{8} \rightarrow \mathbb{H}$

Computes the Taproot script merkle root from a leaf script and merkle proof using BIP 341 TapLeaf and TapBranch tagged hashes.

**TapLeaf Hash** (BIP 341):
$$\text{TapLeafHash}(v, s) = \text{TaggedHash}(\texttt{"TapLeaf"}, v \parallel \text{CompactSize}(\lvert s \rvert) \parallel s)$$

where $v \in \{0,\ldots,255\}$ is the leaf version, $s \in \mathbb{S}$ is the script, and $\text{CompactSize}$ encodes the script length per Bitcoin varint.

**TapBranch Hash** (BIP 341):
$$\text{TapBranchHash}(h_L, h_R) = \text{TaggedHash}(\texttt{"TapBranch"}, h_L \parallel h_R)$$

where $h_L, h_R \in \mathbb{H}$ are 32-byte hashes. For sibling ordering: $(h_{\text{left}}, h_{\text{right}}) = (\min(h_{\text{current}}, h_{\text{proof}}), \max(h_{\text{current}}, h_{\text{proof}}))$ (lexicographic order).

**Definition** (iterative, BIP 341):

$$h_0 = \text{TapLeafHash}(v, s)$$

For $j = 0, \ldots, |proof|-1$:
$$(h_L, h_R) = (\min(h_j, proof[j]), \max(h_j, proof[j])) \quad \text{(lexicographic order)}$$
$$h_{j+1} = \text{TapBranchHash}(h_L, h_R)$$

$$\text{ComputeScriptMerkleRoot}(s, proof, v) = h_{|proof|}$$

**Properties**:
- Hash length: $result = h \implies |h| = 32$
- Root length: $|result| = 32$

**Theorem 11.2.2** (Script Merkle Root Uniqueness): For fixed script $s$, proof $proof$, and leaf version $v$, $\text{ComputeScriptMerkleRoot}(s, proof, v)$ is uniquely determined.

*Proof*: TapLeafHash and TapBranchHash are deterministic cryptographic hash functions. The iterative construction processes each proof element in order; sibling ordering is fixed by lexicographic comparison. Thus the computation is deterministic and produces a unique 32-byte root.

#### 11.2.4 Taproot Witness Structure

**ValidateTaprootWitnessStructure**: $\mathcal{W} \times \{\text{true}, \text{false}\} \rightarrow \{\text{true}, \text{false}\}$

**Properties**:
- Boolean result: $result \in \{\text{true}, \text{false}\}$

**StripTaprootAnnex**: $\mathcal{W} \rightarrow \mathcal{W} \times \mathbb{H}^?$

**Properties**:
- Boolean tuple: $result = (w', h) \implies |w'| \leq |w|$

Optional BIP341 annex: when $|w| \geq 2$ and the last witness element begins with byte $0x50$, remove it before key/script-path dispatch and compute the annex sighash component $\text{SHA256}(\text{varint}(|annex|) \parallel annex)$.

$$\text{StripTaprootAnnex}(w) = \begin{cases}
(w[0..|w|-1], h) & \text{if annex present} \\
(w, \bot) & \text{otherwise}
\end{cases}$$

**ValidateTaprootWitnessStructure**: $\mathcal{W} \times \{\text{true}, \text{false}\} \rightarrow \{\text{true}, \text{false}\}$

**Note**: Key path: $|w| = 1$ after annex strip; $|w[0]| \in \{64, 65\}$ (BIP340 Schnorr). If $|w[0]| = 65$, byte 64 must not be explicit `SIGHASH_DEFAULT` ($0x00$). Script path structure: $|w| \geq 2$ after annex strip; control block at $w[|w|-1]$ with $|control| \geq 33$, $|control| \leq 4129$ (at most 128 hashes), and $(|control| - 33) \bmod 32 = 0$.

For witness $w$ and script path flag $is\_script$ (evaluated on annex-stripped stack):

$$\text{ValidateTaprootWitnessStructure}(w, is\_script) = \begin{cases}
|w| = 1 \land |w[0]| \in \{64, 65\} \land \neg(|w[0]| = 65 \land w[0][64] = 0) & \text{if } \neg is\_script \text{ (key path)} \\
|w| \geq 2 \land 33 \leq |w[|w|-1]| \leq 4129 \land (|w[|w|-1]| - 33) \bmod 32 = 0 & \text{if } is\_script \text{ (script path)}
\end{cases}$$

#### 11.2.5 Taproot Transaction Validation

**ValidateTaprootTransaction**: $\mathcal{TX} \times \mathcal{W}^? \rightarrow \{\text{valid}, \text{invalid}\}$

**Properties**:
- ScriptSig empty: $result = \text{valid} \implies \forall i \in tx.inputs : \text{IsP2TR}(tx.outputs[j].scriptPubkey) \implies i.scriptSig = \emptyset$
- Witness structure: $result = \text{valid} \implies \text{ValidateTaprootWitnessStructure}(w, \text{IsScriptPath}(w)) = \text{true}$
- Validation correctness: $result$ validates all Taproot-specific rules

For transaction $tx$ and witness $w$:

$$\text{ValidateTaprootTransaction}(tx, w) = \begin{cases}
\text{valid} & \text{if } \forall i \in tx.\text{inputs} : \text{IsP2TR}(tx.\text{outputs}[j].\text{scriptPubkey}) \implies i.\text{scriptSig} = \emptyset \land \text{ValidateTaprootWitnessStructure}(w, \text{IsScriptPath}(w)) \\
\text{invalid} & \text{otherwise}
\end{cases}$$

#### 11.2.6 Taproot Signature Hash

**TryParseTaprootSchnorrWitnessSig**: $\mathbb{S} \rightarrow [0,1]^{512} \times \mathbb{N}_8^?$

**Properties**:
- Length: $|sig| \in \{64, 65\} \implies result \neq \bot$

Parses a Taproot witness Schnorr signature element: 64 bytes → implicit `SIGHASH_DEFAULT` ($0x00$), which is accepted; 65 bytes → the last byte is the explicit sighash type, and that byte is only $0x01$–$0x03$ or $0x81$–$0x83$. An explicit $0x00$ suffix is invalid.

**ComputeTaprootSignatureHash**: $\mathcal{TX} \times \mathbb{N} \times \mathcal{US} \times \mathbb{N}_{32} \times \mathbb{H}^? \rightarrow \mathbb{H}$

**Properties**:
- Hash length: $result = h \implies |h| = 32$ (32-byte hash)
- Tagged hash: $result$ is a $\text{TaggedHash}$ ([§11.2.2](#1122-taproot-key-operations)): $\text{SHA256}(\text{SHA256}(\text{tag}) \parallel \text{SHA256}(\text{tag}) \parallel \text{data})$
- Annex: optional annex hash $h_a$ from $\text{StripTaprootAnnex}$; $\text{spend\_type} = (\text{ext\_flag} \ll 1) \lor \text{annex\_present}$ (key path: $0x00$ or $0x01$); append $h_a$ to SigMsg when present

**SigMsg** (BIP 341) is the key-path message. It begins with the epoch byte $0x00$, then the hash type, the transaction version, and the lock time. Then the hashes of the outpoints, amounts, scripts, and sequences, and of the outputs, as the hash type selects them. Then the spend byte. Then the input index, or, under `ANYONECANPAY`, this input's outpoint, amount, script, and sequence. Then the annex hash when present. Then, under `SIGHASH_SINGLE`, the hash of the one output at this input's index. The epoch byte is written once.

For transaction $tx$, input index $i$, UTXO set $us$, sighash type $type$, and optional annex hash $h_a$:

$$\text{ComputeTaprootSignatureHash}(tx, i, us, type, h_a) = \text{TaggedHash}(\text{"TapSighash"}, \text{SigMsg}(tx, i, us, type, h_a))$$

SIGHASH_SINGLE (output type $type \mathbin{\&} \mathtt{0x03} = \mathtt{0x03}$, including $\mathtt{0x83}$) commits to the output at index $i$ only. If $i$ is not an index of $tx.\text{outputs}$, the function returns no hash and the signature check fails.

**Formula** (**F_TaprootSighashSingleMissingOutput**):
$$result == false$$

When $output\_type = 3$, $n\_outputs \geq 0$ and $input\_index \geq n\_outputs$, no Taproot signature hash is produced.

> Lock. `_verify_f_taproot_sighash_single_missing_output`.

#### 11.2.7 Tapscript Signature Hash (BIP 342)

**ComputeTapscriptSignatureHash**: $\mathcal{TX} \times \mathbb{N} \times \mathcal{US} \times \mathbb{S} \times \mathbb{N}_{8} \times \mathbb{N}_{32} \times \mathbb{N}_{8} \times \mathbb{H}^? \rightarrow \mathbb{H}$

**Properties**:
- Annex: same $\text{spend\_type}$ annex bit as key-path; script path uses $\text{spend\_type} = 0x02$ or $0x03$ when annex present; append annex hash before tapleaf extension fields

Computes the signature hash for tapscript (script-path) spending. Same base SigMsg structure as key-path (11.2.6), with an extension field $ext$ that binds the signature to the specific tapscript and OP_CODESEPARATOR position.

**Extension field** (BIP 342):
$$ext = \operatorname{tapleaf\_hash}_{256} \parallel \operatorname{key\_version}_{8} \parallel \operatorname{codesep\_pos}_{32}$$

where:
- $\text{tapleaf\_hash}_{256}$: 32-byte hash of the executing tapscript
- $\text{key\_version}_{8}$: 1 byte, value $0x00$ for current tapscript
- $\text{codesep\_pos}_{32}$: 4-byte little-endian opcode index of the last executed OP_CODESEPARATOR, or `0xffffffff` if none has executed

**Definition**:
$$\text{ComputeTapscriptSignatureHash}(tx, i, us, s, v, \text{codesep}, type) = \text{TaggedHash}(\texttt{"TapSighash"}, \text{SigMsg}(tx, i, us, type) \parallel ext)$$

where $ext = \text{TapLeafHash}(v, s) \parallel 0x00 \parallel \text{LE}_{32}(\text{codesep})$, and $\text{codesep} = \mathtt{0xffffffff}$ when no OP_CODESEPARATOR has executed.

**Properties**:
- Hash length: $result = h \implies |h| = 32$
- Script binding: Signature is bound to specific tapscript via tapleaf_hash
- Codeseparator binding: OP_CODESEPARATOR position affects hash (replay protection across script versions)

**Theorem 11.2.3** (Tapscript Sighash Uniqueness): For fixed transaction $tx$, input index $i$, UTXO data $us$, tapscript $s$, leaf version $v$, codesep position $\text{codesep}$, and sighash type $type$, $\text{ComputeTapscriptSignatureHash}(tx, i, us, s, v, \text{codesep}, type)$ is uniquely determined.

*Proof*: SigMsg is deterministic from $(tx, i, us, type)$ when a hash is returned. The three extension fields are appended after that message. They are not part of the key-path message. TapLeafHash is deterministic. TaggedHash is a deterministic cryptographic hash, so each successful call produces one 32-byte hash. SIGHASH_SINGLE with no output at index $i$ is not one of those calls: it returns no hash, for both this function and $\text{ComputeTaprootSignatureHash}$.

**Formula** (**F_TapscriptSighashSingleMissingOutput**):
$$result == false$$

When $output\_type = 3$, $n\_outputs \geq 0$ and $input\_index \geq n\_outputs$, no tapscript signature hash is produced.

> Lock. `_verify_f_tapscript_sighash_single_missing_output`.

#### 11.2.8 Tapscript Opcodes and SigOp Counting (BIP 342)

**OP_CHECKSIGADD** (opcode 0xba): Tapscript-only opcode for signature aggregation.

**Stack semantics**: Pops the key, then the number, then the signature. An empty key fails. An empty signature pushes the number and does not fail. A 32-byte key checks a 64-byte signature, or a 65-byte signature whose last byte is the hash type. A key that is neither empty nor 32 bytes accepts a non-empty signature, and does not check it, when `SCRIPT_VERIFY_DISCOURAGE_UPGRADABLE_PUBKEYTYPE` is clear. The block mask does not set that flag. The number may be negative. It is a script number of at most 4 bytes.

$$\text{OP\_CHECKSIGADD}(pk, n, sig) = \begin{cases}
\text{fail} & \text{if } pk = \epsilon \\
n & \text{if } sig = \epsilon \\
n+1 & \text{if } |pk| = 32 \land \text{VerifySchnorr}(pk, sig, \text{ComputeTapscriptSignatureHash}(\ldots)) = \text{true} \\
n+1 & \text{if } |pk| \notin \{0, 32\} \land sig \neq \epsilon \land \neg \text{DISCOURAGE\_UPGRADABLE\_PUBKEYTYPE} \\
\text{fail} & \text{otherwise}
\end{cases}$$

**OP_CHECKSIG** and **OP_CHECKSIGVERIFY** in a tapscript use the same key and signature rules and have no numeric argument. An empty signature is false. `OP_CHECKSIGVERIFY` fails when that check is false.

**SigOp cost**: $\text{SigOpCount}(\texttt{0xba}) = 1$ (same as OP_CHECKSIG, OP_CHECKSIGVERIFY).

**Remark (CHECKSIGADD Complexity).** OP_CHECKSIGADD performs one signature
check per opcode (the designated key only). A 15-of-15 tapscript therefore
does 15 verifications (one CHECKSIG plus fourteen CHECKSIGADD, or fifteen
CHECKSIGADD). OP_CHECKMULTISIG is a one-pass greedy walk: each key is consumed
at most once, so worst-case checks are $O(m)$ in the key count, not a
cartesian $n \times m$ (15-of-15 is at most 15 ECDSA checks, not 225).
`OP_CHECKMULTISIG` fails when it runs in a tapscript; CHECKSIGADD is the $O(n)$ replacement.

**CountTapscriptSigOps**: $\mathbb{S} \rightarrow \mathbb{N}$. This is the per-tapscript signature-opcode count during execution. It is **not** added to the legacy block $\text{GetTransactionSigOpCost}$ witness term ($\text{CountWitnessSigOps}$ is witness-v0-only for that cost; see [§5.2.2](#522-signature-operation-counting)).

Parse $s$ sequentially. For each byte: if it is a push opcode (0x01–0x4b, or 0x4c/0x4d/0x4e with length bytes), skip the payload; otherwise it is an opcode byte. Count opcode bytes in $\{0xac, 0xad, 0xba\}$:

$$\text{CountTapscriptSigOps}(s) = \sum_{\text{opcode positions } i} \mathbf{1}[s[i] \in \{0xac, 0xad, 0xba\}]$$

where $0xac = \text{OP\_CHECKSIG}$, $0xad = \text{OP\_CHECKSIGVERIFY}$, $0xba = \text{OP\_CHECKSIGADD}$. Bytes inside push-data payloads are not counted (they are data, not opcodes).

**Tapscript validation budget**: Executing a leaf whose version is $\texttt{0xc0}$ starts a budget at the serialized size of that input's witness stack, plus 50. The serialized size is the compact-size item count plus, for each item, the compact-size length and the item bytes. The size is taken before the annex is removed. $\text{OP\_CHECKSIG}$, $\text{OP\_CHECKSIGVERIFY}$, and $\text{OP\_CHECKSIGADD}$ subtract 50 when the signature is non-empty, and fail the script when the budget goes below 0. An empty signature does not subtract. $\text{OP\_CHECKSIGFROMSTACK}$ ($0xcc$) does not subtract, and it is not in $\text{CountTapscriptSigOps}$.

**Formula** (**F_TapscriptTruncatedPushNotSuccess**):
$$result == false$$

The tapscript success-opcode scan uses the same push rule. A direct push or `OP_PUSHDATA1`/`OP_PUSHDATA2`/`OP_PUSHDATA4` whose length header or payload does not fit is not an opcode. The scan stops. Leftover length bytes are not success opcodes, so the script does not succeed.

> Lock. `_verify_f_tapscript_truncated_push_not_success`.

**Properties**:
- Bounds: $result \leq |s|$ (each opcode byte counts at most once)
- No CHECKMULTISIG: `OP_CHECKMULTISIG` and `OP_CHECKMULTISIGVERIFY` fail when they run in a tapscript. A branch not taken does not fail. Only CHECKSIG-family opcodes count.

**Activation**: These tapscript rules follow the block script mask. Block 709,632 is the activation constant, not the spending gate.

### 11.4 UTXO Commitments

**Scope:** UTXO commitments are **not consensus-active on Bitcoin mainnet** at the chain tip described in this document. They are specified for optional deployments, research implementations, and networks that choose to enable them (for example behind feature flags). Treat material in this section as **non–mainnet-mandatory** unless your deployment explicitly activates UTXO commitments.

UTXO commitments provide cryptographic commitments to the UTXO set using Merkle trees, enabling efficient UTXO set synchronization and verification without requiring full blockchain download.

**UTXO Commitment**: $\mathcal{UC} = \mathbb{H} \times \mathbb{N} \times \mathbb{H} \times \mathbb{N} \times \mathbb{N}$

A UTXO commitment contains:
- `merkle_root`: Root hash of the UTXO Merkle tree
- `block_height`: Block height at which commitment was created
- `block_hash`: Hash of the block at commitment height
- `total_supply`: Total supply committed (sum of all UTXO values)
- `utxo_count`: Number of UTXOs in the commitment

**UTXO Merkle Tree**: Sparse Merkle tree where:
- **Key**: OutPoint hash (256 bits)
- **Value**: Serialized UTXO (value, script_pubkey, height)
- **Root**: Merkle root hash committing to entire UTXO set

**GenerateCommitment**: $\mathcal{US} \times \mathbb{H} \times \mathbb{N} \rightarrow \mathcal{UC}$

**Properties**:
- Merkle root correctness: $result.\text{merkle\_root} = \text{BuildMerkleTree}(us)$ (merkle root commits to entire UTXO set)
- Height consistency: $result.\text{block\_height} = h$ (height matches input)
- UTXO count: $result.\text{utxo\_count} = |us|$ (count matches UTXO set size)
- Total supply: $result.\text{total\_supply} = \sum_{u \in us} u.\text{value}$ (total supply equals sum of UTXO values)
- Block hash: $result.\text{block\_hash} = bh$ (block hash matches input)
- Merkle root length: $result.\text{merkle\_root}$ is 32 bytes (SHA256 hash)
- Supply consistency: $result.\text{total\_supply} \leq \text{MAX\_MONEY}$ (supply respects maximum)

For UTXO set $us$, block hash $bh$, and height $h$:

$$\text{GenerateCommitment}(us, bh, h) = \begin{cases}
uc & \text{where } uc.\text{merkle\_root} = \text{BuildMerkleTree}(us) \\
& uc.\text{block\_height} = h \\
& uc.\text{block\_hash} = bh \\
& uc.\text{total\_supply} = \sum_{utxo \in us} utxo.\text{value} \\
& uc.\text{utxo\_count} = |us|
\end{cases}$$

**FindConsensus**: $[\mathcal{UC}] \times [0,1] \rightarrow \mathcal{UC}^?$

**Properties**:
- Consensus existence: $result = \text{Some}(c) \implies \frac{|\{c' \in cs : c' = c\}|}{|cs|} \geq t$ (consensus requires threshold agreement)
- Threshold requirement: $result = \text{Some}(c) \implies$ at least $\lceil |cs| \times t \rceil$ commitments match $c$ (integer threshold)
- No consensus: $result = \text{None} \implies \nexists c \in cs: \frac{|\{c' \in cs : c' = c\}|}{|cs|} \geq t$ (no commitment meets threshold)
- Minimum peers: $\text{FindConsensus}(cs, t)$ requires $|cs| \geq \text{min\_peers}$ (enough peers for consensus)
- Result type: $result \in \{\text{Some}(\mathcal{UC}), \text{None}\}$
- Threshold range: $\text{FindConsensus}(cs, t)$ requires $t \in [0, 1]$ (threshold must be valid probability)

For commitments $cs \in [\mathcal{UC}]$ and threshold $t \in [0,1]$:

$$\text{FindConsensus}(cs, t) = \begin{cases}
c & \text{if } \exists c \in cs: \frac{|\{c' \in cs : c' = c\}|}{|cs|} \geq t \\
\text{None} & \text{otherwise}
\end{cases}$$

**VerifyConsensusCommitment**: $\mathcal{UC} \times [\mathcal{H}] \rightarrow \{\text{valid}, \text{invalid}\}$

**Properties**:
- PoW verification: $result = \text{valid} \implies \text{VerifyPoW}(uc.\text{block\_hash}, hs) = \text{true}$ (PoW must be valid)
- Supply verification: $result = \text{valid} \implies \text{VerifySupply}(uc.\text{total\_supply}, uc.\text{block\_height}) = \text{true}$
- Non-empty headers: $|hs| = 0 \implies result = \text{invalid}$

**Note**: Header chain membership ($uc.\text{block\_hash} \in hs$) and cryptographic commitment validity are structural properties over set membership and cryptographic predicates — these require quantified set logic not expressible as Z3 arithmetic postconditions.

For commitment $uc$ and headers $hs$:

$$\text{VerifyConsensusCommitment}(uc, hs) = \begin{cases}
\text{valid} & \text{if } \text{VerifyPoW}(uc.\text{block\_hash}, hs) \land \\
& \quad \text{VerifySupply}(uc.\text{total\_supply}, uc.\text{block\_height}) \\
\text{invalid} & \text{otherwise}
\end{cases}$$

**Theorem 11.4.1** (Consensus Threshold Correctness): Consensus threshold calculation using integer arithmetic is correct:

$$\forall cs \in [\mathcal{UC}], t \in [0,1]:$$
$$\text{FindConsensus}(cs, t) = c \iff \lceil |cs| \times t \rceil \text{ peers agree on } c$$

*Proof*: The threshold is $required = \lceil |cs| \times t \rceil$ in integer arithmetic. The $\forall$ over rational $t$ and floating-point $\epsilon$ is not a Z3 integer obligation.

**Integer Arithmetic for Threshold Calculations**: To avoid floating-point precision issues in consensus-critical calculations, we use integer arithmetic with ceiling operations. For threshold $t \in [0,1]$ and count $n \in \mathbb{N}$:

$$required = \lceil n \times t \rceil$$

**Theorem 11.4.2** (Integer Threshold Correctness): Integer threshold calculation correctly implements consensus thresholds:

$$\forall n \in \mathbb{N}, t \in [0,1]:$$
$$required = \lceil n \times t \rceil \implies \forall agreement \in \mathbb{N}:$$
$$(agreement \geq required \implies \frac{agreement}{n} \geq t - \epsilon) \land$$
$$(agreement < required \implies \frac{agreement}{n} < t + \epsilon)$$

Where $\epsilon$ is floating-point precision error (typically $< 10^{-15}$).

*Proof*: Ceiling of an integer product errs toward a larger $required$. The floating-point $\epsilon$ bound is not a Z3 integer obligation.

**Theorem 11.4.3** (Commitment Verification): UTXO commitments can be verified without full UTXO set:

$$\forall us \in \mathcal{US}, uc = \text{GenerateCommitment}(us, bh, h):$$
$$\text{VerifyCommitment}(uc, merkle\_proof, outpoint, utxo) = \text{valid}$$
$$\iff$$
$$utxo \in us \land us[\text{outpoint}] = utxo$$

*Proof*: By construction, the Merkle tree provides cryptographic commitment. A Merkle proof for a specific outpoint can verify inclusion without revealing the entire UTXO set.

### 11.5 Signet (BIP325)

Signet is a test network with an additional consensus parameter: the coinbase witness commitment must satisfy a challenge script. See BIP325.

**SignetChallenge**: $\text{Network} \rightarrow \mathbb{S}^?$

For each network $n$, $\text{SignetChallenge}(n) \in \mathbb{S} \cup \{\emptyset\}$. When $\text{SignetChallenge}(n) \neq \emptyset$, signet validation applies.

**CheckSignetBlockSolution**: $\mathcal{B} \times \text{Network} \rightarrow \{\text{valid}, \text{invalid}\}$

For block $b$ and network $n$:

$$\text{CheckSignetBlockSolution}(b, n) = \begin{cases}
\text{valid} & \text{if } \text{SignetChallenge}(n) = \emptyset \\
\text{valid} & \text{if } \text{SignetChallenge}(n) \neq \emptyset \land \text{WitnessCommitmentSatisfiesChallenge}(b, \text{SignetChallenge}(n)) \\
\text{invalid} & \text{otherwise}
\end{cases}$$

**Witness commitment validation**: When $\text{SignetChallenge}(n) \neq \emptyset$, the block's coinbase witness commitment must commit to data that satisfies the challenge script (script is executed with witness commitment payload as input; must leave exactly one non-zero value on stack). Violation yields invalid block.

**Properties**:
- Boolean result: $result \in \{\text{valid}, \text{invalid}\}$
- No challenge always valid: $\text{SignetChallenge}(n) = \emptyset \implies result = \text{valid}$
- ConnectBlock precondition: $\text{ConnectBlock}(b, us, h) = \text{valid} \land \text{SignetChallenge}(n) \neq \emptyset \implies result = \text{valid}$

### 11.6 Post-Quantum Extensions: P2MR (BIP 360), Hashcover (SHRINCS), Hashstone (P-521), and PANIC (CHECKSIGMUX)

**Scope:** The rules in this section are **not consensus-active on Bitcoin mainnet, testnet, testnet4, default regtest, or default signet**. They specify the optional post-quantum script-path output type (BIP 360 Pay-to-Merkle-Root, `bitcoin/bips` `1520e170`), hash-based signature verification (`OP_CHECKSHRINCS*` / SHRINCS draft v0.2.0 `7bfbd444`, Hashcover `bitcoin-hashcover/bitcoin` `4c336d64`), Hashstone tapscript leaf `0xc2` with SHRINCS and packed66 P-521 keys (`bitcoin-hashstone/bips` `8d59a4c3`), and PANIC CHECKSIGMUX leaf `0xc2` (`libbitcoin.github.io` `29d09510`, CHECKSIGMUX `396593c0`) for explicitly activated test networks (such as SHRINCSnet) and feature-gated research deployments.

#### 11.6.1 P2MR Output Script and Control Block (BIP 360)

**ValidateP2mrScript**: $\mathbb{S} \rightarrow \{\text{true}, \text{false}\}$

For script $s$:

$$\text{ValidateP2mrScript}(s) = (|s| = 34) \land (s[0] = 0x52) \land (s[1] = 0x20)$$

**Properties**:
- Boolean result: $result \in \{\text{true}, \text{false}\}$

A P2MR output is a SegWit witness version 2 program (`OP_2` = `0x52`) with a 32-byte Merkle root directly committing to a BIP 341 TapTree with no elliptic-curve internal key and no key-path spend.

**Formula** (**F_P2mrOutputScriptLengthInvalid**):
$$result == false$$

When the scriptPubKey length is not exactly 34 bytes, `ValidateP2mrScript` returns `false`.

> Lock. `_verify_f_p2mr_output_script_length_invalid`.

**ExtractP2mrMerkleRoot**: $\mathbb{S} \rightarrow \{[0,1]^{256}\}^?$

$$\text{ExtractP2mrMerkleRoot}(s) = \begin{cases}
s[2..34] & \text{if } \text{ValidateP2mrScript}(s) \\
\text{None} & \text{otherwise}
\end{cases}$$

**ParseP2mrScriptPathWitness**: $\mathcal{W} \rightarrow \text{Option}(\text{P2mrWitness})$

After stripping an optional BIP 341 annex (present when at least two witness elements exist and the final element begins with `0x50`), a P2MR spend requires at least two remaining elements (script and control block). Unlike P2TR, the control block omits the 32-byte internal public key and has exact length $|cb| = 1 + 32m$ with $0 \leq m \leq 128$ (so $1 \leq |cb| \leq 4097$). The leaf version is $v = cb[0] \mathbin{\&} \texttt{0xfe}$ and the parity bit $cb[0] \mathbin{\&} 1$ MUST equal $1$. Merkle root recomputation uses BIP 341 `TapLeaf` and `TapBranch` tagged hashes and must equal the 32-byte witness program.

**Formula** (**F_P2mrControlBlockSizeValid**):
$$result == true$$

Any control block length `len` satisfying `len >= 1`, `len <= 4097`, and `(len - 1) % 32 == 0` corresponds to a valid Merkle proof depth $m \in [0, 128]$.

> Lock. `_verify_f_p2mr_control_block_size_valid`.

**Formula** (**F_P2mrControlBlockDepthExceedsMax**):
$$result == false$$

Any control block length `len` with `len > 4097` (exceeding the maximum 128-node Merkle proof) is unconditionally rejected.

> Lock. `_verify_f_p2mr_control_block_depth_exceeds_max`.

**Formula** (**F_P2mrControlBlockParityZeroInvalid**):
$$result == false$$

A P2MR control block whose first byte has parity bit $cb[0] \bmod 2 = 0$ is unconditionally rejected.

> Lock. `_verify_f_p2mr_control_block_parity_zero_invalid`.

#### 11.6.2 SHRINCS Signature Format and Sizing (Draft v0.2.0)

SHRINCS is a SHA-256 hash-based signature scheme combining a stateful FXMSS subtree (parameterized by indicator byte $q \in [0, 254]$ with subtree depth $D = 255 - q$) and a stateless SLH-DSA fallback ($q = 255$) under a single 48-byte public key (`PK.seed` $\parallel$ `PK.root`).

**ShrincsSignatureSize**: $\mathbb{B} \rightarrow \mathbb{N}$

**Properties**:
- Non-negative size: $result \geq 0$

For indicator byte $q \in [0, 255]$ under SHRINCS draft v0.2.0 (`FXMSS_INDEX_BITS = 64`):
- If $q = 255$ (stateless fallback): $\text{ShrincsSignatureSize}(255) = 5777$ bytes.
- If $0 \leq q \leq 254$ (stateful, $D = 255 - q \in [1, 255]$): the signature carries the 1-byte indicator, a fixed-width index encoding ($\min(64, D)$ bits, rounded up to bytes), a 16-byte randomizer, a WOTS+C chain signature, and a $D$-node authentication path ($16D$ bytes), yielding sizes in $[548, 4619]$ bytes.

*Specification note:* `SHRINCS/shrincs-bip` HEAD (`e31cdfe6`) moved `FXMSS_INDEX_BITS` to `32` (stateful maximum `4,615` bytes), whereas SHRINCS draft v0.2.0 (`7bfbd444`) and all five reference implementations (`shrincsnet/bitcoin-dev`, `bitcoin-hashcover/bitcoin`, `rbitcoin`, `libbitcoin-system`, and BLVM) use `FXMSS_INDEX_BITS = 64` (stateful maximum `4,619` bytes), which diverges for $D \geq 33$ ($q \leq 222$).

**Formula** (**F_ShrincsStatelessSignatureSize**):
$$result == 5777$$

When the indicator byte is `255` (`0xff`), the exact SHRINCS stateless signature length is 5,777 bytes.

> Lock. `_verify_f_shrincs_stateless_signature_size`.

**Formula** (**F_ShrincsStatefulDepthFromIndicator**):
$$result == 255 - indicator$$

For any stateful indicator byte $0 \leq indicator \leq 254$, the FXMSS subtree depth is $D = 255 - indicator \in [1, 255]$.

> Lock. `_verify_f_shrincs_stateful_depth_from_indicator`.

**ShrincsVerify**: $\mathbb{B}^* \times \mathbb{B}^* \times \mathbb{B}^* \times \mathbb{B}^{48} \rightarrow \{\text{true}, \text{false}\}$

**Properties**:
- Boolean result: $result \in \{\text{true}, \text{false}\}$

Verifies a SHRINCS signature against a message, domain context (length $\leq 255$), and 48-byte public key. For stateful signatures with $D < 64$, any decoded leaf index $\text{idx} \geq 2^D$ MUST be rejected before Merkle root reconstruction.

**Formula** (**F_ShrincsStatefulLeafIndexOutOfRange**):
$$result == false$$

When the stateful subtree depth $D < 64$ and the decoded leaf index satisfies $\text{idx} \geq 2^D$, verification rejects the signature.

> Lock. `_verify_f_shrincs_stateful_leaf_index_out_of_range`.

#### 11.6.3 OP_CHECKSHRINCS Opcodes, Validation Weight, and Element Limits

When `SCRIPT_VERIFY_CHECKSHRINCS` is active in a Tapscript leaf (`0xc0`, spent via either P2TR or P2MR), opcodes `0xd2` (`OP_CHECKSHRINCS`), `0xd3` (`OP_CHECKSHRINCSVERIFY`), and `0xd4` (`OP_CHECKSHRINCSADD`) are removed from the BIP 342 `OP_SUCCESSx` set and evaluated as SHRINCS signature opcodes:
- **Public keys**: Empty pubkey fails script execution immediately. A 48-byte pubkey is verified with SHRINCS using BIP 342 sighash (`key_version = 0x03`, domain context `"bitcoin/tapscript"`). Any other non-empty pubkey length is an upgradable unknown key type: non-empty signature succeeds at **zero validation weight** (unless `SCRIPT_VERIFY_DISCOURAGE_UPGRADABLE_PUBKEYTYPE` is set); empty signature soft-fails (pushes `0`, leaves `n` unchanged in `ADD`, or fails `VERIFY`).
- **Signature length and hash type**: For a 48-byte key and non-empty signature with indicator $q$ and base length $S = \text{ShrincsSignatureSize}(q)$, valid lengths are $S$ (implicit `SIGHASH_DEFAULT = 0x00`) or $S + 1$ with trailing hash type byte $h \in \{0x01, 0x02, 0x03, 0x81, 0x82, 0x83\}$. An explicit trailing `0x00` byte MUST fail.
- **Validation weight**: Charged from the indicator byte before length parsing on every non-empty signature against a 48-byte key: $75$ weight units for stateful ($q \leq 254$) and $750$ weight units for stateless ($q = 255$). Unknown pubkey lengths charge $0$.
- **Script element limit**: A static pre-execution scan of the tapscript checks whether any non-push opcode byte is in $\{0xd2, 0xd3, 0xd4\}$. When present under `SCRIPT_VERIFY_CHECKSHRINCS`, the maximum script element size is raised uniformly from $520$ bytes to $6000$ bytes across initial witness elements, script pushes, stack copy opcodes, and final stack items; the combined stack + altstack item count limit remains $1000$. *(Cross-implementation note: `bitcoin-hashcover/bitcoin` `4c336d64`, `rbitcoin` `ec8e1511`, `libbitcoin-system` `64c5e405`, and BLVM all enforce this uniform 6,000-byte rule; `shrincsnet/bitcoin-dev` `52785a92` instead leaves initial witness elements uncapped while capping script pushes and final stack items at 520 bytes and forbidding copy opcodes on >520-byte elements.)*

**Formula** (**F_CheckShrincsValidationWeightCost**):
$$result == 750$$

For a 48-byte SHRINCS public key and a non-empty signature with stateless indicator `255`, `OP_CHECKSHRINCS*` subtracts exactly 750 units from the tapscript validation weight budget (versus 75 units for stateful indicators `0..=254`, and 0 for unknown pubkey lengths).

> Lock. `_verify_f_checkshrincs_validation_weight_cost`.

**Formula** (**F_CheckShrincsElementLimitUniform**):
$$result == 6000$$

When a Tapscript leaf contains `OP_CHECKSHRINCS`, `OP_CHECKSHRINCSVERIFY`, or `OP_CHECKSHRINCSADD` and `SCRIPT_VERIFY_CHECKSHRINCS` is set, the uniform maximum script element size is 6,000 bytes (520 bytes otherwise).

> Lock. `_verify_f_checkshrincs_element_limit_uniform`.

**Formula** (**F_CheckShrincsExplicitZeroHashTypeRejected**):
$$result == false$$

When a SHRINCS signature has length $S + 1$ and trailing hash type byte `0x00`, hash-type validation rejects it (`SIGHASH_DEFAULT` must be encoded implicitly via length $S$).

> Lock. `_verify_f_checkshrincs_explicit_zero_hash_type_rejected`.

#### 11.6.4 Optional Delving P2MR Extensions (SHRINCSnet Profile)

On the SHRINCSnet custom signet (`shrincsnet/bitcoin-dev` `52785a92`), P2MR additionally defines two non-Hashcover leaf versions gated separately behind the `p2mr-delving` profile:
- **Leaf `0xc2` (PQC)**: raises the element limit to 6,000 bytes; `OP_CHECKSIG*` dispatches on the leading key-type byte (`0x01` = 49B SHRINCS, `0x03` = 115B SHRINCS+P-521, `0x07` = 147B SHRINCS+P-521+secp256k1; defined type bytes with wrong lengths are malformed and reject even on empty signatures; undefined type bytes are upgradable unknown key types). `0xd2`–`0xd4` remain `OP_SUCCESSx` in leaf `0xc2`.
- **Leaf `0xc4` (ECC)**: 520-byte element limit; `OP_CHECKSIG*` verifies 66B NIST P-521 x-only Schnorr or 98B P-521+secp256k1 hybrid keys.
- **Tripwire**: spending the Nothing-Up-My-Sleeve (NUMS) P-521 Tripwire output inserts a marker that sets `SCRIPT_VERIFY_P2MR_ECC_DISABLED` for all subsequent blocks (disabling leaf `0xc4`), while remaining reversible on chain reorganization via block undo data.

#### 11.6.5 Hashstone Tapscript Leaf `0xc2` (SHRINCS and packed66 P-521)

Hashstone gives meaning to tapleaf version `0xc2` under BIP 341 and BIP 360. The rules are BIP 342 with three changes: `OP_CHECKSIG`, `OP_CHECKSIGVERIFY`, and `OP_CHECKSIGADD` select the scheme by public-key length (32 bytes secp256k1, 48 bytes SHRINCS, 66 bytes packed66 P-521); stack elements may be up to 6,000 bytes; and signature checks are charged by key type. Leaf version `0xc0` is unchanged. A 66-byte key in leaf `0xc0` remains a BIP 342 unknown public key type. The rules apply to P2TR script paths and P2MR spends. No new opcode is introduced.

These rules are pinned to `bitcoin-hashstone/bips` `8d59a4c3c6c27efced5787d1cfd1ecf293539473` (`bip-tapscript-c2.md`, `bip-p521-schnorr.md`). The earlier `bip-p521-tapscript` pin that placed 66-byte keys in leaf `0xc0` is superseded. Delving topic 3835 (S8) says 131-byte signatures and dispatch by signature size; that wording is not the consensus pin.

The Hashstone packed66 scheme is not the Delving leaf `0xc4` x-only SHA-512 scheme in §11.6.4. Both use 66-byte keys and 132-byte signatures. They do not verify each other's signatures.

**P521Packed66PubkeySize**: $\mathbb{B}^* \rightarrow \mathbb{N}$

A Hashstone public key is exactly 66 bytes. The encoding is packed66: bit 7 of byte 0 is the $y$ parity, bits 6 through 1 MUST be zero, and bit 0 is the top bit of $x$. Decode fails if a reserved bit is set, if $x \geq p$, or if $x$ has no point on the curve. The all-zero encoding is a valid point ($x = 0$). The 67-byte SEC1 compressed encoding and the 133-byte uncompressed encoding remain unknown key types.

**Properties**:
- Non-negative size: $result \geq 0$

**Formula** (**F_P521Packed66PubkeySize**):
$$result == 66$$

A Hashstone P-521 public key is exactly 66 bytes.

> Lock. `_verify_f_p521_packed66_pubkey_size`.

**P521SignatureSize**: $\mathbb{B} \rightarrow \mathbb{N}$

A packed66 Schnorr signature is 132 bytes: a 66-byte packed nonce point $R$ followed by a 66-byte scalar $s$. A tapscript signature against a 66-byte key is either those 132 bytes (implicit `SIGHASH_DEFAULT = 0x00`) or 133 bytes whose last byte is a nonzero BIP 341 hash type.

**Properties**:
- Non-negative size: $result \geq 0$

**Formula** (**F_P521SignatureSizeWithoutHashType**):
$$result == 132$$

A Hashstone P-521 signature without an appended hash-type byte is exactly 132 bytes.

> Lock. `_verify_f_p521_signature_size_without_hash_type`.

**P521KeyVersion**: $\mathbb{N}$

The BIP 342 signature message uses `key_version = 0x04`. That value is distinct from BIP 342 Schnorr (`0x00`) and from Hashcover SHRINCS (`0x03`).

**Properties**:
- Non-negative version: $result \geq 0$

**Formula** (**F_P521KeyVersion**):
$$result == 4$$

Hashstone packed66 Schnorr signatures commit to BIP 342 `key_version` `0x04`.

> Lock. `_verify_f_p521_key_version`.

**P521Verify**: $\mathbb{B}^{32} \times \mathbb{B}^{132} \times \mathbb{B}^{66} \rightarrow \{\text{true}, \text{false}\}$

Verification follows `bip-p521-schnorr`: decode the packed66 public key and nonce point, reject $s \geq n$, compute the challenge as `hash_to_scalar("schnorr/challenge", r, pk, m)` under the `libp521/v4` SHAKE256 framed transcript, and accept only when $s\cdot G = R + e\cdot P$. A key or nonce that does not decode, including a reserved-bit encoding, fails verification.

**Properties**:
- Boolean result: $result \in \{\text{true}, \text{false}\}$

When `SCRIPT_VERIFY_TAPSCRIPT_C2` is set, the spend is a leaf `0xc2` script path, and `OP_CHECKSIG`, `OP_CHECKSIGVERIFY`, or `OP_CHECKSIGADD` executes with a 66-byte public key:

1. If the signature is empty, the check fails as BIP 342 does for an empty signature. No validation weight is charged. A 66-byte key that does not decode to a point does not fail the script on an empty signature.
2. Otherwise decrement the validation weight budget by 201. If the budget falls below zero, the script MUST fail. The debit happens before length parsing and before cryptographic verification.
3. Length 132 means `hash_type = 0x00` and the 132-byte signature. Length 133 means the last byte is `hash_type` and the first 132 bytes are the signature; an explicit `hash_type` of `0x00` MUST fail. Any other length MUST fail. An invalid BIP 341 hash type MUST fail.
4. Compute the BIP 342 signature message with `key_version = 0x04` and `tapleaf_hash` committed to leaf version `0xc2`. Verify the 132-byte signature under the packed66 key. If verification fails, including because the key does not decode, the script MUST fail.
5. The check succeeds.

**Formula** (**F_P521ValidationWeightCost**):
$$result == 201$$

A non-empty signature against a 66-byte Hashstone key subtracts exactly 201 units from the tapscript validation weight budget.

> Lock. `_verify_f_p521_validation_weight_cost`.

**Formula** (**F_P521ExplicitZeroHashTypeRejected**):
$$result == false$$

When a Hashstone P-521 signature has length 133 and trailing hash type byte `0x00`, hash-type validation rejects it (`SIGHASH_DEFAULT` must be encoded implicitly via length 132).

> Lock. `_verify_f_p521_explicit_zero_hash_type_rejected`.

Without `SCRIPT_VERIFY_TAPSCRIPT_C2`, a leaf `0xc2` spend remains an undefined leaf version and succeeds once its place in the tree is shown. In leaf `0xc0`, a 66-byte key remains a BIP 342 unknown public key type: a non-empty signature succeeds at validation weight 50, unless `SCRIPT_VERIFY_DISCOURAGE_UPGRADABLE_PUBKEYTYPE` is set.

A 48-byte key in leaf `0xc2` is a SHRINCS key. A non-empty signature charges 250 when the indicator byte is not 255, and 1,000 when it is 255. That stateful charge is distinct from Hashcover `OP_CHECKSHRINCS*` on leaf `0xc0`, which charges 75. Verification uses `shrincs_verify` with context `bitcoin/tapscript` and `key_version = 0x03`. Leaf `0xc2` uses the BIP363 `19e39029` 32-bit FXMSS leaf index (`⌈min(D, 32)/8⌉` bytes; stateful maximum 4,615). Hashcover `OP_CHECKSHRINCS*` on leaf `0xc0` keeps the v0.2.0 64-bit index.

BLVM keeps Hashstone off on every network, including default regtest, until an operator sets an activation height. The draft's "height 1 on regtest" line is not a BLVM default. Enabling Hashstone sets `SCRIPT_VERIFY_P2MR | SCRIPT_VERIFY_TAPSCRIPT_C2`. It does not set `SCRIPT_VERIFY_CHECKSHRINCS`. Relay of 133-byte P-521 signatures is a policy concern, not a consensus rule.

#### 11.6.6 PANIC and CHECKSIGMUX Leaf `0xc2`

PANIC is S9 draft 0.3.1 (`libbitcoin/libbitcoin.github.io` `29d09510cbbb12eccfeb303313a54f3633fe2f3b`). It deploys BIP 360, CHECKSIGMUX (`bip_csmux`, S10 `396593c08ad6f5f9f5b06c0e93e07615115908a7c67a812d9d9b6aea0b9bebfd`), and SHRINCS as CHECKSIGMUX flag `0x03` (`bip_panic`). Where S9 and a referenced document differ, the referenced document governs. S11 flag `0x02` (`ae38afd094107eb123dd9c947f541d47a7c3be413029e9520d0975c62ff2df18`) still accepts a 64-byte BIP340 signature; S9 follows S10, so a CHECKSIGMUX BIP340 signature is 65 bytes with a nonzero `hash_type`.

CHECKSIGMUX leaf `0xc2` is not Delving leaf `0xc2` (§11.6.4). Delving `0xc2` dispatches on a typed key prefix. CHECKSIGMUX `0xc2` uses `flag || pubkey_data`. Hashcover binds SHRINCS with `OP_CHECKSHRINCS*` in leaf `0xc0`. PANIC binds the same SHRINCS constants with `OP_CHECKSIG` / `VERIFY` / `ADD` in leaf `0xc2`. The two bindings sign different messages because the leaf version is committed.

`bip_csmux` applies in every script-tree output, including P2TR. A P2TR `0xc2` leaf remains spendable by the key path. CHECKSIGMUX executes at every Merkle depth, including depth 0. `OP_CHECKMULTISIG` and `OP_CHECKMULTISIGVERIFY` stay disabled. The stack item count limit stays 1,000. The stack element size limit is 6,000 bytes. All other BIP 342 rules apply, including `OP_SUCCESSx`.

**CsmuxLeafVersion**: $\mathbb{N}$

**Properties**:
- Non-negative version: $result \geq 0$

**Formula** (**F_CsmuxLeafVersion**):
$$result == 194$$

CHECKSIGMUX leaf version `0xc2` is decimal 194.

> Lock. `_verify_f_csmux_leaf_version`.

**CsmuxSchnorrFlag**: $\mathbb{N}$

**Properties**:
- Non-negative flag: $result \geq 0$

Flag `0x02` is BIP340. The public key is `0x02 || 32-byte x-only key`. The signature is 64 bytes of BIP340 signature data followed by a nonzero `hash_type`. Cost is 50.

**Formula** (**F_CsmuxSchnorrFlag**):
$$result == 2$$

CHECKSIGMUX flag `0x02` is BIP340 Schnorr.

> Lock. `_verify_f_csmux_schnorr_flag`.

**Formula** (**F_CsmuxBip340SignatureSize**):
$$result == 65$$

A CHECKSIGMUX BIP340 signature is exactly 65 bytes: 64 bytes of signature data and one nonzero `hash_type` byte. A 64-byte signature is invalid.

> Lock. `_verify_f_csmux_bip340_signature_size`.

**Formula** (**F_CsmuxSchnorrCost**):
$$result == 50$$

A defined flag `0x02` verification costs 50 validation-weight units, including when verification fails.

> Lock. `_verify_f_csmux_schnorr_cost`.

**PanicShrincsFlag**: $\mathbb{N}$

**Properties**:
- Non-negative flag: $result \geq 0$

When `SCRIPT_VERIFY_PANIC` is set, flag `0x03` is SHRINCS. The public key is `0x03 || 48-byte SHRINCS key`. Signature data is a stateful or stateless SHRINCS signature verified with context `bitcoin/tapscript`. Cost is 75 stateful or 750 stateless, taken from the first byte of `signature_data`. Without `SCRIPT_VERIFY_PANIC`, flag `0x03` stays reserved.

**Formula** (**F_PanicShrincsFlag**):
$$result == 3$$

PANIC CHECKSIGMUX flag `0x03` is SHRINCS.

> Lock. `_verify_f_panic_shrincs_flag`.

**Formula** (**F_PanicShrincsStatefulCost**):
$$result == 75$$

A defined flag `0x03` verification whose `signature_data` does not start with indicator 255 costs 75 validation-weight units.

> Lock. `_verify_f_panic_shrincs_stateful_cost`.

**Formula** (**F_PanicShrincsStatelessCost**):
$$result == 750$$

A defined flag `0x03` verification whose `signature_data` starts with indicator 255 costs 750 validation-weight units.

> Lock. `_verify_f_panic_shrincs_stateless_cost`.

When `SCRIPT_VERIFY_CSMUX` is set and `OP_CHECKSIG`, `OP_CHECKSIGVERIFY`, or `OP_CHECKSIGADD` executes in leaf `0xc2`:

1. An empty public key fails immediately.
2. An empty signature keeps the BIP 342 empty-signature result: `OP_CHECKSIG` pushes empty, `OP_CHECKSIGADD` leaves `n` unchanged, `OP_CHECKSIGVERIFY` fails. No validation weight is charged.
3. The first public-key byte is the scheme flag. The remainder is `pubkey_data`.
4. A reserved flag succeeds on a non-empty signature at zero validation weight. Flag `0x03` is reserved unless `SCRIPT_VERIFY_PANIC` is set.
5. A defined flag parses the signature as `signature_data || hash_type`. `hash_type` `0x00` is invalid. The valid hash types are the BIP 341 types other than default.
6. The signature message is BIP 342 with `key_version` equal to the flag.
7. Verification uses the scheme for that flag. Flag `0x02` requires a 32-byte key and 64-byte signature data. Flag `0x03` requires a 48-byte key.
8. After verification, debit the scheme cost from the validation-weight budget. The initial budget is 50 plus the serialized witness size. If the budget falls below zero, the script MUST fail. The debit happens even when verification fails. Reserved flags are not charged.
9. If verification fails, the script MUST fail. Otherwise push the opcode's success result.

**CsmuxElementLimit**: $\mathbb{N}$

**Properties**:
- Non-negative limit: $result \geq 0$

**Formula** (**F_CsmuxElementLimit**):
$$result == 6000$$

When CHECKSIGMUX leaf `0xc2` is executed, the uniform maximum script element size is 6,000 bytes.

> Lock. `_verify_f_csmux_element_limit`.

**Formula** (**F_CsmuxDefaultSighashRejected**):
$$result == false$$

A CHECKSIGMUX signature whose trailing `hash_type` byte is `0x00` is rejected.

> Lock. `_verify_f_csmux_default_sighash_rejected`.

BLVM keeps PANIC off on every network, including default regtest, until an operator sets an activation height. The S9 draft's "regtest always active" line is not a BLVM default. Enabling PANIC sets `SCRIPT_VERIFY_P2MR | SCRIPT_VERIFY_CSMUX | SCRIPT_VERIFY_PANIC` and does not set `SCRIPT_VERIFY_CHECKSHRINCS`. If Delving and PANIC are both active on P2MR leaf `0xc2`, Delving wins so SHRINCSnet stays correct. Enabling PANIC does not change the `p2mr-delving` interpreter. Enabling Delving does not execute CHECKSIGMUX on P2MR `0xc2`. P2TR `0xc2` stays CHECKSIGMUX when `SCRIPT_VERIFY_CSMUX` is set.

## 12. Mining Protocol

### 12.2 Coinbase Transaction

**Coinbase Transaction**: Special transaction with no inputs that creates new bitcoins

**CreateCoinbaseTransaction**: $\mathbb{N} \times \mathbb{Z} \times \mathbb{H} \times \mathbb{S} \rightarrow \mathcal{TX}$

Constructs a valid coinbase transaction for block at height $h$ with total fees $fees$, witness commitment hash $witness\_commitment$, and optional extra data $extra\_data$.

BIP34 requires the coinbase `scriptSig` to push the block height; see **Structure** and **Validation Rules** below. Full transaction equality for fixed arguments follows from the explicit field constraints above and the structural definition (a determinism obligation is not encoded as a separate **Property** because the current verifier cannot translate the coinbase constructor body).

**Structure**:
- **Input**: Single input with $prevout = \text{null}$, $scriptSig = \langle height, OP_0 \rangle$
- **Output**: Single output with $value = \text{GetBlockSubsidy}(height) + \text{totalFees}$
- **LockTime**: $nLockTime = height - 1$. After BIP54 this value is required (§5.4.9).

**Validation Rules**:
1. **Height Encoding**: $scriptSig$ must encode current block height
2. **No Inputs**: Must have exactly one input with null $prevout$
3. **Value Limit**: $value \leq \text{GetBlockSubsidy}(height) + \text{totalFees}$
4. **LockTime**: $height - 1$. After BIP54, that locktime is required and the coinbase $nSequence \neq 0xffffffff$.

**Note**: After BIP54 activation (§5.4.9), the required coinbase $\text{nLockTime}$
is $\text{height} - 1$ and the coinbase $nSequence \neq 0xffffffff$.
Before $H_{54}$, coinbase $\text{nLockTime}$ is not constrained by this rule.

### 12.4 Block Template Interface

**BlockTemplate**: Interface for mining software

**Properties**:
- Coinbase first: returns a block with at least one transaction (coinbase must be first)
- Deterministic structure: Block structure follows deterministic rules (coinbase first, then mempool transactions)
- Non-empty: $result \in \{valid, invalid\}$

**Required Methods**:
- `getBlockHeader()`: Return block header for hashing
- `getBlock()`: Return complete block (with dummy coinbase)
- `getCoinbaseTx()`: Return actual coinbase transaction
- `getCoinbaseCommitment()`: Return witness commitment
- `submitSolution(version, timestamp, nonce, coinbase)`: Submit mining solution

**Consensus Requirements**:
1. **SegWit Support**: Must include witness commitment in coinbase
2. **Version Bits**: Must respect BIP9 deployment states
3. **Weight Limits**: Must not exceed $W_{max} = 4 \times 10^6$ weight units
4. **Transaction Selection**: Must respect mempool fee policies

## 13. Engineering-Specific Edge Cases

**PROTOCOL.md** states consensus rules mainly as mathematical predicates, types, and state transitions ([§2](#2-system-model)–[§12](#12-mining-protocol) and cross-referenced clauses). This section adds consensus-critical material not covered by those predicates alone: **engineering invariants** in [§13.3.1](#1331-integer-arithmetic-overflowunderflow)–[§13.3.4](#1334-parser-determinism) (checked arithmetic on amounts and fees, canonical serialization and decoding, exact resource-limit boundaries, and deterministic rejection of malformed data), each of which must align with observable mainnet behavior; and **cross-module integration properties** in [§13.3.5](#1335-integration-proofs). Implementations must satisfy this section as strictly as the rest of the specification so nodes do not diverge.

### 13.3 Engineering Invariants

Subsections **[13.3.1](#1331-integer-arithmetic-overflowunderflow)**–**[13.3.5](#1335-integration-proofs)** state engineering invariants and cross-module integration properties that implementations must satisfy together with the consensus protocol.

#### 13.3.1 Integer Arithmetic Overflow/Underflow

**Critical Requirement**: All monetary value arithmetic must use checked operations to prevent overflow/underflow.

**Edge Cases**:
1. **Value Summation**: Input/output value summation can overflow `i64::MAX` when combining many large UTXOs
2. **Fee Calculation**: `total_in - total_out` can underflow or overflow near boundaries
3. **Coinbase Value**: `subsidy + fees` can exceed `MAX_MONEY` if not checked
4. **Fee Accumulation**: Summing fees across block transactions can overflow

**Implementation**: Use `checked_add()` and `checked_sub()` for all value arithmetic. Satoshi-denominated amounts must follow the same overflow and range rules as the live network (typically a signed 64-bit money type with `MAX_MONEY` bounds).

**Formula** (**F_OutputSumBounded**):
$$result == 0$$

The output sum is a signed 64-bit `bvadd`. CheckTransaction returns the overflow error exactly when that addition overflows. A valid result implies every output value is non-negative, no output exceeds `MAX_MONEY`, and a value equal to `MAX_MONEY` is still in range.

**Note**: Fee accumulation across a block (summing fees from all transactions
to validate the coinbase output) also requires checked arithmetic.
The theoretical maximum aggregate fee ($\approx 3.79 \times$ `i64::MAX`) exceeds
the signed 64-bit range if an attacker burned $\text{MAX\_MONEY}$ per transaction at
minimum weight. Implementations must use checked addition when accumulating
block fees, not only per-transaction fee arithmetic.

**Formula** (**F_FeeArithmeticNonNeg**):
$$result \geq 0$$

For valid transactions with $total\_in \geq total\_out \geq 0$ and $total\_in \leq M_{max}$: fee $= total\_in - total\_out \geq 0$.

**Formula** (**F_FeeArithmeticBounded**):
$$result \leq total\_in$$

The computed fee is always bounded above by the total input value when $total\_in \geq total\_out \geq 0$ and $total\_in \leq M_{max}$.

#### 13.3.2 Serialization/Deserialization Correctness

**Critical Requirement**: Wire format must match the canonical P2P serialization observed on the network byte-for-byte.

**Edge Cases**:
1. **VarInt Encoding**: Boundary values (`0xfc`, `0xfd`, `0xfe`, `0xff`) must use correct encoding format
2. **Little-Endian**: All integers must be serialized as little-endian
3. **Block Header**: Must be exactly 80 bytes
4. **Transaction Format**: Must match the canonical transaction byte layout

**Implementation**: Consolidated serialization module with round-trip correctness guarantees, exercised by tests in the consensus implementation.

**Theorem 13.3.2.1** (Serialization Round-Trip Correctness): Serialization and deserialization are inverse operations:

$$\forall x \in \mathcal{D}: \text{deserialize}(\text{serialize}(x)) = x$$

Where $\mathcal{D}$ is the domain of serializable data structures (block headers, transactions, etc.).

*Proof*: Wire fields are encoded in a fixed little-endian / VarInt layout that decode inverts. Byte-string round-trip is not a Z3 arithmetic obligation.

**Theorem 13.3.2.2** (Serialization Determinism): Serialization is deterministic:

$$\forall x \in \mathcal{D}: \text{serialize}(x) \text{ is deterministic (same input always produces same output)}$$

*Proof*: Serialization uses only the input structure and fixed encoding rules. Determinism of a byte encoder is not a Z3 arithmetic obligation.

#### 13.3.3 Resource Limit Enforcement

**Critical Requirement**: DoS protection limits must be enforced deterministically at exact boundaries.

**Edge Cases**:
1. **Script Operation Limit**: Increment then compare $c > L_{ops}$ ($L_{ops} = 201$). Exactly 201 counted non-push opcodes must pass; the 202nd must fail. (Base / WitnessV0 only; Tapscript has no 201-op cap.)
2. **Combined stack limit**: $|stack| + |altstack| \leq L_{stack} = 1000$ must pass; 1001 must fail. The check is the combined size, not the main stack alone.
3. **Transaction Size (non-witness / stripped)**: Exactly 1,000,000 bytes must pass, 1,000,001 must fail (full serialized size with witness may exceed 1,000,000 bytes up to $W_{max}$)
4. **Coinbase ScriptSig**: Must be exactly 2-100 bytes (boundary validation)

**Implementation**: All limits checked before resource exhaustion. Boundary behavior must match consensus on the live network exactly.

**Formula** (**F_CoinbaseScriptSigMin**):
$$result \geq 0$$

Headroom above the 2-byte minimum for a valid coinbase scriptSig: $result = len - 2 \geq 0$ when $len \geq 2$.

**Formula** (**F_CoinbaseScriptSigMax**):
$$result \geq 0$$

Distance below the 100-byte maximum for a valid coinbase scriptSig: $result = 100 - len \geq 0$ when $2 \leq len \leq 100$.

**Formula** (**F_StackSizeSafe**):
$$result \geq 0$$

Stack headroom before the 1000-item limit: $result = 999 - depth \geq 0$ when $0 \leq depth < 1000$.

**Formula** (**F_StackCombinedSafe**):
$$result \geq 0$$

Combined-stack headroom: $result = 1000 - (stack + alt) \geq 0$ when
$0 \leq stack \leq L_{stack}$, $0 \leq alt \leq L_{stack}$, and $stack + alt \leq L_{stack}$. **F_StackSizeSafe** is one stack only.

> Lock. `_verify_f_stack_combined_safe`.

**Formula** (**F_StackCombinedFail**):
$$result \geq 0$$

Overflow past the combined limit: $result = (stack + alt) - 1001 \geq 0$ when
$0 \leq stack \leq L_{stack}$, $0 \leq alt \leq L_{stack}$, and $stack + alt \geq 1001$.
1000 combined items pass; 1001 fail.

> Lock. `_verify_f_stack_combined_fail`.

#### 13.3.4 Parser Determinism

**Critical Requirement**: Malformed data must be rejected deterministically. All nodes must agree on invalid inputs.

**Edge Cases**:
1. **Truncated Data**: EOF at any point must be rejected with clear error
2. **Invalid Length Fields**: Length > remaining bytes, invalid VarInt encodings
3. **Malformed Structures**: Negative counts, maximum value abuse

**Implementation**: Wire-format parser with comprehensive error handling. Parser rejection behavior is covered by integration tests, for example [parser edge-case tests](https://github.com/BTCDecoded/blvm-consensus/blob/main/tests/engineering/parser_edge_cases.rs) in the `blvm-consensus` repository.

#### 13.3.5 Integration Proofs

Integration proofs verify that different consensus modules work together correctly, ensuring that cross-module interactions maintain mathematical correctness.

**Theorem 13.3.5.1** (CLTV locktime type): The boundary at $500{,}000{,}000$ is the CLTV type rule. It is not the kind of a relative lock.

$$\forall lt \in \mathbb{N}_{32}: \text{DecodeLocktime}(\text{EncodeLocktime}(lt)) = lt$$

*Proof*: Below $500{,}000{,}000$ the type is a block height, and at or above it the type is a timestamp. That determination is proven by blvm-spec-lock formal verification of **F_LocktimeTypeIsHeight** and **F_LocktimeTypeIsTimestamp**. Encode/decode round-trip is not a Z3 arithmetic obligation. A relative lock's kind is bit 22 (`CTX-002`).

**Formula** (**F_LocktimeTypeIsHeight**):
$$result \geq 0$$

Headroom below the block-height/timestamp boundary: $result = 500{,}000{,}000 - lt \geq 0$ when $0 \leq lt < 500{,}000{,}000$. Establishes that a locktime value in the block-height range has non-negative distance from the threshold.

**Formula** (**F_LocktimeTypeIsTimestamp**):
$$result \geq 0$$

Excess above the block-height/timestamp boundary: $result = lt - 500{,}000{,}000 \geq 0$ when $500{,}000{,}000 \leq lt < 2^{32}$. Establishes that a locktime value in the timestamp range has non-negative distance above the threshold.

**Theorem 13.3.5.2** (Locktime/Script Integration): Locktime validation integrates correctly with script execution:

$$\forall tx \in \mathcal{TX}, script \in \mathcal{SC}, lt \in \mathbb{N}_{32}:$$
$$\text{ExecuteScript}(script, tx, lt) \text{ uses consistent locktime validation}$$

*Proof*: Script CLTV uses the same $\text{BIP65Check}$ as transaction locktime. This is proven by blvm-spec-lock formal verification of **F_BIP65Passes**, **F_BIP65PassesZeroZero**, **F_BIP65PassesTimestamp**, **F_BIP65RejectsTypeMismatch**, **F_BIP65RejectsTypeMismatchReverse**, **F_BIP65RejectsValueTooLow**, and **F_BIP65RejectsTimestampValueTooLow**.

**Theorem 13.3.5.3** (Economic/Block Integration): Economic rules integrate correctly with block validation:

$$\forall b \in \mathcal{B}, h \in \mathbb{N}:$$
$$\text{ConnectBlock}(b, us, h) \text{ enforces economic invariants (subsidy, fees, supply limits)}$$

*Proof*: ConnectBlock applies subsidy, fee, and supply checks. Those checks are proven by blvm-spec-lock formal verification of **F_SubsidyZeroAfter33**, **F_FeeNonNeg**, and **F_TotalSupplyBound**.

#### 13.3.6 Spec-lock Formula Anchor Witness

Canonical **`Formula`** block for **named-formula** binding in **blvm-spec-lock**: downstream code may attach **`#[spec_locked("13.3", "F_SpecLockWitness")]`**, and **`cargo spec-lock verify`** (with **`--spec-path`** to this document) derives the obligation from the formula body below. The predicate is deliberately trivial (**Boolean truth**) so verification of the **`F_*`** anchor mechanism does not depend on the substantive consensus lemmas in §§13.3.1–13.3.5.

**Formula** (**F_SpecLockWitness**):

$$true$$
