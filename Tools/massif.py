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

# Profile of the upper massif, in azimuth/elevation degrees.
profile=[(-180,9),(-169,14),(-158,10),(-145,18),(-139,16),(-132,24),(-128,17),(-125,18),(-118,13),(-109,9),(-105,13),(-100,11),(-96,16),(-92,17),(-87,22),(-84,20),(-80,24),(-77,28),(-75,23),(-71,21),(-69,16),(-62,12),(-50,18),(-44,15),(-37,22),(-32,19),(-23,11),(-6,16),(8,10),(25,13),(39,23),(46,16),(53,15),(68,10),(73,14),(79,13),(84,20),(89,24),(92,19),(94,21),(98,16),(106,9),(114,11),(118,15),(124,13),(142,20),(149,17),(164,10),(178,10),(180,9)]
rng=np.random.default_rng(1842)
W,H=2160,122
A,L=np.meshgrid(np.arange(W)*2*pi/W-pi,np.linspace(-60,72,H))
def fb(x,y):
    xi=np.floor(x).astype(int);yi=np.floor(y).astype(int)
    b=rng.standard_normal((997,997))
    x=x-xi;y=y-yi
    x=x*x*(3-2*x);y=y*y*(3-2*y)
    return (b[xi,yi]*(1-x)+b[xi+1,yi]*x)*(1-y)+(b[xi,yi+1]*(1-x)+b[xi+1,yi+1]*x)*y
D=224+L+10*np.sin(A*5)+5*np.sin(12*A+1)
X=D*np.cos(A);Y=-D*np.sin(A)
T=A+.00148*L*np.sin(A*4)+.009*fb(X/18,Y/18)
Z0=(D-L)*np.tan(np.deg2rad(np.interp((np.rad2deg(T)+180)%360-180,*zip(*profile))))
Z=Z0-np.abs(L+fb(X/23,Y/23)*4)*(1.53+.23*np.sin(11*A))
for scale,amp in [(24,9.3),(12,6.2),(5,3.2),(2.5,1.7),(1.15,.85)]:
    Z+=amp*(.37-np.abs(fb((X+L*.33)/scale,(Y-L*.34)/scale)))
Z-=np.maximum(0,np.abs(L)-41)*2.35
k=np.arange(W*(H-1))
r=np.where((k+1)%W==0,k-W+1,k+1)
faces=np.stack([k,r,k+W,r,r+W,k+W],1).reshape(-1,3)
obj=mesh('HighAlps',np.stack([X,Y,Z],2).reshape(-1,3).tolist(),faces.tolist(),[0]*len(faces),['Far_ice'],True)
save(obj,'HighAlps')
print('RESULT heights',Z.min(),Z.max())

