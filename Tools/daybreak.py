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
route=json.loads((root/'SourceArt/trail.json').read_text())
def place(level,d,yaw,pitch):
    if assets.does_asset_exist(level):
        assert levels.load_level(level)
    else:
        assert levels.new_level_from_template(level,'/Game/Alpine/Aurora')
    actors={o.get_actor_label():o for o in editor.get_all_level_actors()}
    start=actors['Alpine Trailhead']
    x,y,z=route[round(4*(d-4))]
    start.set_actor_location(V(x,y,z+124),False,True)
    start.set_actor_rotation(R(roll=0,pitch=pitch,yaw=yaw),False)
    print('RESULT place',level,start.get_actor_location())
    return actors

existing=place('/Game/Alpine/FirstLight',44.5,-112,6)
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
    if key not in ("PolarSky","ApricotSky","DriftingSnow","CoffeeSteam","HearthSparks","DancingFlame","ChimneySmoke","Spindrift","ValleyMist","Spume"): M.set_material_usage(m,u.MaterialUsage.MATUSAGE_NANITE)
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
def polar(m):
    setp(m,shading_model=u.MaterialShadingModel.MSM_UNLIT,is_sky=True)
    pins=[u.CustomInput(),u.CustomInput()]
    for pin,label in zip(pins,['Eye','Moment']):pin.set_editor_property('input_name',label)
    fx=node(m,u.MaterialExpressionCustom,-370,-300,code=noiseSrc.split('float3 p=WorldPos')[0]+"""
float3 ray=-normalize(Eye);
float3 sun=normalize(float3(-.413,-.849,.309));
float sep=length(ray-sun);
float h=asin(clamp(ray.z,-.99999,.99999));
float day=exp(-sep*1.9);
float3 zenith=float3(.052,.24,.475);
float3 peach=lerp(float3(1.17,.49,.345),float3(3.3,1.48,.59),day);
float3 haze=lerp(float3(.6,.65,.94),peach,smoothstep(-.07,.13,h));
float3 bg=lerp(haze,zenith,smoothstep(.075,.84,h));
bg+=float3(.42,.191,.23)*exp(-9.*abs(h-.32));
float2 at=ray.xy/max(ray.z+.045,.024);
float2 uv=at*float2(1.37,3.44)+Moment*float2(.011,-.007);
float warp=F.value(uv*.73)+.37*F.value(uv*1.9);
float2 q=uv+float2(warp,.78*warp);
float density=F.value(q)+.53*F.value(q*2.17)+.31*F.value(q*4.4)+.17*F.value(q*8.7)+.094*F.value(q*17.41);
float cloud=smoothstep(.93,1.54,density)*smoothstep(.089,.31,h);
float3 ice=lerp(float3(1.57,.93,.682),float3(.225,.331,.54),smoothstep(1.29,1.92,density));
bg=lerp(bg,ice+float3(.48,.25,.167)*day,cloud*.74);
bg+=float3(3.4,1.068,.258)*exp(-5.9*sep)+float3(6.2,2.21,.81)*exp(-25.*sep);
bg+=float3(18.,12.5,6.)*(1.-smoothstep(.027,.0285,sep));
return bg;""",inputs=pins,output_type=u.CustomMaterialOutputType.CMOT_FLOAT3)
    wire(node(m,u.MaterialExpressionCameraVectorWS,-810,-200),fx,'Eye')
    wire(node(m,u.MaterialExpressionTime,-810,200),fx,'Moment')
    assert M.connect_material_property(fx,'',P.MP_EMISSIVE_COLOR)
sky=set_material('ApricotSky',polar)
existing['Alpine Afterglow'].static_mesh_component.set_material(0,sky)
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
float snowLine=.625+fold*.038-stone*.098-.24*smoothstep(13.,69.,P.z);
float wind=.06*sin(P.x*2.07+P.y*.38+P.z*.42+fold)+.025*cos(P.y*3.+P.x*5.);
float ice=smoothstep(snowLine-.031,snowLine+.055,n.z+wind+.27*(Grain.r-.45));
float side=saturate(dot(n,normalize(float3(-.434,-.747,.516))));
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
float depth=smoothstep(42.,205.,dist);
float3 dusk=lerp(float3(.056,.101,.185),float3(.288,.431,.696),ice)*(.65+.44*stone);
float3 light=lerp(float3(.44,.28,.23),float3(2.64,1.368,.627),ice);
float fall=side*side*smoothstep(-3.,36.,P.z+rift);
float3 faces=dusk+light*fall+.18*crest*float3(1.,.5,.57);
faces=lerp(faces,float3(.78,.56,.69),depth*(.48-.23*crest));
return lerp(faces,float3(.51,.594,.805),coverage);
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

lit=set_material('FirstLightAlps',ridge)
for label in ['Peaks','GlacierWall','HighAlps','Basin floor']:
    peaks=existing['Alpine '+label].static_mesh_component
    for idx in range(peaks.get_num_materials()):
        peaks.set_material(idx,lit)
