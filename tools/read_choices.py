#!/usr/bin/env python3
"""Reads the QR of the Pantheon's report (My Choices): which bodies somebody would put elsewhere than the roster does.
   python3 tools/read_choices.py 'QOLC v=... c=...' [--json]
The text is what any QR reader gives back for the picture. It has to be read with the pantheon_data.js of the version it came from: the sum of the list says if it is another.
Nothing is changed: to follow a choice, write its word into "show" of that animal's row in tools/roster.json and run QoL_BP/make_pantheon.py."""
import json, os, re, sys
text = open(os.path.join(os.path.dirname(__file__), "..", "QoL_BP", "scripts", "pantheon_data.js"), encoding="utf-8").read()
bodies = [json.loads(l.strip().rstrip(",")) for l in text.split("\n") if l.startswith(' {"id"')]
CHOICES = [None, "museum", "active", "archive"]
def main():
    if len(sys.argv) < 2: sys.exit(__doc__)
    got = dict(re.findall(r"(\w+)=(\S*)", sys.argv[1])); h = 7
    for c in ",".join(f'{b["id"]} {b["show"]}' for b in bodies): h = (h * 31 + ord(c)) % 65521
    if got.get("l") != format(h, "x") or int(got.get("n", 0)) != len(bodies): sys.exit(f"another list than today's: version {got.get('v')}, {got.get('n')} bodies. Read it with the tools of that version.")
    digits = [int(c, 16) for c in got.get("c", "")]
    picks = {b["id"]: CHOICES[(digits[i // 2] >> 2 if i % 2 == 0 else digits[i // 2] & 3)] for i, b in enumerate(bodies) if i // 2 < len(digits)}
    picks = {k: v for k, v in picks.items() if v}
    if "--json" in sys.argv: print(json.dumps(picks)); return
    print(f"version {got.get('v')}: {len(picks)} of {len(bodies)} elsewhere than proposed")
    for b in bodies:
        if b["id"] in picks: print(f'  {b["name"]}{": " + b["part"] if b.get("part") else ""} ({b["id"]}): {b["show"]} -> {picks[b["id"]]}')
main()
