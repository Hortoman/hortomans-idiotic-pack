#!/bin/sh
# new world with the current packs: sh fresh.sh   (container redwood-probe, world w1)
C=redwood-probe; docker start $C >/dev/null 2>&1; docker exec $C sh -c 'rm -rf /data/worlds/w1 /data/development_behavior_packs/RWP_BP /data/development_resource_packs/RWP_RP; mkdir -p /data/worlds/w1'
sh "$(dirname "$0")/serve.sh" $C w1; docker kill $C >/dev/null; T=$(date -u +%Y-%m-%dT%H:%M:%SZ); docker start $C >/dev/null
for i in $(seq 40); do docker logs --since $T $C 2>&1 | rg -q "RWP ready|Server started" && break; sleep 1; done; sleep 2; docker logs --since $T $C 2>&1 | rg -i "error|warn|pack stack|RWP|experiment|seed" | rg -v -i "allow list|allowlist|=====|^.{0,40}WARN\] $"
