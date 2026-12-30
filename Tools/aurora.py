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
night='/Game/Alpine/Aurora'
if not assets.does_asset_exist(night):
    assert levels.new_level_from_template(night,level)
else:
    assert levels.load_level(night)
print('RESULT level',u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world().get_name())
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
    if key not in ("PolarSky","DriftingSnow","CoffeeSteam","HearthSparks","DancingFlame"): M.set_material_usage(m,u.MaterialUsage.MATUSAGE_NANITE)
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

def polar(m):
    setp(m,shading_model=u.MaterialShadingModel.MSM_UNLIT,is_sky=True)
    pins=[u.CustomInput(),u.CustomInput()]
    for pin,label in zip(pins,['Eye','Moment']):pin.set_editor_property('input_name',label)
    fx=node(m,u.MaterialExpressionCustom,-370,-300,code="""// World-space sky, altitude in radians. Animated curtains are evaluated per ray.
float3 ray=-normalize(Eye);
float h=asin(clamp(ray.z,-.99999,.99999));
float a=atan2(ray.y,ray.x)+1.38;
float t=Moment;
float3 bg=lerp(float3(.033,.037,.089),float3(.001,.003,.017),smoothstep(-.08,.52,h));
bg=lerp(bg,float3(.002,.005,.022),smoothstep(.42,1.24,h));
bg+=float3(.052,.008,.048)*exp(-9*abs(h-.17))*(.5+.5*sin(4*a+1.2));
// Three densities of fixed stars. The larger ones shimmer slowly.
float stars=0;
[unroll] for(int j=0;j<3;j++){
    float3 q=ray*(j==0?51.:j==1?116.:228.);
    float3 p=frac(floor(q)*float3(.1031,.1030,.0973));
    p+=dot(p,p.yzx+33.33);
    float3 rnd=frac((p.xxy+p.yzz)*p.zyx);
    float3 dist=frac(q)-(.18+.64*rnd);
    float r2=dot(dist,dist);
    float radius=j==0?.004:j==1?.013:.043;
    float amp=j==0?4.:j==1?1.4:.45;
    stars+=exp(-r2/radius)*amp*step(.93,rnd.y)*(.85+.15*sin(2*t+rnd.x*73));
}
bg+=stars*float3(.74,.88,1.)*smoothstep(.11,.42,h);
// Faint silver moon with atmospheric halo.
float md=length(ray-float3(-.271,-.8663,.4194));
bg+=float3(.034,.075,.137)*exp(-md*9)+float3(.13,.24,.34)*exp(-md*29);
float2 lxy=float2(dot(ray,float3(.9544,-.2985,0)),ray.z-.4194)*44;
float mare=.5+.17*sin(9*lxy.x+cos(lxy.y*9.))+.1*sin(22*lxy.x+sin(27*lxy.y))+.17*cos(11*lxy.y+4*lxy.x);
bg+=float3(1.08,1.31,1.59)*(.24+mare*.84)*(.7+.25*lxy.x)*(1.-smoothstep(.021,.0225,md));
float3 lights=0;
[unroll] for(int j=0;j<3;j++){
    float k=float(j);
    float x=a+k*2.32+.10*sin(.16*t+2*a+1.7*k)+.20*(h-.45)*sin(4*a+.1*t);
    float roll=sin(3*x+.15*t)+.31*sin(7*x-1.-.11*t)+.125*sin(13*x+.19*t);
    float baseH=.35+.18*k+.096*roll+.024*sin(18*x+3*roll+.17*t)+.007*sin(39*x+.3*t+roll);
    float d=h-baseH;
    float phase=x+.012*sin(31*x+.36*t)+.005*sin(58*x-.2*t)+.011*t;
    float rays=.56+.18*sin(81*phase)+.115*sin(163*phase+1)+.09*sin(278*phase)+.06*sin(583*phase+3);
    float brightness=.54+.46*sin(5*x-1.7+.2*t+1.3*roll);
    float activity=.45+.55*(.5+.5*sin(2*x+k*7+.1*t));
    float strength=activity*(.46+.81*brightness);
    float curtain=smoothstep(-.009,.019,d)*exp(-max(d,0.)*(10.8+5.2*sin(4*x+.12*t)));
    float ribbon=.245*exp(-abs(d)*43)+.068*exp(-abs(d)*9);
    float3 low=lerp(float3(.01,.99,.25),float3(.03,.52,.71),.5+.5*sin(4*x+.09*t));
    float3 high=lerp(float3(.23,.28,.98),float3(.71,.02,.84),.5+.5*sin(3*x+1.7));
    float3 color=lerp(low,high,smoothstep(.01,.165,d));
    lights+=(ribbon*low+curtain*(.095+1.24*rays)*color)*strength*(j==0?.99:j==1?.61:.33);
}
return bg+lights*(1.-smoothstep(1.10,1.51,h))*smoothstep(.05,.20,h);""",inputs=pins,output_type=u.CustomMaterialOutputType.CMOT_FLOAT3)
    wire(node(m,u.MaterialExpressionCameraVectorWS,-810,-200),fx,'Eye')
    wire(node(m,u.MaterialExpressionTime,-810,200),fx,'Moment')
    assert M.connect_material_property(fx,'',P.MP_EMISSIVE_COLOR)
