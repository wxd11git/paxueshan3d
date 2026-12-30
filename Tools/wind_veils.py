import bpy, random, json, math
import numpy as np
from pathlib import Path
from mathutils import Vector
from math import sin,cos,pi,exp
root=Path(__file__).resolve().parents[1]/'SourceArt'
random.seed(425)
R=random.uniform
bpy.ops.object.select_all(action='DESELECT')
def save(obj,name):
    obj.select_set(True)
    bpy.context.view_layer.objects.active=obj
    bpy.ops.export_scene.fbx(filepath=str(root/(name+'.fbx')),use_selection=True,object_types={'MESH'},axis_forward='-Y',axis_up='Z',apply_unit_scale=True,bake_anim=False,mesh_smooth_type='FACE')
    obj.select_set(False)
def mesh(name,xyz,faces,ids,materials,smooth=False):
    data=bpy.data.meshes.new(name)
    data.from_pydata(xyz,[],faces)
    for key in materials:data.materials.append(bpy.data.materials.new('AL_'+key))
    data.polygons.foreach_set('material_index',np.array(ids,dtype=np.int32))
    data.polygons.foreach_set('use_smooth',np.full(len(faces),smooth,dtype=bool))
    data.update()
    obj=bpy.data.objects.new(name,data)
    bpy.context.collection.objects.link(obj)
    return obj
# Furniture, textile and pine details.
verts=[];polys=[];ids=[];slots=[]
def add(points,faces,key):
    start=len(verts)
    verts.extend(points)
    polys.extend(tuple(start+i for i in face) for face in faces)
    if key not in slots:slots.append(key)
    ids.extend([slots.index(key)]*len(faces))
def stick(a,b,r,c,n=7,r2=None):
    a,b=Vector(a),Vector(b)
    axis=(b-a).normalized()
    i=axis.orthogonal().normalized()
    j=axis.cross(i)
    ring=[i*cos(t*2*pi/n)+j*sin(t*2*pi/n) for t in range(n)]
    points=[p+v*rr for p,rr in [(a,r),(b,r if r2 is None else r2)] for v in ring]
    add(points,[(k,(k+1)%n,n+(k+1)%n,n+k) for k in range(n)]+[tuple(reversed(range(n))),tuple(range(n,2*n))],c)
def box(x,y,z,dx,dy,dz,c):
    add([(x+dx*a/2,y+dy*b/2,z+dz*d/2) for d in [-1,1] for a,b in [(-1,-1),(1,-1),(1,1),(-1,1)]],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],c)
def ball(x,y,z,r,c):
    stick((x,y,z-r),(x,y,z),r*.32,c,8,r)
    stick((x,y,z),(x,y,z+r),r,c,8,r*.32)
def path(d):
    return -6.25+0.24*(d-4)+1.65*np.sin((d-4)*.223)-.005*(d-4)
def altitude(d):
    return 1.68+.485*(np.minimum(d,46)-4)+.23*np.sin((d-4)*.52)

# Sample across the path at boot-scale intervals and expand gradually into the gullies.
random.seed(811)
rng=np.random.default_rng(331)
def smooth(u):
    u=np.clip(u,0,1)
    return u*u*(3-2*u)
def value(x,y):
    m=np.floor(x).astype(int);n=np.floor(y).astype(int)
    fx=smooth(x-m);fy=smooth(y-n)
    a=rng.normal(size=(509,509))
    return (a[m,n]*(1-fx)+a[m+1,n]*fx)*(1-fy)+(a[m,n+1]*(1-fx)+a[m+1,n+1]*fx)*fy
