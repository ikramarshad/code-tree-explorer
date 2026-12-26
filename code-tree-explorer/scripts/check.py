#!/usr/bin/env python3
"""Check tree data before building the page.

Usage:
    python3 code-tree-explorer/scripts/check.py tree.json

Prints every problem found. Exit code 1 means there are errors to fix;
warnings alone do not fail.
"""
import json
import re
import sys

KINDS = {"function", "method", "class", "event", "module", "file", "external"}
SECRET = re.compile(
    r"(sk-[A-Za-z0-9_-]{16,}|ghp_[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16}|AIza[0-9A-Za-z_-]{30,}"
    r"|-----BEGIN [A-Z ]*PRIVATE KEY-----|xox[abpr]-[A-Za-z0-9-]{10,})"
)


def check(data):
    errors, warnings = [], []
    if not isinstance(data, dict):
        return ["top level must be a JSON object"], []
    nodes = data.get("nodes")
    if not isinstance(nodes, dict) or not nodes:
        return ['"nodes" must be a non-empty object of id -> node'], []
    if not data.get("project"):
        warnings.append('no "project" name')
    roots = data.get("roots") or []
    if not roots:
        warnings.append('no "roots": the viewer will start from nodes nobody calls')
    for r in roots:
        if r not in nodes:
            errors.append(f'root "{r}" is not in nodes')

    called = set()
    for nid, n in nodes.items():
        where = f'node "{nid}"'
        if not isinstance(n, dict):
            errors.append(f"{where} must be an object")
            continue
        if not n.get("name"):
            warnings.append(f'{where} has no "name" (the id will be shown)')
        kind = n.get("kind", "function")
        if kind not in KINDS:
            errors.append(f'{where} has kind "{kind}"; use one of {sorted(KINDS)}')
        if not n.get("purpose"):
            errors.append(f'{where} has no "purpose" (one sentence on what it does)')
        if "line" in n and not isinstance(n["line"], int):
            errors.append(f'{where} "line" must be a whole number')
        calls = n.get("calls", [])
        if not isinstance(calls, list):
            errors.append(f'{where} "calls" must be a list')
            calls = []
        for c in calls:
            to = c if isinstance(c, str) else (c or {}).get("to") if isinstance(c, dict) else None
            if not to:
                errors.append(f'{where} has a call without "to"')
            elif to not in nodes:
                errors.append(f'{where} calls "{to}", which is not in nodes')
            else:
                called.add(to)
        for field in ("purpose", "details", "snippet", "trigger"):
            if isinstance(n.get(field), str) and SECRET.search(n[field]):
                errors.append(f'{where} "{field}" looks like it contains a secret key; remove it')

    if roots:
        seen, todo = set(), list(roots)
        while todo:
            nid = todo.pop()
            if nid in seen or nid not in nodes:
                continue
            seen.add(nid)
            for c in nodes[nid].get("calls", []):
                todo.append(c if isinstance(c, str) else c.get("to"))
        lost = [nid for nid in nodes if nid not in seen]
        if lost:
            warnings.append(
                f"{len(lost)} node(s) can't be reached from the roots (they show only in Files view): "
                + ", ".join(lost[:10]) + (" ..." if len(lost) > 10 else "")
            )
    return errors, warnings


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    try:
        with open(sys.argv[1], encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, ValueError) as e:
        sys.exit(f"ERROR: can't read JSON: {e}")
    errors, warnings = check(data)
    for w in warnings:
        print("warning:", w)
    for e in errors:
        print("ERROR:", e)
    n = len(data.get("nodes", {})) if isinstance(data, dict) else 0
    print(f"{n} nodes, {len(errors)} error(s), {len(warnings)} warning(s)")
    sys.exit(1 if errors else 0)