night_sky=set_material('PolarSky',polar)
existing['Alpine Afterglow'].static_mesh_component.set_material(0,night_sky)
def deco(cls,key,loc):
    label='Alpine '+key
    if label in existing:return existing[label]
    a=editor.spawn_actor_from_class(cls,V(*loc))
    a.set_actor_label(label)
    return a
if 'Alpine SnowVillage' in existing:editor.destroy_actor(existing['Alpine SnowVillage'])
for key in ['FrostVale']:
    mesh=assets.load_asset('/Game/Alpine/Meshes/'+key)
    comp=deco(u.StaticMeshActor,key,(0,0,0)).static_mesh_component
    comp.set_static_mesh(mesh)
    comp.set_collision_profile_name('NoCollision')
    comp.set_cast_shadow(False)
    for i,slot in enumerate(mesh.static_materials):
        matname=re.sub(r'_\d+$','',str(slot.material_slot_name)[3:])
        mat=assets.load_asset('/Game/Alpine/Materials/M_'+matname)
        assert mat,matname
        comp.set_material(i,mat)
    print('RESULT decoration',key,mesh.get_editor_property('nanite_settings').enabled)

for label,actor in existing.items():
    if label.startswith('Alpine Path ') or label.startswith('Alpine Porch ') or label=='Alpine Steps':
        c=actor.get_component_by_class(u.PointLightComponent)
        c.set_intensity(.48 if 'Path ' in label else 1.65)
    if label in ['Alpine Lounge','Alpine Entrance','Alpine Table glow','Alpine Reading light']:
        c=actor.get_component_by_class(u.PointLightComponent)
        c.set_intensity({'Alpine Lounge':4.85,'Alpine Entrance':4.75,'Alpine Table glow':1.26,'Alpine Reading light':1.32}[label])