# Dawn on the west cirque. Blue ice remains visible under the cornices.
def wall(m):
    setp(m,shading_model=u.MaterialShadingModel.MSM_UNLIT)
    shader(m,noiseSrc+"""
float veins=F.value(uv*1.13)+.51*F.value(uv*2.46)+.32*F.value(uv*6.34);
float2 q=uv+float2(.5,-.27)*veins;
float layer=.081*sin(p.x*3.6-p.z*5.1+p.y*1.5+veins*2.2);
float flow=F.value(float2(q.x*.25+q.y*.6,q.y*1.23-q.x*.29));
float alt=smoothstep(29.,75.,p.z);
float snowHeight=lerp(.584,.277,alt);
float ice=smoothstep(snowHeight-.025,snowHeight+.036,n.z+.16*(flow-.4)+.21*(veins-.8)+layer);
float l=saturate(dot(n,normalize(float3(.134,-.815,.549))));
float back=saturate(dot(n,normalize(float3(.47,.68,.24))));
float3 rock=lerp(float3(.011,.024,.048),float3(.096,.167,.272),l*l);
float3 snow=lerp(float3(.043,.114,.23),float3(.53,.72,.85),l*l);
float3 c=lerp(rock,snow,ice)*(.6+.36*veins+.094*flow);
c+=alt*(ice*.78+.22)*float3(.229,.099,.133)*pow(l,2.3);
c+=back*back*float3(.024,.052,.084);
float2 crosswind=p.xy*.037+float2(.035,-.023)*Secs;
float fine=F.value(crosswind)+.54*F.value(crosswind*2.45)+.19*F.value(crosswind*5.9);
float wisp=exp(-pow(abs(p.z-17.-fine*8.),2.)*.039)*smoothstep(.49,1.32,fine);
float haze=saturate(.12+.32*wisp+.78*(1.-smoothstep(0.,31.,p.z+fine*6.)));
float3 blue=lerp(float3(.053,.098,.183),float3(.339,.474,.721),ice)*(.58+.43*veins);
float3 light=lerp(float3(.49,.209,.117),float3(3.15,1.42,.521),ice);
float3 fire=light*l*sqrt(l)*smoothstep(7.,41.,p.z+fine*8.);
return lerp(blue+fire+.135*alt*float3(1.,.46,.24),float3(.549,.599,.817),haze);
""",P.MP_EMISSIVE_COLOR,rgb)

existing['Alpine NorthWall'].static_mesh_component.set_material(0,set_material('RoseIce',wall))
sun=existing['Alpine Late afternoon']
sun.set_actor_rotation(R(roll=0,pitch=-18,yaw=64),False)
sc=sun.get_component_by_class(u.DirectionalLightComponent)
sc.set_light_color(u.LinearColor(1.,.567,.298,1))
sc.set_intensity(7.9)
setp(sc,light_source_angle=1.6)
sk=existing['Alpine Sky capture'].get_component_by_class(u.SkyLightComponent)
sk.set_intensity(1.47)
sk.set_light_color(u.LinearColor(.43,.639,1.,1))
fog=existing['Alpine Valley haze'].get_component_by_class(u.ExponentialHeightFogComponent)
setp(fog,fog_density=.144,fog_height_falloff=.26,start_distance=1740.,fog_max_opacity=.34)
try:setp(fog,fog_inscattering_luminance=u.LinearColor(.27,.306,.44,1))
except Exception as error:print('RESULT fog',error)
settings_actor=existing['Alpine Window exposure']
pp=settings_actor.get_editor_property('settings')
for key,val in dict(auto_exposure_min_brightness=.47,auto_exposure_max_brightness=1.52,auto_exposure_bias=-.08,bloom_intensity=.282,vignette_intensity=.205).items():
    pp.set_editor_property('override_'+key,True)
    pp.set_editor_property(key,val)
setp(settings_actor,settings=pp)
for label,a in existing.items():
    if label.startswith('Alpine High snowfall ') and not label.endswith('0'):
        a.set_actor_hidden_in_game(True)
        a.static_mesh_component.set_visibility(False)

def blend_foothills(actors):
    a=actors.get('Alpine ValleyFolds')
    if a is None:
        a=editor.spawn_actor_from_class(u.StaticMeshActor,V(0,0,0))
        a.set_actor_label('Alpine ValleyFolds')
    c=a.static_mesh_component
    mesh=assets.load_asset('/Game/Alpine/Meshes/ValleyFolds')
    assert mesh
    c.set_static_mesh(mesh)
    c.set_collision_profile_name('NoCollision')
    c.set_cast_shadow(False)
    for i,s in enumerate(mesh.static_materials):
        key=str(s.material_slot_name)[3:]
        if key in ('Sunlit_glacier','Wind_packed_snow'):key='IcePowder'
        mat=assets.load_asset('/Game/Alpine/Materials/M_'+key)
        assert mat,key
        c.set_material(i,mat)
    print('RESULT foothills',a.get_actor_label())
blend_foothills(existing)

assert levels.save_current_level()
print('RESULT daybreak saved')

