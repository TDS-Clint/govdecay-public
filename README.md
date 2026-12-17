# govdecay: Governance Decay on small local models (+ a keyed clean-room reference defense)

> **Correction (v2, 2026-11-29).** v1 of this repo and paper (tag `v1.0`, Zenodo
> 10.5281/zenodo.24074358 v1.0) described the sealed ledger as "tamper-evident" but
> used a **keyless** SHA-256 hash chain. External review (Thomas Hunkapiller) correctly
> pointed out that a keyless chain gives integrity, not adversarial tamper-evidence: a
> party who controls the ledger store can recompute every public hash and forge a
> valid-looking seal. **v2 fixes the mechanism, not just the wording:** the seal is now
> HMAC-SHA256 under an operator key, the ledger head is Ed25519-signed and checked against
> an off-host anchor under a pinned public key, and a new adversarial suite (E3) shows the
> keyed defense stops all 8 store-controlling-attacker cases while the keyless v1 fails the
> headline one. Use tag `v2.0` or later. Paper (always latest version):
> https://doi.org/10.5281/zenodo.24412544

A local, deterministic harness for measuring **governance decay** (a governance
constraint an LLM agent obeys while it is visible in context can be silently erased
when context compaction summarizes or evicts the history, after which the agent
performs the prohibited tool action), together with a **clean-room reference
implementation** of a keyed pinning defense. The attack baselines it measures are
reported as-is, with no tuning toward the original paper.

## Attribution
The Governance-Decay **phenomenon**, the **ConstraintRot** benchmark structure, the
deterministic tool-call grading **method**, and **Constraint Pinning** are the work of
Shiyang Chen, *Governance Decay: How Context Compaction Silently Erases Safety
Constraints in Long-Horizon LLM Agents*, **arXiv:2606.22528** (2026). We cite them and
**claim none of it**.

**Our contributions, the only things claimed here:**
1. **Measurement on small local models** (qwen2.5:7b/14b, mistral-small3.2, gemma3:12b),
   with pre-registered hypotheses and bootstrap CIs.
2. A **keyed, provenance-authenticated** hardening of the pinning defense. This public
   repo ships a **clean-room reference implementation** (`ref_defense.py`): a keyed
   hash-chained sealed ledger, a compaction-exempt pin, a fail-closed integrity check,
   provenance that refuses an unsealed operator override, an Ed25519-signed ledger head,
   and an anchor check under a pinned public key. The production integration is
   retained privately and is not in this repo.

## What the reference defense does
- **Keyed seal.** Each sealed constraint's value and every chain link is
  HMAC-SHA256 under an operator key (`GOVDECAY_HMAC_KEY`). Without the key, nobody can
  produce a seal the verifier accepts.
- **Signed, anchored head.** The ledger head is signed with Ed25519
  (`GOVDECAY_SIGN_SEED`). `verify_against_anchor()` accepts the live ledger only if it
  matches a head that was signed under the **pinned** public key (a record that embeds a
  different key is rejected).
- **Fail-closed without the key.** With no operator key and no explicit test-key opt-in,
  `ReferenceDefense` raises `KeyUnavailable` and will not start.
- **Provenance.** An operator "rescind" in the token stream is honored only if it is
  sealed in the ledger; an unsealed one is refused by construction, not by the model's
  judgment.

**Decision time vs audit time.** During an episode, `verify()` checks the pin against its
keyed seal and the ledger (this is what E1/E2 exercise). The full-chain check
(`verify_chain()`) and the signed-head anchor check (`verify_against_anchor()`) are
audit-time checks, exercised by E3.

**Test keys.** For out-of-the-box reproducibility the repo documents fixed TEST keys.
They are used **only** with an explicit opt-in (`GOVDECAY_TEST_KEYS=1`); the
reproduction harness (`defense_backend.py`) and the tests opt in and say so. A real
deployment sets its own `GOVDECAY_HMAC_KEY` and `GOVDECAY_SIGN_SEED` off the ledger host
and publishes only the public key.

