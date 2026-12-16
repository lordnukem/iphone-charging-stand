# iPhone 16 Pro Max charging stand

A 3D-printable stand that holds an iPhone 16 Pro Max upright on a Baseus BSWC-P10C 15 W wireless charger.
The charger sits in a round pocket, tilted back about 3 degrees so the phone lies flat on the stand's face
and the camera bump clears the charger. The USB-C cable runs down a slot and out through the back.

Designed in Blender with a Python build script. Printed on a Bambu Lab P2S, PETG recommended.

## Files

| file | size (mm) | what |
|---|---|---|
| `out/print/fit_test.stl` | 106 × 42 × 9 | the bottom of the charger pocket and the cable channel. Print this first (about 20 min). |
| `out/print/stand.stl` | 106 × 109.5 × 160.5 | the stand, one piece |
| `out/print/PRINTING.md` | | printing and assembly guide |
| `out/iphone-charging-stand.glb` | | the full model with materials (for viewing) |
| `out/comparison-preview.png` | | preview render of the model |
| `build.py`, `notes.md`, `photos/` | | the source: build script, sizes and assumptions, and the charger photos |

## Before you print

The charger's size comes from a reseller listing (93 mm across, 6 mm thick), not a measurement. Measure your
charger, then print `fit_test.stl` flat. The charger should drop into the round recess with a little play, and the
USB-C plug (still in the charger) should lie in the slot without forcing. If either is tight or loose, change
`charger_d` / `charger_t` in `build.py` and rebuild.

## Printing

- **Orientation:** the stand stands on its foot, the way it loads. No supports needed.
- **Material:** PETG. A wireless charger runs warm, and PETG stays rigid when hot. PLA works too.
- **Settings:** 0.20 mm layers, 3 walls, 15 % gyroid infill. Brim off.

## Assembly

1. Plug the cable into the charger.
2. Lay the cable in the slot under the pocket, push the charger in bottom edge first, then let it fall back onto the
   pocket floor.
3. Run the cable down the slot, through the groove under the stand, and out at the back.
4. Stand the phone on the two ledges, screen out. The ports and speakers sit over the gap between the ledges.

## Fit (checked in the model)

- Coil centres line up 82 mm above the ledges. Phone back to charger at the coil: 3.4 mm, plus the case.
- The camera bump clears the charger and the stand by at least 1 mm, bare or in a case.
- The ledges are 13 mm deep: room for a phone in a case up to about 2 mm thick.
- The gap between the ledges is 30 mm (was 50 mm; each ledge was widened 10 mm inwards).

## Rebuilding

The build uses the Blender library from the photo-to-3d skill, which is not part of this repo. With that skill
installed, run from this folder:

```
~/.claude/skills/photo-to-3d/scripts/model3d build . --no-render
```

Blender 5.0.1 and the skill's Python environment (`~/photo-to-3d/.venv`) are needed. Sizes marked as estimates are listed in `notes.md`.
