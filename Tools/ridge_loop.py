import unreal as u, math, time, json, traceback
from pathlib import Path
root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
levels=u.get_editor_subsystem(u.LevelEditorSubsystem)
levels.load_level('/Game/Alpine/Aurora')
route=json.loads((root/'SourceArt/trail.json').read_text())
targets=[(-125,1170),(-43,855),(51,704),(-94,669),(-315,632),(-425,610)]+[p[:2] for p in route[5::4]]+[route[-1][:2]]
targets+=list(reversed(targets[3:-1]))+[(55,714),(148,560),(293,401),(300,185),(300,-154),(356,-380),(353,-551)]
index=0
start=time.monotonic()
last=start
ending=0
pawn=None
def stop():
    global ending
    levels.editor_request_end_play()
    ending=1
def tick(delta):
    global pawn,index,last,ending
    now=time.monotonic()
    if ending:
        ending+=1
        if ending>20:
            u.unregister_slate_post_tick_callback(handle)
            u.SystemLibrary.quit_editor()
        return
    try:
        if now-start>120:
            print('RESULT timeout',index)
            stop()
            return
        worlds=u.EditorLevelLibrary.get_pie_worlds(False)
        if not worlds:return
        if pawn is None:
            pawn=u.GameplayStatics.get_player_character(worlds[0],0)
            if pawn is None:return
            print('RESULT spawned',pawn.get_actor_location(),pawn.get_class().get_name())
            last=now
        pos=pawn.get_actor_location()
        x,y=targets[index]
        prev=targets[max(0,index-1)]
        heading=math.degrees(math.atan2(y-prev[1],x-prev[0]))
        pawn.get_controller().set_control_rotation(u.Rotator(roll=0,yaw=heading+28*math.sin(.77*now), pitch=11*math.sin(now)+(-19 if index>48 else 13)))
        dx,dy=x-pos.x,y-pos.y
        dist=math.hypot(dx,dy)
        if dist<35:
            print('RESULT reached',index,round(pos.x),round(pos.y),round(pos.z))
            index+=1
            last=now
            if index==len(targets):
                print('RESULT ridge loop complete')
                stop()
            return
        if now-last>5:
            print('RESULT stuck',index,pos,x,y)
            stop()
            return
        pawn.add_movement_input(u.Vector(dx/dist,dy/dist,0),min(.72,dist/120))
    except Exception:
        print('RESULT failure',traceback.format_exc())
        stop()
print('RESULT begin',levels.editor_request_begin_play.__doc__)
handle=u.register_slate_post_tick_callback(tick)
try:
    levels.editor_request_begin_play()
except Exception:
    print('RESULT failure',traceback.format_exc())
    ending=1


