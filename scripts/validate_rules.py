#!/usr/bin/env python3

import sys
from pathlib import Path
from sigma.collection import SigmaCollection

rules_dir = Path(__file__).resolve().parent.parent / "rules"
rule_files = list(rules_dir.rglob("*.yml"))

if not rule_files:
    print("No Sigma rules found.")
    sys.exit(0)

failed = False

for rule_file in rule_files:
    try:
        SigmaCollection.from_yaml(rule_file.read_text())
        print(f"[PASS] {rule_file.relative_to(rules_dir)}")
    except Exception as error:
        failed = True
        print(f"[FAIL] {rule_file.relative_to(rules_dir)}: {error}")

sys.exit(1 if failed else 0)
