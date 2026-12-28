#!/bin/sh
# puts the probe in the test server and starts a new world: sh serve.sh <container> <world>
set -e; H=$(cd "$(dirname "$0")/.." && pwd); C=$1; W=$2
docker cp "$H/RWP_BP" $C:/data/development_behavior_packs/; docker cp "$H/RWP_RP" $C:/data/development_resource_packs/
docker exec $C sh -c "mkdir -p /data/worlds/$W; cd /data/worlds/$W; echo '[{\"pack_id\":\"3f0d5a11-6a0e-4c39-9f0b-5d2b7c1e8a01\",\"version\":[0,1,0]}]' > world_behavior_packs.json; echo '[{\"pack_id\":\"3f0d5a14-6a0e-4c39-9f0b-5d2b7c1e8a04\",\"version\":[0,1,0]}]' > world_resource_packs.json"
