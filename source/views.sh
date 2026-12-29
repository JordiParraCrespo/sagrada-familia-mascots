#!/bin/bash
# some views of the page, four at a time:  ./views.sh TAG ROOT phone|desk view…     (view@az@zoom@up)  -> web/f_TAG_….png
cd "$(dirname "$0")/web"; T=$1; R=$2; K=$3; shift 3; t0=$(date +%s); declare -a L; i=0; for v in "$@"; do L[$((i%4))]+=" $v"; i=$((i+1)); done
for j in 0 1 2 3; do [ -n "${L[$j]}" ] && { if [ $K = phone ]; then ROOT=$R TAG=$T REST=1 TOUCH=1 timeout 580 node frames.cjs 390 844 3 ${L[$j]} > ../logs/views_$T.$j.log 2>&1; else ROOT=$R TAG=$T REST=${REST:-6} timeout 580 node frames.cjs 1280 800 2 ${L[$j]} > ../logs/views_$T.$j.log 2>&1; fi || echo "lane $j stopped"; } & done; wait; grep -h "PE \|rror" ../logs/views_$T.?.log | sort | uniq -c | head -5; echo "$T: $# views in $(( $(date +%s) - t0 )) s"
