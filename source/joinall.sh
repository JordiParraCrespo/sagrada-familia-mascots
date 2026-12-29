#!/bin/bash
# after queue2.sh: joins the strips of every photograph, keeps the first edition in keepG2/, and puts the second in place. Runs with the scene server stopped. Safe to run again.
cd "$(dirname "$0")"; mkdir -p keepG2/plates joined
pgrep -f "python3 srv.py" >/dev/null && { echo "the scene server is still running"; exit 1; }
G2=$(ls bands/g2_*.json 2>/dev/null | sed 's/.*g2_//;s/\.json//' | grep -v '^ground$'); GC=$(ls bands/gc_*.json 2>/dev/null | sed 's/.*gc_//;s/\.json//'); GD=$(ls bands/gd_*.json 2>/dev/null | sed 's/.*gd_//;s/\.json//')
j(){ # tag file-prefix place-prefix names…: joins, checks, swaps in
  tag=$1; pre=$2; shift 2; for n in "$@"; do f=${pre}_$n.exr; [ -e "keepG2/plates/.$f.done" ] && continue
    [ -e "$f" ] && [ ! -e "keepG2/plates/$f" ] && mv "$f" "keepG2/plates/$f"
    python3 joined.py $tag tmpjoin $n && [ -s tmpjoin_$n.exr ] && mv tmpjoin_$n.exr "$f" && touch "keepG2/plates/.$f.done" && mv bands/${tag}_$n.*.exr joined/ || echo "FAILED $f"; done; }
export -f j
[ -e court.on ] && for n in $G2; do for f in bands/g2_$n.*.exr; do [ -e "$f" ] && [ "$f" -nt court.on ] && { grep -qwx "$n" court.txt 2>/dev/null || echo "$n" >> court.txt; break; }; done; done # taken with the paved square behind the church
printf '%s\n' $G2 | xargs -P 3 -I{} bash -c 'j g2 p {}'
printf '%s\n' $GC | xargs -P 2 -I{} bash -c 'j gc clean {}'
printf '%s\n' $GD | xargs -P 1 -I{} bash -c 'j gd gd {}'
GS=$(ls bands/gs_*.json 2>/dev/null | sed 's/.*gs_//;s/\.json//'); printf '%s\n' $GS | xargs -r -P 1 -I{} bash -c 'j gs gs {}' # the album, with trees
echo "g2 $(echo $G2 | wc -w) gc $(echo $GC | wc -w) gd $(echo $GD | wc -w)"; df -h /tmp | tail -1
