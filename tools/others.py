#!/usr/bin/env python3
"""What did the other chats do since I last looked? Run it BEFORE pulling, at the start of a boss, mob or texture task and again right before a push:  python3 tools/others.py
Fetches main and says: new commits, which shared notes and tools they changed (read those), which files both of us touched, and the version that is taken. Changes nothing. --since "12 hours" looks back from main instead, for a fresh clone."""
import subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
SHARED = (".synaptic/knowledge/", ".synaptic/BRAIN.md", "tools/ik/", "tools/boss/", "tools/remodel/", "tools/light/", "tools/dance/", "tools/others.py", "QoL_BP/scripts/boss_", "QoL_BP/tests/boss_", "CLAUDE.md")
def git(*a):
    r = subprocess.run(["git", "-C", str(ROOT), "-c", "core.quotePath=false", *a], capture_output=True, text=True)
    if r.returncode: sys.exit(f"git {' '.join(a)}: {r.stderr.strip()}")
    return r.stdout.rstrip("\n")
def main():
    git("fetch", "--quiet", "origin", "main"); up = "origin/main"
    if "--since" in sys.argv:
        old = git("rev-list", "-1", f"--before={sys.argv[sys.argv.index('--since') + 1]} ago", up); base = old or git("rev-list", "--max-parents=0", up).split("\n")[0]
    else: base = git("merge-base", "HEAD", up)
    log = git("log", "--no-merges", "--format=%h %s", f"{base}..{up}"); theirs = set(git("diff", "--name-only", base, up).split("\n")) - {""}
    mine = set(git("diff", "--name-only", base, "HEAD").split("\n")) | {l[3:].split(" -> ")[-1].strip('"') for l in git("status", "--porcelain", "-uall").split("\n") if l}
    mine -= {""}
    if not log: print("Nothing new on main.")
    else:
        L = log.split("\n"); print(f"{len(L)} new on main:"); [print("  " + l[:150]) for l in L[:25]]; len(L) > 25 and print(f"  and {len(L) - 25} more")
        s = sorted(f for f in theirs if f.startswith(SHARED)); print("\nShared, read what bears on your task:" if s else "\nNo shared note or tool changed."); [print("  " + f) for f in s]
    both = sorted(theirs & mine) if "--since" not in sys.argv else []
    if both: print("\nBOTH OF US CHANGED THESE, merge by hand, keep both sides:"); [print("  " + f) for f in both]
    import json; print("\nVersion on main:", ".".join(map(str, json.loads(git("show", f"{up}:QoL_BP/manifest.json"))["header"]["version"])))
if __name__ == "__main__": main()
