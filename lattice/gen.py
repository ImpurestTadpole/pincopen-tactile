import json, sys, copy, os, io, contextlib, numpy as np, meshio, trimesh
MS=os.path.expanduser(os.environ.get('EFLESH_MS','~/eFlesh/microstructure'))
sys.path.insert(0, MS+'/matopt/tools/material2geometry')
from material2geometry import Material2Geometry
CLI=MS+'/microstructure_inflators/build/isosurface_inflator/cut_cells_cli'
c=float(os.environ.get('CS','6')); E_lo=float(os.environ.get('ELO','0.001')); E_hi=float(os.environ.get('EHI','0.002')); RES=os.environ.get('RES','50')
ZB=float(os.environ.get('ZB','10.5')); dz=-(ZB % c)          # shift so a cell boundary sits at the pouch bottom
nu=0.09; tag=os.environ.get('TAG','v7')
DY=float(os.environ.get('DY','0'))
S=trimesh.load('soft_filled_print.stl'); S.apply_translation([0,DY,dz]); S.export('in_shift.obj')
v=S.vertices; bb=[v.min(0),v.max(0)]
c0=list(map(int,np.ceil(bb[0]/c)-1)); c1=list(map(int,np.floor(bb[1]/c)))
with contextlib.redirect_stdout(io.StringIO()): m2g=Material2Geometry(in_path=MS+'/matopt/tools/material2geometry/0646_geo_1_coeffs.txt')
def young(k):  # k*c .. (k+1)*c in shifted z; boundary at ZB -> shifted (ZB+dz)
    return E_lo if (k+1)*c <= ZB+dz+1e-6 else E_hi
pats=[]
for i in range(c0[0],c1[0]+1):
  for j in range(c0[1],c1[1]+1):
    for k in range(c0[2],c1[2]+1):
      with contextlib.redirect_stdout(io.StringIO()): g=m2g.evaluate(nu,young(k))
      pats.append({"params":list(map(float,g)),"symmetry":"Cubic","pattern":MS+'/microstructure_inflators/data/patterns/3D/reference_wires/pattern0646.wire',"index":[i,j,k]})
json.dump(pats,open('data.json','w'))
print('cells',len(pats),'k range',c0[2],c1[2],'shift',dz)
out=f'latt_{tag}_raw.obj'
cmd=f'{CLI} -p data.json --surface in_shift.obj --gridSize {c} -o {out} -r {RES}'
print(cmd); rc=os.system(cmd); print('rc',rc)
L=trimesh.load(out); L.apply_translation([0,-DY,-dz]); L.export(f'latt_{tag}_raw.stl')
print('faces',len(L.faces),'wt',L.is_watertight,'vol',L.volume if L.is_watertight else None, 'bounds',L.bounds.round(2).tolist())
