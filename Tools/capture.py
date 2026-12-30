import unreal as u
import time
from pathlib import Path
base=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))/'Temp'
editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
levels=u.get_editor_subsystem(u.LevelEditorSubsystem)
levels.load_level('/Game/Alpine/SnowPass')
world=editor.get_editor_world()
u.SystemLibrary.execute_console_command(world,'t.MaxFPS 45')
u.SystemLibrary.execute_console_command(world,'r.ScreenPercentage 100')
views=[('Approach',(-160,1640,258),-70,7),('Porch',(270,540,372),-76,10),('Inside',(334,-158,467),-36,1),('Ridge',(-680,475,484),-172,19),('Summit',(-4560,-327,2366),14,-19)]
exec((base.parent/'Tools/route.py').read_text(),{})
i=0
timer=0
frames=0
def aim():
    global timer, frames
    name,loc,yaw,pitch=views[i]
    editor.set_level_viewport_camera_info(u.Vector(*loc),u.Rotator(roll=0,pitch=pitch,yaw=yaw))
    print('RESULT viewing',name)
    timer=time.monotonic()
    frames=0
def on_tick(delta):
    global i,frames,job
    frames+=1
    if frames<40 or time.monotonic()-timer<2.5: return
    if job is None:
        job=u.AutomationLibrary.take_high_res_screenshot(1280,720,str(base/(views[i][0]+'3.png')))
    elif job.is_task_done() and time.monotonic()-timer>4:
        job=None
        i+=1
        if i==len(views):
            u.unregister_slate_post_tick_callback(handle)
            u.SystemLibrary.quit_editor()
        else:aim()
job=None
aim()
handle=u.register_slate_post_tick_callback(on_tick)

