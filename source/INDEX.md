# What each script does

Made from the first line of every script.

## Building the scene

| Script | What it does |
|---|---|
| [`all2.py`](all2.py) | the whole scene in its first form, built inside the running scene server |
| [`ashlar.py`](ashlar.py) | sawn building blocks with knocked edges instead of clean boxes: the three on the raft and the one that carriers bear (python3 ashlar.py: shape only) |
| [`assets.py`](assets.py) | loads scanned (CC0) models as single instanceable meshes |
| [`bank.py`](bank.py) | the near bank of the pond as nature leaves it: a ragged edge of lawn with a lip of earth, places where the bank is trodden down to wet mud and pebbles, mossy stones at … |
| [`bankput.py`](bankput.py) | the natural near bank in the renderer's scene (bank.py says where everything is) |
| [`beltnew.py`](beltnew.py) | a work belt that looks buckled: a broad strap lying on the plush, its free end drawn through the frame, held by the pin and a loop |
| [`blockput.py`](blockput.py) | the block under the lion as it comes from the quarry: split along a row of drill holes in front, sawn on the other sides, knocked edges, a painted number |
| [`cabinend.py`](cabinend.py) | the end walls of the site cabins that face the square: ribbed sheet with rain streaks, a window with its shutter half down, the air conditioner with its pipe, a downpipe |
| [`cars3.py`](cars3.py) | single cars from the city's own builder, as things to be set down many times |
| [`cars4.py`](cars4.py) | cars of today for the streets: small hatchback, bigger hatchback, estate, saloon, two SUVs, a small and a larger van, and the black and yellow taxi |
| [`cars4put.py`](cars4put.py) | in the scene: the parked and passing cars of the near blocks become the cars of cars4.py (each shape once, set down many times) |
| [`church2.py`](church2.py) | the basilica (metres, z up, crossing at the origin, Nativity facade towards -y) |
| [`city2.py`](city2.py) | Eixample blocks: real openings, balconies, shops, roof terraces, cars |
| [`clawd.py`](clawd.py) | the mascot: a physical, human-sized creature (unit = one "pixel" of the mascot |
| [`clutter.py`](clutter.py) | what a real scaffold collects: a rubble chute into its container, a hoist, tarpaulins and jackets over the rails, bricks, bags, buckets, mortar tubs, boards, rope … |
| [`cores.py`](cores.py) | the inner cores of nave and apse, set back behind the glass, and slim shafts that close the open joints at the corners of the apse |
| [`corewin.py`](corewin.py) | sets the cores back in the renderer's scene, adds the shafts, and renders the windows of the photographs where this shows |
| [`court.py`](court.py) | the ground behind the church, bare until now: pavements along the streets, the hoarding round the site, Gaudí's little school with its wavy roof, the foot of the second … |
| [`crew.py`](crew.py) | places the mascots (felt body + fur) and every scanned plant, rock and prop |
| [`crew2put.py`](crew2put.py) | the second edition of the mascots in the renderer's scene: run after everything else that touches the crew |
| [`crew3put.py`](crew3put.py) | the third edition of the mascots in the renderer's scene, and what the outside review asked for: window frames and curtains, a sign on the crane that says something |
| [`crew3seat.py`](crew3seat.py) | where the snacks sit on the paws, in the body's own units: turn about the thing's own upright axis, then a step |
| [`crewput.py`](crewput.py) | the same moves in the renderer's scene |
| [`crewtools.py`](crewtools.py) | gives every tool to the paw that really holds it, then moves the crew to its places |
| [`crossnew.py`](crossnew.py) | the great cross, clad anew. Each arm ends in a square and turns into an octagon on its way to the core (the double twist of Gaudí's columns); the core is what six … |
| [`dangle.py`](dangle.py) | the lunch party on the beam lets its legs hang over the edge, every leg its own way (they used to stick out to the front, 68 degrees up, and looked like balls sewn to … |
| [`dust.py`](dust.py) | stone dust where a carver works |
| [`facelife.py`](facelife.py) | what people hang on their house fronts: shop names, painted shutters, front doors, machines for cool air, washing, plants, blinds over the rail, cables, downpipes … |
| [`farfelt.py`](farfelt.py) | mascots too far away for modelled fur: their bare felt takes on what the fur looks like from afar: deeper in colour, mottled, without the pale sheen |
| [`fewer.py`](fewer.py) | fewer workers on the scaffolds: idle ones and one-to-a-bay ones go home, the rest stand in twos and threes round their work |
| [`figput.py`](figput.py) | the re-sculpted figures, their brackets and canopies in the scene |
| [`flow.py`](flow.py) | moving traffic: which streets have it, and what may not stand on them |
| [`folk.py`](folk.py) | people on the pavements, scooters at the corners, traffic in the streets, within half a kilometre of the church |
| [`furmat.py`](furmat.py) | the fibres of the plush: polyester threads let light through and shine a little along their length |
| [`gen3.py`](gen3.py) | third round of corrections to the scene: glazed courses that run round the arms of the cross, nets that hang in folds, a forged chisel, plans held in front of the face |
| [`gen5.py`](gen5.py) | fifth round of corrections, after the second outside review: helmets with crisp ribs, a hard brim and stickers |
| [`geo2.py`](geo2.py) | geometry buffers: positions, triangles, per-corner UVs in metres, per-vertex tint |
| [`glassfix.py`](glassfix.py) | church windows of small leaded panes, each at its own slight angle, instead of one wavy sheet that mirrors the sky like crumpled foil |
| [`hamfix.py`](hamfix.py) | the hammer on the ground beside the mason lies on the gravel, not with its handle in the earth |
| [`hatput.py`](hatput.py) | gives the helmets in the scene their new shape |
| [`hills3.py`](hills3.py) | the far hills as in farhills.py, in the renderer's scene (can be run again) |
| [`hills4put.py`](hills4put.py) | the hills with their ravines (hills4.py) in the renderer's scene, in place of the coarse ones |
| [`hillsideput.py`](hillsideput.py) | the houses on the slope behind the city (hillside.py) in the renderer's scene, and the hills' own surface without the painted squares: ground of streets and gardens … |
| [`hook.py`](hook.py) | the crane's hook block: two cheek plates with warning stripes, two sheaves in line with the ropes, a swivel, a forged hook with its safety latch |
| [`hookput.py`](hookput.py) | exchanges the hook blocks in the renderer's scene |
| [`imfree.py`](imfree.py) | frees the copies of pictures that the scene has as tile files anyway |
| [`islandput.py`](islandput.py) | loose drops of carved rock go (their corners are drawn together inside the rock) |
| [`joint.py`](joint.py) | the bolted joint between the shaft of the great cross and its last piece, which hangs from the crane: flanges, stiffeners, studs and guide pins, instead of four plain … |
| [`landmat.py`](landmat.py) | surfaces of the far landmarks |
| [`landput.py`](landput.py) | the far landmarks, the hill by the sea, the plain and the harbour in the renderer's scene (can be run again) |
| [`late.py`](late.py) | changes that came after the scene was built: done once, right before the next photograph (plate2 calls this each time it is read again) |
| [`lawnput.py`](lawnput.py) | the real lawn in the renderer's scene: the near bank exactly as in the home photographs, and more of it on the ground beyond, where only thin tufts stood |
| [`limeput.py`](limeput.py) | the wader with the white helmet (146) gets a lime vest in the scene too (limevest.py does it for the photographs taken before) |
| [`lionbase.py`](lionbase.py) | the piece of rough stone that a carver leaves standing under and behind an unfinished head, so that it does not balance on its beard: split faces with the marks of a … |
| [`lionfur.py`](lionfur.py) | the lower mane of the lion as a toothed chisel leaves it: grooves that run down the locks in short strokes, each a little different, instead of an even weave |
| [`mats.py`](mats.py) | materials built from scanned (CC0) surfaces |
| [`neckfix.py`](neckfix.py) | the core under the great cross ends 30 cm lower, so that its corners no longer come through the tiles |
| [`necks.py`](necks.py) | the eight necks as objects of their own, and small windows around them for photographs that exist already |
| [`nets6.py`](nets6.py) | debris nets as they hang on real scaffolds: laced to the tubes at every lift, the wind bellies the cloth between the laces (a skin held in points, solved, not drawn) … |
| [`newcrew.py`](newcrew.py) | puts the second edition of the mascot's parts in place of the first |
| [`pdefs.py`](pdefs.py) | every projected photograph: camera, size, samples |
| [`phget.py`](phget.py) | downloads the CC0 surfaces, plants, props and the sky from Poly Haven into the current folder (files/, tex/, mod/, hdr/) |
| [`plate2.py`](plate2.py) | photographs in overlapping bands, so that film and denoiser stay small |
| [`plush2.py`](plush2.py) | the mascot, second edition: tufted plush, sewn panels, a vest that hangs like cloth, a helmet that rests on the pile (units: 1 = 1/8 of its width) |
| [`props.py`](props.py) | things the crew hold; built in metres (a bit larger than life so that they suit big paws) |
| [`purge.py`](purge.py) | throws unused meshes, fur, materials and pictures out of memory |
| [`raftfix.py`](raftfix.py) | the raft put right: its boards lie over the whole length of the logs, the upper stone is as long as the one standing on it needs, and the tow rope is made fast to a post |
| [`raftmore.py`](raftmore.py) | what the raft and its crew still lacked when seen from close by: boots that are boots, with the pile left out inside them, and sawn log ends that show the wood |
| [`raftput.py`](raftput.py) | the same in the renderer's scene |
| [`rail.py`](rail.py) | the safety rail along the arms of the great cross: posts on foot plates bolted to the bevelled edge, two ropes with clamps, and a pair across the end of three arms |
| [`rays.py`](rays.py) | pinhole cameras identical to the Blender ones, and embree depth maps |
| [`rebuild.sh`](rebuild.sh) | the whole scene again, with every later correction in its order |
| [`rebuild2.sh`](rebuild2.sh) | the whole scene of the second edition |
| [`rooflife.py`](rooflife.py) | life on the flat roofs of the nearer city blocks: washing lines, tables under parasols, planters, sun beds, dishes, aerials, tanks, machines |
| [`ropeend.py`](ropeend.py) | the loose end of the tow rope hangs from the last paw into the pond instead of standing in the air |
| [`scene2.py`](scene2.py) | assembles the scene from the geometry files and keeps everything loaded between photographs |
| [`sdf.py`](sdf.py) | signed-distance sculpting: numba stamps into a voxel field, meshed with marching cubes |
| [`seams.py`](seams.py) | the panels of the plush are sewn together: a seam round the front panel and one round the back, where the edges are roundest |
| [`seat.py`](seat.py) | new footing for the five mascots on the great cross |
| [`seatput.py`](seatput.py) | sets the crew on the great cross down on its tiles, with the new rail, in the renderer's scene |
| [`site2.py`](site2.py) | building site, cranes, park and the crew, all at human scale (mascots are 1.8 m wide) |
| [`slab.py`](slab.py) | the slab that closes the lantern under the great cross: slightly fallen to the rim, in eight cut pieces |
| [`slim.py`](slim.py) | keeps the dirt on the stone in 8 bits instead of floats, to save memory |
| [`sling.py`](sling.py) | crane B's load as a rigger would hang it: the hook ten metres higher, so that the slings rise at 60 degrees and pass outside the crew |
| [`slingput.py`](slingput.py) | hangs the beam from the higher hook in the renderer's scene |
| [`slump.py`](slump.py) | stuffed bodies slump: each leans a little to a neighbour or to its load, forward or back, while its seat or its feet stay where they are (a shear, not a turn) |
| [`soft.py`](soft.py) | the third edition of the mascot's shape: stuffed instead of carved |
| [`square.py`](square.py) | the square behind the church (Plaça de la Sagrada Família), what stands on it: hedges, benches, a fountain, a playground, a kiosk, a café's parasols, the way down to the … |
| [`squareput.py`](squareput.py) | the square behind the church in the renderer's scene: the green box goes, square.py's pieces come |
| [`srv.py`](srv.py) | persistent Blender: POST python source, get stdout back |
| [`srvstart.sh`](srvstart.sh) | starts the scene server and waits until it answers (right after a restart of the machine that takes a while) |
| [`startscene.sh`](startscene.sh) | the scene server from nothing, ready for pictures |
| [`supports.py`](supports.py) | numbers shared by all steps: the towers, the level their scaffolds stand on, and which triangles were the old braces |
| [`supwin.py`](supwin.py) | exchanges the hanging braces for real supports in the renderer's scene, and renders the windows where they show |
| [`turf.py`](turf.py) | a real lawn for the near bank: small patches of single grass blades, clover, daisies and fallen leaves, overlapped so no grid shows |
| [`turned.py`](turned.py) | workers who face the wall they are building: turn.json says who, and by how much (radians) |
| [`txput.py`](txput.py) | turns the textures of the scene into tile files that are loaded piece by piece |
| [`views.py`](views.py) | the photographs: camera, light and format of every shot |
| [`views2.py`](views2.py) | colour + depth renders for the live page and the stills (cameras in pdefs.py) |
| [`wallwin.py`](wallwin.py) | exchanges the wall bays in the renderer's scene, and renders the parts of the photographs where they show |
| [`yard.py`](yard.py) | what stands about in the stone yard in front of the church: lorry with its crane, concrete mixer, telehandler, containers, silo, bays of sand and gravel, skips, bulk … |

## Taking and developing the photographs, and making the data of the page

| Script | What it does |
|---|---|
| [`addP.py`](addP.py) | adds the newer photographs to the page's list, and leaves everything else in it as it is: the upright ones for screens held upright, and two for the sides of the pond … |
| [`album.py`](album.py) | pictures of the page from its test frames: python3 album.py TAG (home views taken at 1280x800 ratio 2, others at 2560x1600 |
| [`asis.py`](asis.py) | a photograph taken before its size in the list was raised is used at the size it has |
| [`ask_trees.py`](ask_trees.py) | asks the scene server where trees, lamps, shrubs and people stand near the plaza |
| [`asknets.py`](asknets.py) | asks the scene server for the faces of the old debris nets, for nets6.py |
| [`asknets2.py`](asknets2.py) | measures how far tubes and planks reach out from each scaffold panel, for nets6.py |
| [`bankweb.py`](bankweb.py) | the natural bank of the pond (bank.py) for the page |
| [`barlight.py`](barlight.py) | daylight along the thin bars, measured between their ends (which lie inside other bars), against the whole model |
| [`bracket.py`](bracket.py) | carved foliage brackets under the figures of the front, and little crocketed canopies over some |
| [`calmmap.py`](calmmap.py) | where the pond lies still: along the bank and between the lily pads |
| [`cars4at.py`](cars4at.py) | where the parked and passing cars of the near blocks stand: runs the city's builder without making any surface -\> cars4at.pkl {variant:[(kind,colour,x,y,angle)]} |
| [`cast.py`](cast.py) | the basilica's shadow on the city: for every place, up to which height it lies in shade |
| [`chipweb.py`](chipweb.py) | the larger splinters of stone around the carver as real shapes for the page (web/chips.npz): from chips\_raw.npz (q23.py) |
| [`city2.before_yards.py`](city2.before_yards.py) | Eixample blocks: real openings, balconies, shops, roof terraces, cars |
| [`cityold.py`](cityold.py) | the city as before, written elsewhere, to compare with the file in use |
| [`cladding.py`](cladding.py) | the white glazed panels of the cross on a building site: fired one by one, so no two are quite the same white |
| [`closelay.py`](closelay.py) | the toys taken again close up (closeup.py), laid into a photograph on the fly: into the one they were taken for, and into every other one from the same place, whatever … |
| [`closeup.py`](closeup.py) | the toys of a photograph taken again at k times its size (same camera, only the parts of the picture where they are), so that their coat is made of threads and tufts and … |
| [`clouds.py`](clouds.py) | clouds with the sun behind the viewer are the brightest thing in the sky: lifts what is cloud, away from the sun, and keeps the blue, the horizon and the shaded bases |
| [`coattile.py`](coattile.py) | weaves a piece of coat, 1024 pixels wide and without an end, out of the carver's own fur (photograph masonX, between and below its eyes): patches are chosen so that they … |
| [`crew2make.py`](crew2make.py) | the new shapes of the mascot, kept in one file for the renderer and for the page |
| [`crew2web.py`](crew2web.py) | the second edition of the mascots in the page's light model: vests that hang, helmets on the pile, food on the paws, waders on the pond's floor |
| [`crew3make.py`](crew3make.py) | third edition of the mascots: stuffed shapes (soft.py) and a longer, clumpier pile that still reads as plush from twenty metres |
| [`crew3web.py`](crew3web.py) | the third edition of the mascots in the page's light model: stuffed bodies, rounder limbs, vests, belts, eyes and boots that follow |
| [`drape.py`](drape.py) | hanging cloth on a body: position-based grid cloth against a signed-distance field, then turned to stone |
| [`evensky.py`](evensky.py) | where the two cloud photographs of the page's sky meet, their clear blue is made alike first |
| [`exact.py`](exact.py) | every corner of the page's models matched to its exact original |
| [`fans.py`](fans.py) | the fans of the air conditioners: in the photographs each is a black disc on a white box, like a doll's eye |
| [`farpage.py`](farpage.py) | the far landmarks, the hill by the sea and the plain in the page's model, the same shapes that the photographs were taken of (starts from the saved copies, so it can be … |
| [`felt.py`](felt.py) | the plush as it was photographed |
| [`felttint.py`](felttint.py) | how the photographs show the new pile, against the page's own light on it: one factor per corner, smooth over each mascot |
| [`fig3.py`](fig3.py) | stone figures: a posed body, real hanging cloth (tunic, belt, sleeves, cloak or mantle, veil), carved head and hands, a rough base |
| [`figset.py`](figset.py) | which of the 28 figures stands where, and the brackets and canopies that belong to them -\> figset.npz |
| [`finelight.py`](finelight.py) | the page's stone, finished: small reliefs measured in the photographs go in, and large plain faces get light of their own at finer steps, so that none is one flat grey |
| [`finesky.py`](finesky.py) | the clouds at the full resolution of the two cloud photographs (16384 px round, 45.5 px to a degree |
| [`finish46.sh`](finish46.sh) | after the development: the same views as last time, first the ones that changed the most, then phones; ./finish45.sh |
| [`floorbox.py`](floorbox.py) | where the sharp picture of the ground at the feet of the carver lies |
| [`floorjoin.py`](floorjoin.py) | puts the sharp picture of the ground at the mason's feet (floornear.py) into the sheet of the building site, between the square picture and the two samples of gravel |
| [`floornear.py`](floornear.py) | the ground at the mason's feet from straight above, 3 mm a pixel, without what stands on it but with its shadows: floornear.shot() -\> bands/fl\_near.\*.exr |
| [`folkweb.py`](folkweb.py) | street life for the page (web/out/folk.json) and for the fitting step (web/b\_folk.npz) |
| [`footlight.py`](footlight.py) | light and obstacles for people on foot: the ground from straight above, seen from 2.35 m, so that no tree or awning is in the way: how much light falls on it (without … |
| [`furout.py`](furout.py) | takes the strands of the fur out of the scene, for seams.py |
| [`gait.py`](gait.py) | how people walk: where the ankle is (metres in front of the hip, metres above the ground) and how the foot tilts, over one full cycle that begins as the heel touches down |
| [`gapweb.py`](gapweb.py) | asphalt under the cut corners of the square behind the church, where the old street stopped short of the new ground |
| [`grade2.py`](grade2.py) | finishing of the stills: exposure, Blender's own tone curve, gentle lens and film character |
| [`groundshot.py`](groundshot.py) | the ground round the basilica from straight above, without trees, houses, scaffolding and mascots, but with their shadows |
| [`groundweb2.py`](groundweb2.py) | the ground photographed from straight above (groundshot.py, strips bands/g2\_ground.\*) → web/out/ground.webp: colour = (light without haze/.32)^(1/2.2), alpha = how far … |
| [`hatweb.py`](hatweb.py) | the new helmet (gen5.hat) for the page's mascots that are seen from near: thinned to a given number of faces, soft across its curves, sharp at its edges |
| [`heal.py`](heal.py) | turns a render into a projectable photograph: masks what the light geometry does not contain and repairs small gaps from the same surface |
| [`healall.py`](healall.py) | fits all photographs to the light shape, four at a time: python3 healall.py [names] |
| [`hills4.py`](hills4.py) | the wooded hills behind the city with ravines and spurs: the large shapes stay where they are (photographs already taken show them), the mesh becomes five times finer |
| [`hillside.py`](hillside.py) | the houses where the city climbs the wooded hills behind it: rows of flats along streets that follow the foot of the slope, thinning into villas with gardens, in place … |
| [`hillthin.py`](hillthin.py) | the hills with their ravines in fewer faces: the thinning works in kilometres, otherwise its error limits are never reached at this size |
| [`hoardart.py`](hoardart.py) | what is pasted, printed and sprayed on the white boards round the site: 40 pixels a metre, seen from the street (x grows to the right) |
| [`impbank.py`](impbank.py) | sedge and iris of the pond's bank from eight sides at two heights, for the page's sheet of plants (transparent background): web/imp/b\_s0-7.exr, b\_t0-7.exr … |
| [`impsheet.py`](impsheet.py) | puts the plants of impbank.py together into one sheet for the page |
| [`joinall.sh`](joinall.sh) | after queue2.sh: joins the strips of every photograph, keeps the first edition in keepG2/, and puts the second in place |
| [`joined.py`](joined.py) | the bands of a photograph joined into one, blended where they overlap: python3 joined.py tag out name … → out\_name.exr |
| [`land.py`](land.py) | what stands on Barcelona's horizon, at its true place and size: x points inland (north-west), y down the coast (south-west), origin at the basilica |
| [`lattice.py`](lattice.py) | the page's models cut into pieces again so that neighbouring pieces agree exactly on every corner they share: each piece has a grid of its own, but every grid is a power … |
| [`layfix.py`](layfix.py) | small parts taken again (plate2.plate with a box), laid with soft edges into a joined photograph: python3 layfix.py tag prefix NAME ... (prefix p or gd) |
| [`lightmix.py`](lightmix.py) | of what is the light in the shade made up, where people walk? least squares: light = a \* open sky + b \* full sun |
| [`limevest.py`](limevest.py) | the wader with the white helmet (crew 146) wears a lime vest like the others: orange cloth on orange plush cannot be told from the plush |
| [`lionlay.py`](lionlay.py) | the lower lion, taken again with other tool marks (liontake.py): only its own stone changes in the photograph, not the paw, the chisel or the ground around it |
| [`liontake.py`](liontake.py) | run inside the scene server: the lower lion and its plinth once more in every photograph of the carver, with the grooves of lionfur.py |
| [`litmap.py`](litmap.py) | how bright the streets are from straight above -\> lit.npy (half a metre to a pixel, 1024 m, row 0 in the north … as y grows): 1 in the sun, 0 in the shade |
| [`lut.py`](lut.py) | samples Blender's own view transform into a dense table, so every image and the page share one tone curve |
| [`matout.py`](matout.py) | writes down where every part of every mascot stands in the scene |
| [`mended.py`](mended.py) | two small repairs on the photographs of the mascots: creases(picture, faces, distances, camera, first crew face): thin cloth lets light through, so the narrow folds of a … |
| [`mid.sh`](mid.sh) | puts everything photographed so far into the local page (the scene server must be off): |
| [`mkup.py`](mkup.py) | makes web/up, the folder that goes online, out of web/out: the photographs get new names (u- instead of p-), so that the page online keeps its old ones until its code … |
| [`nativ.py`](nativ.py) | Nativity facade: carved volume (portals, archivolts, ledges, icicles) + figure placements |
| [`newsky.py`](newsky.py) | the page's sky: crisp fair-weather clouds away from the sun, the present sky round the sun and along the horizon |
| [`oldbars.py`](oldbars.py) | the ribs, posts and ropes of the great cross as it was before, out of the page's list of thin bars |
| [`pagegeo.py`](pagegeo.py) | the very faces that the page draws, from its own files: V, T, tone per corner, file and piece of each face |
| [`parkmask.py`](parkmask.py) | what feet, shade and summer have done to the lawn and the path round the pond, seen from above: a picture (.1 m a pixel) that the materials 'soil' and 'dirt' read red … |
| [`patina.py`](patina.py) | what a hundred winters do to stone and paint: soot where the rain does not reach, washed streaks, blocks of slightly different stone, faded and rusting crane paint |
| [`people5.py`](people5.py) | present-day visitors, sculpted: a posed body in trousers, shorts, skirts, shirts, jackets and coats with folds at the joints |
| [`plugs.py`](plugs.py) | the top of each head, raised into the helmet: closes the slit below the brim in the page's model |
| [`pondsun.py`](pondsun.py) | sunlight on the plants round the pond as its photographs show it: there the houses behind the viewer and the trees at the southern edge cast no shadow (plate2.py) |
| [`posters.py`](posters.py) | what hangs on the hoarding goes on last: where people stood in front of it when a photograph was taken, the plain white boards are mended first, and the posters are laid … |
| [`q23.py`](q23.py) | the splinters of stone around the carver, for the page |
| [`qem.py`](qem.py) | thins a mesh edge by edge, always the one that changes the shape least (quadric error) |
| [`raysee.py`](raysee.py) | quick look at any mesh by casting rays, so that no face is missed: see(V,T,file,eye,to,…) ; N: a direction for every corner (soft shading), col: a colour for every corner |
| [`reach1.py`](reach1.py) | tries arm positions until the tip of the chisel touches the stone |
| [`regeo.sh`](regeo.sh) | rebuilds the page's geometry and its untinted base copy |
| [`relief.py`](relief.py) | small pieces that the photographs show and the page's model lacks, rebuilt from the photographs' own depth: python3 relief.py prefix name … → web/relief.pkl Each … |
| [`relief2page.py`](relief2page.py) | the pieces from relief.py into the page's stone2.json and into web/b\_stone.npz |
| [`rig.py`](rig.py) | boards, crane mast and sheets of the building site, worked over in the photographs at the place where each of them is: boards get their grain along their length, knots … |
| [`round46.sh`](round46.sh) | thirteenth edition, second run: the stone rule now knows which way is up, so roofs, ledges and slanted walls in every photograph get their slabs, joints and dirt |
| [`rows.py`](rows.py) | where the strips of a photograph belong, by the renderer's own rounding (borders are 32-bit numbers, cut down to whole rows and columns) |
| [`runner.py`](runner.py) | the protective strip on the great cross ends on top of the arm: its last piece used to hang stiffly over the rim, like a torn flap |
| [`seat1.py`](seat1.py) | measures how far every foot on the great cross is above its tile |
| [`shade.py`](shade.py) | trial of the development step that opens the shade (edge-aware): python3 shade.py TAG view [strength] [out.jpg] |
| [`shapesee.py`](shapesee.py) | quick look at a mesh: python3 shapesee.py (used from other scripts: see(V,T,file,eye,to,light)) |
| [`sheetroom.py`](sheetroom.py) | who holds a drawing in front of the belly has it in front of coat and vest: whatever sticks out through the sheet is pressed back behind it |
| [`sheets.py`](sheets.py) | whole drawings for everybody who holds one: an early step had taken away whatever part of a sheet lay behind coat or vest at that time |
| [`sizes.py`](sizes.py) | the loading bar counts bytes: true sizes of the five shape files |
| [`sqplan.py`](sqplan.py) | the square behind the church, Plaça de la Sagrada Família, seen from above: pavement with cut corners, sand paths between lawns with low hedges, a round place with a … |
| [`steelweb.py`](steelweb.py) | the painted steel of gen5.py for the page's model, with as few faces as it takes to look the same from where people stand |
| [`stills46.py`](stills46.py) | the six stills with the corrected stone rule, first to a folder of their own (the page is being photographed) |
| [`streets.py`](streets.py) | where cars and walkers stood in the way when a photograph was taken, the street comes from the picture that was taken from straight above without any traffic … |
| [`suncol2.py`](suncol2.py) | compares the sky of the page with the full cloud photographs, patch by patch |
| [`supwhere.py`](supwhere.py) | in which photographs the supports (or the old braces) show, and in which part of the picture |
| [`tint.py`](tint.py) | teaches the plain lighting of the page what the photographs show: per surface, how far its simple colour is from the rendered one |
| [`tj2.py`](tj2.py) | how many open edges have a corner of another triangle lying on them (the cracks), and how wide the gap is |
| [`tone.py`](tone.py) | applies the tone curve of lut.py to a picture |
| [`touchup.py`](touchup.py) | small repairs on the photographs of the carver |
| [`treecut.py`](treecut.py) | the plaza's trees, cut out by the houses, the basilica and the ground: colour with opacity, and which tree every pixel shows |
| [`treehome.py`](treehome.py) | the plants of the plaza from the opening place: the wide portrait goes down to the bank at the viewer's feet (homeC), and has a sharp picture on either side (homeL … |
| [`treeplate.py`](treeplate.py) | cut-out panorama of the plaza's trees -\> colour with opacity, and which tree every pixel shows (nearest tree = 1) |
| [`treeside.py`](treeside.py) | portraits of the trees round the pond from either side: python3 treeside.py L\|R. t\_treeLH.exr -\> trees-left.webp, trees-left-which.png and an entry in web/asides.json |
| [`treewide.py`](treewide.py) | the plaza's trees once more, in the frame of the wide photograph and as sharp as the best screens: colour with opacity, and which tree every pixel shows |
| [`trustup.py`](trustup.py) | Moves the trust that every photograph carries in its transparency into the upper half of the range (0..255 -\> 128..255) |
| [`tuftref.py`](tuftref.py) | how much light and dark lies between the tufts at a given size: the carver's own coat, shrunk to that size, against the toys in a photograph |
| [`walkers.py`](walkers.py) | people who walk, for the page -\> web/out/people.json (the figures with their joints, the steps, the rounds, who walks where) and web/out/feet.webp (where the sun reaches … |
| [`walkfig.py`](walkfig.py) | people who can walk, made from the sculpted visitors of people5.py: every corner knows which limb it belongs to and how much it follows hip, knee and ankle, or shoulder … |
| [`walklane.py`](walklane.py) | where people walk: closed rounds along the pavements of the house blocks next to the church, along the path round the pond (there and back: the bank where the viewer … |
| [`wallfoot.py`](wallfoot.py) | how far every bit of ground round the church is from the nearest thing that stands on it -\> web/wallfoot.npz (patina.py darkens the ground there) |
| [`wallgeo.py`](wallgeo.py) | the exchange of the wall bays, prepared outside the renderer: which old faces go, what comes instead, and its weathering |
| [`walls.py`](walls.py) | the wall bays of nave, apse, transept and unfinished front, with true curves instead of the steps of a coarse grid, real reveals and round mouldings. |
| [`wallwhere.py`](wallwhere.py) | in which photographs the wall bays show, and which parts of the pictures to take again |
| [`web2.py`](web2.py) | light geometry for the live page: the same generators with cheaper primitives and the same random draws |
| [`web3.py`](web3.py) | decimation: welds each material, collapses edges with a quadric error, keeps tints |
| [`web5.py`](web5.py) | puts the light scene together: one list of triangles in world space, with a material and a bone for every vertex |
| [`web6.py`](web6.py) | the crew in world space at rest, every vertex tagged with the bone that moves it |
| [`web7.py`](web7.py) | bakes sky and sun visibility per vertex, then writes compact geometry for the page |
| [`webcity.py`](webcity.py) | massing-only version of the Eixample blocks: same random draws, facades and ironwork left to the projected photographs |
| [`webpenc.py`](webpenc.py) | WebP with every knob of the encoder (libwebp 1.3.2 by way of ctypes): encode(rgba uint8, quality=…, sns\_strength=…, filter\_strength=…, …) -\> bytes |
| [`whole.py`](whole.py) | closes the holes in the page's mascots: faces that were left out although some allowed camera sees them |
| [`yards.py`](yards.py) | what fills the middle of an Eixample block, one storey up: the tiled terraces of the first-floor flats, garage and workshop roofs, |
| [`zoom.py`](zoom.py) | python3 zoom.py PLATE x0 y0 x1 y1 dirs… : raw photograph \| healed versions (folders under web/), pixel by pixel → web/cb.jpg |

## Testing the page and taking pictures of it

| Script | What it does |
|---|---|
| [`albumshots.sh`](albumshots.sh) | frames of the page at rest for the folder and for my own look: ./albumshots.sh TAG [ROOT] -\> web/f\_TAG\_\*.png, look2/TAG\_\*.jpg |
| [`home.py`](home.py) | home views on a wide screen against the path-traced photographs: home.py TAG\_A TAG\_B views… |
| [`phone.sh`](phone.sh) | the page as a phone held upright shows it, twenty views in four lanes: ./phone.sh TAG [ROOT] -\> web/f\_TAG\_view\_az.png |
| [`scan.py`](scan.py) | before anything is uploaded: no personal details, no leftovers, nothing missing |
| [`tests.sh`](tests.sh) | the whole test run on web/out, in three lanes that do not depend on each other, then the two timing tests alone |
| [`views.sh`](views.sh) | some views of the page, four at a time: ./views.sh TAG ROOT phone\|desk view… (view@az@zoom@up) -\> web/f\_TAG\_….png |
| [`web/act.cjs`](web/act.cjs) | tries the controls: node act.cjs [W H] |
| [`web/album.cjs`](web/album.cjs) | the page without live 3D: from the start, and when the graphics card gives up later |
| [`web/alive.cjs`](web/alive.cjs) | what came with the fourth edition: cars and people move, and stand still when motion is unwanted or work is paused |
| [`web/frames.cjs`](web/frames.cjs) | still frames without motion: ROOT=dir TAG=x [REST=8: so many pictures laid on top of each other] [AT=seconds, or ~seconds behind a view] node frames.cjs W H ratio … |
| [`web/gpu.cjs`](web/gpu.cjs) | the parts that matter on a real graphics card: hidden reflections, speed control on imagined machines, memory on phones |
| [`web/slow.cjs`](web/slow.cjs) | what a visitor sees on a slow connection: opens the plaza, then clicks Mason while its photographs are still on their way |
| [`web/steady.cjs`](web/steady.cjs) | the sharpness control on 200 imagined machines with random stutters |
| [`web/turn.cjs`](web/turn.cjs) | turning a phone while the page is open: the right photograph must come, and never more than there is room for |
| [`web/turnout.cjs`](web/turnout.cjs) | how every part of every toy is turned and where it is, as the page works it out -\> turn.json ROOT=out node turnout.cjs |
