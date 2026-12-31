#!/bin/bash
# NEEDS DOCKER (image itzg/minecraft-bedrock-server, which downloads the official server and accepts its licence in your name) and python3.
# usage: bash tools/check/server.sh <pack.mcaddon> [log file]     the finished pack on the official server, 2 to 3 minutes
# Summons every creature the pack marks is_summonable, all at one spot, and prints: summoned of asked, lines with ERROR or WARN, memory and processor at once and 35 s later.
# It draws nothing and nobody plays. Without Docker: "The official server runs here" in .synaptic/knowledge/building/bedrock-traps.md.
# Its world (about 0.9 GB) lies in a temporary folder and goes at the end; KEEP=1 keeps it and prints where. COMMANDS=file runs those lines, one command each, after the summons.
set -e
command -v docker >/dev/null || { echo "this check needs Docker, and there is none here: see the head of this file"; exit 2; }
[ -f "$1" ] || { echo "usage: bash tools/check/server.sh <pack.mcaddon> [log file]"; exit 2; }
unzip -tq "$1" >/dev/null || { echo "not a good package: $1"; exit 1; }
D=$(mktemp -d); L=${2:-${TMPDIR:-/tmp}/pack-server.log}; N="pack-check-$$"
clean() { docker rm -f "$N" >/dev/null 2>&1 || true; if [ "${KEEP:-}" = 1 ]; then echo "world kept: $D" >&2; else rm -rf "$D" || true; fi; }
trap clean EXIT
mkdir -p "$D/x" "$D/data/worlds/w" "$D/data/behavior_packs" "$D/data/resource_packs"; unzip -q "$1" -d "$D/x"
python3 - "$D" <<'Y'
import glob, json, os, re, shutil, sys
d = sys.argv[1]
for m in glob.glob(d + "/x/*/manifest.json"):
    j = json.load(open(m)); kind = "resource" if "resources" in [x["type"] for x in j["modules"]] else "behavior"; folder = os.path.dirname(m)
    shutil.copytree(folder, f"{d}/data/{kind}_packs/{os.path.basename(folder)}")
    json.dump([{"pack_id": j["header"]["uuid"], "version": j["header"]["version"]}], open(f"{d}/data/worlds/w/world_{kind}_packs.json", "w"))
names = [e["identifier"] for f in glob.glob(d + "/x/*/entities/**/*.json", recursive=True) for e in [json.loads(re.sub(r"^\s*//.*$", "", open(f, encoding="utf-8").read(), flags=re.M)).get("minecraft:entity", {}).get("description", {})] if e.get("is_summonable")]
open(d + "/commands.txt", "w").write("".join(f"summon {n} 0 120 0\n" for n in sorted(names)))
Y
want=$(grep -c '^summon' "$D/commands.txt" || true); [ "$want" -gt 0 ] || { echo "no creature to summon in $1"; exit 1; }
if [ -n "${COMMANDS:-}" ]; then cat "$COMMANDS" >> "$D/commands.txt"; fi
docker run -d -i --name "$N" --memory 3g --cpus 3 -e EULA=TRUE -e LEVEL_NAME=w -e ALLOW_CHEATS=true -e LEVEL_SEED=20261230 -e ONLINE_MODE=false -e ALLOW_LIST=false -e CONTENT_LOG_FILE_ENABLED=true -e CONTENT_LOG_CONSOLE_OUTPUT_ENABLED=true -e EMIT_SERVER_TELEMETRY=false -v "$D/data:/data" itzg/minecraft-bedrock-server >/dev/null
say() { docker exec "$N" send-command "$1" >/dev/null; }
up=0; for _ in $(seq 180); do if docker logs "$N" 2>&1 | grep -q "Server started"; then up=1; break; fi; sleep 1; done
[ $up = 1 ] || { docker logs "$N" > "$L" 2>&1; echo "the server did not start in 3 minutes: read the log"; tail -5 "$L"; exit 1; }
say "tickingarea add circle 0 100 0 2 t"
# the land must be there: a block that can be placed proves it
land=0; for _ in $(seq 30); do say "setblock 0 151 0 stone"; sleep 1; if docker logs "$N" 2>&1 | tail -3 | grep -q "Block placed"; then land=1; break; fi; done
[ $land = 1 ] || echo "no land at 0 0 after 30 seconds: the counts below mean little"
docker cp -q "$D/commands.txt" "$N:/tmp/c.txt"
docker exec "$N" bash -c 'while IFS= read -r l; do send-command "$l"; sleep 0.06; done < /tmp/c.txt' >/dev/null
for _ in $(seq 15); do docker logs "$N" > "$L" 2>&1; [ "$(grep -c 'Object successfully summoned' "$L")" -ge "$want" ] && break; sleep 1; done
use() { docker stats --no-stream --format '{{.MemUsage}} {{.CPUPerc}}' "$N"; }
a=$(use); sleep "${WAIT:-35}"; b=$(use); docker logs "$N" > "$L" 2>&1
got=$(grep -c 'Object successfully summoned' "$L" || true); lines=$(grep -cE 'ERROR|WARN' "$L" || true)
echo "summoned $got of $want; ERROR or WARN lines: $lines; at once $a; later $b; log: $L"
grep -E 'ERROR|WARN' "$L" | sed -E 's/^.*(ERROR|WARN)\]/\1/' | sort | uniq -c | sort -rn | head -20 || true
[ "$got" -ge "$want" ] && [ "$land" = 1 ]
