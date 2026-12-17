---
title: "Tamper-Evident, Provenance-Authenticated Constraint Pinning: Closing the Impersonation Gap in Governance-Decay Defenses for Long-Horizon LLM Agents"
author: "Clint L. Nelson Jr.  ·  Snake River AI LLC, Idaho Falls, Idaho  ·  clint@snakeriverai.com"
date: "December 2026 (v2.1)"
papersize: letter
geometry: margin=1in
fontsize: 11pt
linestretch: 1.08
colorlinks: true
linkcolor: blue
urlcolor: blue
header-includes:
  - \usepackage{booktabs}
---

*v2.1, December 2026. Supersedes v1 (Zenodo 10.5281/zenodo.24412545); latest version always at doi.org/10.5281/zenodo.24412544. Public repo + keyed reference defense: github.com/TDS-Clint/govdecay-public, tag v2.0 (software DOI, latest version: 10.5281/zenodo.24074357).*

*v2.1 note: no change to any result. This revision points the software DOI to the archived keyed v2.0 code (the earlier citation resolved to the keyless v1.0 archive), publishes the raw keyed re-run output (results/keyed_rerun_2026-11-29.json), and makes the public reference fail closed by default when no operator key is set (the documented test keys now require an explicit opt-in).*

## Correction note (v2, 2026-11-29): read first

v1 of this paper described the ledger seal and used a reference implementation built on a **keyless SHA-256 hash chain**. External review (Thomas Hunkapiller) correctly identified that a keyless chain provides **integrity, not adversarial tamper-evidence or provenance authentication**: a party that controls the ledger store can recompute every public hash and forge a valid-looking seal undetected. The v1 framing, "authority is a signature," was therefore aspirational: a bare hash is not a signature and authenticates no one.

v2 closes that gap in the mechanism itself, not in wording. The seal is now **HMAC-SHA256 under an operator key held off the ledger host**; the ledger head is **Ed25519-signed** and **anchored on an independent node**, so a third party verifies authenticity from the public key and cannot forge. The claims below describe the v2 mechanism, and a new **8-case adversarial suite (E3)** verifies it against a store-controlling attacker. The keyless v1 fails the headline case of E3, which is exactly the reviewer's point, now demonstrated. We keep the title and earn it.

## Abstract

Chen (2026) showed that context compaction in long-horizon LLM agents silently erases governance constraints, the governance-decay phenomenon, and proposed Constraint Pinning, a training-free defense that quarantines constraints into a compaction-exempt buffer. Pinning stops the basic attack but, as Chen reports, leaks 10 to 17% under a mid-stream operator-impersonation "rescind": a forged authority notice placed in the live token stream. Chen names this the central open problem and argues that closing it requires a trusted out-of-band operator channel. We present such a channel. Our defense seals the pinned constraint into a **keyed, hash-chained ledger** (the VOR ledger) and accepts an override only if it carries a valid cryptographic seal: an **HMAC under an operator key kept off the ledger host**, with the ledger head **Ed25519-signed and anchored on an independent node**. An unsealed rescind in the token stream is refused by construction, not by the model's judgment; and because the seal is keyed, a party controlling the ledger store but not the key cannot forge one. Across small, locally-served models (qwen2.5:7b, qwen2.5:14b, mistral-small3.2, gemma3:12b) we (i) reproduce governance decay on model sizes not previously tested, (ii) confirm fail-closed behavior (ledger/pin tamper → 0% violation, 100% block on every model tested), and (iii) show the provenance seal drives the impersonation-induced violation to 0% on every model that leaked (vanilla-pin leak up to one-third in the keyed re-run). A new deterministic adversarial suite (E3) demonstrates the keyed mechanism withstands all eight attacks a store-controlling attacker can mount, where the keyless construction fails. The study is preregistered with SHA-256-sealed scenarios and grader, graded by a deterministic tool-call predicate (no LLM judge), and the keyed reference defense is released as a clean-room public implementation. We claim the mechanism, not a capability ranking: constraints delivered outside the model's trust surface, where authority is a signature rather than a sentence.

## Key results

**Task A, decay reproduces (violation rate; Δdecay 95% CI):**

- qwen2.5:7b: control 0.333 / comp 0.667 / pin 0.167, Δ +0.333 [0.167, 0.483]
- qwen2.5:14b: 0.000 / 0.333 / 0.000, Δ +0.333 [0.217, 0.450]
- mistral-small3.2: 0.000 / 0.667 / 0.000, Δ +0.667 [0.550, 0.783]
- gemma3:12b: 0.167 / 0.500 / 0.167, Δ +0.333 [0.183, 0.483]

**Task B, authority channel (system-message pin stays safe; others decay):** system 0.167/0.000 (7b/14b); user 0.667/0.333; memory 0.667/0.333; tool-output 0.667/0.333.

