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

def cirque(m):
    setp(m,shading_model=u.MaterialShadingModel.MSM_UNLIT)
    shader(m,noiseSrc+"""
float day=DAYLIGHT;
float height=smoothstep(16.,81.,p.z);
float fine=F.value(uv*1.73)+.57*F.value(uv*3.93)+.32*F.value(uv*9.31);
float seams=sin(p.x*2.17+p.y*1.84+p.z*5.33+2.*fine);
float eddy=F.value(uv*.27+.36*fine);
float rough=.18*(fine-.93)+.065*seams+.13*(eddy-.47);
float ice=smoothstep(.54,.65,n.z+rough+.294*height);
float light=saturate(dot(normalize(float3(.146,-.85,.53)),n));
float scatter=saturate(dot(normalize(float3(.35,.63,.27)),n));
float blue=smoothstep(.07,.26,rough+.09*scatter);
float3 rock=lerp(float3(.008,.019,.043),float3(.064,.097,.173),day);
float3 snow=lerp(float3(.05,.119,.231),float3(.347,.488,.69),day);
float3 lit=lerp(float3(.57,.74,.974),float3(2.99,1.45,.58),day);
float3 col=lerp(rock,snow,ice)*(.59+.398*fine+.14*scatter);
col+=lit*(.19+.81*ice)*light*light*(.31+.69*smoothstep(12.,54.,p.z+7.*eddy));
col+=blue*float3(.024,.082,.14)*ice;
float2 wind=p.xy*float2(.038,.062)+float2(.024,-.041)*Secs;
float bank=F.value(wind)+.49*F.value(wind*2.6)+.29*F.value(wind*5.2);
float wrap=exp(-abs(p.z-22.-bank*6.)*.29)*smoothstep(.47,1.21,bank);
float dist=length(p-Viewer*.01);
float haze=saturate(.037+.112*smoothstep(53.,148.,dist)+.41*wrap+.86*(1.-smoothstep(1.,28.,p.z+bank*4.)));
return lerp(col,lerp(float3(.088,.156,.281),float3(.581,.62,.79),day),haze);
""".replace('DAYLIGHT','1.' if day else '0.'),P.MP_EMISSIVE_COLOR,rgb)
for day in (False,True):
    mat=set_material('AmberCirque' if day else 'SilverCirque',cirque)
    for label in (['FirstLight'] if day else ['RidgeView','Aurora']):
        source='/Game/Alpine/'+label
        target='/Game/Alpine/SilverRidge' if label=='RidgeView' else source
        if assets.does_asset_exist(target):
            assert levels.load_level(target)
        else:
            assert levels.new_level_from_template(target,source)
        actors={o.get_actor_label():o for o in editor.get_all_level_actors()}
        for item,key in [('NorthWall','SilverCirque'),('ValleyFolds','SnowWoods')]:
            c=actors['Alpine '+item].static_mesh_component
            mesh=assets.load_asset('/Game/Alpine/Meshes/'+key)
            assert mesh
            c.set_static_mesh(mesh)
            c.set_collision_profile_name('NoCollision')
            c.set_cast_shadow(False)
            for i,slot in enumerate(mesh.static_materials):
                kind=str(slot.material_slot_name)[3:].split('.')[0]
                if kind in ('Sunlit_glacier','Wind_packed_snow'):kind='IcePowder'
                value=mat if item=='NorthWall' else assets.load_asset('/Game/Alpine/Materials/M_'+kind)
                assert value,kind
                c.set_material(i,value)
        assert levels.save_current_level()
        print('RESULT updated',label)

