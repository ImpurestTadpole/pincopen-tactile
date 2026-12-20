"""Make light meshes for envelope.py (run once, before envelope.py).
soft_filled_print_wn.stl : pad volume, simplified to ~4000 faces
frame_print_wn.stl       : frame clipped to the pad box + 3 mm, simplified
"""
import numpy as np, trimesh, fast_simplification as fs, manifold3d as mf

def simplify(m, n):
    if len(m.faces) <= n: return m
    v, f = fs.simplify(np.asarray(m.vertices, np.float32), np.asarray(m.faces, np.int32), 1 - n / len(m.faces))
    return trimesh.Trimesh(v, f)

def M(m): return mf.Manifold(mf.Mesh(np.asarray(m.vertices, np.float32), np.asarray(m.faces, np.uint32)))

S = trimesh.load('soft_filled_print.stl')
simplify(S, 4000).export('soft_filled_print_wn.stl')
F = trimesh.load('frame_print.stl')
lo, hi = S.bounds[0] - 3, S.bounds[1] + 3
g = (M(F) ^ M(trimesh.creation.box(bounds=[lo, hi]))).to_mesh()
Fc = trimesh.Trimesh(np.asarray(g.vert_properties)[:, :3], np.asarray(g.tri_verts))
simplify(Fc, 3500).export('frame_print_wn.stl')
print('done')
