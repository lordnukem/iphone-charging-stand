"""Charging stand for an iPhone 16 Pro Max that holds a Baseus Simple Wireless Charger (BSWC-P10C),
from photos/photo_01..02.jpg, for printing on a Bambu Lab P2S.

Millimetres here (scaled to metres at the end); Z up; the stand faces -Y. The phone leans back at ALPHA degrees on
the stand's face, its bottom edge on two ledges. Most parts are built in the "slab frame" (x across, s up the face,
v out of the face towards the phone; the face is v = 0, the ledge floor s = 0) and turned into place with to_world().

The charger sits in a pocket behind the face, tilted back TILT degrees about its bottom edge: lined up with the
phone's charging coil, the 93 mm charger reaches 11 mm into the Pro Max's camera bump, so its top must fall away
behind the bump. The USB-C plug points down into a channel in the face; the cable runs down it, under the stand and
out at the back.
Run: model3d build THIS_FOLDER [--final]
"""
import math

MM = 0.001
DIMS = {   # millimetres
    # the phone (Apple's dimensional drawing for iPhone 16 Pro Max, 2024-09-19)
    "phone_length": 163.03, "phone_width": 77.58, "phone_thickness": 8.25,
    "coil_from_top": 81.76,          # charging (MagSafe) centre: the middle of the phone
    "plateau_w": 45.22, "plateau_l": 46.54, "plateau_h": 2.05,   # camera plateau from the side and top edges
    "lens_h": 4.28,                  # back glass to rear camera glass
    "lens_r": 8.9,                   # est from the drawing
    # the charger (reseller listing 93 x 93 x 6 mm; measure before printing)
    "charger_d": 93.0, "charger_t": 6.0,
    "plug_w": 10.5, "plug_t": 6.5, "plug_l": 20.0,   # est photos: USB-C plug with its strain relief
    "cable_d": 3.5,
    # a case (worst case for the fit checks; the stand works without one)
    "case_back": 1.5, "case_ring": 3.4,   # ring round the cameras, standing out from the case back (est)
    # the stand
    "alpha": 65.0,                   # face angle from the table
    "ledge_height": 25.0,            # ledge floor above the table
    "width": 106.0, "slab": 15.0, "foot_back": 95.0, "foot_t": 5.0, "cheek": 4.0,
    "ledge_depth": 13.0, "lip": 3.0, "lip_height": 5.5, "ledge_gap": 30.0,   # gap: ports, speakers, cable (was 50: each rest 10 mm wider)
    "pocket_clear": 0.3, "face_gap": 0.8,     # charger's front bottom edge this far behind the face
    "cam_clear": 1.0,                # wanted clearance between the camera bump and the charger
    "slab_top": 150.0,
}

ASSUMPTIONS = [
    "Charger size 93 mm across and 6 mm thick from a reseller's listing, not measured. Measure the diameter and the "
    "thickness (and the USB-C plug) before printing; the pocket follows DIMS charger_d and charger_t.",
    "Phone sizes, camera bump and coil position from Apple's dimensional drawing; lens positions read off it.",
    "Phone case at most 1.5 mm thick at the back with a camera ring up to 3.4 mm proud (Apple allows 2.1 mm).",
    "The USB-C port is in the middle of the charger's edge and the cable is about 3.5 mm thick.",
]

VIEWS = {   # name -> (azimuth right of the front, elevation, lens mm)
    "front": (0, 10, 50),
    "three_quarter": (-35, 22, 50),
    "side": (-90, 4, 50),
    "back_three_quarter": (145, 25, 50),
}

PRINT_PARTS = {"stand": ["stand"]}   # fit_test.stl is written by build() itself (kept out of the views)


