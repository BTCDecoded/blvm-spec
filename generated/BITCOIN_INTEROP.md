# Bitcoin Network Interoperability and Relay Policy (Tier 3)

Generated automatically from `PROTOCOL.md`, `ARCHITECTURE.md`, `CONSENSUS_SPEC.md`, and `tier-manifest.json`.

**Non-consensus notice:** Nothing in this file can cause a chain split on identical block bytes.
- **T3a (P2P Wire Interop)** is needed only if your node exchanges headers, blocks, or transactions over the Bitcoin TCP P2P network.
- **T3b (Relay and Mempool Policy)** governs local mempool admission, standardness, and RBF. A validating node with no mempool (or a different relay policy) can omit all of T3b and stay in exact consensus with Bitcoin mainnet.

## Part 1: Tier 3a (P2P Wire Interoperability)

### 10.1 Message Types

*Source: `PROTOCOL.md` section 10.1 | Tier: T3a | Confidence: high*

**NetworkMessage**: $\mathcal{M} = \{\text{version}, \text{verack}, \text{addr}, \text{inv}, \text{getdata}, \text{tx}, \text{block}, \text{headers}, \text{getheaders}, \text{ping}, \text{pong}\}$

**Message Flow**:
1. **Connection**: Nodes establish TCP connections
2. **Handshake**: Exchange `version` and `verack` messages
3. **Synchronization**: Request and receive blocks/headers
4. **Transaction Relay**: Broadcast new transactions
5. **Maintenance**: Periodic `ping`/`pong` to maintain connections

#### 10.1.1 Message Header Parsing

*Source: `PROTOCOL.md` section 10.1.1 | Tier: T3a | Confidence: high*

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

*Source: `PROTOCOL.md` section 10.2 | Tier: T3a | Confidence: high*

**Connection Types**:
- **Outbound**: Active connections to other nodes
- **Inbound**: Passive connections from other nodes
- **Feeler**: Short-lived connections for peer discovery
- **Block-Relay**: Connections that only relay blocks

