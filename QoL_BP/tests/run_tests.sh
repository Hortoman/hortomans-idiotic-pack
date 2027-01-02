#!/bin/sh
# usage (from QoL_BP): sh tests/run_tests.sh nest_test.mjs   -- runs a mock test against copies of scripts/ with a stubbed game API
# the copy is deleted at the end; KEEP=1 keeps it and prints its path (stderr: some callers read stdout)
set -e
T=$(mktemp -d)
if [ "${KEEP:-}" = 1 ]; then echo "test copy kept: $T" >&2; else trap 'rm -rf "$T"' EXIT; fi
mkdir -p "$T/node_modules/@minecraft/server" "$T/node_modules/@minecraft/server-ui"
cp -r scripts "$T/scripts"; cp tests/stub_server.js "$T/node_modules/@minecraft/server/index.js"; cp tests/stub_ui.js "$T/node_modules/@minecraft/server-ui/index.js"
echo '{"type":"module"}' > "$T/package.json"
echo '{"name":"@minecraft/server","version":"2.5.0","type":"module","main":"index.js"}' > "$T/node_modules/@minecraft/server/package.json"
echo '{"name":"@minecraft/server-ui","version":"2.0.0","type":"module","main":"index.js"}' > "$T/node_modules/@minecraft/server-ui/package.json"
cp tests/world_mock.mjs "$T/world_mock.mjs"; cp tests/boss_lab.mjs tests/cenote_land.mjs tests/floor_wood.mjs tests/sign_reader.mjs tests/ui_reader.mjs tests/light_map.mjs "$T/"; cp "tests/$1" "$T/test.mjs"
QOL_RP="$(cd .. && pwd)/QoL_RP"; QOL_BP="$(pwd)"; export QOL_RP QOL_BP
cd "$T" && node test.mjs
