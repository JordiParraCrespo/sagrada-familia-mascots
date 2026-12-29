# How the scene was made

These scripts modelled the scene in Blender, took and developed its photographs, made the data of the page and tested the page. You do not need any of them to run the page: the [`docs`](../docs) folder is complete.

[INDEX.md](INDEX.md) says what each script does.

## What is not in this repository

The scripts also read working files that are too big to keep here: geometry, sculpted figures and fur that earlier steps had computed. Building the scene takes 34 of them (1.1 GB), and developing the photographs about 3 GB in all. With those files in place, these scripts build the complete scene. Without them, this folder shows how everything was made, but it cannot rebuild it.

## What the scripts need

- Linux with about 14 GB of free memory
- Python 3.13 with `bpy` 5.3.1 (Blender as a Python module), `numpy`, `scipy`, `numba`, `opencv-python-headless`, `pillow`, `OpenEXR`, `embreex`, `scikit-image` and `fast-simplification`
- The [Human Base Meshes](https://www.blender.org/download/demo-files/) 1.4.1, unpacked into `assets/human/x`
- The surfaces, plants, props and sky from [Poly Haven](https://polyhaven.com). From the top folder of the repository:

```bash
mkdir -p assets/ph && cd assets/ph && python3 ../../source/phget.py
```

## The order of things

1. `startscene.sh` starts a Blender process that stays in memory (`srv.py`) and builds the whole scene in it (`rebuild2.sh`).
2. `plate2.py` takes the photographs. `pdefs.py` lists their cameras and sizes.
3. `mid.sh` develops them: `healall.py` and `heal.py` fit each photograph to the lighter geometry of the page and mark which parts of it can be trusted.
4. `web2.py` to `web7.py` make that lighter geometry, and `mkup.py` collects the finished page.
5. `tests.sh` tests the page.

The empty files named `*.on` and `go_*` are switches: each one turns on a step.

## Testing the page

This needs [Playwright](https://playwright.dev) for Node. From this folder:

```bash
npm install --prefix ../w three@0.170.0
```

```bash
ln -s ../../docs web/out
```

```bash
./tests.sh
```
