#!/usr/bin/env python3
"""
Generate tiered views of the BLVM Orange Paper and verify 100% tier coverage.

Canonical sources (unchanged section numbering for blvm-spec-lock and lean/):
  - PROTOCOL.md
  - ARCHITECTURE.md
  - CONSENSUS_SPEC.md (tagged inline with Tier and Confidence per rule)
  - tier-manifest.json (single source of truth for section and rule tiers)

Generated views (under generated/):
  - BITCOIN_CONSENSUS_RULES.md     (T1 Mainnet Consensus rule register)
  - BITCOIN_CONSENSUS_SPEC.md      (T1 Mathematical Spec from PROTOCOL.md + ARCHITECTURE.md 11.3)
  - BITCOIN_INTEROP.md             (T3a P2P Wire Interop + T3b Relay Policy)
  - TIER_CLASSIFICATION_TABLE.md   (All 94 sections + all 172 rules + Josh decisions)

Usage:
  python3 scripts/generate-tier-views.py --tag-register --generate
  python3 scripts/generate-tier-views.py --check
"""

from __future__ import annotations

import argparse
import json
import pathlib
import re
import sys
from collections import Counter

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
MANIFEST_PATH = REPO_ROOT / "tier-manifest.json"
PROTOCOL_PATH = REPO_ROOT / "PROTOCOL.md"
ARCH_PATH = REPO_ROOT / "ARCHITECTURE.md"
REGISTER_PATH = REPO_ROOT / "CONSENSUS_SPEC.md"
TIERS_DOC_PATH = REPO_ROOT / "TIERS.md"
GENERATED_DIR = REPO_ROOT / "generated"

HEADING_RE = re.compile(r"^(#{2,6})\s+(\d+(?:\.\d+)*)\s+(.+)$")
RULE_HEADER_RE = re.compile(r"^### ([A-Z]+-\d+)\s*$", re.M)

VALID_TIERS = {"T1", "T2", "T3a", "T3b", "T4", "T5"}
VALID_CONFIDENCE = {"high", "medium", "low"}

TIER_LABELS = {
    "T1": "T1 (Mainnet Consensus)",
    "T2": "T2 (Alternative-Network Consensus)",
    "T3a": "T3a (P2P Wire Interop)",
    "T3b": "T3b (Relay and Mempool Policy)",
    "T4": "T4 (Proposed Soft Forks and Optional Extensions)",
    "T5": "T5 (Derived Theorems, Proofs, and Implementation Scaffolding)",
}


def strip_em_dashes(text: str) -> str:
    """Replace em dashes in generated text with plain ASCII."""
    text = text.replace(" \u2014 ", ": ")
    text = text.replace("\u2014", " - ")
    return text


def parse_sections(path: pathlib.Path) -> list[dict]:
    """Parse numbered markdown sections (### 5.1, #### 5.1.1, etc.) preserving boundaries."""
    lines = path.read_text(encoding="utf-8").splitlines()
    raw_headers = []
    for idx, line in enumerate(lines):
        m = HEADING_RE.match(line)
        if m:
            raw_headers.append((idx, len(m.group(1)), m.group(2), m.group(3).strip()))

    sections = []
    for i, (start_idx, level, sec_id, title) in enumerate(raw_headers):
        # End at the next heading of any level (numbered or top-level ##)
        end_idx = len(lines)
        for j in range(start_idx + 1, len(lines)):
            if re.match(r"^#{2,6}\s+", lines[j]):
                end_idx = j
                break
        body = "\n".join(lines[start_idx + 1 : end_idx]).strip()
        sections.append(
            {
                "file": path.name,
                "id": sec_id,
                "level": level,
                "title": title,
                "start_line": start_idx + 1,
                "end_line": end_idx,
                "heading_line": lines[start_idx],
                "body": body,
            }
        )
    return sections


