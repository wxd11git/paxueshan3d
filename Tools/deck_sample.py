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


for y in range(-8,16):
    print('WEST',y,*(round(ground(x/2,y),1) for x in range(-12,3)))
for y in range(-8,16):
    print('EAST',y,*(round(ground(x/2,y),1) for x in range(20,34)))
