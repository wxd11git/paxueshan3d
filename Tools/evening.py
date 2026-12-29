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
level='/Game/Alpine/SnowPass'
levels.load_level(level)
existing={o.get_actor_label():o for o in editor.get_all_level_actors()}
def set_material(key,action):
    path='/Game/Alpine/Materials'
    name='M_'+key
    addr=path+'/'+name
    if assets.does_asset_exist(addr):
        m=assets.load_asset(addr)
        M.delete_all_material_expressions(m)
    else:
        m=tools.create_asset(name,path,u.Material,u.MaterialFactoryNew())
    setp(m,two_sided=True)
    action(m)
    assert assets.save_loaded_asset(m,False)
    return m
def node(m,k,x,y,**vals):
    n=M.create_material_expression(m,k,x,y)
    setp(n,**vals)
    return n
def wire(a,b,pin,out=''):
    assert M.connect_material_expressions(a,out,b,pin),pin
def const(m,rgb,x=-400,y=0):
    return node(m,u.MaterialExpressionConstant3Vector,x,y,constant=u.LinearColor(*rgb,1))
def sky(m):
    setp(m,shading_model=u.MaterialShadingModel.MSM_UNLIT,is_sky=True)
    tex=assets.load_asset('/Game/Alpine/Surface/WinterGlow')
    sample=node(m,u.MaterialExpressionTextureSample,-730,-200,texture=tex)
    bright=node(m,u.MaterialExpressionMultiply,-260,-110,const_b=1.85)
    wire(sample,bright,'A','RGB')
    M.connect_material_property(bright,'',P.MP_EMISSIVE_COLOR)
def linen(m):
    M.connect_material_property(const(m,(1,.52,.185)),'',P.MP_BASE_COLOR)
    M.connect_material_property(const(m,(2.1,.85,.205),-420,400),'',P.MP_EMISSIVE_COLOR)
def hearth(m):
    M.connect_material_property(const(m,(1,.115,.012)),'',P.MP_BASE_COLOR)
    t=node(m,u.MaterialExpressionTime,-1150,470)
    fast=node(m,u.MaterialExpressionSine,-910,400,period=.33)
    slow=node(m,u.MaterialExpressionSine,-910,640,period=.79)
    wire(t,fast,'Input')
    wire(t,slow,'Input')
    both=node(m,u.MaterialExpressionAdd,-705,430)
    wire(fast,both,'A');wire(slow,both,'B')
    gain=node(m,u.MaterialExpressionAdd,-495,483,const_b=4.8)
    wire(both,gain,'A')
    flicker=node(m,u.MaterialExpressionMultiply,-170,435)
    wire(gain,flicker,'A')
    wire(const(m,(1,.094,.004),-420,250),flicker,'B')
    M.connect_material_property(flicker,'',P.MP_EMISSIVE_COLOR)
def wool(m):
    M.connect_material_property(const(m,(.32,.016,.012)),'',P.MP_BASE_COLOR)
    M.connect_material_property(node(m,u.MaterialExpressionConstant,-310,290,r=.92),'',P.MP_ROUGHNESS)
def deco(cls,key,loc):
    label='Alpine '+key
    if label in existing:return existing[label]
    a=editor.spawn_actor_from_class(cls,V(*loc))
    a.set_actor_label(label)
    return a
def motion(m,code,source,name):
    phase=node(m,u.MaterialExpressionTime,-1030,1190)
    inputs=[u.CustomInput(),u.CustomInput()]
    for pin,label in zip(inputs,['Moment',name]):pin.set_editor_property('input_name',label)
    effect=node(m,u.MaterialExpressionCustom,-495,1150,inputs=inputs,code=code,output_type=u.CustomMaterialOutputType.CMOT_FLOAT3)
    wire(phase,effect,'Moment')
    wire(source,effect,name)
    assert M.connect_material_property(effect,'',P.MP_WORLD_POSITION_OFFSET)
def snow(m):
    setp(m,shading_model=u.MaterialShadingModel.MSM_UNLIT)
    M.connect_material_property(const(m,(1.34,1.48,1.75)),'',P.MP_EMISSIVE_COLOR)
    source=node(m,u.MaterialExpressionTextureCoordinate,-1040,1450)
    motion(m,"""
float phase=Flake.x;
float v=0.058+Flake.y*.047;
float fall=(phase-frac(phase+Moment*v))*1160;
float wobble=phase*80+Moment*1.6;
return float3(27*sin(wobble)+38*sin(.34*Moment),32*cos(.76*wobble),fall);
""",source,'Flake')
def flames(m):
    hearth(m)
    pos=node(m,u.MaterialExpressionWorldPosition,-1030,1490)
    motion(m,"""
float heat=saturate((Place.z-335)*.021);
float pulse=Moment*9+Place.y*.095;
return heat*float3(2*cos(pulse),6*sin(pulse)+3*cos(1.37*pulse),8*sin(Moment*14+Place.y*.19)+4*sin(pulse));
""",pos,'Place')
set_material('Flurries',snow)
set_material('Afterglow',sky)
set_material('Velvet',wool)
set_material('Linen_glow',linen)
set_material('Firelight',flames)
print('RESULT materials ready')
for key in ['Afterglow','GlacierWall','HearthRoom','Flurries']:
    mesh=assets.load_asset('/Game/Alpine/Meshes/'+key)
    comp=deco(u.StaticMeshActor,key,(0,0,0)).static_mesh_component
    comp.set_static_mesh(mesh)
    comp.set_collision_profile_name('NoCollision')
    comp.set_cast_shadow(key not in ('Afterglow','Flurries'))
    for i,slot in enumerate(mesh.static_materials):
        matname=re.sub(r'_\d+$','',str(slot.material_slot_name)[3:])
        mat=assets.load_asset('/Game/Alpine/Materials/M_'+matname)
        assert mat,matname
        comp.set_material(i,mat)
    print('RESULT decoration',key,mesh.get_editor_property('nanite_settings').enabled)
