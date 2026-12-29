#!/bin/bash
# puts everything photographed so far into the local page (the scene server must be off):
#   ./mid.sh "names to fit" "names with a sharper sister" "crown or city names" "crown or city names with a sharper sister"      any of them may be ""
# steps can be left out:  SKIP="plants figures" ./mid.sh …   (join parts ground plants figures light street felt fit)
cd "$(dirname "$0")"; T(){ echo "== $1 $(date +%T)"; }; do_(){ [[ " $SKIP " != *" $1 "* ]]; }
pgrep -f "python3 srv.py" >/dev/null && { echo "the scene server is still running"; exit 1; }
R(){ l=$1; shift; "$@" > logs/$l.log 2>&1; r=$?; tail -1 logs/$l.log | cut -c1-200; [ $r = 0 ] || { echo "STOPPED: $l failed"; tail -5 logs/$l.log | cut -c1-300; exit 1; }; }
mkdir -p logs
do_ join && { T join; ./joinall.sh 2>&1 | grep -v "^p_\|^g" | tail -3; }
F(){ for n in "${@:3}"; do [ -e bands/$1_$n.json ] && echo $n; done | xargs -r -P 3 -I{} python3 layfix.py $1 $2 {} | grep -v already; }
do_ parts && { T "small parts"; for t in fx fy; do F $t p masonX masR masL masR2 masL2 masonU1 masonU2 masonB1 masonP hero heroC lawn raftL raftR raftE raftW raftB1 raftB2 raftB3 raftK3 beamX beamR beamU2 beamU3 beamB2 beamB3 beamD1 beamD2 beamP facadeE; F $t gd mason beam; done; F fc clean hero; F fh p beamX beamL beamP beamU1 beamU2 beamD1 beamB1 beamB2 crownX crown6 crown5; F fh gd beam; }
do_ far && { T "far hills"; R farpage python3 farpage.py; }
do_ ground && { T ground; [ -e bands/zz_ground.json ] && [ -e bands/g2_ground.json ] && mv bands/zz_ground.json keepJ/; R ground python3 groundweb2.py; [ -e bands/fl_near.json ] && R floorjoin python3 floorjoin.py; }
do_ plants && { T "plants of the bank"; [ -e web/imp/b_t7.exr ] || R impbank python3 impbank.py; R impsheet python3 impsheet.py; R bankweb python3 bankweb.py
  T "trees from either side"; R treeside python3 treeside.py LR; T "trees from the opening place"; R treehome python3 treehome.py; }
do_ figures && { T figures; R crew2web python3 crew2web.py; R plugs python3 plugs.py fresh; python3 -c "import numpy as np;print(len(np.load('web/b_crew.npz')['V']))" > keepI/plug_end.txt; R whole python3 whole.py; R crew3web python3 crew3web.py fresh plain; }
do_ light && { T light; R finelight python3 finelight.py norelief; }
do_ street && { T street; R folkweb python3 folkweb.py; }
do_ felt && { T "felt colour"; R felttint python3 felttint.py $(ls bands/g2_*.json | sed 's/.*g2_//;s/.json//' | grep -v 'X$\|ground\|lawn\|heroW\|heroC\|raftK'); R crew3web_tint python3 crew3web.py; }
# once the scaffolds are cluttered (clutter.on), the older photographs of the carver, the beam and the crown are fitted to the model without the clutter
# the people round the pond stand in the pictures of the pond and the facade as well: these are fitted with them, or they would be wiped away
FIT(){ l=$1; p=$2; f=$3; shift 3; a=(); b=(); if [ $f = 0 ] && [ -e strollers.on ]; then o=(); c=(); for n in "$@"; do [[ $n =~ ^(hero|raft|fac) ]] && c+=($n) || o+=($n); done; if [ ${#c[@]} != 0 ]; then FOLK=1 PROCS=$p R ${l}p python3 healall.py "${c[@]}"; fi; set -- "${o[@]}"; fi; for n in "$@"; do if [ -e ${CLUTTER:-clutter.on} ] && [[ $n =~ ^(mas|beam|crown) ]] && ! grep -qwx "$n" fresh.txt 2>/dev/null; then b+=($n); else a+=($n); fi; done; [ $f = 1 ] && export FOLK=1 || unset FOLK
  [ ${#a[@]} = 0 ] || PROCS=$p R $l python3 healall.py "${a[@]}"; [ ${#b[@]} = 0 ] || BARE=1 PROCS=$p R ${l}b python3 healall.py "${b[@]}"; unset FOLK; }
do_ fit && { [ -n "$1" ] && { T fit; FIT heal ${PROCS:-4} 0 $1; }
  [ -n "$3" ] && { T "fit crown and city"; FIT healf ${PROCS:-4} 1 $3; }
  [ -n "$2" ] && { T "sharp ones"; FIT healx ${XPROCS:-3} 0 $2; }
  [ -n "$4" ] && { T "sharp crown and city"; FIT healfx ${XPROCS:-3} 1 $4; }; }
python3 pondsun.py | tail -1; python3 calmmap.py | tail -1; T "trust into the upper half"; R trustup python3 trustup.py web/out; python3 addP.py | cut -c1-160; python3 sizes.py | cut -c1-160
cp web/next/app.js web/next/shaders.js web/next/sky.jpg web/out/; T "PAGE READY"
