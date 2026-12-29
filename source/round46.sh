#!/bin/bash
# thirteenth edition, second run: the stone rule now knows which way is up, so roofs, ledges and slanted walls in every photograph get their slabs, joints and dirt
cd "$(dirname "$0")"; T(){ echo "== $1 $(date +%T)"; }
pgrep -f "python3 srv.py" >/dev/null && { echo "the scene server is still running"; exit 1; }
T "carver from the side first (its coat is copied into three others)"; PROCS=1 python3 healall.py masR2 > logs/r46_first.log 2>&1 || { echo STOPPED; exit 1; }; tail -n 1 logs/r46_first.log
export SKIP="join parts far ground plants figures light street felt" PROCS=3 XPROCS=2
./mid.sh "facade facL facR facadeU1 facadeU2 facadeU3 facadeU4 facadeU5 facadeE facadeW facadeP facadePL facadePR hero heroC heroPL heroPR raftL raftR raftE raftW raftB1 raftB2 raftB3 raftK1 raftK2 raftK3 raftT1 raftT2 raftT3 raftT4 mason masonP masR masL masL2 masonU1 masonU2 masonB1 masonB2 masonB3 masonPL masonPR beam beamR beamL beamU1 beamU2 beamU3 beamB1 beamB2 beamB3 beamD1 beamD2 beamP beamPL beamPR" "facadeX beamX masonX" "crown crown2 crown3 crown4 crown5 crown6 crown7 crown8 crownU1 crownU2 crownU3 crownU4 crownB1 crownB2 crownB3 crownB4 crownD1 crownD2 crownD3 crownD4 crownP crownP1 crownP2 crownP3 crownP4 crownP5 crownP6 crownP7 aerial cityP cityP1 cityP2 cityP3 cityP4 cityP5 cityP6 cityP7 cityU1 cityU2 cityU3 cityU4 cityU5 ring0 ring1 ring2 ring3 ring4 ring5 ring6 ring7 ring8 ring9 ring10 ring11 ring12 ring13 ring14 ring15" "crownX aerialX"
T "ALL DEVELOPED"