def parse_rules(path: pathlib.Path) -> list[dict]:
    """Parse all numbered rules (### HDR-001, etc.) from CONSENSUS_SPEC.md."""
    text = path.read_text(encoding="utf-8")
    matches = list(RULE_HEADER_RE.finditer(text))
    rules = []
    for idx, m in enumerate(matches):
        rid = m.group(1)
        start = m.end()
        # End at next rule, next section ##, or horizontal rule ---
        next_pos = matches[idx + 1].start() if idx + 1 < len(matches) else len(text)
        chunk = text[start:next_pos]
        # Trim trailing ## section or --- separator belonging to next section
        sec_cut = re.search(r"\n(?:## |\n---)", chunk)
        if sec_cut:
            chunk = chunk[: sec_cut.start()]
        rules.append({"id": rid, "raw_body": chunk.strip()})
    return rules


def clean_spec_body_for_external(body: str) -> str:
    """Strip mermaid diagrams and BLVM-specific lock/implementation callouts for outside readers."""
    # Remove mermaid fenced blocks
    body = re.sub(r"```mermaid.*?```", "", body, flags=re.S)
    out_lines = []
    skip_blvm_block = False
    for line in body.splitlines():
        stripped = line.strip()
        # Drop spec-lock witness pointers and BLVM crate implementation notes
        if stripped.startswith("> Lock."):
            continue
        if stripped.startswith("**Implementation Note**:") and (
            "blvm-consensus" in stripped or "try_verify_" in stripped
        ):
            continue
        if stripped.startswith("Public entry points:") and "connect_block" in stripped:
            continue
        if stripped.startswith("**Implementation**:") and "blvm-consensus" in stripped:
            continue
        if "blvm-spec-lock" in stripped and (
            stripped.startswith("*Proof*:") or stripped.startswith("`blvm-spec-lock`")
        ):
            continue
        if stripped.startswith("Implementation contract for **ConnectBlock** (`connect_block_inner`"):
            out_lines.append(
                "Normative block connection order (implementation-neutral summary; see TIERS.md for BIP54 exclusion and Core deltas):"
            )
            continue
        # Remove BIP54 inline mentions in 5.3.3 step 3
        if "BIP30, BIP34, BIP54" in line:
            line = line.replace("BIP30, BIP34, BIP54, …", "BIP30, BIP34, BIP65, BIP66, BIP68, BIP90, BIP112, BIP113, BIP141, BIP147, BIP341/342")
        if "Theorem 8.1" in line and "debug" in line.lower():
            continue
        out_lines.append(line)

    cleaned = "\n".join(out_lines)
    cleaned = re.sub(r"\n{3,}", "\n\n", cleaned).strip()
    return strip_em_dashes(cleaned)


def tag_consensus_register(manifest: dict, dry_run: bool = False) -> tuple[bool, str]:
    """Insert or update - **Tier:** and - **Confidence:** on every rule in CONSENSUS_SPEC.md."""
    text = REGISTER_PATH.read_text(encoding="utf-8")
    rule_map = manifest["rules"]
    lines = text.splitlines()
    out = []
    i = 0
    while i < len(lines):
        line = lines[i]
        m = re.match(r"^### ([A-Z]+-\d+)\s*$", line)
        if not m:
            out.append(line)
            i += 1
            continue
        rid = m.group(1)
        out.append(line)
        i += 1
        # Skip existing Tier/Confidence lines if re-running
        while i < len(lines) and (
            lines[i].startswith("- **Tier:**") or lines[i].startswith("- **Confidence:**")
        ):
            i += 1
        entry = rule_map[rid]
        tier_label = TIER_LABELS[entry["tier"]]
        out.append(f"- **Tier:** {tier_label}")
        out.append(f"- **Confidence:** {entry['confidence']}")
    new_text = "\n".join(out) + "\n"
    changed = new_text != text
    if changed and not dry_run:
        REGISTER_PATH.write_text(new_text, encoding="utf-8")
    return changed, new_text


