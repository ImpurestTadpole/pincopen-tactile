# PincOpen tactile fingers 🤗

eFlesh magnetic touch sensing for the [Pinc'Open](https://github.com/pollen-robotics/PincOpen) parallel gripper on an SO-101 arm. Built for data collection with [LeRobot](https://github.com/huggingface/lerobot).

| | |
|---|---|
| ![Tactile fingers and MCU tray on a Pinc'Open gripper](docs/photos/tray_gripper.jpg) | ![One finished finger](docs/photos/finger.jpg) |

![Cutaway of the finger: lattice, magnet pockets, frame](docs/img/lattice_cut.png)

Each finger has:

- **Frame**: rigid PET-GF part. It replaces the Pinc'Open distal rod and holds the board.
- **Pad**: soft TPU 70A lattice with a 1.2 mm textured skin.
- **4 magnets** (Ø5 × 2 mm) sealed inside the pad.
- **eFlesh 5X board**: 5 magnetometers, 15 values per sample.

One QT Py RP2040 reads both fingers of a gripper, through one USB-C cable.

**Build guide (PDF):** [docs/PincOpen_Tactile_Fingers_Build_Guide.pdf](docs/PincOpen_Tactile_Fingers_Build_Guide.pdf)

## Status

| Part | Status |
|---|---|
| Finger CAD, pad lattice, print files (v13h) | Done, printed and assembled |
| MCU tray and lid (v3c) | Done, printed and fitted |
| Single-finger streaming (eFlesh `5X_eflesh_stream` sketch) | Works |
| Two-finger firmware on one QT Py | In progress |
| LeRobot integration (`observation.tactile.*`) | In progress, see [test-plan.md](test-plan.md) |

## Repository layout

```
cad/finger/   SolidWorks parametric parts + assembly (v13h), STEP files
cad/tray/     SolidWorks + STEP for the MCU tray and lid (v3c)
print/        3MF and STL print files
lattice/      Scripts that turn the solid pad into the eFlesh lattice pad
tray/         cadquery source for the tray and lid
electronics/  Wiring
docs/         Build guide PDF, HTML source, images
test-plan.md  Bench, gripper and policy test plan
```

## Print

| Part | File | Material | Notes |
|---|---|---|---|
| Frame + pad | `print/Distal_Rod_eFlesh_v13h_print.3mf` | PET-GF / TPU 70A | Plates are set up. |
| Frame | `print/Frame_PETGF_print_v13h.stl` | PET-GF or PETG | No supports. |
| Pad | `print/Pad_TPU_eFlesh_v13h_print.stl` | TPU 70A (85A works) | **Pause at Z 15.80 mm**, insert 4 magnets, same pole up, resume. |
| Tray + lid | `print/MCU_Tray_Lid_v3c_print.3mf` | PETG / PET-GF | 2× M2.5 screws. |

Print two of each finger part per gripper.

## Assemble

Full illustrated steps: build guide PDF, pages 8–11.

![Exploded view](docs/img/01_exploded.png)

**Magnets (during the pad print)**
1. Stack the 4 magnets and mark the top face. All marked faces point the same way.
2. Add a pause at Z 15.80 mm. Check that the 4 pockets are open at that layer.
3. At the pause, drop each magnet in, marked face up, with plastic tweezers.
4. Each magnet must sit at or below the top layer, or it can hit the nozzle.
5. Hold a loose magnet over each pocket: all 4 must act the same. Then resume.

**PCB**

| | |
|---|---|
| ![5X board going into the frame from the rear](docs/photos/board_in.jpg) | ![Board seated, socket at the rear exit](docs/photos/board_rear.jpg) |

1. The board must be 19.95 mm wide or less (slot 20.45 mm).
2. Chips up, toward the magnets. Slide it in from the rear, in the side grooves, past the snap bumps.
3. Plug in the JST SH cable and route it out of the rear exit.
4. Run the stream sketch and move a magnet over each chip: all 15 values must change.

**Pad**
1. Dry fit the pad along the dovetails, by hand.
2. Glue the heel faces only (flexible glue), slide the pad on until flush, let it cure.
3. Bolt the finger to the Pinc'Open linkage, the same as the stock distal rod.
4. Press the pad: readings change, then return near zero.

Wiring: [electronics/wiring.md](electronics/wiring.md).

| | |
|---|---|
| ![QT Py RP2040 and Adafruit 5961 wired](docs/photos/boards.jpg) | ![Boards in the tray with right-angle USB-C](docs/photos/tray_close.jpg) |

Parts and earlier versions: ![Frame, pads and 5X board](docs/photos/parts.jpg)

## Regenerate the lattice pad

Research code, tested on Ubuntu 22.04 with Python 3.10+. You need the eFlesh repo built (`cut_cells_cli`):

```bash
git clone --recurse-submodules https://github.com/notvenky/eFlesh ~/eFlesh
# build per the eFlesh README, then:
pip install trimesh manifold3d libigl scikit-image scipy shapely meshio fast-simplification
cd lattice
python prep.py                                   # light meshes for envelope.py
CS=8 ELO=0.0007 EHI=0.0014 ZB=11.70 DY=-3.225 TAG=v13 python gen.py   # lattice (slow)
python simplify.py latt_v13_raw.stl 0.8
python envelope.py                               # 1.2 mm bond layer + 0.6 mm side skin
python simplify.py envelope.stl 0.27
python stage1.py                                 # lattice ∩ pad + pocket shells
python stage2.py                                 # top skin, 213 studs, vents, Ø5.00 pockets
python fit.py                                    # subtract frame, check clash and keep-outs
```

Set `EFLESH_MS` if eFlesh is not in `~/eFlesh/microstructure`.

Inputs: `soft_filled_print.stl` (solid pad, print coords), `frame_print.stl`, `A.npy` (finger → print transform), `pouch_v13e.npy` (magnet centres).
Tuning: larger `CS` (cell size) or smaller `ELO`/`EHI` (beam parameters) gives a softer pad.

## Credits

- **Pinc'Open** gripper, Pollen Robotics: <https://github.com/pollen-robotics/PincOpen>
- **eFlesh**, NYU (Pattabiraman, Huang, Panozzo, Zorin, Pinto, Bhirangi): <https://github.com/notvenky/eFlesh>, paper arXiv:2506.09994
- **AnySkin / ReSkin** magnetic skin work, which eFlesh builds on
- **LeRobot**, Hugging Face: <https://github.com/huggingface/lerobot>
- **SO-101** arm, TheRobotStudio + Hugging Face

Independent community project. Not made or endorsed by Hugging Face, Pollen Robotics or NYU.

## Licence

- Hardware (CAD, print files, docs): **CC BY-SA 4.0**, because it is derived from Pinc'Open.
- Scripts (`lattice/`, `tray/`): **MIT**.
- eFlesh is not included. Follow its own licence when you install it.

Owen Oliver · [owenoliver.io](https://owenoliver.io)
