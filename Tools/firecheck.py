import bpy
from pathlib import Path
root=Path(__file__).resolve().parents[1]/'SourceArt'
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete()
bpy.ops.import_scene.fbx(filepath=str(root/'Chalet.fbx'))
for ob in bpy.context.selected_objects:
    if ob.type=='MESH':
        d=ob.data
        pts=[ob.matrix_world@v.co for v in d.vertices]
        for i,m in enumerate(d.materials):
            box=[pts[index] for f in d.polygons if f.material_index==i for index in f.vertices if 8.07<pts[index].x<9.02 and 3.55<pts[index].y<5.25 and 3.20<pts[index].z<4.25]
            if box:print(i,m.name,len(box),[(round(min(p[a] for p in box),2),round(max(p[a] for p in box),2)) for a in range(3)])

