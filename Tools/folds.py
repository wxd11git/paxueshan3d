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
# Folded foothills soften the slope breaks at the edges of the village.
random.seed(4420)
def height(x,y):
    a=abs(x)
    drift=1.6*cos(.152*x+.088*y)+1.05*sin(.31*y-.26*x)+.72*cos(.28*x+.37*y)+.25*sin(.95*y+.31*x)
    base=8.4+.08*(y-54)+drift+.54*cos(x*.69+y*.54)
    if x<0:
        base+=2.84*exp(-((x+49)**2+(y-64)**2)/68.)
    return base-max(0,43.-a)*2.49-max(0,a-49-.09*(y-52))*.59-max(0,55-y)*.69-max(0,y-66)*.87
def south(x,y):
    return 3.8+3.5*cos(x*.119+y*.026)+2.8*sin(.142*y-.119*x)+.94*sin(.61*x+.22*y)+.38*cos(x*1.14-y*.513)-max(0,y+45)*1.43-max(0,-y-61)*.8-max(0,abs(x)-59)*.9
def relief(f,x0,x1,y0,y1,total):
    w=int((x1-x0)*1.65)
    h=int((y1-y0)*1.65)
    points=[(x,y,f(x,y)) for y in np.linspace(y0,y1,h) for x in np.linspace(x0,x1,w)]
    faces=[(j*w+i,j*w+i+1,(j+1)*w+i+1,(j+1)*w+i) for j in range(h-1) for i in range(w-1)]
    add(points,faces,'Sunlit_glacier')
    for i in range(total):
        x=R(x0,x1);y=R(y0,y1)
        z=f(x,y)
        if z<-.8:continue
        H=R(1.3,4.52)
        stick((x,y,z-.6),(x,y,z+.84*H),H*.037,'Walnut',5,H*.016)
        for j in range(5):
            s=H*(.215-.032*j)
            v=z+H*(j*.16+.054)
            stick((x,y,v),(x,y,v+.26*H),s,'Fir_needles',6,s*.11)
            stick((x,y,v+.049*H),(x,y,v+.309*H),s*.935,'Wind_packed_snow',6,.013)
relief(height,-87,-30,18,92,430)
relief(height,30,87,18,92,361)
relief(south,-92,92,-98,-24,1750)
save(mesh('ValleyFolds',verts,polys,ids,slots,True),'ValleyFolds')
print('RESULT',len(polys),slots)

