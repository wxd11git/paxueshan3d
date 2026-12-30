# Airborne powder crosses the spine in gusts. The lower flurry layer stays near the lodge.
intensity=(.6,.815,1.12)
cycle='float p=SeedPair.x;float v=SeedPair.y;float f=frac(p+ClockTime*(.061+.048*v));float a=p*53.+v*12.+ClockTime*.91;'
move='return float3(94.*(f-p)+25.*cos(a), (300.+260.*v)*(f-p)+72.*sin(a*.62),1200.*(p-f)+24.*cos(a*.73));'
opacity='return fade*fade*.73*smoothstep(52.,166.,distance(Here,ViewOrigin))*(1.-smoothstep(950.,2100.,distance(Here,ViewOrigin)))*smoothstep(0.,.08,f)*(1.-smoothstep(.91,1.,f));'
highsnow=set_material('Spindrift',effects)
for j,xyz in enumerate([(-3650,215,1230),(-4240,-220,2260),(-1960,380,620)]):
    actor=deco(u.StaticMeshActor,'High snowfall '+str(j),xyz)
    actor.set_actor_location(V(*xyz),False,True)
    actor.set_actor_rotation(R(roll=0,pitch=0,yaw=j*107),False)
    c=actor.static_mesh_component
    c.set_static_mesh(assets.load_asset('/Game/Alpine/Meshes/DriftingSnow'))
    c.set_collision_profile_name('NoCollision')
    c.set_cast_shadow(False)
    c.set_material(0,highsnow)
    setp(c,bounds_scale=1.65)
print('RESULT wind')
# Dawn on the west cirque. Blue ice remains visible under the cornices.
def wall(m):
    setp(m,shading_model=u.MaterialShadingModel.MSM_UNLIT)
    shader(m,noiseSrc+"""
float veins=F.value(uv*1.13)+.51*F.value(uv*2.46)+.32*F.value(uv*6.34);
float2 q=uv+float2(.5,-.27)*veins;
float layer=.081*sin(p.x*3.6-p.z*5.1+p.y*1.5+veins*2.2);
float flow=F.value(float2(q.x*.25+q.y*.6,q.y*1.23-q.x*.29));
float alt=smoothstep(29.,75.,p.z);
float snowHeight=lerp(.602,.315,alt);
float ice=smoothstep(snowHeight-.025,snowHeight+.036,n.z+.16*(flow-.4)+.21*(veins-.8)+layer);
float l=saturate(dot(n,normalize(float3(.16,-.91,.57))));
float back=saturate(dot(n,normalize(float3(.47,.68,.24))));
float3 rock=lerp(float3(.011,.024,.048),float3(.096,.167,.272),l*l);
float3 snow=lerp(float3(.043,.114,.23),float3(.62,.78,.96),l*l);
float3 c=lerp(rock,snow,ice)*(.6+.36*veins+.094*flow);
c+=alt*(ice*.78+.22)*float3(.229,.099,.133)*pow(l,2.3);
c+=back*back*float3(.024,.052,.084);
float2 crosswind=p.xy*.037+float2(.035,-.023)*Secs;
float fine=F.value(crosswind)+.54*F.value(crosswind*2.45)+.19*F.value(crosswind*5.9);
float wisp=exp(-pow(abs(p.z-17.-fine*8.),2.)*.039)*smoothstep(.49,1.32,fine);
float haze=saturate(.12+.32*wisp+.78*(1.-smoothstep(0.,31.,p.z+fine*6.)));
return lerp(c,float3(.08,.144,.264),haze);
""",P.MP_EMISSIVE_COLOR,rgb)
north=set_material('Serac',wall)
a=deco(u.StaticMeshActor,'NorthWall',(0,0,0))
c=a.static_mesh_component
c.set_static_mesh(assets.load_asset('/Game/Alpine/Meshes/NorthWall'))
c.set_collision_profile_name('NoCollision')
c.set_cast_shadow(False)
c.set_material(0,north)
def vapour(m):
    setp(m,shading_model=u.MaterialShadingModel.MSM_UNLIT,blend_mode=u.BlendMode.BLEND_TRANSLUCENT)
    assert M.connect_material_property(const(m,tint,-450,-392),'',P.MP_EMISSIVE_COLOR)
    shader(m,noiseSrc.split('float3 n=')[0]+eq,P.MP_OPACITY,scalar)
tint=(.134,.221,.34)
eq="""
float2 q=p.xy*.037+float2(.02,-.018)*Secs;
float field=F.value(q)+.45*F.value(q*2.72)+.23*F.value(q*5.71)+.129*F.value(q*14.3)+.047*F.value(q*35.7);
float r=length(p.xy);
float cloud=smoothstep(.44,1.26,field-.048*p.z);
float vis=smoothstep(25.,47.,r)*(1.-smoothstep(100.,142.,r))*smoothstep(9.,29.,distance(p,Viewer*.01));
float village=1.-.75*(1.-smoothstep(18.,41.,length((p.xy-float2(0.,-52.))*float2(.59,1.))))*smoothstep(.14,6.,p.z);
return (.014+.274*cloud)*vis*village;
"""
clouds=set_material('ValleyMist',vapour)
tint=(.39,.59,.8)
eq="""
float d=-p.x;
float v=p.y-6.25+.235*(d-4.)+1.65*sin((d-4.)*.223);
float h=p.z-(1.68+.485*(d-4.)+.23*sin((d-4.)*.52));
float2 gust=float2(.66*p.x+.14*p.y+.166*Secs,.15*p.y-.66*Secs-.09*p.x);
float curl=F.value(.66*gust)+.24*F.value(gust*2.7);
float w=F.value(gust+curl)+.46*F.value(gust*2.9-.18*Secs)+.22*F.value(gust*6.7);
float edge=smoothstep(7.,12.,d)*(1.-smoothstep(43.,47.,d))*(1.-smoothstep(3.5,7.,abs(v)));
float falloff=exp(-2.95*abs(h-.13))*smoothstep(1.,2.7,length(Viewer*.01-p));
float sight=smoothstep(.065,.31,abs(dot(normalize(Viewer-WorldPos),FaceN)));
return .137*edge*sight*falloff*smoothstep(.84,1.42,w+.16*curl);
"""
spin=set_material('Spume',vapour)
a=deco(u.StaticMeshActor,'WindVeils',(0,0,0))
c=a.static_mesh_component
c.set_static_mesh(assets.load_asset('/Game/Alpine/Meshes/WindVeils'))
c.set_collision_profile_name('NoCollision')
c.set_cast_shadow(False)
c.set_material(0,spin)
c.set_material(1,clouds)
print('RESULT cirque')

# In the deepest ravines the floor is a bank of cold fog, never the underside of the sky.
floor=deco(u.StaticMeshActor,'Basin floor',(0,0,-1780))
c=floor.static_mesh_component
c.set_static_mesh(assets.load_asset('/Engine/BasicShapes/Plane'))
c.set_collision_profile_name('NoCollision')
c.set_cast_shadow(False)
floor.set_actor_scale3d(V(386,386,1))
c.set_material(0,ridge_mat)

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

