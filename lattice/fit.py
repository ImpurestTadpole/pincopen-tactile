import trimesh,numpy as np,manifold3d as mf
def M(m): return mf.Manifold(mf.Mesh(np.asarray(m.vertices,np.float32),np.asarray(m.faces,np.uint32)))
P0=trimesh.load('soft_v13_pad_v10coords.stl'); P0.apply_translation([0,0,1]); F=trimesh.load('../print/Frame_PETGF_print_v13h.stl'); Mf=M(F)
Mp0=M(P0); print('overlap before frame subtract',round((Mp0^Mf).volume(),1))
Mp=Mp0-Mf
for p in Mp.decompose():
    if 0<p.volume()<0.5: Mp=Mp-p
g=Mp.to_mesh(); P=trimesh.Trimesh(g.vert_properties[:,:3],g.tri_verts); P.export('pad_print.stl')
print('pad vol',round(Mp.volume(),1),'bodies',[round(p.volume(),1) for p in Mp.decompose() if abs(p.volume())>0.5])
print('clash pad∩frame mm3',round((Mp^Mf).volume(),3))
# contact: pad bottom-facing faces and frame up-facing faces near each other
pts,fi=trimesh.sample.sample_surface_even(F,60000); n=F.face_normals[fi]
import igl
d=np.abs(igl.signed_distance(pts.astype(np.float64),np.asarray(P.vertices,np.float64),np.asarray(P.faces,np.int64))[0])
zone=(pts[:,0]>14)&(pts[:,2]>4.5)
bond=zone&(d<0.05); gap=zone&(d>=0.05)&(d<0.6)&(np.abs(n[:,1])<0.9)
print('frame surface bonded to TPU mm2 ~',round(bond.sum()/len(pts)*F.area,1),' near-miss gaps (0.05-0.6 mm) mm2 ~',round(gap.sum()/len(pts)*F.area,2))
if gap.any(): print(' gap spots',np.unique(np.round(pts[gap],0),axis=0)[:15].tolist())
# keys wrapped: TPU on both flanks of each dovetail
for nm,x0,x1,zk in [('heel key',16.36,21.36,8.5),('tip key',45.09,50.05,6.9)]:
    for x in (x0-0.15,x1+0.15):
        c=Mp^M(trimesh.creation.box(bounds=[[x-0.1,2,zk-0.2],[x+0.1,20,zk+0.2]])); print(nm,'TPU at flank x %.2f: %.2f'%(x,c.volume()/(0.2*18*0.4)))
# keep-out zones
ko={'pivot Ext':trimesh.creation.cylinder(4.9,30,transform=trimesh.transformations.translation_matrix([4.75,11.225,8.75])@trimesh.transformations.rotation_matrix(np.pi/2,[1,0,0])),
    'pivot Int':trimesh.creation.cylinder(4.9,30,transform=trimesh.transformations.translation_matrix([8.683,11.225,19.556])@trimesh.transformations.rotation_matrix(np.pi/2,[1,0,0])),
    'connector pocket':trimesh.creation.box(bounds=[[0,6.4,3.9],[20,16.1,7.2]]),
    'board slot':trimesh.creation.box(bounds=[[12,1.1,1.85],[44.9,21.3,3.95]]),
    'wire channel':trimesh.creation.box(bounds=[[9.76,16.0,4.75],[14.61,22.5,7.05]])}
for k,b in ko.items(): print('TPU in',k,round((Mp^M(b)).volume(),3))
for f in ['eflesh_5x_board_keepout.stl','jst_sh4_plug_keepout.stl']:
    m=trimesh.load(f); m.apply_translation([0,0,1]); print(f.split('/')[-1],'clash with TPU',round((M(m)^Mp).volume(),3))
print('pad bounds',P.bounds.round(2).tolist())