def height(d,v):
    y=path(np.minimum(d,46))+v
    end=np.maximum(0,d-46)
    width=1.25+.33*np.sin(d*.59+.31*v)+.25*np.sin(d*.36+2.3)+.65*smooth((d-41)/3.5)
    side=np.hypot(v,end)
    wind=np.sin(4.8*v+1.1*d+1.6*np.sin(d*.43))
    snow=.018*wind+.012*np.cos(1.24*d+1.8*v)
    # Alternating left and right boot depressions
    step=np.round(d/.592)
    sway=.18*np.sin(d*.72)+.123*np.cos(pi*step)
    sole=np.hypot((d-step*.592)/.153,(v-sway)/.077)
    snow-=.026*smooth((1.23-sole)*2.55)*smooth((d-4)*2)*smooth((46-d)*2)
    lip=.19+.14*np.sin(d*.84+v*.9)+.052*np.sin(d*.48+v*2.2)
    cornice=lip*np.exp(-((side-width)/.54)**2)+.074*np.exp(-((side-.92)/.3)**2)
    apron=np.maximum(side-width,0)
    r=smooth((side-.93)*.55)
    snow+=r*(.04*np.cos(d*3+v*1.17)+.055*wind)
    rock=0.
    for scale,amp in [(8.7,2.4),(3.7,1.31),(1.5,.55),(.65,.23),(.28,.095)]:
        q=value((d+.28*v)/scale,(v*.78+.44*d)/scale)
        rock+=amp*(.6-abs(q))
    # Two rolling shoulders either side of an asymmetrical arête
    slope=.64+.18*np.sin(d*.28+v*.036)+.075*np.cos(v*.72+d*.63)
    Z=altitude(d)+snow+cornice-slope*apron**1.12+rock*smooth((side-1.57)/6)
    Z-=np.maximum(5.3-d,0)**2*.69
    Z-=np.maximum(0,12-d)*np.clip((side-1.55)*.21,0,1)
    Z-=np.maximum(0,d-69)*.62
    Z-=np.maximum(0,side-27)*.46
    return Z
dd=np.r_[np.linspace(3,49,901),np.linspace(49.38,90,109)]
vv=np.r_[np.linspace(0,.68,27),np.linspace(.72,2.74,43),np.linspace(2.84,7.1,38),np.linspace(7.3,18,34),np.linspace(18.6,58,50)]
vv=np.r_[-vv[:0:-1],vv]
D,V=np.meshgrid(dd,vv)
Y=path(np.minimum(D,46))+V
Z=height(D,V)
width=D.shape[1]
k=np.arange(D.size).reshape(D.shape)[:-1,:-1].ravel()
tris=np.stack([k,k+width,k+width+1,k,k+width+1,k+1],axis=1).reshape(-1,3)
def ground(d,v):
    j=min(len(dd)-2,max(0,np.searchsorted(dd,d)-1))
    i=min(len(vv)-2,max(0,np.searchsorted(vv,v)-1))
    return np.interp(v,vv[i:i+2],[np.interp(d,dd[j:j+2],Z[r,j:j+2]) for r in [i,i+1]])
def spot(d,v):
    return Vector((-d,float(path(min(46,d)))+v,float(ground(d,v))))
# Sparse crossed sheets above the snow and in the basin. Opacity is driven by world position.
idx=np.arange(D.size).reshape(D.shape)
# Omit the footprints for the wind surface
idx=idx[(np.abs(vv)<9.) & (np.arange(len(vv))%4==0),:][:,::5]
idx=idx[:,dd[::5]<49.1]
def carpet(key,A,B,C):
    w=A.shape[1]
    t=np.arange(A.size).reshape(A.shape)[:-1,:-1].ravel()
    faces=np.stack([t,t+w,t+w+1,t,t+w+1,t+1],1).reshape(-1,3)
    add(np.stack([A,B,C],2).reshape(-1,3).tolist(),faces.tolist(),key)
for h in [.074,.205,.372]:
    carpet('Spume',-D.ravel()[idx],Y.ravel()[idx],Z.ravel()[idx]+h)
for h in [-7.,-3.5,-1.,1.75,4.1,7.05,9.1]:
    a,b=np.meshgrid(np.linspace(-158,158,82),np.linspace(-145,145,82))
    carpet('ValleyMist',-a,b,h+.95*np.sin(.12*a+.05*b+h*.21)+.58*np.sin(.18*b-.085*a+.3*h))
save(mesh('WindVeils',verts,polys,ids,slots,True),'WindVeils')
print('RESULT veils',len(polys))

