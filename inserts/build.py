"""Ledge inserts for the printed stand that was made with the 50 mm gap between the ledges.

One part, printed twice. Each insert widens one ledge by 10 mm inwards (x 15 to 25 mm, or -25 to -15 mm), so the gap
becomes 30 mm. The profile is the ledge's own cross-section, taken from build.py (world_pt, ledge floor 13 mm deep,
5.5 mm lip), so the insert sits on the table against the ledge's end face and the slab, with the phone resting on it.

It is printed in its own frame, lying on the 10 mm face that touches the table: the print frame is
  x = Y (depth, front at -14.5), y = Z (up in the assembled stand), z = distance from the inner face (0 to 10 mm).
A 4 mm peg rises from the top face (z 10 to 18 mm) into a 4.4 mm hole drilled 9 mm deep into the ledge's end face.

Run: model3d build THIS_FOLDER --no-render (the output is out/print/ledge_insert.stl)
"""
import math

from mathutils import Matrix

MM = 0.001                        # the model is in mm; Blender units are metres
ALPHA = 65.0                      # face angle from the table, as in build.py
H0 = 25.0                         # ledge floor above the table
LEDGE_DEPTH, LEDGE_LIP, LIP_HEIGHT = 13.0, 3.0, 5.5
INSERT_W = 10.0                   # widens each ledge 10 mm inwards
VIEWS = {"three_quarter": (35, 25, 70), "front": (0, 8, 70), "back_three_quarter": (145, 25, 60)}   # azimuth, elevation, lens

PEG_D, PEG_HOLE_D, PEG_L = 4.0, 4.4, 8.0

A = math.radians(ALPHA)
CA, SA = math.cos(A), math.sin(A)


def world(s, v):
    # the same mapping as build.py's world_pt, in the (Y, Z) plane
    return (s * CA - v * SA, H0 + s * SA + v * CA)


YF = -H0 / math.tan(A)            # where the face meets the table
# the ledge profile, front and back, going round the outline
OUTLINE = [
    (YF, 0.0),                                          # face at the table
    world(0, 0),                                        # face meets the ledge floor
    world(0, LEDGE_DEPTH),                              # back of the floor, foot of the lip
    world(LIP_HEIGHT, LEDGE_DEPTH),                     # top of the lip, back
    world(LIP_HEIGHT, LEDGE_DEPTH + LEDGE_LIP),         # top of the lip, front
    world(0, LEDGE_DEPTH + LEDGE_LIP),                  # front of the lip
    (world(0, LEDGE_DEPTH + LEDGE_LIP)[0], 0.0),        # straight down to the table at the front
]
# the peg centre: well inside the solid, 7 mm below the floor and 6 mm from the face
PEG_YZ = world(-7.0, 6.0)


def signed_area(pts):
    return 0.5 * sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1]
                     for i in range(len(pts)))


def build(lib):
    mat = lib.preset("plastic", "stand_petg", color=lib.color("#34373c"), roughness=0.5)
    pts = OUTLINE if signed_area(OUTLINE) > 0 else list(reversed(OUTLINE))
    insert = lib.extrude("ledge_insert", pts, 0.0, INSERT_W, mat)
    peg = lib.cylinder("ledge_peg", PEG_D / 2, PEG_L, (PEG_YZ[0], PEG_YZ[1], INSERT_W + PEG_L / 2), mat, axis="Z")
    lib.boolean(insert, peg, "UNION")
    insert.data.transform(Matrix.Scale(MM, 4))
    insert.data.update()
    for g, r in lib.export_print_parts("out/print", {"ledge_insert": [insert]}).items():
        print(f"print part {g}: {r['size_mm']} mm, {r['volume_cm3']} cm3, open edges {r['open_edges']}, "
              f"shells {r['shells']}")
    print(f"INSERT outline {len(pts)} points; peg centre (Y, Z) = ({PEG_YZ[0]:.2f}, {PEG_YZ[1]:.2f}); "
          f"hole for the ledge {PEG_HOLE_D} mm x 9 mm deep")
    return [insert]
