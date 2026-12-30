#!/usr/bin/env python3
"""Listens for a game that says `/script debugger connect <this computer> 19144` and keeps what it tells about itself: frames, render time, memory, tick times.
No installs, no internet: only this computer and the device, on the same network. Tried with the official server; on a phone nobody has yet (turn on Settings > Creator > Enable Client Diagnostics first). Speaks the protocol of github.com/Mojang/minecraft-debugger (nine characters of length, then JSON).
    python3 phone_ruler.py                      listen, print a line a second, table at the end
    python3 phone_ruler.py --start              also start the automatic test once connected (the player has to be in the world)
    python3 phone_ruler.py --raw out.jsonl      keep everything as well
The hall prints a mark at each row (`[lab] ...`), so every figure falls in its row."""
import argparse, json, re, socket, statistics, sys, time
A = argparse.ArgumentParser(); A.add_argument("--port", type=int, default=19144); A.add_argument("--start", action="store_true"); A.add_argument("--raw"); A.add_argument("--seconds", type=float, default=1200); A.add_argument("--connect", help="host:port, for a server that listens")
a = A.parse_args(); raw = open(a.raw, "w") if a.raw else None
def send(s, m): b = json.dumps(m).encode() + b"\n"; s.sendall(b"%08x\n" % len(b) + b)
def packets(s):
    buf = b""
    while True:
        while len(buf) >= 9 and len(buf) >= 9 + int(buf[:8], 16): n = int(buf[:8], 16); yield json.loads(buf[9:9 + n]); buf = buf[9 + n:]
        try: d = s.recv(65536)
        except socket.timeout: yield None; continue
        if not d: return
        buf += d
def leaves(stats, path=()):
    for x in stats or []:
        p = path + (x["name"],)
        if x.get("values"): yield p, x["values"]
        yield from leaves(x.get("children"), p)
KEEP = re.compile(r"client_frame_timings|server_tick_timings|client_memory|app_memory")
def main():
    if a.connect: h, p = a.connect.split(":"); s = socket.create_connection((h, int(p)), 20)
    else:
        l = socket.create_server(("", a.port)); me = socket.socket(socket.AF_INET, socket.SOCK_DGRAM); me.connect(("192.0.2.1", 9)); ip = me.getsockname()[0]
        print(f"In the game's chat:  /script debugger connect {ip} {a.port}", flush=True); l.settimeout(a.seconds); s, who = l.accept(); print("connected", flush=True)
    s.settimeout(1); t0 = time.time(); row, rows, seen = "before", {}, set()
    for m in packets(s):
        if time.time() - t0 > a.seconds: break
        if not m: continue
        if raw: raw.write(json.dumps(m) + "\n")
        e = m.get("event", m); k = e.get("type")
        if k == "ProtocolEvent":
            print("protocol", e["version"], [q["name"] for q in e.get("plugins") or []], flush=True); q = e.get("plugins") or [{}]
            send(s, {"type": "protocol", "version": min(e["version"], 11), "target_module_uuid": q[0].get("module_uuid")}); send(s, {"type": "resume"})
            if a.start: send(s, {"type": "minecraftCommand", "command": "scriptevent qol:lab auto", "dimension_type": "overworld"})
        elif k in ("PrintEvent", "NotificationEvent"):
            t = str(e.get("message")); g = re.search(r"\[lab\] (.*)", t)
            if g: row = {"-": "between"}.get(g[1].strip(), g[1].strip()); print("row:", row, flush=True)
            if row == "done": break
        elif k == "StatEvent2":
            for p, v in leaves(e["stats"]):
                n = "/".join(p)
                if n not in seen: seen.add(n)
                if KEEP.search(n) and isinstance(v[-1], (int, float)): rows.setdefault(row, {}).setdefault(n, []).append(v[-1])
    names = sorted({n for r in rows.values() for n in r if re.search(r"fps|render|simtick|level_tick|script_tick", n)})
    print(len(seen), "figures seen;", "client: " + ("yes" if any("client_frame" in n for n in seen) else "NO, turn on Enable Client Diagnostics in Settings > Creator"))
    for r, d in rows.items(): print(f"{r:<22}", "  ".join(f"{n.split('/')[-1].replace('avg_', '')} {statistics.median(d[n]) / (1 if 'fps' in n else 1000):.2f}" for n in names if n in d))
if __name__ == "__main__": main()
