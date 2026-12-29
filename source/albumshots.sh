#!/bin/bash
# frames of the page at rest for the folder and for my own look: ./albumshots.sh TAG [ROOT] -> web/f_TAG_*.png, look2/TAG_*.jpg
cd "$(dirname "$0")/web"; T=$1; R=${2:-out}; t0=$SECONDS
L=("plaza plaza@38 plaza@-38 city@-30@0.7@90" "mason mason@34 mason@-34 city@-96@0.9@-30" "beam@50 beam@-50 facade@-50 city@180" "crown@180 crown@90 crown@-90 city@-90")
for i in 0 1 2 3; do (REST=${N:-12} ROOT=$R TAG=$T timeout 1500 node frames.cjs 1280 800 2 ${L[$i]} > ../logs/$T.$i.log 2>&1; echo "lane $i $((SECONDS-t0)) s"; tail -1 ../logs/$T.$i.log | cut -c1-200) & done; wait
REST=1 TOUCH=1 ROOT=$R TAG=${T}p timeout 500 node frames.cjs 390 844 3 plaza mason@30 crown > ../logs/${T}p.log 2>&1; echo "phone $((SECONDS-t0)) s"
cd ..; python3 - "$T" <<'P'
import glob,os,sys
from PIL import Image
D='./'
for f in glob.glob(D+'web/f_%s_*.png'%sys.argv[1])+glob.glob(D+'web/f_%sp_*.png'%sys.argv[1]):Image.open(f).convert('RGB').save(D+'look2/'+os.path.basename(f)[2:-4]+'.jpg',quality=94)
P
echo SHOTSDONE
