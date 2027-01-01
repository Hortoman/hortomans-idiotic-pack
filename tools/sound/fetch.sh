#!/bin/sh
# The real things the band plays on, from GitHub into LAB (default ~/lab). About 700 MB, never into this repository. Licences: tools/sound/README.md
set -e
LAB="${LAB:-$HOME/lab}"; mkdir -p "$LAB"; cd "$LAB"; G=https://github.com
[ -d emily ] || git -c gc.auto=0 clone -q --depth 1 $G/sfzinstruments/karoryfer.emilyguitar emily
for r in big-rusty-drums pastabass; do [ -d $r ] || git -c gc.auto=0 clone -q --depth 1 --filter=blob:none --no-checkout $G/sfzinstruments/karoryfer.$r $r; done
for r in orodamaral/Speaker-Cabinets-IRs pelennor2170/NAM_models; do d=$(basename $r); [ -d $d ] || git -c gc.auto=0 clone -q --depth 1 $G/$r $d; done
S=Samples; (cd big-rusty-drums && git ls-tree -r --name-only HEAD | grep -E "^$S/(kick_24/kick/(kick|oh)/k_vl(9|1[0-9])|kick_24/kick/(kick|oh)/k_vl[678]_|snare_14/rimshot/|snare_14/center/.*_vl([4-9]|10)_|tom_(14|15|18|22)/center/(cl|oh)/.*_vl([3-9])_|crash_17/cr/|china_18/cn/|ride_22/(rd|bl)/|hihat_14/(tc|open|ho)/)" > /tmp/drums.txt && git -c gc.auto=0 checkout -q HEAD -- $(cat /tmp/drums.txt))
(cd pastabass && git -c gc.auto=0 checkout -q HEAD -- $(git ls-tree -r --name-only HEAD | grep -E '^samples/(linguine|tagliatelle|spaghetti)/' ))

[ "$1" = music ] && exit 0
# The throats of the bosses (cries.py, cast.py): acted outcries of 357 people, and animals. An hour, half a gigabyte
mkdir -p src; cd src; [ -d ESC-50 ] || git -c gc.auto=0 clone -q --depth 1 $G/karolpiczak/ESC-50
[ -d EmoGator ] || { git -c gc.auto=0 clone -q --depth 1 --filter=blob:none --no-checkout $G/fredbuhl/EmoGator; cd EmoGator; git ls-tree -r --name-only HEAD | grep -E 'data/mp3/[0-9]+-(02|03|10|11|12|15|19|24|27|30)-' > ../want.txt; git -c gc.auto=0 checkout -q HEAD --pathspec-from-file=../want.txt; }
# The mouth and the ear of words.py
cd ..; mkdir -p tts/x/libritts; cd tts; [ -f x/libritts/en-us-libritts-high.onnx ] || curl -sSL $G/rhasspy/piper/releases/download/v0.0.2/voice-en-us-libritts-high.tar.gz | tar -xz -C x/libritts
ls x | grep -q sherpa || curl -sSL $G/k2-fsa/sherpa-onnx/releases/download/asr-models/sherpa-onnx-whisper-base.en.tar.bz2 | tar -xj -C x
