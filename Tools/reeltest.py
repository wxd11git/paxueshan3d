import unreal as u
import time
from pathlib import Path
base=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))/'Temp'
editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
levels=u.get_editor_subsystem(u.LevelEditorSubsystem)
levels.load_level('/Game/Alpine/Aurora')
world=editor.get_editor_world()
u.SystemLibrary.execute_console_command(world,'t.MaxFPS 120')
u.SystemLibrary.execute_console_command(world,'r.ScreenPercentage 100')
import json
path=json.loads((base.parent/'SourceArt'/'trail.json').read_text())
def foot(d):
    x,y,z=path[round((d-4)*4)]
    return (x,y,z+160)
import math,traceback
def ridge(d):
    t=(d-4)*4
    i=int(t)
    return [a+(b-a)*(t-i)+dz for a,b,dz in zip(path[i],path[i+1],[0,0,160])]
def frame(t):
    return (*ridge(35+t*3),-111+12*t,-3+6*t)
directory=base/'ReelTest'
directory.mkdir(exist_ok=True)
size=32
count=0
job=None
start=time.monotonic()
last=start
sent=0
def aim(i):
    x,y,z,a,b=frame(i/size)
    editor.set_level_viewport_camera_info(u.Vector(x,y,z),u.Rotator(roll=0,pitch=b,yaw=a))
def tick(delta):
    global count,job,last,sent,start
    now=time.monotonic()
    try:
        if now-start<4:return
        fn=directory/('%05d.png'%count)
        if job is None:
            job=u.AutomationLibrary.take_high_res_screenshot(1920,1080,str(fn))
            sent=now
            return
        if not (fn.exists() and job.is_task_done()):
            if now-sent>10:raise Exception('no image')
            return
        if count%8==0 or count==size-1:print('RESULT frame',count,now-start,now-sent)
        count+=1
        if count<size:
            aim(count)
            job=None
            return
    except Exception:print('RESULT film error',traceback.format_exc())
    u.unregister_slate_post_tick_callback(handle)
    u.SystemLibrary.quit_editor()
aim(0)
handle=u.register_slate_post_tick_callback(tick)

