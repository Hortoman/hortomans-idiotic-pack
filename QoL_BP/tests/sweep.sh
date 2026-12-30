#!/bin/sh
# The same test with other chance: sh tests/sweep.sh humbaba_test.mjs 1 12       A run that crashes counts as failed: only the last line of the test proves that it got to its end
for S in $(seq "$2" "$3"); do SEED=$S sh tests/run_tests.sh "$1" > /tmp/sweep_$S.log 2>&1; if grep -q "^FAIL" /tmp/sweep_$S.log; then echo "$S: $(grep '^FAIL' /tmp/sweep_$S.log | cut -c1-160)"; elif ! grep -q "no warnings" /tmp/sweep_$S.log; then echo "$S: CRASHED $(grep -m1 Error /tmp/sweep_$S.log)"; else n=$((n+1)); fi; done; echo "clean: ${n:-0} of $(( $3 - $2 + 1 ))"