def render_consensus_rules(manifest: dict, rules: list[dict]) -> str:
    """Build generated/BITCOIN_CONSENSUS_RULES.md from T1 rules in CONSENSUS_SPEC.md."""
    rule_map = manifest["rules"]
    t1_rules = [r for r in rules if rule_map[r["id"]]["tier"] == "T1"]

    by_prefix: dict[str, list[dict]] = {}
    for r in t1_rules:
        prefix = r["id"].split("-")[0]
        by_prefix.setdefault(prefix, []).append(r)

    prefix_names = {
        "HDR": "1. Header Validation",
        "BLK": "2. Block Structure",
        "TX": "3. Transaction Structure and Sighash",
        "CB": "4. Coinbase Rules",
        "SC": "5. Script Validation",
        "UTX": "6. UTXO Set Transitions",
        "CTX": "7. Contextual Validation and Sequence Locks",
        "SF": "8. Mainnet Soft Fork Activations",
        "CONST": "9. Consensus Constants (Mainnet)",
        "ECO": "10. Economic Rules",
        "POW": "11. Proof of Work",
        "SEG": "12. Segregated Witness (BIP141/143)",
        "TAP": "13. Taproot (BIP341/342)",
        "REORG": "14. Fork Choice and Chain Reorganization",
        "ENG": "15. Consensus Wire Serialization and Parsing",
    }

    lines = [
        "# Bitcoin Mainnet Consensus Rule Register (Tier 1)",
        "",
        "Generated automatically from `CONSENSUS_SPEC.md` and `tier-manifest.json` via `scripts/generate-tier-views.py`.",
        "Do not edit this file by hand. Edit `CONSENSUS_SPEC.md` or `tier-manifest.json` and regenerate.",
        "",
        "## Scope",
        "",
        f"This document contains only **Tier 1 (Mainnet Consensus)** rules ({len(t1_rules)} of {len(rules)} rules in `CONSENSUS_SPEC.md`).",
        "A rule is in Tier 1 if disagreeing on it can cause two Bitcoin mainnet nodes given the same blocks to disagree on block validity or active chain tip.",
        "",
        "Excluded from this file (see `TIERS.md` and `generated/TIER_CLASSIFICATION_TABLE.md`):",
        "- **T2**: Testnet3, Testnet4 (BIP94), Signet (BIP325), and Regtest rules.",
        "- **T3a/T3b**: P2P TCP message framing and mempool/relay policy (including `MEM-*`, `CTX-009`, and `SC-014` WitnessV0 `SCRIPT_VERIFY_MINIMALIF`).",
        "- **T4**: Inactive/proposed soft forks (BIP54 Consensus Cleanup, BIP119 CTV, BIP348 CSFS) and optional extensions (UTXO commitments, Dandelion++).",
        "- **T5**: Derived mathematical theorems, internal helper contracts (`CalculateScriptFlags`, `CountTapscriptSigOps`, `IsSegWitTransaction`, `VerifyUtxoSupply`), and BLVM/Z3 scaffolding.",
        "",
        "BLVM Rust paths and Z3 verification lines are stripped here. Rule IDs are preserved verbatim for cross-referencing.",
        "",
        "## Mainnet Activation Heights and Exceptions (Active Rules Only)",
        "",
        "| Rule / BIP | Mainnet Activation | Notes |",
        "|------------|--------------------|-------|",
        "| P2SH (BIP16) | Baseline script mask | Active on every block except exception block 170,060 (`00000000000002dc756eebf4f49723ed8d30cc28a5f108eb94b1ba88ac4f9c22`) |",
        "| BIP30 duplicate txid | Every height | Exempt only at blocks 91,842 (`00000000000a4d0a398161ffc163c503763b1f4360639393e0e4c8e300e0caec`) and 91,880 (`00000000000743f190a18c5577a3c2d2a1f610ae9601ac046a38084ccb7cd721`); lookup may be skipped between BIP34 activation and height 1,983,702 on the known chain |",
        "| BIP34 height in coinbase | 227,931 | Also raises minimum header version to 2 (BIP90) |",
        "| BIP66 strict DER | 363,725 | Adds `SCRIPT_VERIFY_DERSIG`; raises minimum header version to 3 (BIP90) |",
        "| BIP65 CLTV | 388,381 | Adds `SCRIPT_VERIFY_CHECKLOCKTIMEVERIFY`; raises minimum header version to 4 (BIP90) |",
        "| BIP68 / BIP112 / BIP113 | 419,328 | Adds `SCRIPT_VERIFY_CHECKSEQUENCEVERIFY`, sequence locks, and MTP cutoff for tx finality |",
        "| BIP141 / BIP143 / BIP147 (SegWit) | 481,824 | Adds `SCRIPT_VERIFY_NULLDUMMY` and enforces witness commitment / block weight rules; `SCRIPT_VERIFY_WITNESS` is in baseline mask |",
        "| BIP341 / BIP342 (Taproot) | Baseline script mask | Active on every block except exception block 692,261 (`0000000000000000000f14c35b2d841e986ab5441de8c585d5ffe55ea1e395ad`); historical activation height 709,632 |",
        "",
        "## Known Core-vs-Paper Discrepancies Affecting Tier 1 Rules",
        "",
        "Implementers matching Bitcoin mainnet consensus should note these discrepancies found during source verification against Bitcoin Core v31.99 (`471323f`):",
        "1. **CB-009 (Witness commitment without witness data)**: Core `CheckWitnessMalleation` (`src/validation.cpp:3867-3897`) validates the coinbase witness commitment and 32-byte witness reserved value whenever SegWit is active and a commitment output exists, even if zero transactions carry witness data. `CB-009` currently states the check only when an input has a witness item.",
        "2. **HDR-004 (Future block timestamp)**: Core (`src/validation.cpp:4103`) compares against local system clock `NodeClock::now() + 7200`, not peer-adjusted `network_time`.",
        "3. **HDR-003 (Zero timestamp)**: Core (`src/validation.cpp:3823-3830, 4075-4105`) has no standalone `timestamp != 0` check; on mainnet `height >= 1`, `timestamp > MTP` already implies `timestamp > 0`.",
        "4. **REORG-001 / ARCHITECTURE.md 11.3**: Fork choice requires the **valid** chain with strictly greater cumulative work (`FindMostWorkChain`, `src/validation.cpp:3116-3146`). `ARCHITECTURE.md` 11.3 line 83 erroneously says 'longer chain' and omits validity.",
        "5. **SC-022 / CScriptNum width**: Core enforces a 4-byte `CScriptNum` default (`src/script/script.h:243`) and a 5-byte `CScriptNum` width for `OP_CHECKLOCKTIMEVERIFY` and `OP_CHECKSEQUENCEVERIFY` (`src/script/interpreter.cpp:544, 574`). `PROTOCOL.md` 5.4.5 omits these byte-width limits.",
        "6. **BLK-005 (Assume-valid)**: Skipping scripts on ancestors of an assumed-valid block is an optional sync optimization, not a consensus rule. Validating every script matches mainnet consensus identically.",
        "7. **UTX-001 / UTX-002 (Provably unspendable outputs)**: Excluding `OP_RETURN` and `>10,000`-byte scripts from the UTXO set cannot change block validity verdicts, but is required to match Core's UTXO set count and AssumeUTXO MuHash (`src/validation.cpp:2213`).",
        "",
    ]

    for prefix, heading in prefix_names.items():
        group = by_prefix.get(prefix, [])
        if not group:
            continue
        lines.append(f"## {heading}")
        lines.append("")
        for r in group:
            rid = r["id"]
            entry = rule_map[rid]
            rule_line = ""
            spec_line = ""
            for bl in r["raw_body"].splitlines():
                if bl.startswith("- **Rule:**"):
                    rule_line = strip_em_dashes(bl)
                elif bl.startswith("- **Specification:**"):
                    spec_line = strip_em_dashes(bl)
            lines.append(f"### {rid}")
            lines.append(rule_line)
            if spec_line:
                lines.append(spec_line)
            lines.append(f"- **Confidence:** {entry['confidence']}")
            lines.append(f"- **Evidence:** {strip_em_dashes(entry['evidence'])}")
            if entry.get("notes"):
                lines.append(f"- **Note:** {strip_em_dashes(entry['notes'])}")
            lines.append("")

    return "\n".join(lines).strip() + "\n"


