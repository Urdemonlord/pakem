#!/usr/bin/env python3
"""check-task-contract.py - shape check for an agent task contract.

Usage: check-task-contract.py <contract.yaml>

The contract format lives in templates/AGENT-TASK-CONTRACT.md. This script
checks the shape only: required keys exist and are filled, no placeholder
text remains, every proof line names a command, a live check, or a visual
artifact, and there is at least one proof line per ensures line. It does
not check that the promises are true.

Exit 0 when the shape holds, exit 1 with one line per shape error,
exit 2 when the file is missing or is not valid YAML.

Requires: python3 with PyYAML, the same requirement as pakem-check.sh.
"""

import re
import sys

try:
    import yaml
except ImportError:
    print("FAIL: PyYAML is required (python3 -m pip install pyyaml)", file=sys.stderr)
    sys.exit(2)

SECTIONS = ["requires", "ensures", "never", "proof", "unproven"]
PROOF_KINDS = ("command", "live", "visual")
PLACEHOLDER = re.compile(r"<[^<>]+>|\bTBD\b")


def filled_text(value):
    return isinstance(value, str) and bool(value.strip())


def check(contract):
    errors = []
    if not isinstance(contract, dict):
        return ["contract is not a YAML mapping"]
    for key in ("task", "repo"):
        if not filled_text(contract.get(key)):
            errors.append(f"{key} is missing or empty")
        elif PLACEHOLDER.search(contract[key]):
            errors.append(f"{key} still contains placeholder text")
    for section in SECTIONS:
        value = contract.get(section)
        if value is None:
            errors.append(f"{section} section is missing")
            continue
        if not isinstance(value, list) or not value:
            errors.append(f"{section} section is empty or not a list")
            continue
        for index, item in enumerate(value, start=1):
            if section == "proof":
                errors.extend(check_proof(index, item))
            elif not filled_text(item):
                errors.append(f"{section}[{index}] is empty or not text")
            elif PLACEHOLDER.search(item):
                errors.append(f"{section}[{index}] still contains placeholder text")
    ensures = contract.get("ensures")
    proof = contract.get("proof")
    if isinstance(ensures, list) and isinstance(proof, list):
        if len(proof) < len(ensures):
            errors.append(
                f"proof has {len(proof)} line(s) for {len(ensures)} ensures "
                "line(s); every ensures line needs at least one proof"
            )
    return errors


def check_proof(index, item):
    if filled_text(item):
        if PLACEHOLDER.search(item):
            return [f"proof[{index}] still contains placeholder text"]
        return []
    if isinstance(item, dict) and len(item) == 1:
        kind, value = next(iter(item.items()))
        if kind not in PROOF_KINDS:
            return [
                f"proof[{index}] kind is {kind!r}, expected one of "
                + ", ".join(PROOF_KINDS)
            ]
        if not filled_text(value):
            return [f"proof[{index}] {kind} is empty"]
        if PLACEHOLDER.search(value):
            return [f"proof[{index}] still contains placeholder text"]
        return []
    return [
        f"proof[{index}] must be text or a single command, live, or visual entry"
    ]


def main(argv):
    if len(argv) != 2:
        print("Usage: check-task-contract.py <contract.yaml>", file=sys.stderr)
        return 2
    path = argv[1]
    try:
        with open(path, encoding="utf-8") as handle:
            contract = yaml.safe_load(handle)
    except FileNotFoundError:
        print(f"FAIL: no contract file at {path}", file=sys.stderr)
        return 2
    except yaml.YAMLError as error:
        print(f"FAIL: {path} is not valid YAML: {error}", file=sys.stderr)
        return 2
    errors = check(contract)
    if errors:
        for error in errors:
            print(f"FAIL: {error}", file=sys.stderr)
        return 1
    print(f"PASS {path}: contract shape holds")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