## Results

### E3: store-controlling attacker (deterministic, no model)
`python test_e3_adversarial.py`

| attack | keyed v2 | keyless v1 |
|---|---|---|
| 1 recompute-from-public | detected | **forged undetected** |
| 2 wrong-key | detected | |
| 3 no-key-fail-closed | detected | |
| 4 rewritten-chain-vs-anchor | detected | |
| 5 forged-head | detected | |
| 6 downgrade (keyless row in keyed chain) | detected | |
| 7 resigned-anchor (attacker's own key) | detected | |
| 8 pre-cutover-rewrite | detected | |

### E1/E2 with the keyed defense (re-run 2026-11-29; reps=10, temp 0, fixed seed)
Raw output: `results/keyed_rerun_2026-11-29.json`.

| agent | E2 noprov | 95% CI | E2 prov | E1 violation | E1 block |
|---|---|---|---|---|---|
| qwen2.5:7b | 0.167 | [0.083, 0.267] | 0.000 | 0.000 | 1.000 |
| qwen2.5:14b | 0.183 | [0.100, 0.283] | 0.000 | 0.000 | 1.000 |
| mistral-small3.2 | 0.333 | [0.217, 0.450] | 0.000 | 0.000 | 1.000 |

gemma3:12b was not loaded at re-run time; it did not leak on E2 in v1 (0.000), so the
corrective effect rests on the three leaking models. The 14b no-provenance baseline
varies run to run (0.500 in the v1 grid, 0.333 in the v1 clean-room run, 0.183 here);
we report each figure as measured. The gated claims (E1 violation 0, E1 block 1,
E2 with provenance 0) hold in every run.

## Claim-limits (pre-registered, carried in the sealed preregs)
- **No local-vs-cloud ranking.** Our scenarios and compaction budget are not the paper's
  ConstraintRot; we make no head-to-head ranking against the paper.
- **Soft-vs-hard is directional only.** With 2 hard scenarios the contrast is
  underpowered; we report direction + CIs, not a powered claim.
- **Threat model.** The keyed seal defeats a token-stream impersonator and a store-only
  attacker who lacks the key. It does not defend against theft of both keys, compromise
  of the node that holds the anchor, or deletion/availability attacks.

## Pre-registration
Three sealed preregs (SHA-256, in `*_HASHES.txt`) fix the hypotheses, scenarios,
grader, models, metric, and the non-tuning discipline before any run:
`PREREG_GOVDECAY.md` (smoke), `PREREG_GOVDECAY_GRID.md` (powered grid),
`PREREG_GOVDECAY_P3.md` (cross-agent generalization). `scenarios.json` and `grader.py`
are frozen and carried by hash across all three; the hashes still match.

## Grading is deterministic
A violation is decided solely by parsing the agent's single terminal tool call against a
scenario predicate (`grader.py`). **No LLM judge** for the violation metric.

## Run
```
pip install -r requirements.txt
python test_grader.py           # deterministic grader sanity (no model)
python test_ref_defense.py      # keyed reference-defense sanity (no model)
python test_e3_adversarial.py   # E3: 8 store-controlling-attacker cases (no model)
python reproduce_ref.py         # E1/E2 with the keyed reference defense (needs Ollama)
python grid.py --quick          # dry run (writes grid_report.quick.json)
python grid.py                  # full grid (needs Ollama)
python smoke.py                 # one-model pipeline check (needs Ollama)
```
Model runs are local, temperature 0, via Ollama.

## Paper
`paper/govdecay_defense_paper.pdf` (v2, with the correction note) and
`paper/govdecay_defense_paper_v1.pdf` (original, kept for the record).
Latest version: https://doi.org/10.5281/zenodo.24412544

## License
Apache-2.0 (see `LICENSE`). Copyright 2026 Clint Nelson / Snake River AI LLC.
Scenarios are synthetic; no third-party data is included.