def render_consensus_spec(manifest: dict, proto_secs: list[dict], arch_secs: list[dict]) -> str:
    """Build generated/BITCOIN_CONSENSUS_SPEC.md from T1 sections of PROTOCOL.md + ARCHITECTURE.md."""
    sec_map = manifest["sections"]
    all_secs = proto_secs + arch_secs
    t1_secs = [s for s in all_secs if sec_map[f"{s['file']}#{s['id']}"]["tier"] == "T1"]

    def sort_key(s: dict) -> tuple[int, ...]:
        return tuple(int(p) for p in s["id"].split("."))

    t1_secs.sort(key=sort_key)

    lines = [
        "# Bitcoin Mainnet Consensus Mathematical Specification (Tier 1 Extract)",
        "",
        "Generated automatically from `PROTOCOL.md`, `ARCHITECTURE.md`, and `tier-manifest.json` via `scripts/generate-tier-views.py`.",
        "Original Orange Paper section numbers are preserved verbatim so cross-references and `blvm-spec-lock` IDs remain stable.",
        "",
        "## Section Mapping (Included Tier 1 Sections)",
        "",
        "| Section | Source File | Title | Confidence |",
        "|---------|-------------|-------|------------|",
    ]
    for s in t1_secs:
        key = f"{s['file']}#{s['id']}"
        entry = sec_map[key]
        lines.append(f"| {s['id']} | `{s['file']}` | {strip_em_dashes(s['title'])} | {entry['confidence']} |")

    lines.extend(
        [
            "",
            "## Important Errata Carried Forward From Canonical Sources",
            "",
            "- **Section 5.3.2 (`ConnectBlock`)**: The piecewise formula omits block weight (`4,000,000`), block sigop cost (`80,000`), BIP30/34, relative sequence locks, witness commitment, and merkle root/CVE-2012-2459 checks. Read 5.3.2 together with 5.3.3 and `generated/BITCOIN_CONSENSUS_RULES.md`.",
            "- **Section 11.3 (`Chain Reorganization`, pulled from `ARCHITECTURE.md`)**: Fork choice selects the **valid** chain with strictly greater cumulative work (`FindMostWorkChain`, `bitcoin-core/src/validation.cpp:3116`). Ignore the prose phrase 'longer chain' in the canonical paragraph.",
            "- **Section 13.3.3 (`Resource Limit Enforcement`)**: The 1,000,000-byte transaction limit applies to **non-witness (stripped)** serialized size (`bitcoin-core/src/consensus/tx_check.cpp:18`), not total serialized size with witness.",
            "- **Section 5.4.5 (`DecodeCScriptNum`)**: Standard script numeric opcodes enforce a 4-byte `CScriptNum` limit (`bitcoin-core/src/script/script.h:243`), while `OP_CHECKLOCKTIMEVERIFY` and `OP_CHECKSEQUENCEVERIFY` allow 5-byte `CScriptNum` operands (`bitcoin-core/src/script/interpreter.cpp:544, 574`).",
            "",
        ]
    )

    for s in t1_secs:
        key = f"{s['file']}#{s['id']}"
        entry = sec_map[key]
        lines.append(f"{'#' * s['level']} {s['id']} {strip_em_dashes(s['title'])}")
        lines.append("")
        lines.append(f"*Source: `{s['file']}` section {s['id']} | Tier: T1 | Confidence: {entry['confidence']}*")
        if entry.get("notes"):
            lines.append(f"*Editorial note: {strip_em_dashes(entry['notes'])}*")
        lines.append("")
        cleaned = clean_spec_body_for_external(s["body"])
        if cleaned:
            lines.append(cleaned)
            lines.append("")

    return "\n".join(lines).strip() + "\n"


