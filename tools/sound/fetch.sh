#!/bin/sh
# The real things the band plays on, from GitHub into LAB (default ~/lab). About 700 MB, never into this repository. Licences: tools/sound/README.md
set -e
LAB="${LAB:-$HOME/lab}"; mkdir -p "$LAB"; cd "$LAB"; G=https://github.com
[ -d emily ] || git -c gc.auto=0 clone -q --depth 1 $G/sfzinstruments/karoryfer.emilyguitar emily
for r in big-rusty-drums pastabass; do [ -d $r ] || git -c gc.auto=0 clone -q --depth 1 --filter=blob:none --no-checkout $G/sfzinstruments/karoryfer.$r $r; done
for r in orodamaral/Speaker-Cabinets-IRs pelennor2170/NAM_models; do d=$(basename $r); [ -d $d ] || git -c gc.auto=0 clone -q --depth 1 $G/$r $d; done
S=Samples; (cd big-rusty-drums && git ls-tree -r --name-only HEAD | grep -E "^$S/(kick_24/kick/(kick|oh)/k_vl(9|1[0-9])|kick_24/kick/(kick|oh)/k_vl[678]_|snare_14/rimshot/|snare_14/center/.*_vl([4-9]|10)_|tom_(14|15|18|22)/center/(cl|oh)/.*_vl([3-9])_|crash_17/cr/|china_18/cn/|ride_22/(rd|bl)/|hihat_14/(tc|open|ho)/)" > /tmp/drums.txt && git -c gc.auto=0 checkout -q HEAD -- $(cat /tmp/drums.txt))
(cd pastabass && git -c gc.auto=0 checkout -q HEAD -- $(git ls-tree -r --name-only HEAD | grep -E '^samples/(linguine|tagliatelle|spaghetti)/' ))
