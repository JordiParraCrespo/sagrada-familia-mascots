#!/bin/bash
# the page as a phone held upright shows it, twenty views in four lanes:  ./phone.sh TAG [ROOT]     -> web/f_TAG_view_az.png
cd "$(dirname "$0")/web"; T=$1; R=${2:-out}; t0=$(date +%s)
L(){ n=$1; shift; ROOT=$R TAG=$T REST=1 TOUCH=1 timeout 580 node frames.cjs 390 844 3 "$@" > ../logs/phone_$n.log 2>&1 || echo "lane $n stopped: $(tail -1 ../logs/phone_$n.log | cut -c1-200)"; }
L 1 plaza plaza@30 plaza@-30 facade facade@-45 & L 2 facade@40 mason mason@30 mason@-30 beam & L 3 beam@50 beam@-50 crown crown@90 crown@180 & L 4 crown@-90 city city@90 city@180 city@-90 & wait
grep -h "PE \|error\|Error" ../logs/phone_[1-4].log | sort | uniq -c | head; echo "PHONE $T $(ls f_${T}_*.png | wc -l) pictures in $(( $(date +%s) - t0 )) s"