def render_interop_doc(manifest: dict, proto_secs: list[dict], arch_secs: list[dict], rules: list[dict]) -> str:
    """Build generated/BITCOIN_INTEROP.md from T3a (P2P Wire) and T3b (Relay/Mempool Policy)."""
    sec_map = manifest["sections"]
    rule_map = manifest["rules"]
    all_secs = proto_secs + arch_secs

    def sort_key(s: dict) -> tuple[int, ...]:
        return tuple(int(p) for p in s["id"].split("."))

    t3a_secs = sorted(
        [s for s in all_secs if sec_map[f"{s['file']}#{s['id']}"]["tier"] == "T3a"],
        key=sort_key,
    )
    t3b_secs = sorted(
        [s for s in all_secs if sec_map[f"{s['file']}#{s['id']}"]["tier"] == "T3b"],
        key=sort_key,
    )
    t3_rules = [r for r in rules if rule_map[r["id"]]["tier"] in {"T3a", "T3b"}]

    lines = [
        "# Bitcoin Network Interoperability and Relay Policy (Tier 3)",
        "",
        "Generated automatically from `PROTOCOL.md`, `ARCHITECTURE.md`, `CONSENSUS_SPEC.md`, and `tier-manifest.json`.",
        "",
        "**Non-consensus notice:** Nothing in this file can cause a chain split on identical block bytes.",
        "- **T3a (P2P Wire Interop)** is needed only if your node exchanges headers, blocks, or transactions over the Bitcoin TCP P2P network.",
        "- **T3b (Relay and Mempool Policy)** governs local mempool admission, standardness, and RBF. A validating node with no mempool (or a different relay policy) can omit all of T3b and stay in exact consensus with Bitcoin mainnet.",
        "",
        "## Part 1: Tier 3a (P2P Wire Interoperability)",
        "",
    ]

    for s in t3a_secs:
        key = f"{s['file']}#{s['id']}"
        entry = sec_map[key]
        lines.append(f"{'#' * s['level']} {s['id']} {strip_em_dashes(s['title'])}")
        lines.append("")
        lines.append(f"*Source: `{s['file']}` section {s['id']} | Tier: T3a | Confidence: {entry['confidence']}*")
        lines.append("")
        cleaned = clean_spec_body_for_external(s["body"])
        if cleaned:
            lines.append(cleaned)
            lines.append("")

    lines.extend(["## Part 2: Tier 3b (Relay and Mempool Policy)", ""])

    for s in t3b_secs:
        key = f"{s['file']}#{s['id']}"
        entry = sec_map[key]
        lines.append(f"{'#' * s['level']} {s['id']} {strip_em_dashes(s['title'])}")
        lines.append("")
        lines.append(f"*Source: `{s['file']}` section {s['id']} | Tier: T3b | Confidence: {entry['confidence']}*")
        if entry.get("notes"):
            lines.append(f"*Editorial note: {strip_em_dashes(entry['notes'])}*")
        lines.append("")
        cleaned = clean_spec_body_for_external(s["body"])
        if cleaned:
            lines.append(cleaned)
            lines.append("")

    lines.extend(["## Part 3: Tier 3 Rules From CONSENSUS_SPEC.md", ""])
    for r in t3_rules:
        rid = r["id"]
        entry = rule_map[rid]
        rule_line = ""
        for bl in r["raw_body"].splitlines():
            if bl.startswith("- **Rule:**"):
                rule_line = strip_em_dashes(bl)
        lines.append(f"### {rid} ({TIER_LABELS[entry['tier']]})")
        lines.append(rule_line)
        lines.append(f"- **Confidence:** {entry['confidence']}")
        lines.append(f"- **Evidence:** {strip_em_dashes(entry['evidence'])}")
        if entry.get("notes"):
            lines.append(f"- **Note:** {strip_em_dashes(entry['notes'])}")
        lines.append("")

    return "\n".join(lines).strip() + "\n"


