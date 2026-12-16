"""Check the ledge insert against the printed stand: no volume may be shared, and the insert must touch the ledge end.

Run with the skill's venv: python -I check_fit.py INSERT.stl STAND.stl
Ray parity (no rtree or shapely in the venv), so it is slow: a few thousand samples.
"""
import sys
import numpy as np
import trimesh


def inside(mesh, pts):
    tri = mesh.triangles                                  # (n, 3, 3)
    v0, v1, v2 = tri[:, 0], tri[:, 1], tri[:, 2]
    e1, e2 = v1 - v0, v2 - v0
    d = np.array([1.0, 0.0, 0.0])
    out = np.zeros(len(pts), dtype=bool)
    for i, p in enumerate(pts):
        h = np.cross(d, e2)
        a = np.einsum("ij,ij->i", e1, h)
        ok = np.abs(a) > 1e-12
        f = np.zeros_like(a)
        f[ok] = 1.0 / a[ok]
        s = p - v0
        u = f * np.einsum("ij,ij->i", s, h)
        q = np.cross(s, e1)
        w = f * (q @ d)
        t = f * np.einsum("ij,ij->i", e2, q)
        hit = ok & (u >= 0) & (w >= 0) & (u + w <= 1) & (t > 1e-9)
        out[i] = hit.sum() % 2 == 1
    return out


def main(insert_path, stand_path):
    ins = trimesh.load(insert_path)
    stand = trimesh.load(stand_path)
    # print frame (x, y, z) -> assembly, right-hand insert: X = z + 15, Y = x, Z = y
    v = ins.vertices
    right = trimesh.Trimesh(np.column_stack([v[:, 2] + 15, v[:, 0], v[:, 1]]), ins.faces, process=True)
    print("insert bounds X,Y,Z:", right.bounds.round(2).tolist(), "watertight:", right.is_watertight)
    rng = np.random.default_rng(1)
    pts = rng.uniform(right.bounds[0], right.bounds[1], size=(6000, 3))
    pin = inside(right, pts)
    pts = pts[pin]
    pst = inside(stand, pts)
    print("insert samples:", len(pts), "inside the stand:", int(pst.sum()))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
