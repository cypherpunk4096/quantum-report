# Quantum compliance architecture

> On the web this report is folded into sections, with more pages beside it: [answers in depth](https://cypherpunk.pythai.net/answers.html), [BANKON BTC WaaS](https://cypherpunk.pythai.net/waas.html), [references](https://cypherpunk.pythai.net/references.html) and [watch](https://cypherpunk.pythai.net/watch.html).

**A review of the public work at [cypherpunk2048](https://github.com/cypherpunk2048) and [cypherpunk4096](https://github.com/cypherpunk4096), with the ongoing work in [BANKON BTC WaaS](https://github.com/cypherpunk4096/BANKONBTCWaaS), the diagnostic extension and interface for Bitcoin Core, and the [PARSEC](https://github.com/parsec-wallet) wallet the rail map names**

23 December 2026, checked 31 December 2026 · Professor Codephreak · [bankon.pythai.net](https://bankon.pythai.net)

---

## 1. Summary

- Two public organizations hold one line of work on surviving the quantum transition. **cypherpunk2048** publishes **CP2048-QR**, a quantum-resistance standard with three conformance tiers. **cypherpunk4096** is a strict superset whose fifth commitment, **quantum compliance**, turns the idea into rules a contract can be tested against.
- The first rule of both is honest labelling. A system is named by what it runs today. Calling a classical signature "quantum-resistant" is a conformance violation, and the standards apply that to their own projects first.
- The architecture is crypto-agility: keep the symmetric and hash core, make every signature scheme replaceable, run classical and post-quantum together through the change, and keep keys with the holder.
- There is working code behind it: Falcon-1024 master phrases for Algorand's native post-quantum accounts (`dmnemonic`), a timelock that never parses a signature (`liqlocker`), and hybrid ML-KEM custody with an ML-DSA quorum in the BANKON BTC WaaS vault.
- [BANKON BTC WaaS](https://github.com/cypherpunk4096/BANKONBTCWaaS) is cypherpunk4096's extension and interface for your own Bitcoin Core node: a diagnostics console, a desktop instrument panel and a vault. It is a diagnostics build pending audit, and diagnostics are its supported use today. Its Bitcoin signatures stay classical because Bitcoin's are. Everything around the Bitcoin signature is being moved to post-quantum primitives now, and that work is public.
- [PARSEC](https://github.com/parsec-wallet/PARSEC), the wallet at [github.com/parsec-wallet](https://github.com/parsec-wallet), is the Algorand rail in the status table. It signs with classical keys today and [says so](https://github.com/parsec-wallet/PARSEC/blob/HEAD/QUANTUM.md); Tier-Q on Algorand is its target.

## 2. Why now

Two different quantum algorithms matter, and they do very different damage (CP2048-QR `STANDARD.md` §1.2).

| Primitive | Attack | Verdict |
|---|---|---|
| RSA-2048 / RSA-4096 | Shor | Broken |
| ECDSA secp256k1 (Bitcoin, Ethereum) | Shor | Broken: private key recovered from a public key |
| EdDSA ed25519 | Shor | Broken |
| AES-256 | Grover | Survives at about 128-bit strength |
| SHA-256 / SHA-512 / SHA-3 | Grover | Survives |
| HKDF, PBKDF2, Argon2id over a strong core | Grover | Survives |

The danger sits almost entirely in **signatures and key exchange**. The symmetric and hashing core holds.

The standard names three adversaries: the classical one, the future machine that runs Shor's algorithm at scale, and the one already at work, **harvest now, decrypt later**, who records ciphertext and signatures today to open them when that machine exists. Anything long-lived that is signed or sealed under an elliptic-curve key is already exposed to the third.

Where the wider field stood when this was written:

- **NIST.** FIPS 203 (ML-KEM), FIPS 204 (ML-DSA) and FIPS 205 (SLH-DSA) have been final since August 2024. FIPS 206 (FN-DSA, the Falcon standard) is still not final. Check [NIST's project page](https://csrc.nist.gov/projects/post-quantum-cryptography) for the current state.
- **Algorand.** Native Falcon-1024 accounts are live on mainnet under consensus v42, opt-in. Consensus voting and the VRF are still classical ([Algorand](https://algorand.co/blog/how-algorand-uses-post-quantum-signatures)).
- **Ethereum.** EIP-8141 (Frame Transactions), native account abstraction, is a Draft Scheduled for Inclusion in the Hegotá upgrade, with no activation date set. Its current draft includes a hash-based post-quantum verifier and a way to turn an account's ECDSA key off. None of it is live ([EIP-8141](https://eips.ethereum.org/EIPS/eip-8141)).
- **Bitcoin.** BIP-360 (Pay-to-Merkle-Root) is a draft with no activation path defined. It hides public keys until spend and adds no post-quantum signature; BIP-361 (migration and legacy sunset) is also a draft ([bip360.org](https://bip360.org/)).

## 2a. How they break: the evidence

**Run it yourself:** <https://cypherpunk.pythai.net/icebreaker/> has four experiments that run on your own processor, memory and graphics card. The code is free software (GPL-3.0-or-later): <https://github.com/cypherpunk4096/icebreaker>.

RSA and elliptic-curve signatures have had a known, efficient break since 1994. What is missing is a machine large enough to run it, and the size it needs keeps falling.

Both families rest on one kind of problem: a function that repeats with a secret period. Finding that period is slow on any ordinary computer. A quantum computer finds it quickly, and ordinary arithmetic turns the period into the private key. A public key is all the attacker needs.

**RSA, in four steps**

1. Take the public modulus N and pick any number a. The sequence a, a², a³, … mod N repeats with some period r.
2. **The quantum step.** Compute a^x mod N for every x at once, then apply a quantum Fourier transform. The measurement lands near a multiple of Q/r.
3. Read r off the measured number with continued fractions.
4. gcd(a^(r/2) ± 1, N) gives the two primes. The primes give the private exponent, and the attacker can sign as the owner.

**Elliptic curves (Bitcoin, Ethereum, ed25519).** A public key is Q = k·G. The function f(a, b) = a·G + b·Q does not change when you step by (k, −1), so its period is the private key. The same quantum step, in two dimensions, measures a pair (c, d) with d = c·k. One division gives k. A public key is exposed whenever a Bitcoin output is spent, in every Taproot output, with the first transaction of an Ethereum account, and in every Algorand ed25519 address.

**Code.** [`break_demo.py`](https://cypherpunk.pythai.net/break_demo.py) runs both attacks against toy keys with no dependencies and prints every step of its working (`--selftest` breaks 56 keys and checks each answer). Its companion [`crack.py`](https://cypherpunk.pythai.net/crack.py) runs the ordinary-computer attacks on the same toy keys and measures how their cost grows (`--ladder`): the textbook RSA key N = 3233 and a 7-bit curve with Bitcoin's equation y² = x³ + 7. The quantum step is simulated, which costs exponential time and is why the keys are tiny. Everything after the measurement is the real mathematics at any size:

```python
def period_from_measurement(y, Q, a, N):
    # y/Q is close to j/r, so the continued fraction of y/Q reveals the period r
    r = Fraction(y, Q).limit_denominator(N - 1).denominator
    for m in range(1, 9):
        if pow(a, r * m, N) == 1:
            return r * m

# RSA: the period gives the factors, the factors give the private key
p = gcd(pow(a, r // 2, N) - 1, N);  q = N // p
d = pow(e, -1, (p - 1) * (q - 1))
forged = pow(hash_of_message, d, N)          # verifies under the victim's public key

# Elliptic curve: the measured pair (c, d) satisfies d = c·k mod n
k = d * pow(c, -1, n) % n                    # the private key, from one measurement
assert ec_mul(k, G) == public_key
```

**The record**

| Year | What was shown | Source |
|---|---|---|
| 1994 | Shor's algorithm: factoring and discrete logarithms in polynomial time on a quantum computer | [Shor](https://arxiv.org/abs/quant-ph/9508027) |
| 2001, 2012 | 15 and then 21 factored on real hardware, with circuits simplified using knowledge of the answer; 21 is still the commonly cited record | [Vandersypen et al.](https://arxiv.org/abs/quant-ph/0112176) · [Martín-López et al.](https://arxiv.org/abs/1111.4147) · [Integer factorization records](https://en.wikipedia.org/wiki/Integer_factorization_records) |
| 2017 | 256-bit elliptic-curve discrete logarithm estimated at about 2,330 logical qubits, fewer than RSA-2048 | [Roetteler et al.](https://arxiv.org/abs/1706.06752) |
| 2019 | RSA-2048 estimated at 8 hours with 20 million noisy qubits | [Gidney and Ekerå](https://arxiv.org/abs/1905.09749) |
| 2025 | RSA-2048 estimated at under a week with under one million noisy qubits | [Gidney](https://arxiv.org/abs/2505.15917) |
| 2026 | secp256k1 estimated at fewer than 1,200 logical qubits and 90 million Toffoli gates, or fewer than 1,450 and 70 million; under 500,000 physical qubits on superconducting hardware | [arXiv 2603.28846](https://arxiv.org/abs/2603.28846) · [IACR ePrint 2026/625](https://eprint.iacr.org/2026/625) |
| 2026 | NIST IR 8547 final, 27 October 2026: RSA, ECDSA, EdDSA and Diffie-Hellman deprecated after 2030, disallowed under NIST standards and guidelines after 2035 | [NIST IR 8547](https://csrc.nist.gov/pubs/ir/8547/final) |

**What this does not show**

- No machine today can break a real key. RSA-2048 and secp256k1 have not been broken by a quantum computer. The largest numbers factored with Shor's algorithm on hardware are 15 and 21.
- The estimates are estimates. They assume error rates and error correction demonstrated only at small scale. The Google authors withheld their circuits and published a zero-knowledge proof of the counts.
- Ciphers and hashes are a different case. Grover's algorithm gives a square-root speed-up and nothing more: searching a 256-bit key still takes about 2^128 steps.

"Broken" in this report means the first sense only: the algorithm is known, it is efficient, and it is waiting for hardware.

## 3. The architecture: two standards, one ladder

### CP2048-QR — [cypherpunk2048/quantum-standard](https://github.com/cypherpunk2048/quantum-standard)

Version CP2048-QR-1, June 2026, status Draft, Apache-2.0 / CC0. Four documents: `STANDARD.md` (normative), `RAILS.md` (per-rail self-certification), `ROADMAP.md`, `REFERENCES.md`.

**Requirements**

- Signatures **MUST** be crypto-agile: verification is a swappable component, never hard-wired.
- A NIST post-quantum signature path **SHOULD** exist (ML-DSA, FN-DSA/Falcon, SLH-DSA), and classical and post-quantum signatures **SHOULD** run together through the transition.
- Key transport **SHOULD** use ML-KEM, hybrid with X25519 where interoperability needs it.
- Bulk encryption **MUST** be AES-256-GCM or equivalent; key derivation HKDF-SHA-512, PBKDF2 at 600k iterations or more, or Argon2id; hashing SHA-256, SHA-512 or SHA-3.
- Keys **MUST** be generated and held on the client in open-source code, **one keypair per connection**, zeroed after signing. No server may hold a copy that can be reconstructed.

**Tiers** — a system declares exactly one per rail:

| Tier | Meaning | Bar |
|---|---|---|
| **Tier-Q** quantum-native | Post-quantum signatures are live on this rail | A NIST PQC signature protects accounts or finality on mainnet now |
| **Tier-A** crypto-agile | Classical today, replaceable | Verification is a pluggable module and a concrete swap path is documented |
| **Tier-C** classical-legacy | Classical, not yet agile | Conforming only with a written transition plan and an honest label |

**Mandatory honesty.** A system must publish its tier and must not claim a higher one. The standard calls the alternative PQ-washing.

### cypherpunk4096, commitment V — [cypherpunk4096/standard](https://github.com/cypherpunk4096/standard)

cypherpunk4096 inherits everything in cypherpunk2048 and adds five commitments: determinism as identity, zero dependencies, verification over trust, precision without approximation, and quantum compliance. Compliance is all or nothing. `technical.md` C5 states the quantum rules so they can be checked:

1. **Signatures are `bytes`, never `(v, r, s)`.** A 65-byte layout cannot hold a post-quantum signature: ML-DSA-44 is 2,420 bytes, SLH-DSA-128s is 7,856, Falcon-1024 about 1,280.
2. **ERC-1271 is honoured**, so smart accounts, multisigs and delegated accounts can sign.
3. **The scheme can migrate without moving assets**: the verifier is an address the contract reads, replaceable behind a published timelock.
4. An authorization path that is only raw `ecrecover((v,r,s))` with no migration route cannot carry the mark, however correct it is today.

The two fit together. CP2048-QR says where a system stands. Commitment V says what an interface must look like so that it can move up.

### The EVM mapped onto the tiers — [cypherpunk2048/standards](https://github.com/cypherpunk2048/standards)

`eip.md` reads EIP-8141 against the tiers, refreshed on 24 December 2026 against the current draft. On activation it moves the EVM signature layer from Tier-C to Tier-A: the verifier becomes an address, and an account can change its key without changing its address. The draft now also specifies a post-quantum verifier (leanSPHINCS, a hash-based scheme) and lets an account switch its ECDSA key off. It is not live, so the EVM is still quantum-ready, not quantum-resistant. leanSPHINCS is not a NIST parameter set, which leaves open whether such an account would meet Tier-Q.

## 4. What a builder can check

**Self-certification (CP2048-QR §6).** Publish, per rail:

1. the tier;
2. the signature scheme or schemes, and whether hybrid;
3. the symmetric and hash core;
4. the key custody model: client-side? one key per connection?
5. for Tier-A and Tier-C, the path to a post-quantum scheme.

**The C5 test (cypherpunk4096 `technical.md`).** The ABI takes `bytes`; an ERC-1271 signer is accepted in tests; a scheme-migration path exists and is timelocked.

**The words.** "Quantum-resistant" is used only for a layer that runs a post-quantum scheme, and the claim names the layer.

## 5. Working code

### dmnemonic — [cypherpunk4096/dmnemonic](https://github.com/cypherpunk4096/dmnemonic)

Algorand keys as mnemonic phrases, with k-of-n Shamir sharding and post-quantum master phrases.

- Creates the 25-word master phrase for a native **Falcon-1024** account (scheme tag `f1`) and follows go-algorand's derivation ([PR 6639](https://github.com/algorand/go-algorand/pull/6639)): `falcon_seed = SHA-512/256("PQK" ‖ "f1" ‖ entropy)`, deterministic Falcon-1024 key generation, and an address salted so it is never a valid Ed25519 point.
- The address helper `tools/pqaddr` links Algorand's own Falcon library and reproduces go-algorand's test vector exactly; the self-test checks it.
- [`docs/QUANTUM.md`](https://github.com/cypherpunk4096/dmnemonic/blob/HEAD/docs/QUANTUM.md) holds a practical guide and a referenced technical survey of Falcon.
- It documents a trap worth knowing: **never import a post-quantum master phrase into an ordinary wallet.** The same 32 bytes are a valid Ed25519 seed, an Algorand Ed25519 address is its public key, and a quantum attacker who recovers that seed can regenerate the Falcon key.
- Shamir shards are information-theoretically secure, so quantum computers do not affect them.

### LIQlocker — [cypherpunk4096/liqlocker](https://github.com/cypherpunk4096/liqlocker)

An ownerless timelock with zero imports. Its permanent unit verifies no signatures at all: every right is exercised by `msg.sender`, so externally owned accounts, ERC-1271 smart accounts and multisigs are treated alike, and `assign(id, to)` moves the right to a post-quantum account without moving the asset or its maturity. A seam is kept so a `bytes`/ERC-1271 door with a timelocked verifier registry can sit in front later.

### SCIEN·TIFIC — [cypherpunk4096/scientific](https://github.com/cypherpunk4096/scientific)

The reference deployment for the standard: one deterministic address on every chain it is on, with the bytecode verified on the public explorers of Ethereum, Optimism, Base and Arbitrum as [the standard records](https://github.com/cypherpunk4096/standard/blob/HEAD/technical.md). Its deployment record is at [scientific.pythai.net](https://scientific.pythai.net/): every amount is a whole number of 10^-18 and is never a float. It has no signature surface, so it meets C5 vacuously. The standard says so, and names a signature-bearing reference (a `bytes`/ERC-1271 door with a timelocked verifier) as the next work.

## 6. BANKON BTC WaaS — ongoing work

[cypherpunk4096/BANKONBTCWaaS](https://github.com/cypherpunk4096/BANKONBTCWaaS) attaches to your own Bitcoin Core node (pinned at v31.0 in [cypherpunk4096/bitcoin](https://github.com/cypherpunk4096/bitcoin)) and gives it wallets, diagnostics and a vault. Keys stay on your machine. It is not a standalone wallet and not a hosted service: without a running `bitcoind` it has nothing to attach to.

### The diagnostic tool: an extension and interface for Bitcoin Core

Diagnostics are the part of the repository that is supported for use today, and they are the useful thing cypherpunk4096 has built here: a way to see what your own node is doing. The [README](https://github.com/cypherpunk4096/BANKONBTCWaaS/blob/HEAD/README.md) describes these surfaces as read-only against the node, and each number says whether it is the live answer from the node or a count of events in a log window, because the two differ.

- **[Console](https://github.com/cypherpunk4096/BANKONBTCWaaS/blob/HEAD/docs/console.md)**, a web dashboard on `127.0.0.1:8090`: node health, sync, filesystem, and connection activity parsed from `debug.log`, so it still answers while the node is too busy with its first download of the chain to reply.
- **[Qt desktop interface](https://github.com/cypherpunk4096/BANKONBTCWaaS/blob/HEAD/docs/QTbankonQT.md)**, started with `bankon qt`: sync, mempool and a projection of how long the disk will last; ₿TC.oracle, a clock kept on Bitcoin blocks, with the figures for each block from `getblockstats` in whole satoshis; peers on a map; and a control tab that starts and stops the node.
- **[I.C.E.](https://github.com/cypherpunk4096/BANKONBTCWaaS/blob/HEAD/docs/ICE.md)**: holds the processor cool and can switch the radios off for an air gap, with firewall diagnostics and a live transaction monitor that reads the node's own ZMQ `rawtx` feed on the machine.
- **Measured on the machine**: fees sampled every five minutes and each process's memory every minute into bounded local logs; peer efficiency every minute; and which peer announced each block first.
- **[Install](https://github.com/cypherpunk4096/BANKONBTCWaaS/blob/HEAD/USAGE.md)**: one installer that skips what is present and has a dry run. It can fetch Bitcoin Core v31 and check it against `SHA256SUMS`. A pruned node is supported ([PRUNING.md](https://github.com/cypherpunk4096/BANKONBTCWaaS/blob/HEAD/PRUNING.md)).

The wallet side is in the same repository: keys are made in the browser, the node holds watch-only descriptors and builds unsigned transactions, and you sign locally. It is tested on regtest ([docs/testing.md](https://github.com/cypherpunk4096/BANKONBTCWaaS/blob/HEAD/docs/testing.md)), and the repository asks you to treat everything beyond diagnostics as unaudited. Code that holds keys is GPLv3 and the rest is MIT ([POLICY.md](https://github.com/cypherpunk4096/BANKONBTCWaaS/blob/HEAD/POLICY.md)).

**Status, as the repository states it:** an incomplete version, for diagnostic use only, pending cypherpunk audit completion. Do not rely on it for custody or mainnet transactions.

Its vault, `bankon-vault`, declares its quantum posture against CP2048-QR in [`SECURITY.md`](https://github.com/cypherpunk4096/BANKONBTCWaaS/blob/HEAD/bankon-vault/SECURITY.md):

| Layer | What runs | Posture |
|---|---|---|
| Bitcoin signing | secp256k1 ECDSA | **Tier-C, by necessity.** Bitcoin itself is pre-quantum; no vault can change consensus. |
| Encryption and derivation | AES-256-GCM, HKDF-SHA512, PBKDF2-SHA512 at 600k | Conforming unchanged |
| Master custody | `HybridPQCOverseer`: master = HKDF(classical material ‖ ML-KEM-768 shared secret) | An attacker must break both the classical layer and ML-KEM (FIPS 203) |
| Identity and signing approval | ML-DSA (FIPS 204) keys; ML-DSA verifier in the policy engine | N-of-M approval is post-quantum while the Bitcoin signature stays classical |
| Falcon | FN-DSA proof of concept through liboqs | Experimental |
| Key custody | Client-side, no server escrow, one key per use, zeroized | Conforming |

Why a key-encapsulation mechanism and not a post-quantum signature for custody: Falcon and ML-DSA signatures are randomized, so they cannot serve as deterministic input for key derivation. That reasoning is in the document.

Every post-quantum module reports what is available and the vault stays usable classically when a backend is missing. The file also declines a claim: more overwrite passes on a shredded file is anti-forensic depth and has nothing to do with quantum resistance.

**In progress on public branches, not yet merged to `main`:**

- [`daio-ceremony`](https://github.com/cypherpunk4096/BANKONBTCWaaS/tree/daio-ceremony) — a vault whose quorum is a governance council: shares split across seats, a 5-of-7 threshold, veto seats whose pieces are required.
- [`daio-mlkem`](https://github.com/cypherpunk4096/BANKONBTCWaaS/tree/daio-mlkem) — envelope v2. Each seat's share is sealed under HKDF of the seat's wallet signature **and** an ML-KEM-768 shared secret. A first-version envelope, sealed under the signature alone, could be harvested today and opened once a quantum computer recovers the seat's secp256k1 key; version 2 also needs the seat's offline ML-KEM seed. Genesis refuses a classical seat unless asked, and a version 2 seat cannot be downgraded.

**Tests.** On branch `daio-mlkem` (commit [`d78503d`](https://github.com/cypherpunk4096/BANKONBTCWaaS/commit/d78503d7fb631e2fb5219990fc2436d9c2ce6eca)), run on 23 December 2026 in a clean environment with `cryptography` 51: 67 of 67 vault tests pass, including 7 post-quantum and 18 council tests. On a system whose `cryptography` library lacks ML-KEM, the hybrid ceremony refuses to run and says why.

This is the pattern for any chain whose base signature cannot change yet: label the base layer honestly, and move custody, approval and sealed secrets to post-quantum primitives now.

## 7. Status, as declared

Each row is the project's own statement, with its date. Nothing here is upgraded by this report.

| System | Signature today | Declared | Source and date |
|---|---|---|---|
| Algorand rail / [PARSEC wallet](https://github.com/parsec-wallet/PARSEC) | ed25519; native Falcon-1024 accounts available on the rail | Tier-Q target; Tier-C on signatures today | [`quantum-standard/RAILS.md`](https://github.com/cypherpunk2048/quantum-standard/blob/HEAD/RAILS.md), December 2026 · [PARSEC `QUANTUM.md`](https://github.com/parsec-wallet/PARSEC/blob/HEAD/QUANTUM.md) |
| EVM contracts (iNFT, ENS, agents) | secp256k1 | Tier-A | [`RAILS.md`](https://github.com/cypherpunk2048/quantum-standard/blob/HEAD/RAILS.md), June 2026 |
| bankon-vault admin signature | secp256k1 | Tier-A | [`RAILS.md`](https://github.com/cypherpunk2048/quantum-standard/blob/HEAD/RAILS.md), June 2026 |
| Solana rail | ed25519 | Tier-C | [`RAILS.md`](https://github.com/cypherpunk2048/quantum-standard/blob/HEAD/RAILS.md), June 2026 |
| Arweave rail | RSA-4096 | Tier-C | [`RAILS.md`](https://github.com/cypherpunk2048/quantum-standard/blob/HEAD/RAILS.md), June 2026 |
| Mesh transport | ed25519 | Tier-C | [`RAILS.md`](https://github.com/cypherpunk2048/quantum-standard/blob/HEAD/RAILS.md), June 2026 |
| BANKON BTC WaaS, Bitcoin signing | secp256k1 | Tier-C by necessity | [`bankon-vault/SECURITY.md`](https://github.com/cypherpunk4096/BANKONBTCWaaS/blob/HEAD/bankon-vault/SECURITY.md) |
| BANKON BTC WaaS, custody and quorum | ML-KEM-768 hybrid, ML-DSA | Shipped in a diagnostics build | [`bankon-vault/SECURITY.md`](https://github.com/cypherpunk4096/BANKONBTCWaaS/blob/HEAD/bankon-vault/SECURITY.md) |
| dmnemonic | Falcon-1024 master phrases | Tool; address matches go-algorand's vector | [`docs/QUANTUM.md`](https://github.com/cypherpunk4096/dmnemonic/blob/HEAD/docs/QUANTUM.md), October 2026 |
| LIQlocker | none (msg.sender only) | Compliant by construction | [`README.md`](https://github.com/cypherpunk4096/liqlocker/blob/HEAD/README.md) |
| SCIEN·TIFIC | none | C5 met vacuously | [`standard/technical.md`](https://github.com/cypherpunk4096/standard/blob/HEAD/technical.md) |

The PARSEC row carries two labels because the rail map does: the wallet still signs with ed25519, so it is Tier-C on signatures until Falcon signing ships, and Tier-Q is where it is going. PARSEC also says it does not carry the cypherpunk4096 mark, with two of the five commitments unmet ([docs/cypherpunk4096.md](https://github.com/parsec-wallet/PARSEC/blob/HEAD/docs/cypherpunk4096.md)).

Both rail documents were refreshed on 24 December 2026:

- [`RAILS.md`](https://github.com/cypherpunk2048/quantum-standard/blob/HEAD/RAILS.md) now records Algorand's native Falcon-1024 accounts as the Tier-Q path, adds a row for the BANKON BTC WaaS vault, and dates every row. No tier changed.
- [`standards/eip.md`](https://github.com/cypherpunk2048/standards/blob/HEAD/eip.md) now reads EIP-8141 against its December 2026 draft: proof frames, a post-quantum verifier, and still not live.

In June 2026 the standard said plainly that no cypherpunk2048 project was quantum-resistant yet. Since then post-quantum primitives have shipped at the custody and key layers described above. No rail in the table has been re-certified to Tier-Q.

## 7a. Four domains: DeFi, scifi, BitFi, AlgoFi

This grouping is the report's own way of reading the table above. It is not text of either standard, and it raises no label.

**Chaining** is carrying one thing across chains: one address, one amount, one name. **Containment** means a domain keeps its own chains, its own signature scheme and its own skills, so that a fault or a change in one does not travel into the next. Between domains a thing crosses only at a named place, and is counted the same on both sides.

| Domain | The chains it keeps | Signature today, as declared | The skills it asks for |
|---|---|---|---|
| **DeFi** (contracts on the EVM) | Ethereum and the chains that run its machine | secp256k1, Tier-A | Solidity; signatures as `bytes`; ERC-1271; a replaceable verifier behind a published timelock; the explorer match of deployed bytecode |
| **scifi** ([SCIEN·TIFIC](https://scientific.pythai.net/)) | one address on every chain its [record](https://scientific.pythai.net/#record) lists | none: no signature surface, C5 met vacuously | exact whole-number arithmetic at 10^-18, never a float; an address computed before deployment |
| **BitFi** (Bitcoin) | Bitcoin, through BANKON BTC WaaS | secp256k1, Tier-C by necessity; custody and quorum post-quantum, in a diagnostics build pending audit | Bitcoin Core; no reuse of an address; custody sealed under hybrid ML-KEM-768; an ML-DSA quorum |
| **AlgoFi** (Algorand) | Algorand, through PARSEC and dmnemonic | ed25519, Tier-C on signatures today, Tier-Q target | Falcon-1024 accounts and master phrases; moving an account to a new key without moving its assets |

SCIEN·TIFIC is the measure, not a fourth place to trade: an amount is a whole number of 10^-18 and the same bytes wherever it is read. Its own statement is [accuracy, 18 decimals, exactly](https://scientific.pythai.net/#accuracy). It makes no quantum claim, because it signs nothing. AlgoFi here means finance on Algorand, not the former lending protocol of that name.

## 8. Forward path

From [`quantum-standard/ROADMAP.md`](https://github.com/cypherpunk2048/quantum-standard/blob/HEAD/ROADMAP.md), with the pieces already described:

- **Now.** Take the wallet rail to Tier-Q on Algorand: a Falcon keypair per connection, held on the client, spending from post-quantum accounts, hybrid through the cutover. Keep the EVM contracts at an honestly labelled Tier-A. Merge and audit the vault's hybrid ceremony.
- **The EVM agility window, 2026 to 2029.** Adopt account abstraction as it lands (ERC-4337, EIP-7702, EIP-8141) and move critical accounts to smart accounts whose verifier is a post-quantum scheme. Ship a post-quantum verifier behind the existing iNFT verifier interface. Build the signature-bearing reference for commitment V.
- **Bitcoin.** Keep the base signature labelled Tier-C until Bitcoin itself changes, track BIP-360 and BIP-361, and keep everything around the signature hybrid.
- **Hybrid, then pure.** Run classical and post-quantum together until the post-quantum libraries, hardware and audits are mature, then drop the classical half. Re-issue long-lived identities under post-quantum keys.
- **The long horizon.** Bind value to hash-based commitments and to names whose control can be re-keyed. Sovereignty is the invariant: a holder with client-side keys can change cryptography without asking permission. Crypto-agility is permanent: post-quantum schemes are the next state, not the last.

## 9. Adopt it

1. Read [CP2048-QR](https://github.com/cypherpunk2048/quantum-standard). Start with `STANDARD.md`.
2. Tier each rail of your system and publish the five self-certification lines from section 4.
3. Read [cypherpunk4096 commitment V](https://github.com/cypherpunk4096/standard) and run the C5 test on every interface that verifies a signature.
4. Fix the words. Remove "quantum-resistant" from anything that signs with an elliptic curve.
5. Move what can move today: key transport and sealed secrets to hybrid ML-KEM, approvals to ML-DSA, long-lived backups to information-theoretic sharding.

Both standards are CC0. They belong to no one: adopt them, extend them, hold the line.

Agents and indexers: read [`llms.txt`](https://raw.githubusercontent.com/cypherpunk4096/map/main/llms.txt) in the [map](https://github.com/cypherpunk4096/map) of cypherpunk4096 first.

## 10. Sources

**Repositories reviewed** (public, 23 December 2026, read again 31 December 2026)

- cypherpunk2048: [quantum-standard](https://github.com/cypherpunk2048/quantum-standard) · [standards](https://github.com/cypherpunk2048/standards) · [x402-rails](https://github.com/cypherpunk2048/x402-rails) · [chronos](https://github.com/cypherpunk2048/chronos) · [chronos.oracle](https://github.com/cypherpunk2048/chronos.oracle)
- cypherpunk4096: [standard](https://github.com/cypherpunk4096/standard) · [dmnemonic](https://github.com/cypherpunk4096/dmnemonic) · [liqlocker](https://github.com/cypherpunk4096/liqlocker) · [scientific](https://github.com/cypherpunk4096/scientific) · [BANKONBTCWaaS](https://github.com/cypherpunk4096/BANKONBTCWaaS) · [bitcoin](https://github.com/cypherpunk4096/bitcoin) · [LUVwallet](https://github.com/cypherpunk4096/LUVwallet) · [map](https://github.com/cypherpunk4096/map) · [icebreaker](https://github.com/cypherpunk4096/icebreaker)
- parsec-wallet: [PARSEC](https://github.com/parsec-wallet/PARSEC) ([QUANTUM.md](https://github.com/parsec-wallet/PARSEC/blob/HEAD/QUANTUM.md), [docs/cypherpunk4096.md](https://github.com/parsec-wallet/PARSEC/blob/HEAD/docs/cypherpunk4096.md)) · [x402](https://github.com/parsec-wallet/x402)
- Deployment record of the reference: [scientific.pythai.net](https://scientific.pythai.net/)

**Outside sources**

- NIST post-quantum cryptography project: https://csrc.nist.gov/projects/post-quantum-cryptography
- Algorand, how Algorand uses post-quantum signatures: https://algorand.co/blog/how-algorand-uses-post-quantum-signatures
- EIP-8141, Frame Transaction: https://eips.ethereum.org/EIPS/eip-8141
- Ethereum quantum-resistance roadmap: https://ethereum.org/roadmap/future-proofing/quantum-resistance/
- BIP-360, Pay-to-Merkle-Root: https://github.com/bitcoin/bips/blob/master/bip-0360.mediawiki (https://bip360.org/)
- BIP-361, Post Quantum Migration and Legacy Signature Sunset: https://github.com/bitcoin/bips/blob/master/bip-0361.mediawiki
- Bitcoin Core 31.0: https://bitcoincore.org/en/releases/31.0/
- NIST FIPS 203, 204, 205: https://csrc.nist.gov/pubs/fips/203/final · https://csrc.nist.gov/pubs/fips/204/final · https://csrc.nist.gov/pubs/fips/205/final
- NIST IR 8547: https://csrc.nist.gov/pubs/ir/8547/final
- go-algorand PR 6639, native PQ accounts: https://github.com/algorand/go-algorand/pull/6639 · release 5.0.0: https://github.com/algorand/go-algorand/releases/tag/v5.0.0-stable
- EIP-8081, Hardfork Meta, Hegotá: https://eips.ethereum.org/EIPS/eip-8081

The outside statements were checked again on 31 December 2026 against the primary pages linked above. Two were not settled from a primary page: that 21 is still the largest number factored with Shor's algorithm on hardware, and the word "opt-in" for Algorand's Falcon accounts, which is this report's description of a new account type that leaves existing accounts unchanged. Standards and fork scopes move; check the primary sources before relying on them.

[SCIEN·TIFIC](https://scientific.pythai.net/): objective accuracy in measurement. Every amount is a whole number of 10^-18, kept exact and never rounded, at one address on every chain it is on.

## Terms in plain words

- **Shor's algorithm** — The quantum method that breaks RSA and elliptic-curve keys. It is the reason today's signatures have an expiry date.
- **Grover's algorithm** — A quantum speed-up for brute-force search. It halves the strength of ciphers and hashes, which AES-256 and SHA-256 can afford.
- **Post-quantum cryptography (PQC)** — Schemes that run on ordinary computers and are believed to resist quantum attack.
- **ML-KEM (FIPS 203)** — The NIST standard for agreeing on a secret key. Formerly Kyber.
- **ML-DSA (FIPS 204)** — The main NIST standard for signatures. Formerly Dilithium.
- **FN-DSA / Falcon (FIPS 206, pending)** — A compact lattice signature. Algorand uses it for state proofs and post-quantum accounts.
- **SLH-DSA (FIPS 205)** — A signature built only from hash functions. Large, and conservative. Formerly SPHINCS+.
- **Hybrid** — A classical scheme and a post-quantum scheme used together, so breaking one alone is not enough.
- **Crypto-agility** — The signature scheme is a replaceable part and is never welded into the protocol.
- **Harvest now, decrypt later** — Recording encrypted data and signatures today in order to break them once a quantum computer exists.
- **ERC-1271** — The Ethereum rule that lets a contract, such as a smart account or multisig, act as a signer.
- **Tier-Q · Tier-A · Tier-C** — The CP2048-QR labels: post-quantum live, classical but replaceable, classical and fixed.

## Guide to the codebases

| I want to | Read first | What you will find |
|---|---|---|
| Understand the threat | [quantum-standard/STANDARD.md](https://github.com/cypherpunk2048/quantum-standard/blob/HEAD/STANDARD.md) | Section 1: adversaries, and what breaks against what holds. |
| Label my own system | [quantum-standard/STANDARD.md](https://github.com/cypherpunk2048/quantum-standard/blob/HEAD/STANDARD.md) [quantum-standard/RAILS.md](https://github.com/cypherpunk2048/quantum-standard/blob/HEAD/RAILS.md) | Sections 4 and 6 give the tiers and the five lines to publish. RAILS.md is a worked example in seven rows. |
| Write a contract that can migrate | [standard/technical.md](https://github.com/cypherpunk4096/standard/blob/HEAD/technical.md) [liqlocker](https://github.com/cypherpunk4096/liqlocker) | C5 states the three checks. LIQlocker shows the no-signature route in zero-import Solidity. |
| Make a post-quantum Algorand account | [dmnemonic/docs/QUANTUM.md](https://github.com/cypherpunk4096/dmnemonic/blob/HEAD/docs/QUANTUM.md) [dmnemonic/docs/USAGE.md](https://github.com/cypherpunk4096/dmnemonic/blob/HEAD/docs/USAGE.md) | The derivation, the tool, and the rule about never crossing readings. |
| See what my own Bitcoin Core node is doing | [BANKONBTCWaaS/README.md](https://github.com/cypherpunk4096/BANKONBTCWaaS/blob/HEAD/README.md) [BANKONBTCWaaS/USAGE.md](https://github.com/cypherpunk4096/BANKONBTCWaaS/blob/HEAD/USAGE.md) [docs/console.md](https://github.com/cypherpunk4096/BANKONBTCWaaS/blob/HEAD/docs/console.md) [docs/QTbankonQT.md](https://github.com/cypherpunk4096/BANKONBTCWaaS/blob/HEAD/docs/QTbankonQT.md) | The diagnostic extension and interface for Bitcoin Core: the Console, the Qt instrument panel and I.C.E. Diagnostics are the supported use today. |
| See the wallet on the Algorand rail | [PARSEC/QUANTUM.md](https://github.com/parsec-wallet/PARSEC/blob/HEAD/QUANTUM.md) [PARSEC/docs/cypherpunk4096.md](https://github.com/parsec-wallet/PARSEC/blob/HEAD/docs/cypherpunk4096.md) | PARSEC's own self-certification: classical signatures today, Tier-Q on Algorand as the target, and the gap list against cypherpunk4096. |
| Protect Bitcoin custody now | [BANKONBTCWaaS/bankon-vault/SECURITY.md](https://github.com/cypherpunk4096/BANKONBTCWaaS/blob/HEAD/bankon-vault/SECURITY.md) [BANKONBTCWaaS/bankon-vault/README.md](https://github.com/cypherpunk4096/BANKONBTCWaaS/blob/HEAD/bankon-vault/README.md) | The declared posture, hybrid ML-KEM custody and the ML-DSA quorum. Diagnostics build, pending audit. |
| Follow the Ethereum path | [standards/eip.md](https://github.com/cypherpunk2048/standards/blob/HEAD/eip.md) [standards/erc.md](https://github.com/cypherpunk2048/standards/blob/HEAD/erc.md) | Account abstraction from ERC-4337 to EIP-8141, read against the tiers. |
| Plan a migration | [quantum-standard/ROADMAP.md](https://github.com/cypherpunk2048/quantum-standard/blob/HEAD/ROADMAP.md) | Near term, the 2026 to 2029 window, hybrid then pure, and the long horizon. |
| Check the claims | [quantum-standard/REFERENCES.md](https://github.com/cypherpunk2048/quantum-standard/blob/HEAD/REFERENCES.md) | The NIST, Algorand and Ethereum sources the standard rests on. |
| Point an agent or a model at it | [map/llms.txt](https://raw.githubusercontent.com/cypherpunk4096/map/main/llms.txt) [standard/llms.txt](https://github.com/cypherpunk4096/standard/blob/HEAD/llms.txt) | Machine-readable entry points to every public repository and to the standard. |

## Questions people ask

Each answer starts short, then goes deeper, and ends with where to read it in our work.

### What is quantum compliance?

**Quantum compliance means every place a system checks a signature can change its signature scheme without moving the assets it protects. In the cypherpunk4096 standard that is three checkable rules: signatures are passed as bytes, ERC-1271 contract signers are accepted, and the verifier can be replaced behind a published timelock.**

It is a property of an interface, and it can be tested. A function that takes `(v, r, s)` or a fixed 65 bytes cannot carry a post-quantum signature at all: ML-DSA-44 is 2,420 bytes, SLH-DSA-128s is 7,856, and Falcon-1024 about 1,280. A function that takes `bytes` can carry any of them.

The third rule matters most. If the only way to change the scheme is to move the assets to a new contract, then the migration happens under pressure, on the day it is needed, with every holder acting at once. A verifier that sits behind a published timelock can be replaced in the open, with notice, while the assets stay where they are.

Compliance is not resistance. A compliant contract may still be running a classical scheme today. The word says the door is built, and the tier says whether anyone has walked through it.

In our work:

- [cypherpunk4096 technical.md, commitment V and the C5 checks](https://github.com/cypherpunk4096/standard/blob/HEAD/technical.md)
- [cypherpunk4096/standard](https://github.com/cypherpunk4096/standard)
- [The rules a builder can check (in this report)](https://cypherpunk.pythai.net/#checks)
- [liqlocker, the timelock that never parses a signature](https://github.com/cypherpunk4096/liqlocker)
- [scientific, the reference deployment](https://github.com/cypherpunk4096/scientific)

### Is Bitcoin quantum-resistant?

**No. Bitcoin signs with secp256k1, which Shor's algorithm breaks. BIP-360 is a draft that hides public keys until spend and adds no post-quantum signature. Until Bitcoin itself changes, the honest label for Bitcoin signing is classical, and the work that can be done now is around the signature: hybrid ML-KEM custody, post-quantum approval quorums and sealed secrets.**

The exposure is the public key. A key is on the chain whenever an output is spent, and in every Taproot output from the moment it is created. An address that has never spent shows only a hash, and a hash gives Shor's algorithm nothing to work on. That is why hiding the key until spend, as BIP-360 proposes, reduces exposure without removing it.

No wallet can fix this from the outside, because the signature is checked by consensus. CP2048-QR therefore labels Bitcoin signing Tier-C: classical and fixed, with a written plan. What a builder controls is everything beside the signature.

That is the ongoing work in BANKON BTC WaaS. The vault derives its master secret from classical material and an ML-KEM-768 shared secret together, so an attacker must break both. Approval is an N-of-M quorum of ML-DSA keys. On a branch not yet merged, each council seat's share is sealed under the seat's wallet signature and an ML-KEM-768 shared secret together. The repository states its own status: a diagnostics build, pending audit, not for custody or mainnet. What it supports today is diagnostics: a console and a desktop interface that show what your own Bitcoin Core node is doing.

In our work:

- [BANKON BTC WaaS, bankon-vault/SECURITY.md, the declared posture](https://github.com/cypherpunk4096/BANKONBTCWaaS/blob/HEAD/bankon-vault/SECURITY.md)
- [bankon-vault/README.md](https://github.com/cypherpunk4096/BANKONBTCWaaS/blob/HEAD/bankon-vault/README.md)
- [BANKON BTC WaaS README, the diagnostics for Bitcoin Core](https://github.com/cypherpunk4096/BANKONBTCWaaS/blob/HEAD/README.md)
- [BIP-360, the text](https://github.com/bitcoin/bips/blob/master/bip-0360.mediawiki)
- [cypherpunk4096/bitcoin, Bitcoin Core pinned at v31.0](https://github.com/cypherpunk4096/bitcoin)
- [RAILS.md, the tier of every rail, dated](https://github.com/cypherpunk2048/quantum-standard/blob/HEAD/RAILS.md)
- [BANKON BTC WaaS (in this report)](https://cypherpunk.pythai.net/#btc-waas)
- [icebreaker: break toy keys on your own machine](https://cypherpunk.pythai.net/icebreaker/index.html)

### Is Ethereum quantum-resistant?

**No. Ordinary Ethereum accounts sign with secp256k1. Account abstraction (ERC-4337, EIP-7702 and the proposed EIP-8141) makes the signature scheme replaceable, which is the step called Tier-A or quantum-ready. The current EIP-8141 draft also specifies a hash-based post-quantum verifier, but it is not live on mainnet.**

An ordinary account is a key, so its scheme is fixed and its public key becomes public with the first transaction it sends. A smart account is a contract, so the rule for what counts as a valid signature is code, and code behind a timelock can be replaced. That is the whole difference between Tier-C and Tier-A on the EVM.

EIP-8141 is a Draft scheduled for inclusion in the Hegotá upgrade, with no activation date. Its draft includes a hash-based verifier and a way to turn an account's ECDSA key off. Until it is live, the honest label for an EVM smart account is quantum-ready, and the standards forbid calling it resistant.

You can paste your own Ethereum public key into icebreaker and see what an attacker would have and would need. It reads the key and breaks nothing.

In our work:

- [standards/eip.md, EIP-8141 mapped to the tiers](https://github.com/cypherpunk2048/standards/blob/HEAD/eip.md)
- [LUVwallet, an ERC-4337 smart account](https://github.com/cypherpunk4096/LUVwallet)
- [cypherpunk4096 technical.md, commitment V and the C5 checks](https://github.com/cypherpunk4096/standard/blob/HEAD/technical.md)
- [icebreaker: read your own Ethereum public key](https://cypherpunk.pythai.net/icebreaker/index.html#eth-act)
- [The forward path (in this report)](https://cypherpunk.pythai.net/#forward)

### Which chain do these standards use for post-quantum accounts?

**Algorand. Its state proofs have been signed with Falcon since 2022 and native Falcon-1024 accounts are live on mainnet as an opt-in. Algorand's consensus voting is still classical, so a claim of quantum resistance there must name the account layer.**

Native Falcon-1024 accounts arrived under consensus v42 ([go-algorand PR 6639](https://github.com/algorand/go-algorand/pull/6639)). An account of that kind is Tier-Q at the account layer: a post-quantum signature is checked on mainnet today. Consensus voting and the VRF are still classical, which is why the rail map names the layer in every row.

dmnemonic makes such an account from a master phrase. Its address derivation is checked against go-algorand's own test vector, and its guide sets one rule above the others: never cross the readings. A phrase read one way gives a classical account and read the other way gives a Falcon account. If one phrase is used both ways, a quantum attacker who breaks the classical account can rebuild the Falcon key from it.

The wallet for this rail is [PARSEC](https://github.com/parsec-wallet/PARSEC). It signs with ed25519 today, so its own label is Tier-C on signatures with Tier-Q as the target.

Falcon's own standard, FIPS 206, is still in development at NIST, so the report labels it pending.

In our work:

- [dmnemonic/docs/QUANTUM.md, the practical guide](https://github.com/cypherpunk4096/dmnemonic/blob/HEAD/docs/QUANTUM.md)
- [dmnemonic/docs/USAGE.md](https://github.com/cypherpunk4096/dmnemonic/blob/HEAD/docs/USAGE.md)
- [RAILS.md, the tier of every rail, dated](https://github.com/cypherpunk2048/quantum-standard/blob/HEAD/RAILS.md)
- [Working code (in this report)](https://cypherpunk.pythai.net/#code)

### Has a quantum computer broken RSA or Bitcoin?

**No. The largest numbers factored with Shor's algorithm on real hardware are 15 and 21, and no machine today can break RSA-2048 or secp256k1. What exists is the algorithm, published in 1994, and resource estimates that keep falling: under one million noisy qubits for RSA-2048 (2025) and under 500,000 for Bitcoin's curve (2026).**

The gap between 21 and a 2048-bit key is error correction. A useful machine needs logical qubits, each built from many noisy physical ones, and that has been shown only at small scale. The estimates are estimates, and the report says so beside each number.

The mathematics is not in doubt, and you can run it. icebreaker breaks toy keys on your own processor, memory and graphics card and shows every step. break_demo.py does the same from a command line, and crack.py runs the ordinary attacks beside it and measures the wall they hit. The same steps scale to real keys on a machine that does not yet exist.

The planning question is therefore not whether, but how long a secret must stay secret and how long a migration takes. If those two together are longer than the wait, the work is already late.

In our work:

- [How they break: the evidence (in this report)](https://cypherpunk.pythai.net/#evidence)
- [icebreaker: break toy keys on your own machine](https://cypherpunk.pythai.net/icebreaker/index.html)
- [icebreaker source](https://github.com/cypherpunk4096/icebreaker)
- [break_demo.py, the quantum way with the working printed](https://cypherpunk.pythai.net/break_demo.py)
- [crack.py, the ordinary attacks and the wall they hit](https://cypherpunk.pythai.net/crack.py)
- [REFERENCES.md, the primary sources](https://github.com/cypherpunk2048/quantum-standard/blob/HEAD/REFERENCES.md)

### What is harvest now, decrypt later?

**An adversary records encrypted data and signatures today and keeps them until a quantum computer can break the keys. It is why long-lived secrets need post-quantum protection before such a computer exists.**

Recording costs almost nothing, so it should be assumed. Anything encrypted under a key agreed with a classical exchange can be opened later, and anything sealed under a secret derived from a classical signature can be opened once the signing key is recovered.

The vault's ceremony work shows the case exactly. A version 1 envelope seals each seat's share under the seat's wallet signature alone, so it could be harvested today and opened once that secp256k1 key falls. Version 2 seals it under the signature and an ML-KEM-768 shared secret together, and so also needs the seat's offline ML-KEM seed.

Signatures have a second form of the problem: a forged signature on an old key is as good as a real one wherever that key still has authority. That is why identities must be able to outlive their keys.

In our work:

- [CP2048-QR, the standard](https://github.com/cypherpunk2048/quantum-standard/blob/HEAD/STANDARD.md)
- [BANKON BTC WaaS, bankon-vault/SECURITY.md, the declared posture](https://github.com/cypherpunk4096/BANKONBTCWaaS/blob/HEAD/bankon-vault/SECURITY.md)
- [What breaks, what holds, and who is already recording (in this report)](https://cypherpunk.pythai.net/#why-now)
- [ROADMAP.md, the forward path](https://github.com/cypherpunk2048/quantum-standard/blob/HEAD/ROADMAP.md)

### What is crypto-agility?

**Crypto-agility means the signature scheme is a replaceable part and is never hard-wired into the protocol it secures. It is the first requirement of CP2048-QR, because post-quantum schemes will themselves be replaced one day.**

The post-quantum schemes are young. Parameters will change, one of them may weaken, and Falcon's standard is not yet final. A system that hard-wires ML-DSA has repeated the original mistake with a newer name.

In a contract, agility is the three C5 rules. In a protocol, it is a version field and a negotiated scheme. In custody, it is a hybrid: a classical scheme and a post-quantum one used together, so that breaking either alone gains nothing, kept until the libraries, hardware and audits are mature.

liqlocker shows the cleanest form. It never parses a signature at all and authorises by `msg.sender` only, so the right it holds can move to a post-quantum account without the locked asset moving.

In our work:

- [CP2048-QR, the standard](https://github.com/cypherpunk2048/quantum-standard/blob/HEAD/STANDARD.md)
- [cypherpunk4096 technical.md, commitment V and the C5 checks](https://github.com/cypherpunk4096/standard/blob/HEAD/technical.md)
- [liqlocker, the timelock that never parses a signature](https://github.com/cypherpunk4096/liqlocker)
- [The architecture (in this report)](https://cypherpunk.pythai.net/#architecture)

### What is the difference between quantum-ready and quantum-resistant?

**Quantum-ready means the system can swap in a post-quantum scheme but still runs a classical one. Quantum-resistant means a post-quantum scheme is running now on the layer being described. CP2048-QR calls the first Tier-A and the second Tier-Q, and forbids using the second word for the first thing.**

There are three tiers. Tier-C is classical and fixed, and needs a written plan: Bitcoin signing today. Tier-A is classical and replaceable, with the swap path documented: EVM smart accounts. Tier-Q has a post-quantum signature live on mainnet: Algorand Falcon accounts.

Using the stronger word for the weaker thing is what the standard calls PQ-washing. The test is simple: name the scheme that is actually checking signatures today, on the layer you are describing. If it is an elliptic curve, the word is not resistant.

A tier belongs to a layer, not to a product. One system can be Tier-Q for accounts, Tier-C for consensus and Tier-A for its contracts, and an honest label says all three.

In our work:

- [CP2048-QR, the standard](https://github.com/cypherpunk2048/quantum-standard/blob/HEAD/STANDARD.md)
- [RAILS.md, the tier of every rail, dated](https://github.com/cypherpunk2048/quantum-standard/blob/HEAD/RAILS.md)
- [The status table (in this report)](https://cypherpunk.pythai.net/#status)
- [Terms in plain words (in this report)](https://cypherpunk.pythai.net/#terms)

### Does AES-256 or SHA-256 need replacing?

**No. Grover's algorithm only halves their effective strength, which leaves AES-256 at about 128 bits. The standards keep AES-256, SHA-256, SHA-512, SHA-3 and HKDF unchanged and concentrate the migration on signatures and key exchange.**

Shor's algorithm works because RSA and elliptic curves hide a repeating pattern, and a quantum computer can read the length of a pattern directly. Ciphers and hashes have no such pattern. The best quantum attack on them is a faster search, and a search that is still 2¹²⁸ steps long is out of reach.

icebreaker shows the difference: the first experiment is the pattern itself, and the rest follow from it. The practical rule is to prefer the 256-bit sizes, and to remember that AES-128 falls to about 64 bits.

The vault's symmetric core is unchanged for this reason: AES-256-GCM, HKDF-SHA512 and PBKDF2-SHA512.

In our work:

- [CP2048-QR, the standard](https://github.com/cypherpunk2048/quantum-standard/blob/HEAD/STANDARD.md)
- [icebreaker: break toy keys on your own machine](https://cypherpunk.pythai.net/icebreaker/index.html)
- [What breaks and what holds (in this report)](https://cypherpunk.pythai.net/#why-now)
- [BANKON BTC WaaS, bankon-vault/SECURITY.md, the declared posture](https://github.com/cypherpunk4096/BANKONBTCWaaS/blob/HEAD/bankon-vault/SECURITY.md)

### How do I certify my own project?

**Publish five lines for each rail you run on: the tier, the signature scheme and whether it is hybrid, the symmetric and hash core, the key custody model, and the path to a post-quantum scheme. Then run the three C5 checks on every interface that verifies a signature. Both standards are CC0 and need no permission.**

There is no fee, no vendor and no registry. The claim is yours, it is public, and anyone can check it. RAILS.md is a worked example: one row per rail, each with its tier and the date it was last checked.

Then fix the words. Remove quantum-resistant from anything that signs with an elliptic curve, and say quantum-ready where the swap path is real and documented.

The cypherpunk4096 mark is stricter and all-or-nothing: five commitments, of which quantum compliance is the fifth. A tool or a page reports each commitment separately and does not claim the mark, which belongs to a deployed artifact. scientific is the reference deployment, and it states plainly that it meets the fifth commitment vacuously, because it has no signature surface.

In our work:

- [CP2048-QR, the standard](https://github.com/cypherpunk2048/quantum-standard/blob/HEAD/STANDARD.md)
- [RAILS.md, the tier of every rail, dated](https://github.com/cypherpunk2048/quantum-standard/blob/HEAD/RAILS.md)
- [cypherpunk4096 technical.md, commitment V and the C5 checks](https://github.com/cypherpunk4096/standard/blob/HEAD/technical.md)
- [cypherpunk4096/standard](https://github.com/cypherpunk4096/standard)
- [scientific, the reference deployment](https://github.com/cypherpunk4096/scientific)
- [the map of every public repository](https://github.com/cypherpunk4096/map)
- [Adopt it (in this report)](https://cypherpunk.pythai.net/#adopt)
