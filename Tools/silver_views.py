import unreal as u
import time
from pathlib import Path
base=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))/'Temp'
editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
levels=u.get_editor_subsystem(u.LevelEditorSubsystem)
levels.load_level('/Game/Alpine/SilverRidge')
world=editor.get_editor_world()
u.SystemLibrary.execute_console_command(world,'t.MaxFPS 45')
u.SystemLibrary.execute_console_command(world,'r.ScreenPercentage 100')
import json
path=json.loads((base.parent/'SourceArt'/'trail.json').read_text())
def foot(d):
    x,y,z=path[round((d-4)*4)]
    return (x,y,z+160)
views=[
('Ridge',foot(45.75),-153,15),
('Pass',foot(25),-169,19),
('Village',foot(44),-83,2),
('Porch',(310,272,461),97,11),
('Face',foot(45),-171,14),
('Dawn',foot(45.75),-152,13),
('Pines',foot(43),96,-4),
('Upper',foot(29),-165,19),
('DayVillage',foot(45),-61,-3)]
i=0
timer=0
frames=0
job=None
def aim():
    global timer,frames
    name,loc,yaw,pitch=views[i]
    if i==5: levels.load_level('/Game/Alpine/FirstLight')
    editor.set_level_viewport_camera_info(u.Vector(*loc),u.Rotator(roll=0,pitch=pitch,yaw=yaw))
    print('RESULT viewing',name)
    timer=time.monotonic()
    frames=0
def on_tick(delta):
    global i,frames,job
    frames+=1
    wait=5. if i in (0,5) else 1.2
    if frames<38 or time.monotonic()-timer<wait:return
    filepath=base/(views[i][0]+'Silver.png')
    if job is None:job=u.AutomationLibrary.take_high_res_screenshot(2560,1440,str(filepath))
    elif job.is_task_done() and filepath.exists():
        job=None
        i+=1
        if i==len(views):
            print('RESULT gallery done')
            u.unregister_slate_post_tick_callback(handle)
            u.SystemLibrary.quit_editor()
        else:aim()
aim()
handle=u.register_slate_post_tick_callback(on_tick)



