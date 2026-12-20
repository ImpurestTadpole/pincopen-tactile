import trimesh, numpy as np, manifold3d as mf, fast_simplification, shapely
from shapely.geometry import Point
def M(m): return mf.Manifold(mf.Mesh(np.asarray(m.vertices,np.float32),np.asarray(m.faces,np.uint32)))
def T(R): g=R.to_mesh(); return trimesh.Trimesh(np.asarray(g.vert_properties)[:,:3],np.asarray(g.tri_verts))
A=np.load('A.npy'); Ai=np.linalg.inv(A); GY=0.507   # grip face plane, finger frame
S=trimesh.load('soft_filled_print.stl'); Ms=M(S)
P=np.load('pouch_v13e.npy'); WALL=0.8; rc=2.5/np.cos(np.pi/128)
out=M(trimesh.load('stage1.stl'))
# top skin 1.2 mm under the new grip face
b=trimesh.creation.box(bounds=[[30,GY-1.2,-20],[100,GY+0.4,20]]); b.apply_transform(A); out=out+(Ms^M(b))
# studs
Sf=S.copy(); Sf.apply_transform(Ai); sec=Sf.section(plane_origin=[0,GY-0.1,0],plane_normal=[0,1,0])
inner=shapely.unary_union([shapely.Polygon(e[:,[0,2]]) for e in sec.discrete if len(e)>3]).buffer(0).buffer(-1.2)
n=0
for kk in range(-7,8):
    z=kk*2.0*np.sqrt(3)/2
    for x in np.arange(30,100,2.0)+(1.0 if abs(kk)%2 else 0):
        if inner.contains(Point(x,z)):
            c=trimesh.creation.cylinder(radius=0.6,height=0.7,sections=20); c.apply_transform(trimesh.transformations.rotation_matrix(-np.pi/2,[1,0,0]))
            c.apply_translation([x,GY+0.15,z]); c.apply_transform(A); out=out+M(c); n+=1
# vents
for y0 in (-1.0,19.9):
    c=trimesh.creation.cylinder(radius=0.6,height=3.5,sections=24); c.apply_transform(trimesh.transformations.rotation_matrix(np.pi/2,[1,0,0])); c.apply_translation([34.4,y0+1.75,19.5]); out=out-M(c)
g=out.to_mesh(); v2,f2=fast_simplification.simplify(np.asarray(g.vert_properties)[:,:3].astype(np.float32),np.asarray(g.tri_verts).astype(np.int32),target_reduction=0.62)
R=mf.Manifold(mf.Mesh(np.asarray(v2,np.float32),np.asarray(f2,np.uint32)))
for c in P:
    sl=trimesh.creation.cylinder(radius=2.9,height=3.1,sections=128); sl.apply_translation(c)
    cv=trimesh.creation.cylinder(radius=rc,height=2.3,sections=128); cv.apply_translation(c); R=(R+M(sl))-M(cv)
print('studs',n,R.status(),'vol',round(R.volume(),1),'solid frac',round(R.volume()/S.volume,3),sorted([round(p.volume(),2) for p in R.decompose()])[:6])
Rt=T(R); Rt.export('soft_v13_pad_v10coords.stl')
F=trimesh.load('frame_print.stl')
# checks: pocket size, lattice under, cover over, PETG/TPU volumes
e=trimesh.load('envelope_s.stl'); parts=sorted(e.split(only_watertight=False),key=lambda p:-abs(p.volume))
for p in parts[1:]:
    p.invert() if p.volume>0 else None
B=trimesh.util.concatenate(parts)
for c in P:
    d=[np.linalg.norm(Rt.ray.intersects_location([c],[[np.cos(a),np.sin(a),0]])[0]-c,axis=1).min() for a in np.linspace(0,2*np.pi,36,endpoint=False)]
    hb=Rt.ray.intersects_location([c-[0,0,1.15+WALL+0.05]],[[0,0,-1]])[0][:,2]
    bond=B.ray.intersects_location([c-[0,0,2.0]],[[0,0,-1]])[0][:,2].max()
    top=c+[2.5+WALL,0,1.15+WALL]; up=S.ray.intersects_location([top],[[0,0,1]])[0][:,2].min()-top[2]
    print(np.round(c,2),'dia %.3f-%.3f'%(2*min(d),2*max(d)),'open lattice under wall %.2f'%(c[2]-1.15-WALL-bond),'TPU over wall (tip edge) %.2f'%up)
print('PETG frame vol',round(F.volume,1),' TPU part vol',round(R.volume(),1))
