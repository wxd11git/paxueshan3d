import unreal as u, re, json, math
from pathlib import Path

root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
assets=u.EditorAssetLibrary
tools=u.AssetToolsHelpers.get_asset_tools()
editor=u.get_editor_subsystem(u.EditorActorSubsystem)
levels=u.get_editor_subsystem(u.LevelEditorSubsystem)
M=u.MaterialEditingLibrary
P=u.MaterialProperty
V=u.Vector
R=u.Rotator
def setp(obj,**props):
    for key,value in props.items():
        obj.set_editor_property(key,value)
surfaces={
    'Larch':(['Oiled_cedar','Honey_oak','Walnut','Bark'],210),
    'Powder':(['Wind_packed_snow','Sunlit_glacier','Far_ice'],434),
    'Schist':(['Ashlar','Granite_faces','Dawn_rock','Graphite_schist'],320)
}
textures={}
for tex in surfaces:
    addr='/Game/Alpine/Surface/'+tex
    if not assets.does_asset_exist(addr):
        task=u.AssetImportTask()
        task.filename=str(root/'SourceArt'/(tex+'.png'))
        task.destination_path='/Game/Alpine/Surface'
        task.automated=True
        task.save=True
        tools.import_asset_tasks([task])
    textures[tex]=assets.load_asset(addr)
def mat_for(key,rgb):
    name='M_'+key
    path='/Game/Alpine/Materials'
    addr=path+'/'+name
    if assets.does_asset_exist(addr):
        mat=assets.load_asset(addr)
        M.delete_all_material_expressions(mat)
    else:
        mat=tools.create_asset(name,path,u.Material,u.MaterialFactoryNew())
    def node(kind,x,y,**args):
        item=M.create_material_expression(mat,kind,x,y)
        setp(item,**args)
        return item
    def value(p,n,y):
        M.connect_material_property(node(u.MaterialExpressionConstant,-300,y,r=n),'',p)
    def color(rgb,x,y):
        return node(u.MaterialExpressionConstant3Vector,x,y,constant=u.LinearColor(*rgb,1))
    lit=key in ('Luminous_strips','Firelight')
    glass=key=='Clear_insulated_glass'
    if glass:
        setp(mat,blend_mode=u.BlendMode.BLEND_TRANSLUCENT,two_sided=True)
        value(P.MP_OPACITY,.075,460)
    if key in ['Rescue_orange','Oatmeal_boucle','Fir_needles','Blue_ice','Granite_faces','Sunlit_glacier','Wind_packed_snow','Far_ice','Dawn_rock']:
        setp(mat,two_sided=True)
    base=color(rgb,-400,-180)
    tex=next((k for k,(keys,size) in surfaces.items() if key in keys),None)
    if tex:
        size=surfaces[tex][1]
        position=node(u.MaterialExpressionWorldPosition,-1550,-210)
        uv=node(u.MaterialExpressionAppendVector,-880,-370)
        axes=[[1,.25,.86],[.1,1,.08]] if tex=='Larch' else [[1,.14,.52],[.12,1,.78]]
        if key=='Oiled_cedar':axes=[[.05,.08,1],[1,.93,.04]]
        def wire(a,b,input_name):
            assert M.connect_material_expressions(a,'',b,input_name), input_name
        for j,axis in enumerate(axes):
            dot=node(u.MaterialExpressionDotProduct,-1140,-620+390*j)
            wire(position,dot,'A')
            wire(color([k/size for k in axis],-1510,-770+j*430),dot,'B')
            wire(dot,uv,'AB'[j])
        sample=node(u.MaterialExpressionTextureSample,-665,-640,texture=textures[tex])
        wire(uv,sample,'UVs')
        mul=node(u.MaterialExpressionMultiply,-100,-220)
        wire(base,mul,'A')
        assert M.connect_material_expressions(sample,'RGB',mul,'B')
        base=mul
    M.connect_material_property(base,'',P.MP_BASE_COLOR)
    if lit:
        M.connect_material_property(color([k*3.7 for k in rgb],-340,700),'',P.MP_EMISSIVE_COLOR)
    metal=key in ['Brushed_brass','Charcoal_steel']
    value(P.MP_ROUGHNESS,.14 if glass else .34 if metal else .76,240)
    if metal:value(P.MP_METALLIC,.68,50)

    assert assets.save_loaded_asset(mat,False)
    return mat
