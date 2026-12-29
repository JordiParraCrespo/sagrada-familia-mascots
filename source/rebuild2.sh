#!/bin/bash
# the whole scene of the second edition
cd "$(dirname "$0")"
B(){ curl -s --max-time 3000 --data-binary @- http://127.0.0.1:8777/; }
./rebuild.sh
echo "import raftput;raftput.put()" | B
curl -s --max-time 600 --data-binary @crewtools.py http://127.0.0.1:8777/
echo "import islandput;islandput.put()" | B
echo "import figput;figput.put()" | B
echo "import landput,neckfix;landput.put();neckfix.put()" | B
echo "exec(open('./hills3.py').read())" | B
[ -e hills.on ] && echo "exec(open('./hills4put.py').read())" | B
[ -e slope.on ] && echo "import hillsideput;hillsideput.put()" | B
echo "import hamfix;hamfix.put()" | B
echo "import crew2put;crew2put.waders();crew2put.put();crew2put.rope();crew2put.trees()" | B
echo "import gen3;gen3.put()" | B
echo "import crew3put;crew3put.put()" | B
echo "import squareput;squareput.put()" | B
echo "import lionbase;lionbase.put()" | B
echo "import bankput;bankput.put()" | B
echo "import ropeend;ropeend.put()" | B
echo "import blockput;blockput.put()" | B
echo "import blockput,ashlar,raftmore;ashlar.put();raftmore.put()" | B
[ -e go_glass ] && echo "import glassfix,joint;glassfix.put();joint.put()" | B
[ -e cars.on ] && echo "import cars4put;cars4put.put()" | B
[ -e go_crown ] && echo "import folk;folk.put()" | B
[ -e flow.on ] && echo "import flow;flow.clear()" | B
[ -e clutter.on ] && echo "import clutter;clutter.put()" | B
[ -e roof.on ] && echo "import rooflife;rooflife.put()" | B
[ -e yard.on ] && echo "import cabinend;cabinend.put()" | B
[ -e face.on ] && echo "import facelife;facelife.put()" | B
[ -e turn.on ] && echo "import turned;turned.put()" | B
[ -e fewer.on ] && echo "import fewer;fewer.put()" | B
[ -e cross.on ] && echo "import crossnew;crossnew.put()" | B
[ -e five.on ] && echo "import gen5;gen5.put()" | B
[ -e seams.on ] && echo "import seams;seams.put()" | B
[ -e nets.on ] && echo "import nets6;nets6.put()" | B
[ -e slump.on ] && echo "import slump;slump.put()" | B
[ -e fur.on ] && echo "import farfelt,furmat;farfelt.put();furmat.best()" | B
[ -e lime.on ] && echo "import limeput;limeput.put()" | B
curl -s --data-binary @purge.py http://127.0.0.1:8777/
curl -s --data-binary @slim.py http://127.0.0.1:8777/
curl -s --max-time 1500 --data-binary @txput.py http://127.0.0.1:8777/
curl -s --data-binary @imfree.py http://127.0.0.1:8777/
echo ALLDONE
