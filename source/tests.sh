#!/bin/bash
# the whole test run on web/out, in three lanes that do not depend on each other, then the two timing tests alone. Only with the scene server stopped.
cd "$(dirname "$0")/web"; pgrep -f "python3 srv.py" >/dev/null && { echo "the scene server is still running"; exit 1; }
[ -d tl ] && mv tl tl.$(date +%H%M%S); mkdir -p tl; t0=$SECONDS; L(){ n=$1; shift; "$@" > tl/$n.log 2>&1; echo "$n ended with $? after $((SECONDS-t0)) s"; }
(L home env ROOT=out TAG=n timeout 500 node frames.cjs 1280 800 2 plaza mason facade beam crown city; L compare python3 ../home.py n n plaza mason facade beam crown city; L turn timeout 400 node turn.cjs) &
(L wide timeout 500 node act.cjs 900 560; L scan python3 ../scan.py out; L steady node steady.cjs; L alive timeout 560 node alive.cjs) &
(L phone timeout 500 node act.cjs 390 844; L album timeout 400 node album.cjs) &
wait
L gpu timeout 500 node gpu.cjs; L slow timeout 400 node slow.cjs
echo "== not ok"; grep -n "BAD\|Error\|PE \|missing\|SWALLOWED" tl/*.log | cut -c1-200 | head -30; echo "== last lines"; tail -qn 1 tl/*.log | cut -c1-200; cat tl/compare.log; echo TESTS DONE $((SECONDS-t0)) s
