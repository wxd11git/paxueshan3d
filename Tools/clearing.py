import bpy, numpy as np, collections, json
from pathlib import Path
root=Path(__file__).resolve().parents[1]/'SourceArt'
graph=bpy.context.evaluated_depsgraph_get()
groups=collections.defaultdict(list)
palette={}
def read(data, key, width, dtype=np.float32):
    values=np.empty(len(data)*width,dtype=dtype)
    data.foreach_get(key,values)
    return values.reshape((-1,width))
for obj in list(bpy.context.scene.objects):
    if obj.type not in ('MESH','CURVE','FONT'): continue
    name=obj.name.split('.')[0]
    if name in ['Valley cloud','Spindrift']:continue
    layer='Chalet'
    if 'range' in name:layer='Peaks'
    if name in ['Snow basin','Trail powder']:layer='Snowfield'
    if name in ['Fir trunk','Rime fir']:layer='Forest'
    if name in ['Panorama glass']:layer='Glazing'
    if name in ['Trekker','Rucksack','Trekking pole','Trousers','Sleeping roll','Down']:layer='Hiker'
    if name in ['Trail light','Diffuser','Cap','Pebble','Snowcap']:layer='Trail'
    ev=obj.evaluated_get(graph)
    mesh=ev.to_mesh()
    mesh.calc_loop_triangles()
    if not len(mesh.loop_triangles):ev.to_mesh_clear();continue
    V=read(mesh.vertices,'co',3)
    mat=np.array(obj.matrix_world,dtype=np.float32)
    V=V@mat[:3,:3].T+mat[:3,3]
    if layer not in ('Trail','Forest'):
        ev.to_mesh_clear()
        continue
    x,y,z=(V.min(0)+V.max(0))/2
    if layer=='Forest' and -9.3<x<-5.5 and -6.4<y<-3.25:
        print('cleared',name,x,y)
        ev.to_mesh_clear()
        continue
    if name in ('Snowcap','Pebble') and -6.7<x<-3.5 and -7.15<y<-4.0:
        print('cleared',name,x,y)
        ev.to_mesh_clear()
        continue
    layer+='Path'
    F=read(mesh.loop_triangles,'vertices',3,np.int32)
    indices=read(mesh.loop_triangles,'material_index',1,np.int32).ravel()
    if np.linalg.det(mat[:3,:3])<0:F=F[:,::-1]
    mats=[]
    for slot in obj.material_slots:
        m=slot.material
        key=m.name.replace(' ','_')
        palette[key]=list(m.diffuse_color[:3])
        mats.append(key)
    if not mats:mats=['Walnut']
    if name=='Panorama glass':print('PANE',V.min(0),V.max(0))
    if layer=='Snowfield':
        print(name,V.min(0),V.max(0))
        for x,y in [(-2,-18),(-1.6,-15),(0,-8.5),(1.5,-5.75),(3,-4.15),(3,0),(4,4),(-5,0)]:
            print('height',V[np.argmin(((V[:,:2]-(x,y))**2).sum(1))])
    groups[layer].append((V,F,indices,mats))
    ev.to_mesh_clear()

bpy.ops.object.select_all(action='DESELECT')
for layer,items in groups.items():
    slots=[]
    vertices=[]
    faces=[]
    ids=[]
    offset=0
    for V,F,indices,mats in items:
        remap=[]
        for key in mats:
            if key not in slots:slots.append(key)
            remap.append(slots.index(key))
        vertices.append(V)
        faces.append(F+offset)
        ids.append(np.take(remap,indices))
        offset+=len(V)
    V=np.concatenate(vertices)
    F=np.concatenate(faces)
    data=bpy.data.meshes.new(layer)
    data.vertices.add(len(V))
    data.vertices.foreach_set('co',V.ravel())
    data.loops.add(F.size)
    data.loops.foreach_set('vertex_index',F.ravel())
    data.polygons.add(len(F))
    data.polygons.foreach_set('loop_start',np.arange(0,F.size,3,dtype=np.int32))
    for key in slots:
        m=bpy.data.materials.new('AL_'+key)
        m.diffuse_color=(*palette[key],1)
        data.materials.append(m)
    data.polygons.foreach_set('material_index',np.concatenate(ids).astype(np.int32))
    if layer in ['ForestPath']:
        data.polygons.foreach_set('use_smooth',np.ones(len(F),dtype=bool))
    data.update()
    inst=bpy.data.objects.new('SM_'+layer,data)
    bpy.context.collection.objects.link(inst)
    inst.select_set(True)
    bpy.context.view_layer.objects.active=inst
    print(layer,len(V),len(F),slots,flush=True)
    bpy.ops.export_scene.fbx(filepath=str(root/(layer+'.fbx')),use_selection=True,object_types={'MESH'},use_mesh_modifiers=False,axis_forward='-Y',axis_up='Z',apply_unit_scale=True,bake_anim=False,mesh_smooth_type='FACE')
    inst.select_set(False)

