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
    if key not in ("PolarSky","DriftingSnow","CoffeeSteam","HearthSparks","DancingFlame","ChimneySmoke","Spindrift","ValleyMist","Spume"): M.set_material_usage(m,u.MaterialUsage.MATUSAGE_NANITE)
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
float3 bg=lerp(float3(.116,.077,.166),float3(.001,.003,.017),smoothstep(-.08,.52,h));
bg=lerp(bg,float3(.002,.005,.022),smoothstep(.42,1.24,h));
bg+=float3(.121,.026,.074)*exp(-9*abs(h-.17))*(.5+.5*sin(4*a+1.2));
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
// A meteor crosses the northern sky at intervals, with a short warm trail.
float tick=frac((t+14.)/23.)*23.;
float id=floor((t+14.)/23.);
float2 head=float2(-.62+.72*tick+.14*sin(4.*id),.66-.28*tick+.052*cos(id));
float2 off=float2(a,h)-head;
float back=dot(off,float2(-.932,.3624));
float side=abs(dot(off,float2(.3624,.932)));
float seal=smoothstep(.02,.14,tick)*(1.-smoothstep(.68,1.07,tick));
bg+=float3(.9,.81,.72)*seal*(4.9*exp(-dot(off,off)*148000.)+1.28*exp(-abs(back)*20.)*exp(-side*488.)*step(0.,back));
float3 lights=0;
[unroll] for(int j=0;j<3;j++){
    float k=float(j);
    float x=a+k*2.32+.10*sin(.16*t+2*a+1.7*k)+.20*(h-.45)*sin(4*a+.1*t);
    float roll=sin(3*x+.15*t)+.31*sin(7*x-1.-.11*t)+.125*sin(13*x+.19*t);
    float baseH=.391+.205*k+.125*roll+.024*sin(18*x+3*roll+.17*t)+.007*sin(39*x+.3*t+roll);
    float d=h-baseH;
    float phase=x+.012*sin(31*x+.36*t)+.005*sin(58*x-.2*t)+.011*t;
    float rays=.56+.18*sin(81*phase)+.115*sin(163*phase+1)+.09*sin(278*phase)+.06*sin(583*phase+3);
    float brightness=.54+.46*sin(5*x-1.7+.2*t+1.3*roll);
    float activity=.45+.55*(.5+.5*sin(2*x+k*7+.1*t));
    float strength=activity*(.46+.81*brightness);
    float curtain=smoothstep(-.009,.019,d)*exp(-max(d,0.)*(10.8+5.2*sin(4*x+.12*t)));
    float ribbon=.245*exp(-abs(d)*43)+.068*exp(-abs(d)*9);
    float3 low=lerp(float3(.01,.99,.25),float3(.03,.52,.71),.58+.42*sin(4*x+.09*t));
    float3 high=lerp(float3(.23,.28,.98),float3(.71,.02,.84),.5+.5*sin(3*x+1.7));
    float3 color=lerp(low,high,smoothstep(.01,.165,d));
    lights+=(ribbon*low+curtain*(.092+1.13*rays)*color)*strength*(j==0?.79:j==1?.51:.26);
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
if 'Alpine LodgeFinery' in existing:editor.destroy_actor(existing['Alpine LodgeFinery'])
for old in ('Alpine FrostVale','Alpine WinterCraft'):
    if old in existing:editor.destroy_actor(existing[old])
for key in ['ValeTerraces','HearthAndPines']:
    mesh=assets.load_asset('/Game/Alpine/Meshes/'+key)
    obj=deco(u.StaticMeshActor,key,(0,0,0))
    existing['Alpine '+key]=obj
    comp=obj.static_mesh_component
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
for label in ['Chalet','HearthRoom','ValeTerraces']:
    obj=existing.get('Alpine '+label)
    if obj is None:continue
    comp=obj.static_mesh_component
    for idx,slot in enumerate(comp.static_mesh.static_materials):
        name=str(slot.material_slot_name)
        if 'Luminous_strips' in name and label=='Chalet':comp.set_material(idx,lamps)
        if 'Firelight' in name:comp.set_material(idx,coals)
        if 'Wind_packed_snow' in name and label=='ValeTerraces':comp.set_material(idx,snow_mat)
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
def ridge(m):
    setp(m,shading_model=u.MaterialShadingModel.MSM_UNLIT)
    pins=[u.CustomInput() for _ in range(4)]
    for pin,label in zip(pins,['Loc','Facet','TimeSec','Grain']):pin.set_editor_property('input_name',label)
    terrain=node(m,u.MaterialExpressionCustom,-366,-310,code="""
float3 P=Loc*.01;
float dist=length(P.xy);
float horizonDepth=smoothstep(158.,214.,dist);
float3 n=Facet*(Facet.z<0.?-1.:1.);
float fold=sin(P.x*.41+P.y*.35+P.z*.28)+.55*sin(P.x*.74-P.y*.66+P.z*.52);
float stone=Grain.r*.68+.23+.12*fold;
float snowLine=.66+fold*.038-stone*.098-.24*smoothstep(13.,69.,P.z);
float wind=.06*sin(P.x*2.07+P.y*.38+P.z*.42+fold)+.025*cos(P.y*3.+P.x*5.);
float ice=smoothstep(snowLine-.031,snowLine+.055,n.z+wind+.27*(Grain.r-.45));
float side=saturate(dot(n,normalize(float3(-.77,-.29,.395))));
float flick=pow(side,3.);
float3 wall=lerp(float3(.0038,.011,.039),float3(.061,.122,.21),side*side);
float3 cap=lerp(float3(.027,.074,.158),float3(.35,.54,.71),side*side);
float3 c=lerp(wall*(.56+stone*.65),cap*(.71+stone*.41),ice);
float crest=smoothstep(.21,.39,P.z/max(50.,dist));
c+=crest*(.3+.7*ice)*float3(.136,.085,.133)*(.15+flick);
float haze=smoothstep(87.,255.,dist);
c=lerp(c,float3(.092,.124,.231),haze*(.65-.32*crest));
float phase=TimeSec*.039;
float a=P.x*.063+P.y*.049;
float b=P.y*.12-P.x*.073;
float rift=1.66*sin(a+phase)+.61*cos(b-phase)+.44*sin(2.6*a-1.6*phase);
float belt=abs(P.z-(7.2+.047*dist+rift));
float wisp=exp(-.075*belt*belt)*saturate(.25+.32*cos(b*1.42-phase)+.2*sin(a*3.+phase)+.32*stone);
float pool=1.-smoothstep(-7.,21.+rift,P.z);
float coverage=saturate(.46*wisp+.76*pool);
return lerp(c,float3(.078,.144,.241)+float3(.06,.018,.035)*horizonDepth,coverage);
""",inputs=pins,output_type=u.CustomMaterialOutputType.CMOT_FLOAT3)
    pos=node(m,u.MaterialExpressionWorldPosition,-1750,120)
    wire(pos,terrain,'Loc')
    wire(node(m,u.MaterialExpressionPixelNormalWS,-980,-280),terrain,'Facet')
    wire(node(m,u.MaterialExpressionTime,-980,-496),terrain,'TimeSec')
    uv=node(m,u.MaterialExpressionAppendVector,-1140,380)
    for i,vec in enumerate([[.0011,.00017,.00046],[.0002,.00082,.00095]]):
        dot=node(m,u.MaterialExpressionDotProduct,-1350,255+285*i)
        wire(pos,dot,'A')
        wire(const(m,vec,-1660,335+285*i),dot,'B')
        wire(dot,uv,'AB'[i])
    stone=node(m,u.MaterialExpressionTextureSample,-806,398,texture=assets.load_asset('/Game/Alpine/Surface/Schist'))
    wire(uv,stone,'UVs')
    wire(stone,terrain,'Grain','RGB')
    assert M.connect_material_property(terrain,'',P.MP_EMISSIVE_COLOR)
ridge_mat=set_material('AlpineHaze',ridge)
distant=deco(u.StaticMeshActor,'HighAlps',(0,0,0))
distant.static_mesh_component.set_static_mesh(assets.load_asset('/Game/Alpine/Meshes/HighAlps'))
distant.static_mesh_component.set_collision_profile_name('NoCollision')
distant.static_mesh_component.set_cast_shadow(False)
distant.static_mesh_component.set_material(0,ridge_mat)
for label in ['Peaks','GlacierWall']:
    obj=existing['Alpine '+label]
    obj.set_actor_scale3d(V(1,1,.369) if label=='GlacierWall' else V(1.89,1.89,.63))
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
setp(fog,fog_density=.15,fog_height_falloff=.36,start_distance=1380.,fog_max_opacity=.38)

try:setp(fog, fog_inscattering_luminance=u.LinearColor(.028,.041,.080,1))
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
def amber(key,xyz,strength,range_,kelvin):
    lamp=deco(u.PointLight,key,xyz)
    lamp.set_actor_location(V(*xyz),False,False)
    c=lamp.get_component_by_class(u.PointLightComponent)
    c.set_mobility(u.ComponentMobility.MOVABLE)
    setp(c,attenuation_radius=float(range_),use_temperature=True,temperature=float(kelvin),cast_shadows=False,source_radius=14.)
    c.set_intensity(strength)
for i,x in enumerate([92,540,993]):amber('Veranda '+str(i),(x,205,479),1.56,271,2330)
amber('Star lamp',(545,215,769),2.96,316,2580)
for i,x in enumerate([114,966]):amber('Gables '+str(i),(x,266,590),1.24,287,2580)
from math import sin,cos

def valley(x,y):
    return -5.4+.26*(y-23)+1.1*sin(.089*x+.083*y)+1.22*cos(y*.196+x*.137)+.26*sin(.41*x-.15*y)+.13*sin(y*.61+.35*x)-max(0,y-66)*1.16-1.35*max(0,abs(x)-45)-max(0,31-y)*1.1

for j in range(10):
    x=-30.25+7*j
    y=44.+2.35*sin(.22*x+1.)+1.21*cos(.47*x+.62)
    amber('Lane '+str(j),(100*x,-100*y,100*valley(x,y)+83),.945,296,2260)
for i,(x,y,z) in enumerate([(-421,886,558),(1178,-240,590),(726,574,496)]):
    amber('Snow fill '+str(i),(x,y,z),2.8,545,8300)

def smoke(m):
    setp(m,shading_model=u.MaterialShadingModel.MSM_UNLIT,blend_mode=u.BlendMode.BLEND_TRANSLUCENT)
    pins=[u.CustomInput(),u.CustomInput(),u.CustomInput()]
    for pin,label in zip(pins,['Loc','Centre','Secs']):pin.set_editor_property('input_name',label)
    fx=node(m,u.MaterialExpressionCustom,-430,264,code="""
float h=saturate((Loc.z-Centre.z+264.)/530.);
float t=Secs+Centre.x*.035;
float w=(Loc.x-Centre.x)*.01;
float offset=.21*h+2.61*h*h+.22*h*sin(17.*h-t*1.24)+.068*sin(27.*h-2.*t);
float dx=(w-offset)/(.08+.32*h+.23*h*(1.+sin(22.*h-t*1.7)));
float alpha=.74+.12*sin(20.*h-t*2.4)+.12*sin(51.*h-4.*t);
return .39*alpha*exp(-dx*dx)*smoothstep(0.,.059,h)*(1.-smoothstep(.07,.96,h));
""",inputs=pins,output_type=u.CustomMaterialOutputType.CMOT_FLOAT1)
    wire(node(m,u.MaterialExpressionWorldPosition,-1190,208),fx,'Loc')
    wire(node(m,u.MaterialExpressionActorPositionWS,-1190,480),fx,'Centre')
    wire(node(m,u.MaterialExpressionTime,-1190,721),fx,'Secs')
    assert M.connect_material_property(fx,'',P.MP_OPACITY)
    assert M.connect_material_property(const(m,(.32,.34,.39)),'',P.MP_EMISSIVE_COLOR)
plume=set_material('ChimneySmoke',smoke)
sites=[(-21,53,1.95),(-18,52,1.74),(-15,50,2.08),(-11,59,1.84),(-7,55,1.7),(-4,52,2.06),(.2,55,1.81),(4,60,1.84),(12,51,2.1),(15,48,1.79),(19,50,2.15),(25,56,1.77),(30,52,1.74),(33,56,1.88),(-22,64,1.85),(6,50,1.7),(10,62,1.85),(22,62,2.02)]
for j,(x,y,w) in enumerate(sites):
    if w==1.7 or j%4==2: continue
    base_z=valley(x,y)+.025*w
    pos=((x+.22*w)*100,-(y+.34*w)*100,100*(base_z+1.47*w)+265)
    cloud=deco(u.StaticMeshActor,'Woodsmoke '+str(j),pos)
    cloud.set_actor_location(V(*pos),False,False)
    c=cloud.static_mesh_component
    c.set_static_mesh(assets.load_asset('/Engine/BasicShapes/Plane'))
    c.set_material(0,plume)
    c.set_cast_shadow(False)
    c.set_collision_profile_name('NoCollision')
    cloud.set_actor_scale3d(V(7.4,5.3,1.))
    cloud.set_actor_rotation(R(roll=90,pitch=0,yaw=0),False)
print('RESULT chimneys')
palette=json.loads((root/'SourceArt/palette.json').read_text())
def tweed(m):
    color=palette[swatch]
    code="float3 base=float3(%g,%g,%g);" % tuple(color)
    code+="""
float2 uv=float2(Place.x+.74*Place.z,Place.y+.51*Place.z);
float2 warp=sin(uv*5.7);
float grain=frac(sin(dot(floor(uv*2.),float2(.384,2.38)))*724.3);
float3 cloth=base*(.93+.08*warp.x*warp.y+.10*grain);
"""
    if swatch=='Woven_rug':
        code+="""
float2 p=Place.xy-float2(645.,428.);
float edge=max(abs(p.x),abs(p.y));
float2 tile=abs(frac(p/41.+.5)-.5);
float d=tile.x+tile.y;
float band=1.-smoothstep(.024,.042,abs(d-.32));
float fill=1.-smoothstep(.052,.125,d);
float accent=1.-smoothstep(.032,.053,abs(d-.43));
float3 yarn=lerp(cloth,float3(.12,.021,.013),.51);
float side=1.-smoothstep(147.,152.,edge);
float3 pattern=lerp(yarn,float3(.86,.54,.23),.68*band+.78*fill);
pattern=lerp(pattern,float3(.10,.026,.016),accent*.78);
cloth=lerp(cloth,pattern,side*smoothstep(296.,300.,Place.z));
"""
    procedural(m,code+"return cloth;",P.MP_BASE_COLOR,-512,-258)
    assert M.connect_material_property(node(m,u.MaterialExpressionConstant,-280,481,r=.88),'',P.MP_ROUGHNESS)
for swatch in ('Oatmeal_boucle','Cognac','Forest_wool','Woven_rug'):
    mat=set_material('Tweed_'+swatch,tweed)
    obj=existing['Alpine Chalet'].static_mesh_component
    for idx,slot in enumerate(obj.static_mesh.static_materials):
        if swatch in str(slot.material_slot_name):obj.set_material(idx,mat)
print('RESULT fabrics')
# Pocket shadows between crystals, packed treads and blue compression layers.
def shader(m,txt,prop,sz,yy=0):
    pins=[u.CustomInput() for _ in range(4)]
    for pin,n in zip(pins,['WorldPos','FaceN','Secs','Viewer']):pin.set_editor_property('input_name',n)
    fx=node(m,u.MaterialExpressionCustom,-426,yy,code=txt,inputs=pins,output_type=sz)
    for i,(n,k) in enumerate([('WorldPos',u.MaterialExpressionWorldPosition),('FaceN',u.MaterialExpressionPixelNormalWS),('Secs',u.MaterialExpressionTime),('Viewer',u.MaterialExpressionCameraPositionWS)]):
        wire(node(m,k,-1080,yy-200+i*202),fx,n)
    assert M.connect_material_property(fx,'',prop)
rgb=u.CustomMaterialOutputType.CMOT_FLOAT3
scalar=u.CustomMaterialOutputType.CMOT_FLOAT1
noiseSrc="""
struct Fields {
float hash(float2 p) {
  float3 r=frac(p.xyx*float3(.11369,.13787,.14751));
  r+=dot(r,r.yzx+19.19);
  return frac((r.x+r.y)*r.z);
}
float value(float2 p) {
  float2 k=floor(p),s=frac(p);
  s=s*s*(3.-2.*s);
  return lerp(lerp(hash(k),hash(k+float2(1,0)),s.x),lerp(hash(k+float2(0,1)),hash(k+1.),s.x),s.y);
}
};
Fields F;
float3 p=WorldPos*.01;
float2 uv=p.xy+float2(.31,.55)*p.z;
float3 n=FaceN*sign(FaceN.z+.000001);
"""
def powder(m):
    shader(m,noiseSrc+"""
float drift=F.value(uv*.8)+.5*F.value(uv*2.2);
float ripple=sin(7.*uv.y+uv.x*1.6+5.*drift);
float sheen=.88+.084*drift+.024*ripple+.052*(F.value(uv*35.)-.45);
float detail=F.value(uv*4.7)+.48*F.value(uv*12.5);
float run=clamp(-p.x,4.,46.);
float off=-p.y+6.25-.235*(run-4.)-1.65*sin((run-4.)*.223);
float id=round(run/.592);
float toe=run-.592*id;
float foot=off-.18*sin(run*.72)-.123*cos(3.14159265*id)-toe*.12*cos(3.14159265*id);
float edge=length(float2(toe/.153,foot/.077))+.057*(detail-.6);
float trace=(1.-smoothstep(.74,1.08,edge))*smoothstep(4.4,6.,-p.x)*(1.-smoothstep(45.,46.,-p.x));
float tread=.36+.16*smoothstep(.10,.32,abs(frac(toe*31.+abs(foot)*9.)-.5));
float cap=smoothstep(.525,.72,n.z+.11*drift+.115*detail-.08*ripple);
float3 baseRock=lerp(float3(.028,.047,.078),float3(.155,.215,.31),saturate(detail*.91));
float3 snow=float3(.78,.865,.96)*sheen*(1.-trace*tread);
return lerp(baseRock,snow,cap);
""",P.MP_BASE_COLOR,rgb)
    shader(m,noiseSrc+"""
float shade=smoothstep(.53,.79,n.z+.16*F.value(uv*4.));
float dist=length(Viewer-WorldPos);
float2 grain=uv*48.;
float2 sub=frac(grain)-.5;
float glint=F.hash(floor(grain));
float spark=smoothstep(.964,.998,glint)*exp(-dot(sub,sub)*40.)*pow(saturate(.47+.53*sin(dist*.112+glint*111.)),6.);
float blowing=smoothstep(.54,.92,F.value(float2(uv.x*.55-Secs*1.2,uv.y*4.+1.33*F.value(uv))))*F.value(uv*.35-Secs*.36);
return float3(.017,.041,.083)*(.24+.77*shade)+shade*float3(.49,.76,.95)*(spark*(1.-smoothstep(120.,398.,dist))+.112*blowing);
""",P.MP_EMISSIVE_COLOR,rgb,1030)
    assert M.connect_material_property(node(m,u.MaterialExpressionConstant,-355,1760,r=.7),'',P.MP_ROUGHNESS)
powderMat=set_material('DriftSnow',powder)
def outcrop(m):
    shader(m,noiseSrc+"""
float ridge=F.value(uv*1.9)+.31*F.value(uv*7.4);
float beds=sin(p.z*29.+p.x*4.-p.y*7.+ridge*3.);
float frost=smoothstep(.48,.79,n.z*.71+.48*ridge+.11*beds);
return lerp(float3(.064,.114,.183)*(.55+.68*ridge+.19*beds),float3(.47,.62,.76),frost);
""",P.MP_BASE_COLOR,rgb)
    assert M.connect_material_property(const(m,(.011,.024,.045),-460,740),'',P.MP_EMISSIVE_COLOR)
shale=set_material('WinterSlate',outcrop)
for name in ('Ascent','Waymarks','RimeLedges'):
    if 'Alpine '+name in existing:editor.destroy_actor(existing['Alpine '+name])
for key in ('WhiteSpine','FrostCrags'):
    mesh=assets.load_asset('/Game/Alpine/Meshes/'+key)
    assert mesh and mesh.get_editor_property('nanite_settings').enabled
    a=deco(u.StaticMeshActor,key,(0,0,0))
    c=a.static_mesh_component
    c.set_static_mesh(mesh)
    c.set_collision_profile_name('BlockAll' if key=='WhiteSpine' else 'NoCollision')
    c.set_cast_shadow(True)
    for i,slot in enumerate(mesh.static_materials):
        k=str(slot.material_slot_name)[3:].split('.')[0]
        mat=powderMat if key=='WhiteSpine' or k=='Wind_packed_snow' else shale if k in ('Dawn_rock','Granite_faces') else assets.load_asset('/Game/Alpine/Materials/M_'+k)
        assert mat,k
        c.set_material(i,mat)
for idx,loc in enumerate(json.loads((root/'SourceArt'/'beacons.json').read_text())):
    amber('Ridge lamp '+str(idx),loc,.72,244,2420)
print('RESULT ridge')

exec((root/'Tools'/'drift.py').read_text(encoding='utf-8-sig'))
print('RESULT exposure')
assert levels.save_current_level()
print('RESULT vista saved')






