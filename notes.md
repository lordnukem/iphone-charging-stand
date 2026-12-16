# iphone-charging-stand

## What the user asked for
"I need to design a charging stand for my iphone 16 pro max using the existing baseus wireless charger. Help design
for me to print on my bambulab p2s"

## The objects (from the photos)
- **Charger**: Baseus Simple Wireless Charger (Updated Version), model BSWC-P10C (label, photo_02). Round pad: white
  glass top with "15w", aluminium body, rubber pads in two arcs on the back. USB-C port in the edge (cable plugged in
  radially, photo_01 and photo_02). Input 5 V/9 V/12 V 2 A.
- **Phone**: iPhone 16 Pro Max (not in the photos; sizes from Apple's dimensional drawing).

## Sizes
| size | value | source |
|---|---|---|
| charger diameter x thickness | 93 x 6 mm | est: reseller listing "9.3 x 9.3 x 0.6 cm" (round pad, so 93 is the diameter) |
| USB-C plug body (with strain relief) | 10.5 x 6.5 x 20 mm | est, photo_01/photo_02 at ~10 px/mm |
| phone | 163.03 x 77.58 x 8.25 mm | given: Apple drawing |
| charging coil centre | middle of the phone (81.76 mm from the top) | given: Apple drawing, MagSafe circle 57.5 mm |
| camera plateau | 45.22 x 46.54 mm from the top corner, 2.05 mm proud | given: Apple drawing |
| camera lenses | 4.28 mm proud, ~17.8 mm across | given (height), est (diameter, positions) |
| P2S build volume | 256 x 256 x 256 mm | given: Bambu Lab |

## The design problem
With the coils lined up, the 93 mm charger reaches 11 mm into the Pro Max's camera bump, so the phone cannot lie
flat on it. The charger is tilted back about 3 degrees in the stand: the phone lies flat on the stand's face,
the charger's top drops away behind the bump, and the gap at the coil stays about 3.5 mm (+ case).

## Photos (direction taken from)
photo_01: top of the charger, from above, cable at the top. photo_02: its underside (label).

## For 3D printing
One part, `stand` (106 x 110 x 161 mm), printed upright on its foot with no supports, plus `fit_test` (the pocket's
bottom and the plug channel) to try the charger before the full print. PETG recommended (warm charger).

## Rounds
1. First build: booleans collapsed the stand (a pocket cutter made of two pieces meeting face to face; parts
   sitting exactly on the table plane). Fixed by overlapping the pieces, pushing parts 1 mm below the table and
   trimming it first. Fit checks: cable caught the corner where it turns under the stand (chamfer drawn on the
   wrong side); fixed.
2. Close-ups showed the pocket's flared mouth breaking through the side walls: stand widened 102 -> 106 mm, flare
   25 -> 20 degrees and stopped at the face; the camera recess stops 6.5 mm short of the side. All fit checks clear:
   tilt 3.17 degrees, 3.4 mm phone-to-charger at the coil, camera bump clear by >= 1 mm bare and in a case.
