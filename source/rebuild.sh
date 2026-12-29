#!/bin/bash
# the whole scene again, with every later correction in its order
cd "$(dirname "$0")"
B(){ curl -s --max-time 3000 --data-binary @- http://127.0.0.1:8777/; }
curl -s --max-time 3000 --data-binary @all2.py http://127.0.0.1:8777/
echo "import corewin;corewin.put()" | B
echo "L=[o for o in bpy.data.objects if o.name.startswith('shaft')];n=len(L);bpy.data.batch_remove(L);print('shafts out',n)" | B
echo "import seatput;seatput.put()" | B
echo "import slab;slab.put()" | B
curl -s --max-time 600 --data-binary @hatput.py http://127.0.0.1:8777/
echo "import slingput;slingput.put()" | B
echo "import crewput;crewput.put()" | B
curl -s --max-time 600 --data-binary @crewtools.py http://127.0.0.1:8777/
echo REBUILT
