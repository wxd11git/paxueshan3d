import unreal as u
import time
from pathlib import Path
base=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))/'Temp'
editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
levels=u.get_editor_subsystem(u.LevelEditorSubsystem)
levels.load_level('/Game/Alpine/SilverRidge')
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
# In-engine tracking shots. Interpolate positions along the actual trail for the ascent.
out=base/'SnowReel'
out.mkdir(exist_ok=True)
def shot(k,t):
    s=.32*t+.68*t*t*(3-2*t)
    if k==0:return (*ridge(19.+4.6*s),-178+12*s,16+10*s)
    if k==1:return (*ridge(44.6+1.35*s),-169+25*s,19-4*s)
    if k==2:return (*ridge(44.25+.52*s),-95.+31*s,5.-10*s)
    if k==3:return (-161+48*s,1640-149*s,257+32*s,-69.-2*s,11.+3*s)
    if k==4:return (365.+39*s,-391.-52*s,446.+9*s,-102.+11*s,12.+2*s)
    if k==5:return (*ridge(25.3+4.8*s),-172+14*s,17+6*s)
    if k==6:return (*ridge(45.2+.58*s),-161+34*s,17-6*s)
    if k==7:return (*ridge(44.2+.7*s),-119+38*s,10-9*s)
lengths=[96,108,108,84,84,96,108,108]
k=i=n=0
job=None
sent=0
warm=0
def aim():
    global warm
    if i==0:
        print('RESULT take',k,n)
        if k==5:levels.load_level('/Game/Alpine/FirstLight')
        warm=175 if k in (0,5) else 70
    x,y,z,a,b=shot(k,i/(lengths[k]-1))
    editor.set_level_viewport_camera_info(u.Vector(x,y,z),u.Rotator(roll=0,pitch=b,yaw=a))
start=time.monotonic()
elapsed=0
def tick(delta):
    global k,i,n,job,sent,warm,elapsed
    now=time.monotonic()
    elapsed+=delta
    try:
        if warm:
            warm-=1
            return
        fn=out/('%05d.png'%n)
        if job is None:
            job=u.AutomationLibrary.take_high_res_screenshot(1920,1080,str(fn))
            sent=now
            return
        if not (fn.exists() and job.is_task_done()):
            if now-sent>11:raise Exception('no image for '+str(n))
            return
        if n%32==0:print('RESULT frame',n,round(now-start,2),round(elapsed,2),round(delta,4))
        n+=1
        i+=1
        if i>=lengths[k]:
            i=0
            k+=1
        if k<len(lengths):
            aim()
            job=None
            return
        print('RESULT reel saved',n)
    except Exception:print('RESULT film error',traceback.format_exc())
    u.unregister_slate_post_tick_callback(handle)
    u.SystemLibrary.quit_editor()
aim()
handle=u.register_slate_post_tick_callback(tick)

