"""Shatter a round mirror into irregular glass shards and write one OBJ per shard (offline tool, NOT used at runtime).

Fracture model: an impact point near the centre, RADIAL cracks at jittered angles, and two jagged RING cracks. Each cell
(wedge or ring sector) is a convex-ish polygon with jittered corners; long cells are sometimes split into a sliver + a
triangle. Every shard is written centred on its own centroid, lying flat in the OBJ X/Y plane (Z = 0), with two material
groups: "Face" (the glass polygon, double-sided at the material level) and "Edge" (a thin strip just inside the perimeter
for the bright outline). A JSON manifest stores each shard's home position (centroid, cm) so the Facet can reassemble the
mirror from its sweet spot.

Usage: python Tools/gen_mirror_shards.py <out_dir>
"""
import json
import math
import os
import sys

import numpy as np

RADIUS = 60.0          # mirror radius, cm
RADIAL_CRACKS = 11
RING_RADII = (0.32, 0.68)
EDGE_W = 0.7           # outline strip width, cm
JITTER = 0.06          # corner jitter (fraction of radius)
SEED = 3


def jitter(rng, p, amt):
    return p + rng.normal(0, amt, 2)


def polygon_area(poly):
    x, y = poly[:, 0], poly[:, 1]
    return 0.5 * (np.dot(x, np.roll(y, -1)) - np.dot(y, np.roll(x, -1)))


def write_obj(path, poly):
    """poly: (n,2) CCW points relative to the centroid. Face = fan; Edge = inset strip."""
    n = len(poly)
    c = poly.mean(axis=0)
    inset = []
    for p in poly:
        d = c - p
        L = np.linalg.norm(d)
        inset.append(p + d / max(L, 1e-6) * min(EDGE_W, 0.35 * L))
    inset = np.array(inset)
    lines = ['# mirror shard', 'mtllib shard.mtl']
    verts = list(poly) + list(inset)
    for v in verts:
        lines.append('v %.4f %.4f 0.0' % (v[0], v[1]))
    # UVs: planar (cm / 100) so materials could use them
    for v in verts:
        lines.append('vt %.5f %.5f' % (v[0] / 100.0 + 0.5, v[1] / 100.0 + 0.5))
    lines.append('vn 0 0 1')
    lines.append('usemtl Face')
    for i in range(1, n - 1):
        a, b, cc = 1, i + 1, i + 2
        lines.append('f %d/%d/1 %d/%d/1 %d/%d/1' % (a, a, b, b, cc, cc))
    lines.append('usemtl Edge')
    for i in range(n):
        j = (i + 1) % n
        o0, o1, i0, i1 = i + 1, j + 1, n + i + 1, n + j + 1
        lines.append('f %d/%d/1 %d/%d/1 %d/%d/1' % (o0, o0, o1, o1, i1, i1))
        lines.append('f %d/%d/1 %d/%d/1 %d/%d/1' % (o0, o0, i1, i1, i0, i0))
    with open(path, 'w') as f:
        f.write('\n'.join(lines) + '\n')


def main(out_dir):
    os.makedirs(out_dir, exist_ok=True)
    rng = np.random.default_rng(SEED)
    impact = rng.normal(0, RADIUS * 0.08, 2)
    # shared crack lattice: even-ish radial angles, jittered once per (crack, ring) so neighbouring shards tile exactly
    step = 2 * math.pi / RADIAL_CRACKS
    angles = np.array([k * step + rng.uniform(-0.3, 0.3) * step for k in range(RADIAL_CRACKS)])
    ring_r = [r * RADIUS for r in RING_RADII]
    lattice = {}
    for k, a in enumerate(angles):
        for ri, rad in enumerate(ring_r):
            p = np.array([math.cos(a) * rad, math.sin(a) * rad])
            lattice[(k, ri)] = jitter(rng, p, RADIUS * JITTER)
        lattice[(k, len(ring_r))] = np.array([math.cos(a) * RADIUS, math.sin(a) * RADIUS])

    def rim(a0, a1, n=3):
        return [np.array([math.cos(a) * RADIUS, math.sin(a) * RADIUS]) for a in np.linspace(a0, a1, n + 2)[1:-1]]

    cells = []
    for k in range(RADIAL_CRACKS):
        k1 = (k + 1) % RADIAL_CRACKS
        a0, a1 = angles[k], angles[k1] + (2 * math.pi if k1 == 0 else 0)
        # inner wedge: impact -> first ring
        cells.append(np.array([impact, lattice[(k, 0)], lattice[(k1, 0)]]))
        for ri in range(len(ring_r)):
            outer = ri + 1
            poly = [lattice[(k, ri)], lattice[(k, outer)]]
            if outer == len(ring_r):
                poly += rim(a0, a1)
            poly += [lattice[(k1, outer)], lattice[(k1, ri)]]
            poly = np.array(poly)
            if polygon_area(poly) < 0:
                poly = poly[::-1]
            if len(poly) == 4 and rng.random() < 0.45:   # split into a sliver + a triangle
                cells.append(poly[[0, 1, 2]])
                cells.append(poly[[0, 2, 3]])
            else:
                cells.append(poly)
    for i, c in enumerate(cells):
        if polygon_area(c) < 0:
            cells[i] = c[::-1]
    manifest = []
    for i, poly in enumerate(cells):
        c = poly.mean(axis=0)
        name = 'SM_MirrorShard_%02d' % i
        write_obj(os.path.join(out_dir, name + '.obj'), poly - c)
        manifest.append({'name': name, 'home': [round(float(c[0]), 3), round(float(c[1]), 3)], 'verts': len(poly)})
    with open(os.path.join(out_dir, 'shard.mtl'), 'w') as f:
        f.write('newmtl Face\nKd 0.8 0.9 1.0\nnewmtl Edge\nKd 1 1 1\n')
    with open(os.path.join(out_dir, 'manifest.json'), 'w') as f:
        json.dump({'radius': RADIUS, 'shards': manifest}, f, indent=1)
    print(len(cells), 'shards ->', out_dir)


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else 'MirrorShards')
