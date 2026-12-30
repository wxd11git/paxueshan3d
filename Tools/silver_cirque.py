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

# Fissured north wall, two hanging glaciers and a corniced knife edge facing the trail.
rng=np.random.default_rng(789)

def fb(x,y):
    xi=np.floor(x).astype(int);yi=np.floor(y).astype(int)
    b=rng.standard_normal((997,997))
    x=x-xi;y=y-yi
    x=x*x*(3-2*x);y=y*y*(3-2*y)
    return (b[xi,yi]*(1-x)+b[xi+1,yi]*x)*(1-y)+(b[xi,yi+1]*(1-x)+b[xi+1,yi+1]*x)*y

x=np.linspace(65,203,476)
y=np.linspace(-116,107,717)
D,T=np.meshgrid(x,y)
X=-D
Y=T
def cut(f,s):
    return fb((X+T*.26)/f,(T-X*.29)/s)
line=Y+2.4*cut(23,34)+1.6*cut(9,13)
# Each transverse ridge leans as it approaches the headwall
def spine(d,y,h,frontal,back,across,drift):
    ridge=X+d+np.sin(Y*.11+d)*2+cut(24,29)*3
    across_y=line-y+ridge*drift
    q=ridge*ridge/(4+np.abs(ridge))
    z=h-np.abs(across_y)*across-np.where(ridge>0,frontal,back)*q
    return z
Z=np.maximum.reduce([
    spine(147,19,83,1.10,1.65,1.28,.34),
    spine(141,28,76,1.28,1.7,1.38,.41),
    spine(134,9,66,1.27,1.3,1.75,-.42),
    spine(159,-24,65,.99,1.66,.93,-.29),
    spine(134,-33,52,1.02,1.31,1.41,-.17),
    spine(125,49,47,1.24,1.15,.89,.15),
    spine(124,-72,39,1.04,1.86,1.04,.38),
    spine(146,77,41,.86,1.44,.91,.33)
])
# Glacial shoulders and transverse buttresses.
Z=np.maximum.reduce([Z,
    spine(118,24,53,.93,1.11,1.26,-.52),
    spine(113,5,44,.82,1.37,.84,.39),
    spine(106,-14,38,.84,1.06,1.28,.64),
    spine(99,42,32,.76,.72,1.06,-.55),
    spine(138,58,61,1.15,1.32,1.23,.28),
    spine(125,-48,52,1.1,1.3,1.42,-.32)])
Z+=.52*cut(25,18)*4
for wavelength,amp in [(18,7.6),(8,4.5),(4,2.58),(2,1.43),(.85,.67),(.47,.22)]:
    crevasse=fb((X+T*.13)/wavelength,(T+X*.37+1.8*cut(17,16))/wavelength*1.45)
    Z+=amp*(.49-np.abs(crevasse))
# Eroded ledges break up the vertical faces. Wind fills concave slopes.
Z+=.81*np.sin(Z*.94+Y*.26+X*.19+cut(8,9))+.35*np.sin(2.63*Z+Y*.46)
for i in range(4):
    mean=(np.roll(Z,1,0)+np.roll(Z,-1,0)+np.roll(Z,1,1)+np.roll(Z,-1,1))*.25
    Z+=.88*np.maximum(0,mean-Z)
Z-=np.clip((np.abs(T)-82),0,None)*2.5+np.clip((96-D),0,None)*1.75
Z-=np.maximum(D-177,0)
W=X.shape[1]
k=np.arange(X.size).reshape(X.shape)[:-1,:-1].ravel()
faces=np.stack([k,k+W,k+W+1,k,k+W+1,k+1],1).reshape(-1,3)
obj=mesh('SilverCirque',np.stack([X,Y,Z],2).reshape(-1,3).tolist(),faces.tolist(),[0]*len(faces),['Far_ice'],True)
save(obj,'SilverCirque')
print('RESULT heights',Z.min(),Z.max())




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
    base=7.1+.08*(y-54)+drift+.54*cos(x*.69+y*.54)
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
    for j in range(total//6):
        cx=R(x0,x1);cy=R(y0,y1)
        H=R(2.4,5.15)
        for i in range(random.randint(4,10)):
            x=cx+random.gauss(0,2.8);y=cy+random.gauss(0,2.45)
            if not(x0+1<x<x1-1 and y0+1<y<y1-1): continue
            z=f(x,y)
            if z<-.6:continue
            h=H*R(.49,1.25)
            lean=R(-.08,.08)
            stick((x,y,z-h*.3),(x+lean*h,y,z+h),h*.036,'Walnut',5,.008*h)
            for level in range(8):
                t=level*.113+.11
                a=t*6.8+R(0,.31)
                for k in range(6):
                    ang=a+k*1.047+R(-.19,.19)
                    r=h*(.254-.191*t)*R(.69,1.25)
                    b=Vector((-sin(ang),cos(ang),0))*r*.42
                    tip=Vector((cos(ang),sin(ang),-R(.47,.91)))*r
                    o=Vector((x+lean*h*t,y,z+h*t))
                    v=Vector((0,0,r*.24))
                    m=o+tip*.64
                    add([o,m-b,o+tip,m+b,m-v],[(0,1,4),(1,2,4),(2,3,4),(3,0,4)],'Fir_needles')
                    add([o+v*.51,m-b,o+tip+v*.23,m+b,m+v],[(0,1,4),(1,2,4),(2,3,4),(3,0,4)],'Wind_packed_snow')
relief(height,-87,-30,18,92,392)
relief(height,30,87,18,92,378)
relief(south,-92,92,-98,-24,1512)
save(mesh('SnowWoods',verts,polys,ids,slots,True),'SnowWoods')
print('RESULT',len(polys),slots)

