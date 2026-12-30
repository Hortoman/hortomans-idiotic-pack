"""A lock on scripts that drew something for the first time and have been overtaken since: run today they would lay old bodies, coats, icons or recipes over newer ones (tried one by one, 2026-12-30).
They stay to be read and imported. To run one all the same: AGAIN=1 python3 make_x.py, then look at `git diff` and take back what is not meant."""
import os, sys
def old(path):
    if os.environ.get("AGAIN") != "1": sys.exit(f"{os.path.basename(path)} is out of date: it would undo newer work. Read QoL_BP/guard.py first.")
