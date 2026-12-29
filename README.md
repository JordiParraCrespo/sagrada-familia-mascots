# Sagrada Família mascot build

Plush Claude mascots in hard hats building the Sagrada Família in Barcelona: an interactive 3D scene that runs in the browser.

**[Open the live page](https://claude.ai/artifact/Lo6W9Nh3RiXcUYzaEaVcgA)**

[![The mascots on the pond in front of the basilica](pictures/small/opening-view.jpg)](pictures/opening-view.jpg)

| | |
|---|---|
| [![A mascot carving a stone lion](pictures/small/mason.jpg)](pictures/mason.jpg) | [![Lunch on a hanging steel beam, with the towers behind](pictures/small/beam-and-towers.jpg)](pictures/beam-and-towers.jpg) |
| [![Mascots around the white cross on top of the highest tower](pictures/small/crown-from-behind.jpg)](pictures/crown-from-behind.jpg) | [![The basilica from above, against the sun](pictures/small/city-against-the-sun.jpg)](pictures/city-against-the-sun.jpg) |

## Run it on your computer

```bash
git clone https://github.com/JordiParraCrespo/sagrada-familia-mascots.git
```

```bash
cd sagrada-familia-mascots/docs && python3 -m http.server 8000
```

Then open http://localhost:8000. Double-clicking `index.html` is not enough: browsers only let the page load its scene files from a web server.

The page needs WebGL 2 and an internet connection, because three.js and the two fonts come from the web. There is nothing to build.

## Controls

- Drag to look around, and scroll or pinch to zoom.
- The buttons Plaza, Mason, Façade, Beam, Crown and City fly to each view. A view can also be opened directly, for example with `#beam` at the end of the address.
- Tap a mascot and it cheers.
- **Pause work** stops all movement. **Photo** shows the fully path-traced picture of the current view.

## How it works

The scene was modelled with Python scripts in Blender and path-traced with Cycles. The page loads a lighter copy of the geometry and projects 121 path-traced photographs onto it, up to six at a time, so the light stays true while you turn the view. Everything that moves is drawn live: the mascots, the water, the flag, the traffic, the passers-by and the gulls.

## What is in here

| Path | Contents |
|---|---|
| `docs/index.html`, `docs/app.js`, `docs/shaders.js` | The page, its logic and its shaders |
| `docs/u-*.webp` | The 121 photographs that are projected onto the model |
| `docs/photo-*.jpg` | The seven full stills behind the **Photo** button |
| `docs/*.json` | Geometry of the church, the city, the mascots, the traffic and the visitors |
| `pictures/` | Pictures of the page on a computer and on a phone |
| [`source/`](source) | The scripts that built the scene in Blender, developed the photographs and tested the page |

## Put it on the web

GitHub Pages can serve the `docs` folder as it is: in the repository's **Settings → Pages**, choose **Deploy from a branch**, then `main` and `/docs`.

## Credits

- Sky, stone, wood and other surfaces, plants and several props: [Poly Haven](https://polyhaven.com), CC0
- Passers-by: based on the [Human Base Meshes](https://www.blender.org/download/demo-files/) by Blender Studio, CC0
- [three.js](https://threejs.org), MIT licence
- Fonts: [Federo](https://fonts.google.com/specimen/Federo) and [Figtree](https://fonts.google.com/specimen/Figtree), SIL Open Font License
- The mascot is modelled on Anthropic's Claude character