def build(lib):
    from mathutils import Matrix, Vector
    from mathutils.bvhtree import BVHTree
    d = DIMS
    _bool = lib.boolean

    def boolean(target, cutter, op="DIFFERENCE"):
        n0, name = len(target.data.polygons), cutter.name
        _bool(target, cutter, op)
        if target.name == "stand":
            import bmesh
            bm = bmesh.new()
            bm.from_mesh(target.data)
            bad = sum(1 for e in bm.edges if not e.is_manifold)
            bm.free()
            print(f"BOOL {op:10s} {name:14s} {n0} -> {len(target.data.polygons)} faces, open edges {bad}")
        return target
    A = math.radians(d["alpha"])
    ca, sa = math.cos(A), math.sin(A)
    H0 = d["ledge_height"]
    W2 = d["width"] / 2
    R = d["charger_d"] / 2
    tc = d["charger_t"]
    T = d["slab"]
    # phone (bare) on the face: back at v = 0, bottom at s = 0; coil centre
    PL = d["phone_length"]
    s_c = PL - d["coil_from_top"] + d["case_back"] / 2   # halfway between bare and cased
    s_bot = s_c - R                                        # charger's bottom edge (the tilt pivot)
    g0 = d["face_gap"]

    # ---- tilt: every camera point over the charger must clear it by cam_clear
    def camera_points(case):
        cb = d["case_back"] if case else 0.0
        top = PL + cb                                       # the phone's top end along s
        xe = d["phone_width"] / 2
        feats = []                                          # (points, how far it stands out behind v = 0)
        m = 1.5 if case else 0.0
        x0, x1 = xe - d["plateau_w"] - m, xe + m
        sb = top - cb - d["plateau_l"] - m
        rect = [(x0 + (x1 - x0) * i / 40, sb) for i in range(41)] + [(x0, sb + j) for j in range(0, 50, 2)] \
            + [(x1, sb + j) for j in range(0, 50, 2)]
        feats.append((rect, (d["case_ring"] if case else d["plateau_h"])))
        if not case:
            for xb, yb in LENSES:
                xl, sl = xe - xb, top - yb
                circ = [(xl + d["lens_r"] * math.cos(t), sl + d["lens_r"] * math.sin(t))
                        for t in [k * math.pi / 36 for k in range(72)]]
                feats.append((circ, d["lens_h"]))
        return feats

    need = 0.0
    for case in (False, True):
        for pts, h in camera_points(case):
            for x, s in pts:
                if x * x + (s - s_c) ** 2 <= (R + 0.5) ** 2:          # over the charger
                    need = max(need, (h + d["cam_clear"] - g0) / (s - s_bot))
    tilt = math.degrees(math.atan(need)) + 0.2
    tt = math.tan(math.radians(tilt))
    coil_gap = g0 + R * tt
    print(f"DESIGN tilt {tilt:.2f} deg; phone back to charger at the coil {coil_gap:.2f} mm "
          f"(+ the case back with a case)")

    stand_mat = lib.preset("plastic", "stand_petg", color=lib.color("#34373c"), roughness=0.5)
    alu = lib.preset("brushed_metal", "charger_alu", color=lib.color("#c9cbce"))
    glass_white = lib.preset("glossy_plastic", "charger_top", color=lib.color("#eef1f1"))
    cable_mat = lib.preset("plastic", "cable", color=lib.color("#f2f2f0"), roughness=0.4)
    titanium = lib.preset("metal", "phone_titanium", color=lib.color("#8f8c88"), roughness=0.35)
    back_glass = lib.material("phone_back", color=lib.color("#9c9893"), roughness=0.55)
    screen = lib.material("phone_screen", color=lib.color("#0b0c0e"), roughness=0.08, coat=0.6)
    lens_mat = lib.material("lens", color=lib.color("#1a1b1e"), roughness=0.1, metallic=0.3)

    def to_world(ob):
        return lib.transform(ob, rotate_deg=(d["alpha"], 0, 0), move=(0, 0, H0))

    def world_pt(s, v):
        return Vector((0.0, s * ca - v * sa, H0 + s * sa + v * ca))

    C = Vector((0.0, s_c, -g0 - R * tt - tc / 2))     # charger centre (slab frame, before the tilt)

    def tilted(ob):
        return lib.transform(ob, rotate_deg=(-tilt, 0, 0), about=tuple(C))

    def prism_x(name, pts_yz, x0, x1, mat):
        ob = lib.extrude(name, pts_yz, x0, x1, mat)
        ob.data.transform(Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1))))
        ob.data.update()
        return ob

    # ---- the stand: slab, ledges, foot, cheeks
    s_lo = -60.0
    stand = to_world(lib.rounded_box("stand", (d["width"], d["slab_top"] - s_lo, T),
                                     (0, (d["slab_top"] + s_lo) / 2, -T / 2), 1.5, stand_mat))
    yf = -H0 / math.tan(A)                                 # where the face meets the table
    for side in (-1, 1):
        lp = [(0, 0), (0, d["ledge_depth"]), (d["lip_height"], d["ledge_depth"]),
              (d["lip_height"], d["ledge_depth"] + d["lip"]), (0, d["ledge_depth"] + d["lip"])]
        pts = [world_pt(s, v) for s, v in lp]
        front = pts[-1]
        pts = [(p.y, p.z) for p in pts] + [(front.y, -1.0), (yf + 1.0, -1.0)]
        x0, x1 = (d["ledge_gap"] / 2, W2) if side > 0 else (-W2, -d["ledge_gap"] / 2)
        boolean(stand, prism_x(f"ledge{side}", pts, x0, x1, stand_mat), "UNION")

    def back_y(z):                                         # the slab's back face at height z
        s = (z - H0 + T * ca) / sa
        return s * ca + T * sa
    y_rear = d["foot_back"]
    foot = lib.rounded_box("foot", (d["width"], y_rear - yf - 2, d["foot_t"] + 1),
                           (0, (y_rear + yf + 2) / 2, (d["foot_t"] - 1) / 2), 1.2, stand_mat)
    boolean(stand, foot, "UNION")
    zc = 110.0
    cheek_pts = [(back_y(0) - 2, -1.0), (y_rear, -1.0), (y_rear, d["foot_t"]), (back_y(zc) - 2, zc)]
    for side in (-1, 1):
        x0 = W2 - d["cheek"] if side > 0 else -W2
        boolean(stand, prism_x(f"cheek{side}", cheek_pts, x0, x0 + d["cheek"], stand_mat), "UNION")
    boolean(stand, lib.rounded_box("table", (400, 400, 100), (0, 0, -50), 0, None))

    # ---- cuts: charger pocket (straight 3 mm at the back, then flared 20 deg so it prints without support),
    # vents behind it, camera recess, cable channel, cable groove under the stand
    rp = R + d["pocket_clear"]
    v_back = C.z - tc / 2
    vents = None
    for x in (-24.1, -12.1, 0.1, 12.1, 24.1):
        vent = lib.rounded_box("vent", (6.0, 44.0, 40.0), (x, s_c, v_back - 18.0), 0, None)
        vents = vent if vents is None else boolean(vents, vent, "UNION")
    boolean(stand, to_world(tilted(vents)))
    straight = lib.cylinder("pocket", rp, 3.5, (0, s_c, v_back + 1.75), None, segments=128)
    h = 0.5 - (v_back + 3.0)                          # flare up to just past the face (20 deg: prints unsupported)
    cone = lib.cylinder("pocket_flare", rp, h, (0, s_c, v_back + 3.0 + h / 2), None, segments=128,
                        radius_top=rp + h * math.tan(math.radians(20)))
    cone_out = lib.cylinder("pocket_out", rp + h * math.tan(math.radians(20)), 8.0, (0, s_c, 0.5 + 3.5), None,
                            segments=128)
    boolean(cone, cone_out, "UNION")
    boolean(straight, cone, "UNION")
    boolean(stand, to_world(tilted(straight)))
    xe = d["phone_width"] / 2
    cam_x0 = xe - d["plateau_w"] - 4.0
    cam_s0 = PL - d["plateau_l"] - 4.0
    cam_x1 = W2 - 6.5                                      # leave a rail along the side
    recess = lib.rounded_box("cam_recess", (cam_x1 - cam_x0, d["slab_top"] - cam_s0 + 10, 8.0),
                             ((cam_x1 + cam_x0) / 2, (d["slab_top"] + cam_s0 + 10) / 2, -6.5 + 4.0 - 0.0), 0, None)
    boolean(stand, to_world(recess))
    ch_w, ch_d = 12.0, 8.5
    channel = lib.rounded_box("channel", (ch_w, s_bot + 4 - s_lo + 10, ch_d + 2),
                              (0, (s_bot + 4 + s_lo - 10) / 2, -ch_d / 2 + 1), 0, None)
    boolean(stand, to_world(channel))
    groove = lib.rounded_box("groove", (9.0, y_rear - yf + 20, 8.0), (0, (y_rear + yf) / 2, 3.0), 0, None)
    boolean(stand, groove)
    # round the corner the cable turns round: where the channel's back wall meets the groove roof
    s7 = (7.0 - H0 + ch_d * ca) / sa
    E = world_pt(s7, -ch_d)
    u = Vector((0, ca, sa))
    k = 12.0                                               # cut the corner 12 mm back along each face
    chamfer = [(E.y - 1, E.z - 1), (E.y + k, E.z - 1), (E.y + k, E.z),
               ((E + k * u).y, (E + k * u).z), ((E + k * u).y - 1, (E + k * u).z)]
    boolean(stand, prism_x("bend", chamfer, -ch_w / 2, ch_w / 2, None))

    # ---- the charger (reference, not printed)
    body = lib.cylinder("charger", R, tc, tuple(C), alu, segments=128)
    top_disc = lib.cylinder("charger_top", R - 0.8, 0.4, (0, s_c, C.z + tc / 2 - 0.15), glass_white, segments=128)
    plug = lib.rounded_box("usb_plug", (d["plug_w"], d["plug_l"], d["plug_t"]),
                           (0, s_bot - d["plug_l"] / 2, C.z), 1.2, cable_mat)
    charger = [tilted(o) for o in (body, top_disc, plug)]
    for o in charger:
        to_world(o)
    # cable: from the plug down the channel, round the bend, out under the stand
    m_tilt = (Matrix.Translation(C) @ Matrix.Rotation(math.radians(-tilt), 4, "X") @ Matrix.Translation(-C))
    m_world = Matrix.Translation((0, 0, H0)) @ Matrix.Rotation(A, 4, "X")
    start = m_world @ m_tilt @ Vector((0, s_bot - d["plug_l"] + 0.5, C.z))
    v_c = (m_world.inverted() @ start).z                    # the cable's depth in the channel
    rc = d["cable_d"] / 2
    s_turn = (rc + 9.0 - H0 - v_c * ca) / sa                # where the cable centre is 9 mm above the table
    p1 = m_world @ Vector((0, s_turn, v_c))
    pts = [start, p1]
    for k in range(1, 7):                                   # turn from down the face to straight back
        t = k / 6
        pts.append(Vector((0, p1.y + 9.0 * t + 4.0 * t * t, rc + 0.6 + (9.0 - 0.6) * (1 - t) ** 2)))
    pts += [Vector((0, y_rear + 15, rc + 0.6)), Vector((0, y_rear + 45, rc))]
    cable = lib.tube("cable", [tuple(p) for p in pts], rc, cable_mat)

    # ---- the phone (reference), bare, resting on the ledge and the face
    lift = 0.05
    phone = [to_world(lib.rounded_box("phone", (d["phone_width"], PL, d["phone_thickness"]),
                                      (0, PL / 2 + lift, d["phone_thickness"] / 2 + lift), 3.6, titanium))]
    phone.append(to_world(lib.rounded_box("phone_screen", (d["phone_width"] - 2.0, PL - 2.0, 0.2),
                                          (0, PL / 2 + lift, d["phone_thickness"] + lift), 0.08, screen)))
    px = xe - d["plateau_w"] / 2
    ps = PL - d["plateau_l"] / 2
    phone.append(to_world(lib.rounded_box("camera_plateau", (d["plateau_w"], d["plateau_l"], d["plateau_h"] + 0.4),
                                          (px, ps + lift, -d["plateau_h"] / 2 + 0.2 + lift), 0.8, back_glass)))
    for i, (xb, yb) in enumerate(LENSES):
        phone.append(to_world(lib.cylinder(f"lens_{i}", d["lens_r"], d["lens_h"] - d["plateau_h"] + 0.2,
                                           (xe - xb, PL - yb + lift, -(d["lens_h"] + d["plateau_h"]) / 2 + 0.1 + lift),
                                           lens_mat)))

    # ---- fit test print: the bottom of the pocket and the plug channel, flat, to try the charger in first
    ft_t = tc + 3.0
    fit = lib.rounded_box("fit_test", (d["width"], 42.0, ft_t), (0, s_bot + 9.0, -ft_t / 2), 1.0, stand_mat)
    boolean(fit, lib.cylinder("ft_pocket", rp, tc + 0.8 + 5, (0, s_c, -(tc + 0.8) + (tc + 5.8) / 2), None,
                                  segments=128))
    boolean(fit, lib.rounded_box("ft_channel", (ch_w, 40.0, ch_d + 2), (0, s_bot - 20.0, -ch_d / 2 + 1), 0, None))
    boolean(fit, lib.rounded_box("ft_window", (56.0, 40.0, 40.0), (0, s_bot + 27.0, 0), 0, None))
    fit.data.transform(Matrix.Scale(MM, 4) @ Matrix.Translation((0, 0, ft_t)))
    fit.data.update()
    for g, r in lib.export_print_parts("out/print", {"fit_test": [fit]}).items():
        print(f"print part {g}: {r['size_mm']} mm, {r['volume_cm3']} cm3, open edges {r['open_edges']}, "
              f"shells {r['shells']}")
    bpy_remove(fit)

    # ---- fit checks (mm)
    def tree(obs, m=Matrix.Identity(4)):
        vs, fs = [], []
        for ob in obs:
            o = len(vs)
            vs += [m @ v.co for v in ob.data.vertices]
            fs += [[o + i for i in p.vertices] for p in ob.data.polygons]
        return BVHTree.FromPolygons(vs, fs)
    t_stand = tree([stand])
    t_charger = tree([body])
    print("FIT phone (bare) touches the stand:", bool(tree(phone).overlap(t_stand)))
    print("FIT phone (bare) touches the charger:", bool(tree(phone).overlap(t_charger)))
    off = Matrix.Translation(Vector((0, -sa, ca)) * 0.05)          # resting on the pocket floor is contact
    print("FIT charger touches the stand:", bool(tree([body], off).overlap(t_stand)),
          "| plug touches the stand:", bool(tree([charger[2]]).overlap(t_stand)))
    hits = tree([cable]).overlap(t_stand)
    print("FIT cable touches the stand:", bool(hits))
    for i, _ in hits[:6]:
        print("   cable hits at", [round(c, 1) for c in cable.data.polygons[i].center])
    # camera bump grown by the wanted clearance
    grown = []
    grown.append(to_world(lib.rounded_box("g_plateau", (d["plateau_w"] + 2 * d["cam_clear"], d["plateau_l"] + 2,
                                                        d["plateau_h"] + d["cam_clear"]),
                                          (px, ps, -(d["plateau_h"] + d["cam_clear"]) / 2 + 0.01), 0, None)))
    for xb, yb in LENSES:
        hh = d["lens_h"] + d["cam_clear"]
        grown.append(to_world(lib.cylinder("g_lens", d["lens_r"] + d["cam_clear"], hh,
                                           (xe - xb, PL - yb, -hh / 2 + 0.01), None)))
    print(f"FIT camera bump (bare) within {d['cam_clear']} mm of the charger or stand:",
          bool(tree(grown).overlap(t_charger)), "/", bool(tree(grown).overlap(t_stand)))
    # with a case: phone 1.5 mm further out and up, case ring round the cameras
    cb, m = d["case_back"], 1.5
    case = [to_world(lib.rounded_box("g_case", (d["phone_width"] + 2 * cb, PL + 2 * cb, d["phone_thickness"] + 2 * cb),
                                     (0, PL / 2 + cb + lift, (d["phone_thickness"] + 2 * cb) / 2 + lift), 3.0, None))]
    case.append(to_world(lib.rounded_box("g_ring", (d["plateau_w"] + 2 * m, d["plateau_l"] + 2 * m, d["case_ring"]),
                                         (px + cb, ps + cb, -d["case_ring"] / 2 + 0.01 + lift), 0, None)))
    ring_grown = to_world(lib.rounded_box("g_ring2", (d["plateau_w"] + 2 * m + 2, d["plateau_l"] + 2 * m + 2,
                                                       d["case_ring"] + d["cam_clear"]),
                                          (px + cb, ps + cb, -(d["case_ring"] + d["cam_clear"]) / 2 + 0.01), 0, None))
    print("FIT phone in a case touches the stand:", bool(tree(case).overlap(t_stand)),
          "| case ring within clearance of the charger:", bool(tree([ring_grown]).overlap(t_charger)))
    print(f"FIT ledge: {d['ledge_depth']:.1f} mm deep for a {d['phone_thickness']:.2f} mm phone "
          f"({d['phone_thickness'] + 2 * cb:.2f} mm in a case); coil centre {s_c:.1f} mm above the ledge")
    for ob in grown + case + [ring_grown]:
        bpy_remove(ob)

    parts = [stand] + charger + [cable] + phone
    for ob in parts:
        ob.data.transform(Matrix.Scale(MM, 4))
        ob.data.update()
    return parts


LENSES = [(14.17, 14.17), (14.17, 32.16), (33.4, 23.2)]   # (from the camera-side edge, from the top), mm


def bpy_remove(ob):
    import bpy
    me = ob.data
    bpy.data.objects.remove(ob)
    if me.users == 0:
        bpy.data.meshes.remove(me)
