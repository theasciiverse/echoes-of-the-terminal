#!/usr/bin/env python3
"""Writes english/upstream.json: a fingerprint of the Korean text each English
case was written from. Run it after a merge, but only once the English follows
every change that tests/test_asciiverse.py has named.

    python3 asciiverse/fingerprints.py
"""
import json
import os
import sys

sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", where) for where in (".", "tests")]
from cases import fingerprint
from test_asciiverse import ROOT, UPSTREAM

prints = {number: fingerprint(case) for number, case in sorted(UPSTREAM.items(), key=lambda case: float(case[0]))}
(ROOT / "english" / "upstream.json").write_text(json.dumps(prints, indent=0) + "\n", encoding="utf-8")
print(len(prints), "fingerprints")
