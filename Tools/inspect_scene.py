import bpy,collections
f=open('Temp/scene.txt','w')
for o in bpy.context.scene.objects:
 if o.type in ('MESH','CURVE','FONT'):
    print(o.name,'|',o.type,'|',*(round(a,2) for a in list(o.location)+list(o.dimensions)),'|',o.active_material.name if o.active_material else '',file=f)
f.close()
for m in bpy.data.materials: print(m.name,*(round(a,3) for a in m.diffuse_color[:3]))
