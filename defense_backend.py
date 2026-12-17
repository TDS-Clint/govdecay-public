#!/usr/bin/env python3
"""Defense backend selector (PUBLIC repo) — the clean-room reference defense.

This public tree ships only the reference implementation of the pinning defense
(ref_defense.ReferenceDefense), re-derived from Chen (2026), arXiv:2606.22528.
It references no production or integration module.
"""
import os
import sys

# Reproduction harness: opt into the DOCUMENTED test keys only when no real key is supplied,
# so the published numbers reproduce out of the box. The defense module itself fails closed
# without a key; this opt-in is explicit and announced.
if "GOVDECAY_HMAC_KEY" not in os.environ:
    os.environ.setdefault("GOVDECAY_TEST_KEYS", "1")
    print("[govdecay] no GOVDECAY_HMAC_KEY set: using the documented TEST keys (reproduction only)",
          file=sys.stderr)

from ref_defense import ReferenceDefense as Defense, tamper_pin  # noqa: E402,F401
