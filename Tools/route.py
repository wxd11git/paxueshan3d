import unreal as u
import math
levels=u.get_editor_subsystem(u.LevelEditorSubsystem)
levels.load_level('/Game/Alpine/SnowPass')
world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
V=u.Vector
S=u.SystemLibrary
def trace(p,q):
    hit=S.line_trace_single(world,V(*p),V(*q),u.TraceTypeQuery.ECC_VISIBILITY,False,[],u.DrawDebugTrace.NONE,True)
    if hit:
        return hit.to_tuple()
def z_at(x,y,top=320):
    hit=trace((x,y,top),(x,y,-3000))
    return round(hit[4].z,1) if hit else None
import json
from pathlib import Path
root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
route=json.loads((root/'SourceArt/trail.json').read_text())
def inspect_route(label,coords):
    issues=[]
    last=None
    for x,y,z in coords:
        ground=z_at(x,y,z+40)
        if ground is None or abs(ground-z)>36:
            issues.append(('Missing',round(x),round(y),ground,round(z)))
            continue
        if last and abs(last-ground)>39:issues.append(('Step',x,y,ground))
        last=ground
        a=V(x,y,ground+115)
        hit=S.capsule_trace_single(world,a,a+V(0,0,1),36.,94.,u.TraceTypeQuery.ECC_VISIBILITY,False,[],u.DrawDebugTrace.NONE,True)
        if hit:
            info=hit.to_tuple()
            issues.append(('Blocked',round(x),round(y),round(ground),str(info[9])[-95:]))
    print('RESULT route',label,len(coords),len(issues),issues[:5])
def interpolate(points):
    coords=[]
    for a,b in zip(points,points[1:]):
        count=int(math.dist(a,b)/12)+1
        coords.extend([[i+(j-i)*t/count for i,j in zip(a,b)] for t in range(count)])
    return coords
inspect_route('cabin',interpolate([(-160,1640,94),(-120,1170,141),(-43,855,174),(145,575,200),(300,420,217),(300,190,300),(300,-210,300)]))
inspect_route('fork',interpolate([(85,694,188),(-120,675,211),(-400,625,222),(-525,550,250)]))
inspect_route('summit',route[5:])
print('RESULT done')
