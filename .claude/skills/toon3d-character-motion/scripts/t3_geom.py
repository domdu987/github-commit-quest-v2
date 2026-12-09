"""t3_geom.py -- mesh builders for the toon-3D cast (numpy -> one Blender mesh with weights, colours, UVs).

Every part is a closed loft (rings of points joined by quads, fan caps), so the inverted-hull outline is well defined.
Model space: metres, soles at z = 0, the figure faces -Y, the character's LEFT is +X.
"""
import math
import numpy as np
import bpy

X3 = np.array([1.0, 0.0, 0.0]); Y3 = np.array([0.0, 1.0, 0.0]); Z3 = np.array([0.0, 0.0, 1.0])


def nrm(v):
    v = np.asarray(v, float); n = np.linalg.norm(v)
    return v / n if n > 1e-12 else v


def smooth01(x):
    x = np.clip(x, 0.0, 1.0)
    return x * x * (3 - 2 * x)


def sring(c, rx, ry, ax, ay, n=24, p=2.0, t0=0.0):
    """superellipse ring: c + rx*C(t)*ax + ry*S(t)*ay ; p = 2 ellipse, larger = boxier."""
    t = t0 + np.linspace(0, 2 * math.pi, n, endpoint=False)
    ct, st = np.cos(t), np.sin(t)
    e = 2.0 / p
    x = rx * np.sign(ct) * np.abs(ct) ** e; y = ry * np.sign(st) * np.abs(st) ** e
    return np.asarray(c, float)[None, :] + x[:, None] * np.asarray(ax, float)[None, :] + y[:, None] * np.asarray(ay, float)[None, :]


def loft(rings, cap0=True, cap1=True, wrap=False, us=None, vs=None):
    """rings (K, n, 3) -> verts, faces, uvs (per face list of (u, v)). wrap closes the K direction (torus)."""
    R = np.asarray(rings, float); K, n, _ = R.shape
    V = R.reshape(-1, 3).tolist(); F = []; UV = []
    us = np.linspace(0, 1, n + 1) if us is None else np.asarray(us, float)
    vs = (np.linspace(0, 1, K + (1 if wrap else 0)) if vs is None else np.asarray(vs, float))
    kk = K if wrap else K - 1
    for k in range(kk):
        k2 = (k + 1) % K
        for j in range(n):
            j2 = (j + 1) % n
            F.append((k * n + j, k * n + j2, k2 * n + j2, k2 * n + j))
            UV.append(((us[j], vs[k]), (us[j + 1], vs[k]), (us[j + 1], vs[k + 1]), (us[j], vs[k + 1])))
    if not wrap:
        if cap0:
            ci = len(V); V.append(R[0].mean(0).tolist())
            for j in range(n):
                j2 = (j + 1) % n
                F.append((ci, j2, j)); UV.append(((0.5, vs[0]),) * 3)
        if cap1:
            ci = len(V); V.append(R[-1].mean(0).tolist()); b = (K - 1) * n
            for j in range(n):
                j2 = (j + 1) % n
                F.append((ci, b + j, b + j2)); UV.append(((0.5, vs[-1]),) * 3)
    return np.array(V), F, UV


def frames_along(path, up):
    """tangents and a twist-free normal / binormal along a polyline, seeded with `up`."""
    P = np.asarray(path, float); K = len(P)
    T = np.zeros_like(P)
    T[1:-1] = P[2:] - P[:-2]; T[0] = P[1] - P[0]; T[-1] = P[-1] - P[-2]
    T = np.array([nrm(t) for t in T])
    N = np.zeros_like(P); B = np.zeros_like(P)
    u = np.asarray(up, float)
    for k in range(K):
        u = u - T[k] * np.dot(u, T[k])
        if np.linalg.norm(u) < 1e-6:
            u = np.cross(T[k], X3)
            if np.linalg.norm(u) < 1e-6: u = np.cross(T[k], Y3)
        u = nrm(u); N[k] = u; B[k] = np.cross(T[k], u)
    return T, N, B


def sweep(path, rx, ry, up=Z3, n=20, p=2.0, round0=True, round1=True, m=4, t0=0.0, sharp1=False):
    """tube along a path. Cross-section: rx along the binormal (T x up), ry along `up`. Round ends are half ellipsoids."""
    P = np.asarray(path, float); K = len(P)
    rx = np.broadcast_to(np.asarray(rx, float), (K,)).copy(); ry = np.broadcast_to(np.asarray(ry, float), (K,)).copy()
    T, N, B = frames_along(P, up)
    rings = []
    if round0:
        r0 = min(rx[0], ry[0])
        for i in range(m, 0, -1):
            a = (i / (m + 0.35)) * math.pi / 2
            rings.append(sring(P[0] - T[0] * r0 * math.sin(a), rx[0] * math.cos(a), ry[0] * math.cos(a), B[0], N[0], n, p, t0))
    for k in range(K):
        rings.append(sring(P[k], rx[k], ry[k], B[k], N[k], n, p, t0))
    if round1 and not sharp1:
        r1 = min(rx[-1], ry[-1])
        for i in range(1, m + 1):
            a = (i / (m + 0.35)) * math.pi / 2
            rings.append(sring(P[-1] + T[-1] * r1 * math.sin(a), rx[-1] * math.cos(a), ry[-1] * math.cos(a), B[-1], N[-1], n, p, t0))
    return loft(np.array(rings))


