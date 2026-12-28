#!/usr/bin/env python3
import sys
from pathlib import Path
from sigma.collection import SigmaCollection

rules_dir = Path(__file__).resolve().parent.parent / "rules"
rule_files = sorted(
    [*rules_dir.rglob("*.yml"), *rules_dir.rglob("*.yaml")]
)

if not rule_files:
    print("No Sigma rules found.")
    sys.exit(1)

failed = False

for rule_file in rule_files:
    try:
        content = rule_file.read_text(encoding="utf-8-sig")
        SigmaCollection.from_yaml(content)
        print(f"[PASS] {rule_file.relative_to(rules_dir)}")
    except Exception as error:
        failed = True
        print(f"[FAIL] {rule_file.relative_to(rules_dir)}: {error}")

sys.exit(1 if failed else 0)
