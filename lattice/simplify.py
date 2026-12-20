"""Reduce the lattice and envelope meshes before stage1.py / stage2.py.
Usage: python simplify.py latt_v13_raw.stl 0.8   -> latt_v13_raw_s.stl
       python simplify.py envelope.stl 0.27       -> envelope_s.stl
"""
import sys, numpy as np, trimesh, fast_simplification as fs
src, keep = sys.argv[1], float(sys.argv[2])
m = trimesh.load(src)
v, f = fs.simplify(np.asarray(m.vertices, np.float32), np.asarray(m.faces, np.int32), 1 - keep)
out = src.replace('.stl', '_s.stl'); trimesh.Trimesh(v, f).export(out)
print(out, len(f), 'faces')