# Secondary motion. UV0 stores particle phase and speed, UV1 the local sprite coordinates.
def effects(m):
    setp(m,shading_model=u.MaterialShadingModel.MSM_UNLIT,blend_mode=u.BlendMode.BLEND_ADDITIVE)
    t=node(m,u.MaterialExpressionTime,-1270,300)
    uv=node(m,u.MaterialExpressionTextureCoordinate,-1270,610,coordinate_index=0)
    surface=node(m,u.MaterialExpressionTextureCoordinate,-1270,100,coordinate_index=1)
    pos=node(m,u.MaterialExpressionWorldPosition,-1270,-270)
    eye=node(m,u.MaterialExpressionCameraPositionWS,-1270,-550)
    def custom(code,inputs,y,prop,kind):
        pins=[u.CustomInput() for _ in inputs]
        for pin,(key,src) in zip(pins,inputs):pin.set_editor_property('input_name',key)
        out=node(m,u.MaterialExpressionCustom,-540,y,inputs=pins,code=code,output_type=kind)
        for key,src in inputs: wire(src,out,key)
        assert M.connect_material_property(out,'',prop)
    inputs=[('ClockTime',t),('SeedPair',uv)]
    custom(cycle+move,inputs,790,P.MP_WORLD_POSITION_OFFSET,u.CustomMaterialOutputType.CMOT_FLOAT3)
    custom(cycle+"float2 q=Coord*2.-1.; float fade=saturate(1.-dot(q,q)); "+opacity,inputs+[('Coord',surface),('Here',pos),('ViewOrigin',eye)],350,P.MP_OPACITY,u.CustomMaterialOutputType.CMOT_FLOAT1)
    assert M.connect_material_property(const(m,intensity,-500,-120),'',P.MP_EMISSIVE_COLOR)
if 'Alpine Flurries' in existing:editor.destroy_actor(existing['Alpine Flurries'])
for kind,intensity,rate,move,opacity in [
 ('DriftingSnow',(.88,1.02,1.34),'(.045+.049*v)',
    'return float3(29*sin(a)+19*sin(ClockTime*.33),32*cos(.81*a),1200*(p-f));',
    'return fade*fade*.92*smoothstep(45.,167.,distance(Here,ViewOrigin))*smoothstep(0.,.09,f)*(1.-smoothstep(.89,1.,f));'),
 ('HearthSparks',(6.,1.27,.135),'(.48+.72*v)',
    'return float3(-8.*f+3.*f*cos(a),6.*sin(a+f*4.)*f,f*(38.+72.*v));',
    'return fade*smoothstep(0.,.12,f)*(1.-smoothstep(.37,1.,f));'),
 ('CoffeeSteam',(.53,.55,.59),'(.34+.22*v)',
    'return float3(-5.*f+f*5.*cos(2.*ClockTime+7.*f),3.*f*sin(ClockTime+6.*f),f*32.);',
    'return .038*fade*fade*smoothstep(0.,.19,f)*(1.-smoothstep(.27,1.,f));')]:
    cycle='float p=SeedPair.x; float v=SeedPair.y; float f=frac(p+ClockTime*'+rate+'); float a=p*80.+ClockTime*1.63; '
    mat=set_material(kind,effects)
    comp=deco(u.StaticMeshActor,kind,(0,0,0)).static_mesh_component
    comp.set_static_mesh(assets.load_asset('/Game/Alpine/Meshes/'+kind))
    comp.set_material(0,mat)
    comp.set_collision_profile_name('NoCollision')
    comp.set_cast_shadow(False)
    setp(comp,bounds_scale=1.8 if kind=='DriftingSnow' else 6.)
print('RESULT particles')
# Distinct incandescent coals and offset, translucent tongues of fire.
def procedural(m,code,prop,x,y):
    pins=[u.CustomInput(),u.CustomInput()]
    for pin,label in zip(pins,['Place','Moment']):pin.set_editor_property('input_name',label)
    fx=node(m,u.MaterialExpressionCustom,x,y,code=code,inputs=pins,output_type=u.CustomMaterialOutputType.CMOT_FLOAT3)
    wire(node(m,u.MaterialExpressionWorldPosition,x-540,y),fx,'Place')
    wire(node(m,u.MaterialExpressionTime,x-540,y+238),fx,'Moment')
    assert M.connect_material_property(fx,'',prop)