def sellipsoid(c, radii, ax=X3, ay=Y3, az=Z3, n=24, k=14, p=2.0, q=2.0):
    """superellipsoid: ring exponent p (in the ax, ay plane), profile exponent q along az."""
    c = np.asarray(c, float); rings = []
    for i in range(k):
        a = -math.pi / 2 + (i + 0.5) / k * math.pi
        ca, sa = math.cos(a), math.sin(a)
        e = 2.0 / q
        rr = abs(ca) ** e; zz = math.copysign(abs(sa) ** e, sa)
        rings.append(sring(c + np.asarray(az, float) * radii[2] * zz, radii[0] * rr, radii[1] * rr, ax, ay, n, p))
    return loft(np.array(rings))


def bezier2(p0, p1, p2, k=10):
    t = np.linspace(0, 1, k)[:, None]
    return (1 - t) ** 2 * np.asarray(p0, float) + 2 * t * (1 - t) * np.asarray(p1, float) + t ** 2 * np.asarray(p2, float)


def catmull(pts, k=8):
    P = np.asarray(pts, float); out = []
    Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]])
    for i in range(len(P) - 1):
        p0, p1, p2, p3 = Q[i], Q[i + 1], Q[i + 2], Q[i + 3]
        for j in range(k):
            t = j / k
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    out.append(P[-1])
    return np.array(out)


class MeshBuilder:
    """collects parts; build() -> one mesh object with vertex groups, a point colour attribute `col`, UV map, material slots."""

    def __init__(self, name):
        self.name = name; self.V = []; self.F = []; self.UV = []; self.MI = []; self.COL = []; self.W = []; self.OW = []; self.nv = 0
        self.mats = []

    def slot(self, mat):
        if mat not in self.mats: self.mats.append(mat)
        return self.mats.index(mat)

    def add(self, part, mat, col=(1, 1, 1), weights=None, ow=1.0):
        """part = (verts, faces, uvs); weights = {"bone": 1.0} or callable(P (N,3)) -> {"bone": (N,) array}."""
        V, F, UV = part; V = np.asarray(V, float)
        # outward orientation: signed volume must be positive
        vol = 0.0
        for f in F:
            a = V[f[0]]
            for i in range(1, len(f) - 1):
                vol += np.dot(a, np.cross(V[f[i]], V[f[i + 1]]))
        flip = vol < 0
        mi = self.slot(mat)
        for f, uv in zip(F, UV):
            if flip: f = tuple(reversed(f)); uv = tuple(reversed(uv))
            self.F.append(tuple(i + self.nv for i in f)); self.UV.append(uv); self.MI.append(mi)
        self.V.append(V); self.COL.append(np.tile(np.asarray(list(col)[:3] + [1.0], float), (len(V), 1)))
        w = weights(V) if callable(weights) else {k: np.full(len(V), float(v)) for k, v in (weights or {}).items()}
        self.W.append(w); self.nv += len(V); self.OW.append(np.broadcast_to(np.asarray(ow, float), (len(V),)).copy())      # ow: one number or one per vertex
        return self

    def build(self, collection=None):
        V = np.vstack(self.V); me = bpy.data.meshes.new(self.name)
        me.from_pydata(V.tolist(), [], self.F)
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
        me.polygons.foreach_set("material_index", self.MI)
        uvl = me.uv_layers.new(name="UVMap")
        flat = [c for uv in self.UV for pt in uv for c in pt]
        uvl.data.foreach_set("uv", flat)
        ca = me.color_attributes.new("col", "FLOAT_COLOR", "POINT")
        ca.data.foreach_set("color", np.vstack(self.COL).reshape(-1).tolist())
        oa = me.attributes.new("ow", "FLOAT", "POINT"); oa.data.foreach_set("value", np.concatenate(self.OW).tolist())      # outline weight
        for m in self.mats: me.materials.append(m)
        me.update(); me.validate()
        ob = bpy.data.objects.new(self.name, me)
        (collection or bpy.context.scene.collection).objects.link(ob)
        off = 0; groups = {}
        for V1, w in zip(self.V, self.W):
            tot = np.zeros(len(V1))
            for k, a in w.items(): tot += a
            tot[tot < 1e-9] = 1.0
            for k, a in w.items():
                g = groups.get(k) or ob.vertex_groups.new(name=k); groups[k] = g
                a = a / tot
                for i in np.nonzero(a > 1e-4)[0]:
                    g.add([int(off + i)], float(a[i]), "REPLACE")
            off += len(V1)
        return ob