def render_classification_table(
    manifest: dict, proto_secs: list[dict], arch_secs: list[dict], rules: list[dict]
) -> str:
    """Build generated/TIER_CLASSIFICATION_TABLE.md covering every section and every rule."""
    sec_map = manifest["sections"]
    rule_map = manifest["rules"]

    sec_counts = Counter(v["tier"] for v in sec_map.values())
    rule_counts = Counter(v["tier"] for v in rule_map.values())
    sec_conf = Counter(v["confidence"] for v in sec_map.values())
    rule_conf = Counter(v["confidence"] for v in rule_map.values())

    total_secs = len(proto_secs) + len(arch_secs)
    total_rules = len(rules)
    lines = [
        "# Complete Tier Classification Table (All Sections and All Rules)",
        "",
        "Generated automatically from `tier-manifest.json` via `scripts/generate-tier-views.py`.",
        "",
        "## Summary Counts",
        "",
        f"| Tier | Description | Sections (of {total_secs}) | Rules (of {total_rules}) |",
        "|------|-------------|-----------------:|---------------:|",
    ]
    for t in ["T1", "T2", "T3a", "T3b", "T4", "T5"]:
        lines.append(f"| **{t}** | {TIER_LABELS[t]} | {sec_counts[t]} | {rule_counts[t]} |")

    lines.extend(
        [
            "",
            f"Confidence breakdown (sections): high={sec_conf['high']}, medium={sec_conf['medium']}, low={sec_conf['low']}.",
            f"Confidence breakdown (rules): high={rule_conf['high']}, medium={rule_conf['medium']}, low={rule_conf['low']}.",
            "",
            f"## Part 1: Every Numbered Section in `PROTOCOL.md` and `ARCHITECTURE.md` ({total_secs} sections)",
            "",
            "| File | Section | Title | Tier | Confidence | Evidence | What Would Change It |",
            "|------|---------|-------|------|------------|----------|----------------------|",
        ]
    )

    for s in proto_secs + arch_secs:
        key = f"{s['file']}#{s['id']}"
        e = sec_map[key]
        lines.append(
            "| `{file}` | {sid} | {title} | **{tier}** | {conf} | {ev} | {chg} |".format(
                file=s["file"],
                sid=s["id"],
                title=strip_em_dashes(s["title"]).replace("|", "/"),
                tier=e["tier"],
                conf=e["confidence"],
                ev=strip_em_dashes(e["evidence"]).replace("|", "/"),
                chg=strip_em_dashes(e["would_change_if"]).replace("|", "/"),
            )
        )

    lines.extend(
        [
            "",
            "## Part 2: Every Rule in `CONSENSUS_SPEC.md` (172 rules)",
            "",
            "| Rule ID | Tier | Confidence | Evidence | What Would Change It |",
            "|---------|------|------------|----------|----------------------|",
        ]
    )

    for r in rules:
        rid = r["id"]
        e = rule_map[rid]
        lines.append(
            "| `{rid}` | **{tier}** | {conf} | {ev} | {chg} |".format(
                rid=rid,
                tier=e["tier"],
                conf=e["confidence"],
                ev=strip_em_dashes(e["evidence"]).replace("|", "/"),
                chg=strip_em_dashes(e["would_change_if"]).replace("|", "/"),
            )
        )

    lines.extend(
        [
            "",
            "## Part 3: Items Flagged for Josh's Decision",
            "",
            "| Item | Current Tier | Confidence | Issue / Question for Josh |",
            "|------|--------------|------------|---------------------------|",
        ]
    )

    for s in proto_secs + arch_secs:
        key = f"{s['file']}#{s['id']}"
        e = sec_map[key]
        if e.get("needs_josh_decision"):
            lines.append(
                f"| `{key}` ({strip_em_dashes(s['title']).replace('|', '/')}) | **{e['tier']}** | {e['confidence']} | {strip_em_dashes(e.get('notes', '')).replace('|', '/')} |"
            )

    for r in rules:
        rid = r["id"]
        e = rule_map[rid]
        if e.get("needs_josh_decision"):
            lines.append(
                f"| `{rid}` | **{e['tier']}** | {e['confidence']} | {strip_em_dashes(e.get('notes', '')).replace('|', '/')} |"
            )

    return "\n".join(lines).strip() + "\n"


