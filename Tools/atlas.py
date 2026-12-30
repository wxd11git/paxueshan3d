import bpy, random, json, math
import numpy as np
from pathlib import Path
from mathutils import Vector
from math import sin,cos,pi,exp
root=Path(__file__).resolve().parents[1]/'SourceArt'
random.seed(425)
R=random.uniform
bpy.ops.object.select_all(action='DESELECT')
from mathutils.bvhtree import BVHTree
surfaces=[]
for n in ['Snowfield','Ascent','ForestPath','TrailPath']:
    bpy.ops.import_scene.fbx(filepath=str(root/(n+'.fbx')))
    for obj in bpy.context.selected_objects:
        if obj.type=='MESH':
            X=[obj.matrix_world@v.co for v in obj.data.vertices]
            print('BOUNDS',n,[tuple(round(f(a[i] for a in X),1) for i in range(3)) for f in (min,max)])
            if n in ['Snowfield','Ascent','ForestPath','TrailPath']:
                surfaces.append(BVHTree.FromPolygons(X,[tuple(p.vertices) for p in obj.data.polygons]))
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete()
for m in list(bpy.data.materials):bpy.data.materials.remove(m)
def ground(x,y):
    pts=[s.ray_cast((x,y,200),(0,0,-1))[0] for s in surfaces]
    return max((p.z for p in pts if p is not None),default=-99)



print('x',*(f'{x:2}' for x in range(-16,30,2)))
for y in range(18,-19,-1):
    marks=''
    for i in range(-24,48):
        x=i*.67
        pts=[s.ray_cast((x,y,30),(0,0,-1))[0] for s in surfaces]
        h=max((p.z for p in pts[:2] if p is not None),default=-100)
        marks+=('#' if pts[2]!=None and pts[2].z>h+.8 else 'o' if pts[3]!=None and pts[3].z>h+.4 else 'X' if .6<x<10 and -1.4<y<7.3 else ' ' if h<0 else str(int(h)) if h<10 else '+')
    print('%3d'%y,marks)