Further P2P lifecycle and dispatch details appear with [§10.3](./ARCHITECTURE.md#103-peer-discovery) and [§10.6](./ARCHITECTURE.md#106-dandelion-k-anonymity) in [`ARCHITECTURE.md`](./ARCHITECTURE.md).

#### 10.2.1 Handshake Invariants

*Source: `PROTOCOL.md` section 10.2.1 | Tier: T3a | Confidence: high*

**HandleVersionReceived**: On receipt of `version` message, node must send `verack` only after processing. VerAck is never sent before Version.

**Note**: Version-before-VerAck ordering: $\text{VerAckSent} \implies \text{VersionReceived}$: VerAck is only sent after Version is received and processed. This is a temporal state-machine property on protocol session state variables, not a function postcondition expressible as a Z3 arithmetic constraint.

**Theorem 10.2.1** (Handshake Ordering): Version must be received before VerAck can be sent. This ensures proper connection establishment and prevents protocol violations.

### 10.3 Peer Discovery

*Source: `ARCHITECTURE.md` section 10.3 | Tier: T3a | Confidence: high*

**AddrMan**: Address manager maintaining peer database

**GetAddr**: Request peer addresses from connected nodes
**Addr**: Broadcast known peer addresses

### 10.4 Block Synchronization

*Source: `PROTOCOL.md` section 10.4 | Tier: T3a | Confidence: high*

**GetHeaders**: Request block headers from a specific point
**Headers**: Response containing block headers
**GetBlocks**: Request block inventory (deprecated)
**Inv**: Inventory message listing available objects
**GetData**: Request specific objects (blocks, transactions)
**Block**: Full block data
**MerkleBlock**: Block with merkle proof for filtered nodes

### 10.5 Transaction Relay

*Source: `PROTOCOL.md` section 10.5 | Tier: T3a | Confidence: high*

**Tx**: Broadcast transaction to peers
**MemPool**: Request mempool contents
**FeeFilter**: Set minimum fee rate for transaction relay

## Part 2: Tier 3b (Relay and Mempool Policy)

### 9.1 Mempool Validation

*Source: `PROTOCOL.md` section 9.1 | Tier: T3b | Confidence: high*

**AcceptToMemoryPool**: $\mathcal{TX} \times \mathcal{US} \rightarrow \{\text{accepted}, \text{rejected}\}$

**Properties**:
- Boolean result: $result \in \{\text{true}, \text{false}\}$

**Note**: Acceptance correctness: $result = \text{accepted} \implies \text{CheckTransaction}(tx) = \text{valid} \land \neg \text{IsCoinbase}(tx)$. Coinbase is always rejected.

#### 9.1.1 Transaction Finality

*Source: `PROTOCOL.md` section 9.1.1 | Tier: T3b | Confidence: high*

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

*Source: `PROTOCOL.md` section 9.2 | Tier: T3b | Confidence: high*
*Editorial note: Matches Core v30+/v31.99 100,000-byte OP_RETURN limit, contradicting outdated SPEC_CORE_DELTA.md D-05.*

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

*Source: `PROTOCOL.md` section 9.3 | Tier: T3b | Confidence: high*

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

## Part 3: Tier 3 Rules From CONSENSUS_SPEC.md

### SC-014 (T3b (Relay and Mempool Policy))
- **Rule:** Under SCRIPT_VERIFY_MINIMALIF, IF/NOTIF condition bytes MUST be empty or exactly 0x01.
- **Confidence:** high
- **Evidence:** bitcoin-core/src/script/interpreter.cpp:621 explicitly states: 'Under witness v0 rules it is only a policy rule, enabled through SCRIPT_VERIFY_MINIMALIF' (src/policy/policy.h:123; absent from GetBlockScriptFlags at validation.cpp:2249-2285). Tapscript minimal-IF is T1 in TAP-013.
- **Note:** Misclassified in CONSENSUS_SPEC.md as consensus: in Core, WitnessV0 SCRIPT_VERIFY_MINIMALIF is strictly relay policy (T3b). Tapscript minimal-IF is T1 (TAP-013).

### CTX-009 (T3b (Relay and Mempool Policy))
- **Rule:** Mempool admission MUST require absolute and relative locktimes satisfied at chain tip.
- **Confidence:** high
- **Evidence:** CheckFinalTxAtTip (bitcoin-core/src/validation.cpp:148, 816) is mempool admission policy; block finality is CTX-015.

### SEG-002 (T3b (Relay and Mempool Policy))
- **Rule:** Virtual size MUST satisfy weight/4 ≤ vsize ≤ weight/4 + 1.
- **Confidence:** high
- **Evidence:** Virtual size (GetVirtualTransactionSize = ceil(weight/4)) is used only for fee-rate/mempool policy and mining templates; consensus enforces weight (SEG-001, BLK-007).

### MEM-001 (T3b (Relay and Mempool Policy))
- **Rule:** Coinbase transactions MUST NOT be accepted to the mempool.
- **Confidence:** high
- **Evidence:** Rejecting coinbase transactions from mempool is local mempool admission policy (bitcoin-core/src/validation.cpp PreChecks).

### MEM-002 (T3b (Relay and Mempool Policy))
- **Rule:** Mempool transactions MUST pass CheckTransaction and IsStandardTx.
- **Confidence:** high
- **Evidence:** IsStandardTx is strictly mempool relay policy (bitcoin-core/src/policy/policy.cpp:100).

### MEM-003 (T3b (Relay and Mempool Policy))
- **Rule:** Non-witness serialized size MUST be ≥ 65 bytes for mempool acceptance.
- **Confidence:** high
- **Evidence:** MIN_STANDARD_TX_NONWITNESS_SIZE = 65 is mempool policy (bitcoin-core/src/policy/policy.h:40); blocks accept valid <65-byte non-witness txs.

### MEM-004 (T3b (Relay and Mempool Policy))
- **Rule:** RBF replacement MUST require conflicting prevouts and a higher fee rate. Conservative mode also requires a signal (`nSequence < SEQUENCE_FINAL`). Standard mode does not.
- **Confidence:** high
- **Evidence:** RBF replacement rules are strictly local mempool relay policy.