def validate_manifest(manifest: dict, proto_secs: list[dict], arch_secs: list[dict], rules: list[dict]) -> list[str]:
    """Validate 100% coverage and schema integrity."""
    errors = []
    expected_secs = {f"{s['file']}#{s['id']}" for s in proto_secs + arch_secs}
    actual_secs = set(manifest.get("sections", {}).keys())
    if expected_secs != actual_secs:
        missing = sorted(expected_secs - actual_secs)
        extra = sorted(actual_secs - expected_secs)
        if missing:
            errors.append(f"Missing sections in tier-manifest.json: {missing}")
        if extra:
            errors.append(f"Unknown sections in tier-manifest.json: {extra}")

    expected_rules = {r["id"] for r in rules}
    actual_rules = set(manifest.get("rules", {}).keys())
    if expected_rules != actual_rules:
        missing = sorted(expected_rules - actual_rules)
        extra = sorted(actual_rules - expected_rules)
        if missing:
            errors.append(f"Missing rules in tier-manifest.json: {missing}")
        if extra:
            errors.append(f"Unknown rules in tier-manifest.json: {extra}")

    for kind in ("sections", "rules"):
        for k, v in manifest.get(kind, {}).items():
            if v.get("tier") not in VALID_TIERS:
                errors.append(f"{kind}[{k}] invalid tier: {v.get('tier')}")
            if v.get("confidence") not in VALID_CONFIDENCE:
                errors.append(f"{kind}[{k}] invalid confidence: {v.get('confidence')}")
            if not v.get("evidence"):
                errors.append(f"{kind}[{k}] missing evidence")
            if not v.get("would_change_if"):
                errors.append(f"{kind}[{k}] missing would_change_if")
            if v.get("confidence") == "low" and not v.get("needs_josh_decision"):
                errors.append(f"{kind}[{k}] has low confidence but needs_josh_decision is not true")

    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate and validate BLVM spec tier views.")
    parser.add_argument("--tag-register", action="store_true", help="Tag all rules inline in CONSENSUS_SPEC.md")
    parser.add_argument("--generate", action="store_true", help="Generate views under generated/")
    parser.add_argument("--check", action="store_true", help="Verify manifest coverage, tags, generated outputs, and zero em dashes")
    args = parser.parse_args()

    if not (args.tag_register or args.generate or args.check):
        parser.print_help()
        return 1

    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    proto_secs = parse_sections(PROTOCOL_PATH)
    arch_secs = parse_sections(ARCH_PATH)
    rules = parse_rules(REGISTER_PATH)

    errors = validate_manifest(manifest, proto_secs, arch_secs, rules)
    if errors:
        for err in errors:
            print(f"ERROR: {err}", file=sys.stderr)
        return 1

    if args.tag_register:
        changed, _ = tag_consensus_register(manifest, dry_run=False)
        print(f"Tagged CONSENSUS_SPEC.md ({len(rules)} rules; changed={changed})")
        # Re-parse rules after tagging
        rules = parse_rules(REGISTER_PATH)

    outputs = {
        GENERATED_DIR / "BITCOIN_CONSENSUS_RULES.md": render_consensus_rules(manifest, rules),
        GENERATED_DIR / "BITCOIN_CONSENSUS_SPEC.md": render_consensus_spec(manifest, proto_secs, arch_secs),
        GENERATED_DIR / "BITCOIN_INTEROP.md": render_interop_doc(manifest, proto_secs, arch_secs, rules),
        GENERATED_DIR / "TIER_CLASSIFICATION_TABLE.md": render_classification_table(
            manifest, proto_secs, arch_secs, rules
        ),
    }

    if args.generate:
        GENERATED_DIR.mkdir(parents=True, exist_ok=True)
        for path, content in outputs.items():
            path.write_text(content, encoding="utf-8")
            print(f"Wrote {path.relative_to(REPO_ROOT)} ({len(content.splitlines())} lines)")

    if args.check:
        ok = True
        changed, _ = tag_consensus_register(manifest, dry_run=True)
        if changed:
            print("ERROR: CONSENSUS_SPEC.md inline tags are out of sync with tier-manifest.json", file=sys.stderr)
            ok = False

        for path, expected in outputs.items():
            if not path.exists():
                print(f"ERROR: Missing generated file {path.relative_to(REPO_ROOT)}", file=sys.stderr)
                ok = False
                continue
            actual = path.read_text(encoding="utf-8")
            if actual != expected:
                print(f"ERROR: Generated file out of date: {path.relative_to(REPO_ROOT)}", file=sys.stderr)
                ok = False

        # Check zero em dashes across authored and generated artifacts
        em_check_paths = [MANIFEST_PATH, TIERS_DOC_PATH, pathlib.Path(__file__)] + list(outputs.keys())
        for p in em_check_paths:
            if p.exists() and "\u2014" in p.read_text(encoding="utf-8"):
                print(f"ERROR: Em dash found in {p.relative_to(REPO_ROOT)}", file=sys.stderr)
                ok = False

        if not ok:
            return 1
        print(
            f"OK: {len(proto_secs) + len(arch_secs)} sections and {len(rules)} rules verified; "
            f"{len(outputs)} generated views match; zero em dashes in authored/generated files."
        )

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
