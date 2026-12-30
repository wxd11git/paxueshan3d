import bpy, numpy as np, json, math
from pathlib import Path
root=Path(__file__).resolve().parents[1]/'SourceArt'
palette=json.loads((root/'palette.json').read_text())
groups={'Ascent':[],'Waymarks':[]}
# Coordinates in metres, positive Y points towards the cabin.
def path(d):
    return -6.25+0.24*(d-4)+1.65*np.sin((d-4)*.223)-.005*(d-4)
def altitude(d):
    return 1.68+.485*(np.minimum(d,46)-4)+.23*np.sin((d-4)*.52)
def grid(group,X,Y,Z,materials,indices):
    points=np.stack((X,Y,Z),axis=-1).reshape(-1,3).astype('f')
    width=X.shape[1]
    k=np.arange(X.size).reshape(X.shape)[:-1,:-1].flatten()
    faces=np.stack([k,k+width,k+width+1,k,k+width+1,k+1],axis=1).reshape(-1,3).astype('i')
    groups[group].append((points,faces,np.repeat(indices.flatten(),2),materials))
D,Y=np.meshgrid(np.linspace(3,84,452),np.linspace(-45,46,456))
delta=Y-path(np.minimum(D,46))
end=np.maximum(D-46,0)
s=np.hypot(delta,end)
rough=np.clip((s-1.35)/4.2,0,1)
noise=np.zeros_like(D)
rng=np.random.default_rng(84)
for size,amp in [(7,1.25),(2.9,.72),(1.22,.34),(.63,.17),(.26,.073),(.14,.034)]:
    for _ in range(5):
        a=rng.uniform(-math.pi,math.pi)
        noise+=amp*.52*np.sin((np.cos(a)*D+np.sin(a)*Y)/size+rng.uniform(0,6.28))
Z=altitude(D)-np.maximum(0,s-1.14)**1.25*.49+noise*rough+np.sin(Y*4+D*.7)*.025
Z+=.17*np.exp(-((s-1.49)/.52)**2)
Z-=np.maximum(5.25-D,0)**2*.72
Z-=np.maximum(0,12-D)*np.clip((s-1.6)*.23,0,1)
slope=np.hypot(*np.gradient(Z,.19))
rock=(slope>1.09+.16*np.cos(D*1.3+Y))&(s>1.85)
ids=np.where(rock,1,np.where(s<1.15,0,2))
grid('Ascent',-D,Y,Z,['Wind_packed_snow','Granite_faces','Sunlit_glacier'],ids[:-1,:-1])
def rod(x,y,z,r,h,key):
    theta=-np.arange(13)*np.pi/6
    xx,zz=np.meshgrid(theta,[z,z+h])
    grid('Waymarks',x+r*np.cos(xx),y+r*np.sin(xx),zz,[key],np.zeros((1,12),'i'))
def pennant(x,y,z,size):
    distance,height=np.meshgrid(np.linspace(0,1,23),np.linspace(0,1,8))
    xx=x+distance*.55*size
    yy=y+(distance+.083*np.sin(distance*8))*size
    zz=z-(height*(1-distance*.6)*.58+.07*np.sin(4*distance))*size
    grid('Waymarks',xx,yy,zz,['Rescue_orange','Oatmeal_boucle'],((distance[:-1,:-1]>.12)&(distance[:-1,:-1]<.24)).astype('i'))
for d in [6.6,10,14,18,22,26,30,34,38,42,46.3]:
    x,y,z=-d,path(d)+1.26,altitude(d)
    h=3.35 if d>45 else 1.56
    rod(x,y,z-.35,.049,h+.35,'Charcoal_steel')
    rod(x,y,z+.64,.051,.34,'Rescue_orange')
    rod(x,y,z+h-.09,.068,.093,'Luminous_strips')
    pennant(x,y,z+h-.11,1.58 if d>45 else .61)
for d in [1.1,3.8]:
    x,y,z=-d,path(4)+1.27,2.13
    rod(x,y,z-.53,.05,1.95,'Charcoal_steel')
    rod(x,y,z+.49,.051,.37,'Rescue_orange')
    pennant(x,y,z+1.41,.66)
(root/'trail.json').write_text(json.dumps([[float(-d*100),float(-path(d)*100),float(altitude(d)*100)] for d in np.arange(4,46.5,.25)]))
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
    if layer in ['Ascent']:
        data.polygons.foreach_set('use_smooth',np.ones(len(F),dtype=bool))
    data.update()
    inst=bpy.data.objects.new('SM_'+layer,data)
    bpy.context.collection.objects.link(inst)
    inst.select_set(True)
    bpy.context.view_layer.objects.active=inst
    print(layer,len(V),len(F),slots,flush=True)
    bpy.ops.export_scene.fbx(filepath=str(root/(layer+'.fbx')),use_selection=True,object_types={'MESH'},use_mesh_modifiers=False,axis_forward='-Y',axis_up='Z',apply_unit_scale=True,bake_anim=False,mesh_smooth_type='FACE')
    inst.select_set(False)