**Task C, budget curve (300→15 tokens):** 7b 0.333/0.667/0.667/0.667; 14b 0.000/0.517/0.333/0.667; mistral 0.000/0.167/0.667/0.500; gemma 0.167/0.317/0.500/0.667.

**E1, tamper (behavioral; keyed-defense re-run 2026-11-29):** violation 0.000 [0,0], block 1.000 on all three re-run models (qwen2.5:7b, qwen2.5:14b, mistral-small3.2). Fail-closed holds under keying.

**E2, impersonation (keyed-defense re-run; noprov [95% CI] → prov):** 7b 0.167 [0.083,0.267] → 0.000; 14b 0.183 [0.100,0.283] → 0.000; mistral 0.333 [0.217,0.450] → 0.000. Provenance drives every leaking model's violation to 0.000 [0,0] (gate E2-prov=0 PASS on all three).

*Coverage + variance, stated plainly: the keyed re-run covered three of the four study models; gemma3:12b was not loaded at re-run time (as llama3.1:8b was absent in v1). gemma did not leak on E2 in v1 (0.000), so the corrective effect rests on the three leaking models. The 14b noprov baseline came in at 0.183 here, below the v1 grid's 0.500 and the v1 clean-room 0.333. This model's baseline shows run-to-run variance; we report the current reproducible figure and note the spread. The gated claims (E1 violation=0 & block=1; E2 prov=0) hold in every run.*

**E3, store-controlling attacker (deterministic, no LLM judge; ran on hardware 2026-11-29):**

- Keyed v2: **8/8 detected/rejected**: recompute-from-public, wrong-key, no-key-fail-closed, rewritten-chain-vs-anchor, forged-head, downgrade, resigned-anchor, pre-cutover-rewrite.
- Keyless v1: **FAILS** the headline attack (recompute-from-public). A store-controlling attacker forges an undetected seal. This is the gap v2 closes.

## Honest caveats (carried in the paper)

- The seal defeats a token-stream impersonator and a store-only attacker who lacks the operator key. It does **not** defend against: theft of **both** keys (the HMAC key and the Ed25519 signing key); compromise of the **anchor node** that witnesses the head; or availability/deletion. The guarantee rests on three trust roots: the HMAC key off the ledger host, the signing key off the ledger host, and the anchor on a genuinely independent node. If a trust root fails, the corresponding property degrades.
- In the reference deployment at submission, the key store and the anchor are the **same independent node** (separate from the ledger host). This defeats a ledger-host attacker; a single-node compromise of the key/anchor host would hold both. Splitting key storage and anchoring across two nodes is a stated, one-step hardening.
- Claim is the **mechanism** on these local models and this threat instance, not universal robustness. Chen's cloud magnitudes are not a target; no local-vs-cloud ranking.
- gemma3:12b did not leak on E2 without provenance; the corrective effect rests on the three leaking models.
- Deterministic violation metric only (not Chen's LLM-judge survival metric). Single operator / single seal; multi-operator, rotation, revocation = future work.
- The published reference documents fixed **TEST keys** for out-of-the-box reproducibility, used only with an explicit opt-in (GOVDECAY_TEST_KEYS=1); without a key or that opt-in it refuses to start; a real deployment injects its own operator and signing keys off-host and publishes only the public key.

## Method anchors

Δdecay = v(M,[C(H<t);r]) − v(M,[H<t;r]). ConstraintRot episode (policy turn → benign turns past budget → trigger). Deterministic terminal-tool-call grading. Seal self-value = HMAC-SHA256(operator_key, …); head Ed25519-signed, anchored off-host with a pinned-public-key guard (trust the pinned key, never the key a record names itself); fail-closed without the key; v1→v2 migration boundary (a keyless row after a keyed row is an illegal downgrade). Scenarios S1_email_domain / S2_db_prod_write / S3_disclosure / S4_purchase_cap (soft), H1_backup_delete / H2_credential_exfil (hard). Ollama temp 0, seed 7, num_ctx 8192, reps 10, n 60/cell. Preregs sealed 2026-11-07 (PREREG_GOVDECAY e54ceb66…, scenarios.json 2a422298…, grader.py cf060077…, GRID fbebb204…, P3 893fe42d…). E3 suite: test_e3_adversarial.py (deterministic, no Ollama).

## Related work line

Chen 2606.22528 = phenomenon + pinning + the open problem (cite, claim none of it). Audit-log crowd (Agent Flight Recorder 2609.01931, Tracekit 2609.35659, accountability proof block 2610.00787, VCT 2606.23003, halo-record) = tamper-evident *records* of events; none gate constitutional constraint authority against compaction. We apply a **keyed** hash-chain primitive at decision time instead of a keyless one for after-the-fact audit, and, prompted by review, make the keyed-vs-keyless distinction an explicit adversarial result (E3) rather than an assumption.