def alpine_ice(m):
    pos=node(m,u.MaterialExpressionWorldPosition,-1370,-110)
    normal=node(m,u.MaterialExpressionPixelNormalWS,-1390,240)
    uv=node(m,u.MaterialExpressionAppendVector,-1040,-585)
    for j,axis in enumerate([[.0012,.00061,.00022],[-.00018,.0004,.00141]]):
        dot=node(m,u.MaterialExpressionDotProduct,-1320,-910+265*j)
        wire(pos,dot,'A')
        wire(const(m,axis,-1650,-935+j*265),dot,'B')
        wire(dot,uv,'AB'[j])
    grain=node(m,u.MaterialExpressionTextureSample,-852,-512,texture=assets.load_asset('/Game/Alpine/Surface/Schist'))
    wire(uv,grain,'UVs')
    pins=[u.CustomInput() for j in range(3)]
    for pin,label in zip(pins,['Slope','Pnt','Detail']):pin.set_editor_property('input_name',label)
    code="""
float high=smoothstep(225,5600,Pnt.z);
float drift=0.085*sin(Pnt.x*.006+Pnt.y*.003+Pnt.z*.013)+.034*cos(Pnt.z*.047+Pnt.y*.019);
float cover=abs(Slope.z)+high*.23+drift+(Detail.r-.4)*.36;
float frost=smoothstep(.616,.69,cover);
float3 shade=lerp(float3(.095,.123,.18),float3(.78,.87,.995),frost);
return shade*lerp(.67,1.21,saturate(Detail.r*1.45));
"""
    col=node(m,u.MaterialExpressionCustom,-490,-295,code=code,inputs=pins,output_type=u.CustomMaterialOutputType.CMOT_FLOAT3)
    wire(normal,col,'Slope');wire(pos,col,'Pnt');wire(grain,col,'Detail','RGB')
    assert M.connect_material_property(col,'',P.MP_BASE_COLOR)
    tint=node(m,u.MaterialExpressionMultiply,-255,375)
    wire(col,tint,'A');wire(const(m,(.084,.15,.247),-610,535),tint,'B')
    haze=node(m,u.MaterialExpressionAdd,-125,510)
    wire(tint,haze,'A');wire(const(m,(.012,.026,.047),-560,795),haze,'B')
    assert M.connect_material_property(haze,'',P.MP_EMISSIVE_COLOR)
    M.connect_material_property(node(m,u.MaterialExpressionConstant,-310,205,r=.92),'',P.MP_ROUGHNESS)
ridge_mat=set_material('Alpenglow',alpine_ice)
for label in ['Peaks','GlacierWall']:
    peaks=existing['Alpine '+label].static_mesh_component
    for idx in range(peaks.get_num_materials()):
        peaks.set_material(idx,ridge_mat)
sun=existing['Alpine Late afternoon']
sun.set_actor_rotation(R(roll=0,pitch=-20,yaw=32),False)
sc=sun.get_component_by_class(u.DirectionalLightComponent)
sc.set_light_color(u.LinearColor(1,.62,.37,1))
sc.set_intensity(8.2)
setp(sc,light_source_angle=2.)
sk=existing['Alpine Sky capture'].get_component_by_class(u.SkyLightComponent)
sk.set_intensity(2.15)
sk.set_light_color(u.LinearColor(.51,.7,1,1))
fog=existing['Alpine Valley haze'].get_component_by_class(u.ExponentialHeightFogComponent)
setp(fog,fog_density=.205,fog_height_falloff=.22,start_distance=1380.,fog_max_opacity=.61)
def light(key,loc,power,radius,k=2650):
    obj=deco(u.PointLight,key,loc)
    c=obj.get_component_by_class(u.PointLightComponent)
    c.set_mobility(u.ComponentMobility.MOVABLE)
    setp(c,attenuation_radius=float(radius),use_temperature=True,temperature=float(k),cast_shadows=False,source_radius=9.)
    c.set_intensity(power)
light('Reading light',(228,-628,456),1.85,258)
light('Mantel',(814,-443,531),.48,270,2550)
light('Table glow',(640,-435,474),1.8,344)
light('Embers',(828,-439,365),2.45,415,1850)
light('Lounge',(605,-395,574),7.2,680,2950)
for i,(x,y) in enumerate([(145,66),(476,81),(922,85)]):light('Lantern %d'%i,(x,y,337),.85,164,2100)
if 'Alpine Fireside' in existing:
    editor.destroy_actor(existing['Alpine Fireside'])
settings_actor=deco(u.PostProcessVolume,'Window exposure',(0,0,0))
setp(settings_actor,unbound=True,priority=4.)
pp=settings_actor.get_editor_property('settings')
for key,val in dict(auto_exposure_min_brightness=.16,auto_exposure_max_brightness=2.1,auto_exposure_bias=.38,auto_exposure_speed_up=2.5,auto_exposure_speed_down=1.7,bloom_intensity=.32,vignette_intensity=.27,motion_blur_amount=0.).items():
    pp.set_editor_property('override_'+key,True)
    pp.set_editor_property(key,val)
setp(settings_actor,settings=pp)
print('RESULT exposure')
assert levels.save_current_level()
print('RESULT cabin saved')
