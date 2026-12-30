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

x=np.linspace(65,203,356)
y=np.linspace(-116,107,603)
D,T=np.meshgrid(x,y)
X=-D
Y=T
def cut(f,s):
    return fb((X+T*.26)/f,(T-X*.29)/s)
line=Y+3.9*cut(23,34)+2.4*cut(9,13)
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
Z+=.52*cut(25,18)*4
for wavelength,amp in [(18,7.6),(8,4.5),(4,2.58),(2,1.43),(.85,.67),(.47,.22)]:
    crevasse=fb((X+T*.13)/wavelength,(T+X*.37+1.8*cut(17,16))/wavelength*1.45)
    Z+=amp*(.49-np.abs(crevasse))
Z-=np.clip((np.abs(T)-82),0,None)*2.5+np.clip((96-D),0,None)*1.75
Z-=np.maximum(D-177,0)
W=X.shape[1]
k=np.arange(X.size).reshape(X.shape)[:-1,:-1].ravel()
faces=np.stack([k,k+W,k+W+1,k,k+W+1,k+1],1).reshape(-1,3)
obj=mesh('NorthWall',np.stack([X,Y,Z],2).reshape(-1,3).tolist(),faces.tolist(),[0]*len(faces),['Far_ice'],True)
save(obj,'NorthWall')
print('RESULT heights',Z.min(),Z.max())

