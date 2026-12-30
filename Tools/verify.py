import unreal as u
import math
levels=u.get_editor_subsystem(u.LevelEditorSubsystem)
levels.load_level('/Game/Alpine/SnowPass')
world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
V=u.Vector
S=u.SystemLibrary
def trace(p,q):
    hit=S.line_trace_single(world,V(*p),V(*q),u.TraceTypeQuery.TRACE_TYPE_QUERY1,False,[],u.DrawDebugTrace.NONE,True)
    if hit:
        return u.GameplayStatics.break_hit_result(hit)
def z_at(x,y,top=320):
    hit=trace((x,y,top),(x,y,-3000))
    return round(hit[4].z,1) if hit else None
print('RESULT game',u.EditorAssetLibrary.load_blueprint_class('/Game/FirstPerson/Blueprints/BP_FirstPersonCharacter'))
start=trace((-160,1640,350),(-160,1640,-300))
print('RESULT spawn',start)
for x in range(0,-3500,-500):
    print('RESULT hillside',x,[z_at(x,y,650) for y in range(1500,-1600,-300)])
for x,y in [(-160,1640),(-150,1250),(-50,930),(124,650),(270,483),(300,419),(300,389),(300,340),(300,290),(300,241),(300,192),(300,100),(300,0),(300,-100),(300,-250)]:
    print('RESULT walk',x,y,z_at(x,y,335))
for z in [340,420,480]:
    print('RESULT door',z,trace((300,140,z),(300,-250,z)))

