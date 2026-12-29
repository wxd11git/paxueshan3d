import unreal as u, time, math, traceback, statistics
from pathlib import Path
root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
levels=u.get_editor_subsystem(u.LevelEditorSubsystem)
levels.load_level('/Game/Alpine/SnowPass')
print('SPIN nanite', [k for k in dir(u.StaticMeshEditorSubsystem) if 'nanite' in k])
for n in ('Ascent','Peaks','Snowfield','Chalet','ForestPath'):
    m=u.EditorAssetLibrary.load_asset('/Game/Alpine/Meshes/'+n)
    print('SPIN assets',n,m.get_editor_property('nanite_settings'))
views=[(-160,1640,211),(300,325,378),(334,-158,410),(619,-483,410)]
index=0
frames=-80
start=time.perf_counter()
last=start
ending=0
pawn=None
times=[]
def stop():
    global ending
    levels.editor_request_end_play()
    ending=1
def tick(delta):
    global pawn,frames,last,ending,index,pc
    now=time.perf_counter()
    if ending:
        ending+=1
        if ending>18:
            u.unregister_slate_post_tick_callback(handle)
            u.SystemLibrary.quit_editor()
        return
    try:
        if now-start>95:
            print('SPIN timeout',index)
            stop()
            return
        if pawn is None:
            worlds=u.EditorLevelLibrary.get_pie_worlds(False)
            if not worlds:return
            pawn=u.GameplayStatics.get_player_character(worlds[0],0)
            if pawn is None:return
            pc=pawn.get_controller()
            print('SPIN start',pawn.get_actor_location())
        if frames==-40:
            pawn.set_actor_location(u.Vector(*views[index]),False,True)
        if frames>=0:
            pc.set_control_rotation(u.Rotator(roll=0,pitch=26*math.sin(frames*math.pi/48),yaw=frames*3-70))
            times.append((now-last)*1000)
        frames+=1
        last=now
        if frames==240:
            print('SPIN view',index,'location',pawn.get_actor_location(),'median p95 p99 max',*[round(v,2) for v in (statistics.median(times),sorted(times)[227],sorted(times)[237],max(times))],'over33ms',sum(t>33.33 for t in times))
            times.clear()
            frames=-40
            index+=1
            if index==len(views):
                print('SPIN complete')
                stop()
    except Exception:
        print('SPIN failure',traceback.format_exc())
        stop()
handle=u.register_slate_post_tick_callback(tick)
levels.editor_request_begin_play()