def embers(m):
    setp(m,shading_model=u.MaterialShadingModel.MSM_UNLIT)
    procedural(m,"return float3(0,0,-.91*max(0.,Place.z-328.));",P.MP_WORLD_POSITION_OFFSET,-420,430)
    procedural(m,"return float3(2.3,.23,.014)*(.84+.14*sin(Place.y*.5+Moment*6.)+.24*cos(Place.y*1.1+Moment*2.));",P.MP_EMISSIVE_COLOR,-420,-320)
def burning(m):
    setp(m,shading_model=u.MaterialShadingModel.MSM_UNLIT,blend_mode=u.BlendMode.BLEND_ADDITIVE)
    assert M.connect_material_property(node(m,u.MaterialExpressionConstant,-310,395,r=1.),'',P.MP_OPACITY)
    procedural(m,"""
float layer=(Place.x-841.)*.058;
float height=(Place.z-323.)/91.;
float lateral=(Place.y+442.)/79.;
float intensity=0.;
float flicker=Moment*3.5+layer*4.;
[unroll] for(int j=0;j<9;j++){
    float phase=float(j)*7.37+layer*9.;
    float x0=.198*(float(j)-4.)+.035*sin(8.*phase);
    float t=flicker*(.93+.13*sin(phase))+phase;
    float H=.49+.152*sin(2.*t)+.13*sin(phase*4.3)+.094*sin(1.31*t)+.075*cos(3.4*t);
    H*=1.-.27*abs(x0);
    float v=height/max(H,.14);
    float u=lateral-x0-.053*sin(8.*height-1.6*t)*v-.074*sin(4.*height-1.1*t)*v-.017*sin(35.*height-t*3.)*v;
    float width=.153*pow(saturate(1.-v),.78)*(.90+.19*sin(18.*height-2.27*t));
    float core=exp(-1.42*u*u/(.00028+width*width));
    intensity+=core*(1.-smoothstep(.63,1.05,v));
}
float edge=1.-smoothstep(.84,.997,abs(lateral));
float flame=intensity*edge*smoothstep(0.,.095,height)*(1.-smoothstep(.80,.99,height));
float3 pale=float3(4.2,1.42,.21);
float3 orange=float3(3.8,.38,.03);
return lerp(orange,pale,saturate(flame*.91-height*.48))*flame;
""",P.MP_EMISSIVE_COLOR,-430,-230)
def moon_snow(m):
    assert M.connect_material_property(const(m,(.78,.88,1.0)),'',P.MP_BASE_COLOR)
    procedural(m,"float a=.5+.5*sin(Place.x*.003+Place.y*.002+Moment*.18);return float3(.013,.033,.061)*(.74+.26*a);",P.MP_EMISSIVE_COLOR,-370,200)
def soft_lamps(m):
    setp(m,shading_model=u.MaterialShadingModel.MSM_UNLIT)
    procedural(m,"float hot=step(828.,Place.x)*step(Place.x,880.)*step(abs(Place.y+442.),80.)*step(Place.z,397.); return float3(0,0,-.93*hot*max(0.,Place.z-329.));",P.MP_WORLD_POSITION_OFFSET,-420,430)
    assert M.connect_material_property(const(m,(3.25,1.37,.298)),'',P.MP_EMISSIVE_COLOR)
lamps=set_material('WarmLantern',soft_lamps)
coals=set_material('BankedCoals',embers)
curtain=set_material('DancingFlame',burning)
snow_mat=set_material('IcePowder',moon_snow)
for label in ['Chalet','HearthRoom','FrostVale']:
    obj=existing.get('Alpine '+label)
    if obj is None:continue
    comp=obj.static_mesh_component
    for idx,slot in enumerate(comp.static_mesh.static_materials):
        name=str(slot.material_slot_name)
        if 'Luminous_strips' in name and label=='Chalet':comp.set_material(idx,lamps)
        if 'Firelight' in name:comp.set_material(idx,coals)
        if 'Wind_packed_snow' in name and label=='FrostVale':comp.set_material(idx,snow_mat)
