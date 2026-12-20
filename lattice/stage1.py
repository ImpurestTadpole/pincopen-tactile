import trimesh, numpy as np, manifold3d as mf, fast_simplification, shapely
from shapely.geometry import Point
def M(m): return mf.Manifold(mf.Mesh(np.asarray(m.vertices,np.float32),np.asarray(m.faces,np.uint32)))
def T(R): g=R.to_mesh(); return trimesh.Trimesh(np.asarray(g.vert_properties)[:,:3],np.asarray(g.tri_verts))
A=np.load('A.npy'); Ai=np.linalg.inv(A); GY=0.507   # grip face plane, finger frame
S=trimesh.load('soft_filled_print.stl'); Ms=M(S)
e=trimesh.load('envelope_s.stl'); parts=sorted(e.split(only_watertight=False),key=lambda p:-abs(p.volume))
for p in parts[1:]:
    if p.volume>0: p.invert()
E=M(trimesh.util.concatenate(parts)); print('envelope',round(E.volume(),1))
L=(M(trimesh.load('latt_v13_raw_s.stl'))-M(trimesh.load('crease_void.stl')))^Ms
P=np.load('pouch_v13e.npy'); WALL=0.8; rc=2.5/np.cos(np.pi/128); shell=None; cav=None
for c in P:
    o=trimesh.creation.cylinder(radius=2.5+WALL,height=2.3+2*WALL,sections=128); o.apply_translation(c)
    i=trimesh.creation.cylinder(radius=rc,height=2.3,sections=128); i.apply_translation(c)
    shell=M(o) if shell is None else shell+M(o); cav=M(i) if cav is None else cav+M(i)
out=(L+(E^Ms)+(shell^Ms))-cav
parts=out.decompose(); vols=np.array([p.volume() for p in parts])
for k,p in enumerate(parts):
    if 0<vols[k]<0.5*vols.max(): out=out-p
print('floaters dropped',int(((vols>0)&(vols<0.5*vols.max())).sum()))
T(out).export('stage1.stl')