palette=json.loads((root/'SourceArt/palette.json').read_text())
materials={key:mat_for(key,rgb) for key,rgb in palette.items()}
print('RESULT materials',len(materials))
meshes={}
for name in ['Chalet','ForestPath','Snowfield','Glazing','Hiker','TrailPath','Peaks','Ascent','Waymarks']:
    mesh=assets.load_asset('/Game/Alpine/Meshes/'+name)
    for i,slot in enumerate(mesh.static_materials):
        key=re.sub(r'_\d+$','',str(slot.material_slot_name)[3:])
        if slot.material_interface!=materials[key]:mesh.set_material(i,materials[key])
    assets.save_loaded_asset(mesh,True)
    meshes[name]=mesh
print('RESULT assigned')
level='/Game/Alpine/SnowPass'
if assets.does_asset_exist(level):
    levels.load_level(level)
    for actor in editor.get_all_level_actors():
        if actor.get_actor_label().startswith('Alpine '):editor.destroy_actor(actor)
else:
    assert levels.new_level(level)
def spawn(cls,label,loc=(0,0,0),yaw=0,pitch=0):
    obj=editor.spawn_actor_from_class(cls,V(*loc),R(roll=0,pitch=pitch,yaw=yaw))
    obj.set_actor_label('Alpine '+label)
    return obj
for name,mesh in meshes.items():
    obj=spawn(u.StaticMeshActor,name)
    comp=obj.static_mesh_component
    comp.set_static_mesh(mesh)
    comp.set_collision_profile_name('BlockAll')
    if name=='Glazing':comp.set_cast_shadow(False)
    print('RESULT placed',name,obj.get_actor_bounds(False))
threshold=spawn(u.StaticMeshActor,'Top stair join',(300,165,295.25))
threshold.static_mesh_component.set_static_mesh(assets.load_asset('/Engine/BasicShapes/Cube'))
threshold.set_actor_scale3d(V(2.35,.14,.09))
threshold.static_mesh_component.set_material(0,materials['Oiled_cedar'])
threshold.static_mesh_component.set_collision_profile_name('BlockAll')
spawn(u.PlayerStart,'Trailhead',(-160,1640,211),-70)
sun=spawn(u.DirectionalLight,'Late afternoon',(0,0,1800),-46,-22)
sc=sun.get_component_by_class(u.DirectionalLightComponent)
sc.set_mobility(u.ComponentMobility.MOVABLE)
sc.set_intensity(12.0)
sc.set_light_color(u.LinearColor(1,.87,.73,1))
setp(sc,atmosphere_sun_light=True,light_source_angle=2.4)
spawn(u.SkyAtmosphere,'Alpine sky',(0,0,-6000))
sky=spawn(u.SkyLight,'Sky capture',(0,0,1450))
sk=sky.get_component_by_class(u.SkyLightComponent)
sk.set_mobility(u.ComponentMobility.MOVABLE)
setp(sk,real_time_capture=True)
sk.set_intensity(1.65)
fog=spawn(u.ExponentialHeightFog,'Valley haze',(0,0,100))
fc=fog.get_component_by_class(u.ExponentialHeightFogComponent)
setp(fc,fog_density=.082,fog_height_falloff=.13,start_distance=1400.)
print('RESULT sky')
def light(label,loc,power,radius,k=2800):
    obj=spawn(u.PointLight,label,loc)
    c=obj.get_component_by_class(u.PointLightComponent)
    c.set_mobility(u.ComponentMobility.MOVABLE)
    setp(c,attenuation_radius=float(radius),use_temperature=True,temperature=float(k),cast_shadows=False,source_radius=9.)
    c.set_intensity(power*.038)
for i,(x,y,z) in enumerate([(-298,1500,199),(-34,1500,193),(-259,1170,215),(5,1170,225),(-174,855,237),(90,855,252),(13,575,286),(277,575,279)]):
    light('Path %02d'%i,(x,y,z+4),28,225,2400)
for i,x in enumerate([191,409,909]):
    light('Porch %d'%i,(x,48,487),95,325)
light('Embers',(828,-439,365),210,460,1850)
light('Lounge',(605,-395,574),420,685,2950)
light('Entrance',(315,-146,523),180,490,3100)
light('Steps',(300,311,328),58,235,2450)
print('RESULT lights')

assert levels.save_current_level()
print('RESULT saved',level)
