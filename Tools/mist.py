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

for name in ['DriftingSnow','HearthSparks','CoffeeSteam']:
    points=[];faces=[];coords=[]
    for i in range({'DriftingSnow':10400,'HearthSparks':38,'CoffeeSteam':35}[name]):
        x=R(-21,25);y=R(-24,27);z=R(.1,13)
        if name=='DriftingSnow' and -.94<x<11.9 and -3.7<y<9.1:continue
        phase=R(0,1)
        width=R(.0,1.)
        radius=R(.008,.028)
        if name=='HearthSparks':
            x=R(8.38,8.54);y=R(3.74,5.11);z=3.38
            radius=R(.004,.011)
        if name=='CoffeeSteam':
            x=R(6.875,6.905);y=R(4.61,4.65);z=3.73
            radius=.048
        axes=[(radius,0,0),(0,radius,0)] if name!='HearthSparks' else [(0,radius,0)]
        for axis in axes:
            fur=Vector(axis);mid=Vector((x,y,z))
            rise=Vector((0,0,radius*(1.12 if name=='DriftingSnow' else 1.65)))
            k=len(points)
            points.extend([mid-fur-rise,mid+fur-rise,mid+fur+rise,mid-fur+rise])
            faces.append((k,k+1,k+2,k+3))
            coords.extend([(phase,width)]*4)
    flakes=mesh(name,points,faces,[0]*len(faces),[name])
    for j in range(2):
        layer=flakes.data.uv_layers.new()
        for loop in flakes.data.loops:layer.data[loop.index].uv=coords[loop.vertex_index] if j==0 else [(0,0),(1,0),(1,1),(0,1)][loop.vertex_index%4]
    save(flakes,name)
