import trimesh, numpy as np, manifold3d as mf, igl
from scipy.ndimage import distance_transform_edt, label, binary_dilation
from skimage.measure import marching_cubes
T=0.6; IFL=1.2; GAP=2.0; D=1.5; h=0.08
def M(m): return mf.Manifold(mf.Mesh(np.asarray(m.vertices,np.float32),np.asarray(m.faces,np.uint32)))
def mc(field,org):
    v,f,_,_=marching_cubes(np.pad(field.astype(np.float32),1),0.5,spacing=(h,h,h)); m=trimesh.Trimesh(v+org-h,f); m.fix_normals()
    if m.volume<0: m.invert()
    return m
S=trimesh.load('soft_filled_print_wn.stl'); F=trimesh.load('frame_print_wn.stl')
lo=S.bounds[0]-0.5; hi=S.bounds[1]+0.5
xs,ys,zs=[np.arange(lo[i],hi[i],h) for i in range(3)]; sh=(len(xs),len(ys),len(zs))
from skimage.draw import polygon as _poly
def wn(m):
    Mm=M(m); occ=np.zeros(sh,bool)
    for k,z in enumerate(zs):
        lay=np.zeros(sh[:2],bool)
        for ring in Mm.slice(float(z)).to_polygons():
            r=np.asarray(ring)
            if len(r)<3: continue
            rr,cc=_poly((r[:,0]-xs[0])/h,(r[:,1]-ys[0])/h,shape=sh[:2]); tmp=np.zeros(sh[:2],bool); tmp[rr,cc]=True; lay^=tmp
        occ[:,:,k]=lay
    return occ
oS=wn(S); oF=wn(F); print('occupancy done',oS.sum()*h**3,oF.sum()*h**3,flush=True)
dF=distance_transform_edt(~oF).astype(np.float32)*h
dS=distance_transform_edt(oS|(dF<=0.25)).astype(np.float32)*h      # depth below exposed surface
s=(dF-IFL)/GAP; w=D*(1-np.abs(2*np.clip(s,0,1)-1)); TN=T*np.sqrt(1+(2*D/GAP)**2)
band=dF<=IFL
fold=(s>0)&(s<1)&(dS>=w)&(dS<=w+TN)
main=(s>=1)&(dS<=T)
env=oS&(band|fold|main)
void=oS&(s>0)&(s<1)&(dS<w)                   # groove outside the fold
del dS,s,w
# leak check: air inside the envelope must not reach the outside
air=~env&~oF; lab,n=label(air)
outside=lab[0,0,0]; ctr=tuple(np.array(sh)//2)
inner=(lab==lab[ctr])
leak=lab[ctr]==outside
print('leak',leak)
if leak:
    # find thin spots: dilate the envelope 1 voxel and retry
    for it in range(1,4):
        env2=env|(binary_dilation(env,iterations=it)&oS&~void)
        lab,n=label(~env2&~oF); leak=lab[ctr]==lab[0,0,0]; print('dilate',it,'leak',leak)
        if not leak: env=env2; break
mc(env,lo).export('envelope.stl'); mc(void,lo).export('crease_void.stl')
print('env vox vol',env.sum()*h**3)
