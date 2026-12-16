# iPhone 16 Pro Max charging stand (Baseus BSWC-P10C): printing guide

| file | size (mm) | what |
|---|---|---|
| `fit_test.stl` | 106 × 42 × 9 | the bottom of the charger pocket and the cable channel: print this first (about 20 min) |
| `stand.stl` | 106 × 109.5 × 160.5 | the stand, one piece |

Both are millimetres, single watertight solids. Volumes are of solid parts; a slicer will use far less.

## 1. Measure, then print the fit test
The charger's size comes from a reseller listing (93 mm across, 6 mm thick), not a measurement. Before printing the
stand, measure the charger's diameter and thickness, and print `fit_test.stl` flat as it loads. The charger should
drop into the round recess with a little play, and the USB-C plug, still in the charger, should lie in the slot
without forcing. If either is tight or loose, tell me the measurements and I'll change the stand.

## 2. Print the stand (Bambu Lab P2S)
- **Orientation**: as it loads, standing on its foot (the flat underside). No supports needed: the pocket's top is
  flared to 45 degrees, the vents and the cable groove are short bridges.
- **Material**: PETG recommended (a wireless charger runs warm, and PETG stays rigid hotter than PLA). PLA works too.
- **Settings**: 0.20 mm layers, 3 walls, 15 % infill (gyroid), brim off (the footprint is 106 × 110 mm).
- Bambu Studio shows the time and filament after slicing.

## 3. Assemble
1. Plug the cable into the charger.
2. Lay the cable into the slot below the pocket, push the charger into the pocket bottom edge first, then let it
   fall back: it rests on the pocket floor, tilted back about 3 degrees. That's on purpose: it keeps the top of the
   charger clear of the Pro Max's camera bump.
3. Run the cable down the slot, under the stand through the groove, and out at the back.
4. Stand the phone on the two ledges, screen out. The ports and speakers sit over the gap between the ledges.

## Fit (checked in the model)
- Coil centres line up at 82 mm above the ledges. Phone back to charger at the coil: 3.4 mm, plus the case.
- The camera bump clears the charger and the stand by at least 1 mm, bare or in a case.
- Ledges 13 mm deep: room for the phone in a case up to about 2 mm thick. The gap between the ledges is 30 mm.