for j in range(2):
    actor=deco(u.StaticMeshActor,'Living Fire '+str(j),(841+16*j,-442,368))
    c=actor.static_mesh_component
    c.set_static_mesh(assets.load_asset('/Engine/BasicShapes/Plane'))
    c.set_material(0,curtain)
    c.set_cast_shadow(False)
    c.set_collision_profile_name('NoCollision')
    actor.set_actor_scale3d(V(.96,1.59,1.))
    actor.set_actor_rotation(R(roll=0,pitch=90,yaw=0),False)
print('RESULT fire')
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
    wire(col,tint,'A');wire(const(m,(.032,.094,.178),-610,535),tint,'B')
    haze=node(m,u.MaterialExpressionAdd,-125,510)
    wire(tint,haze,'A');wire(const(m,(.005,.014,.034),-560,795),haze,'B')
    assert M.connect_material_property(haze,'',P.MP_EMISSIVE_COLOR)
    M.connect_material_property(node(m,u.MaterialExpressionConstant,-310,205,r=.92),'',P.MP_ROUGHNESS)
ridge_mat=set_material('MoonlitRidge',alpine_ice)
for label in ['Peaks','GlacierWall']:
    obj=existing['Alpine '+label]
    obj.set_actor_scale3d(V(1,1,.635) if label=='GlacierWall' else V(2.05,2.05,.86))
    print('RESULT bounds',label,obj.get_actor_bounds(False))
    peaks=existing['Alpine '+label].static_mesh_component
    peaks.set_cast_shadow(False)
    for idx in range(peaks.get_num_materials()):
        peaks.set_material(idx,ridge_mat)
sun=existing['Alpine Late afternoon']
sun.set_actor_rotation(R(roll=0,pitch=-24,yaw=76),False)
sc=sun.get_component_by_class(u.DirectionalLightComponent)
sc.set_light_color(u.LinearColor(.42,.72,1.,1))
sc.set_intensity(1.62)
setp(sc,light_source_angle=2.)
sk=existing['Alpine Sky capture'].get_component_by_class(u.SkyLightComponent)
sk.set_intensity(1.34)
sk.set_light_color(u.LinearColor(.42,.62,1,1))
fog=existing['Alpine Valley haze'].get_component_by_class(u.ExponentialHeightFogComponent)
setp(fog,fog_density=.17,fog_height_falloff=.36,start_distance=1380.,fog_max_opacity=.38)

try:setp(fog, fog_inscattering_luminance=u.LinearColor(.014,.031,.082,1))
except Exception as error:print('RESULT fog',error)
settings_actor=existing['Alpine Window exposure']
setp(settings_actor,unbound=True,priority=4.)
pp=settings_actor.get_editor_property('settings')
for key,val in dict(auto_exposure_min_brightness=-.53,auto_exposure_max_brightness=.75,auto_exposure_bias=.12,auto_exposure_speed_up=2.5,auto_exposure_speed_down=1.7,bloom_intensity=.34,vignette_intensity=.27,motion_blur_amount=0.).items():
    pp.set_editor_property('override_'+key,True)
    pp.set_editor_property(key,val)
setp(settings_actor,settings=pp)
spawn=existing['Alpine Trailhead']
spawn.set_actor_rotation(R(roll=0,pitch=11,yaw=-70),False)
for i,(x,y,z) in enumerate([(-1550,-4840,246),(-700,-5330,180),(390,-5770,498),(1510,-4640,104),(2480,-5420,434),(3130,-5030,330)]):
    lamp=deco(u.PointLight,'Village glow '+str(i),(x,y,z)).get_component_by_class(u.PointLightComponent)
    lamp.set_mobility(u.ComponentMobility.MOVABLE)
    setp(lamp,attenuation_radius=315.,use_temperature=True,temperature=2150.,cast_shadows=False,source_radius=21.)
    lamp.set_intensity(2.65)
print('RESULT exposure')
assert levels.save_current_level()
print('RESULT night saved')




