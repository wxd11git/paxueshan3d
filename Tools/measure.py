import bpy, bmesh
from pathlib import Path
root=Path(__file__).resolve().parents[1]/'SourceArt'
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete()
bpy.ops.import_scene.fbx(filepath=str(root/'Chalet.fbx'))
rows=[]
for ob in bpy.context.selected_objects:
    if ob.type!='MESH':continue
    d=ob.data
    b=bmesh.new()
    b.from_mesh(d)
    for v in b.verts:
        if v.tag: continue
        v.tag=True;todo=[v];pts=[]
        while todo:
            vert=todo.pop()
            pts.append(ob.matrix_world@vert.co)
            for edge in vert.link_edges:
                n=edge.other_vert(vert)
                if not n.tag:n.tag=True;todo.append(n)
        if not v.link_faces:continue
        name=d.materials[v.link_faces[0].material_index].name[3:].split('.')[0]
        lo=[round(min(p[i] for p in pts),3) for i in range(3)]
        hi=[round(max(p[i] for p in pts),3) for i in range(3)]
        rows.append([name,*lo,*hi])
    b.free()
with open(root.parent/'Temp'/'parts.csv','w') as fp:
    fp.write('key,x,y,z,X1,Y1,Z1\n')
    for row in sorted(rows):fp.write(','.join(map(str,row))+'\n')
print('RESULT',len(rows))
