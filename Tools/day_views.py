import unreal as u
import time
from pathlib import Path
base=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))/'Temp'
editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
levels=u.get_editor_subsystem(u.LevelEditorSubsystem)
levels.load_level('/Game/Alpine/FirstLight')
world=editor.get_editor_world()
u.SystemLibrary.execute_console_command(world,'t.MaxFPS 45')
u.SystemLibrary.execute_console_command(world,'r.ScreenPercentage 100')
import json
path=json.loads((base.parent/'SourceArt'/'trail.json').read_text())
def foot(d):
    x,y,z=path[round((d-4)*4)]
    return (x,y,z+160)
views=[('North',foot(42),-168,12),('Crest',foot(46),-152,9),('Balcony',foot(44),-116,1),('Top',foot(45),-68,1),('Thaw',foot(37),-79,-3),('Window',(374,-399,447),-97,14),('Lounge',(334,-158,463),-42,6),('Path',(-160,1640,258),-70,12),('Headwall',foot(45),-176,17),('ValleyFloor',foot(45),110,-23),('WestFace',foot(40),-151,13),('Glow',foot(43),-81,-6),('TrailIn',(-199,678,386),-165,14),('Ascent',foot(10),-179,18),('Face',foot(20),-177,19),('Pass',foot(27),-162,16),('Alpine',foot(34),-111,0),('Bowl',foot(41),-86,-1),('West',foot(45),-168,8),('East',foot(45),0,-12),('South',foot(42),87,-2),('Below',foot(32),19,-27),('Slope',foot(25),-59,-8),('Foot',foot(13),-177,-13)]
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
    if frames<25 or time.monotonic()-timer<(5 if i==0 else 1.03): return
    if job is None:
        job=u.AutomationLibrary.take_high_res_screenshot(1152,648,str(base/(views[i][0]+'D1.png')))
    elif job.is_task_done() and time.monotonic()-timer>1.6:
        job=None
        i+=1
        if i==len(views):
            u.unregister_slate_post_tick_callback(handle)
            u.SystemLibrary.quit_editor()
        else:aim()
job=None
aim()
handle=u.register_slate_post_tick_callback(on_tick)







