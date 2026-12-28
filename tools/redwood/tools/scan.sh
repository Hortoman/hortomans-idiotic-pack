#!/bin/sh
# sh scan.sh <x> <z> <log>
T=$(date -u +%Y-%m-%dT%H:%M:%SZ); sleep 1; docker exec redwood-probe send-command "scriptevent rwp:scan $1 $2 96"; for i in $(seq 60); do docker logs --since $T redwood-probe 2>&1 | rg -q "RWP done" && break; sleep .5; done; sleep .5; docker logs --since $T redwood-probe > $3 2>&1
