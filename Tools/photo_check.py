import unreal as u, math, time, json, traceback
from pathlib import Path
root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
levels=u.get_editor_subsystem(u.LevelEditorSubsystem)
levels.load_level('/Game/Alpine/SilverRidge')
route=json.loads((root/'SourceArt/trail.json').read_text())
t0=time.monotonic()
n=0
ready=0
stage=0
controller=None
def tick(delta):
    global n,controller,stage,ready
    n+=1
    try:
        if time.monotonic()-t0>40:raise Exception('timeout')
        if stage==5:
            if n-ready>34 and not u.EditorLevelLibrary.get_pie_worlds(False):
                u.unregister_slate_post_tick_callback(handle)
                u.SystemLibrary.quit_editor()
            return
        worlds=u.EditorLevelLibrary.get_pie_worlds(False)
        if not worlds:return
        w=worlds[0]
        if controller is None:
            controller=u.GameplayStatics.get_player_controller(w,0)
            if not controller:return
            print('RESULT capture', [name for name in dir(controller) if 'key' in name or 'fov' in name])
            ready=n
            return
        if n-ready<95:return
        cam=u.GameplayStatics.get_player_camera_manager(w,0)
        print('RESULT lens',stage,cam.get_fov_angle(),cam.get_camera_location(),cam.get_camera_rotation())
        if stage==0:
            u.SystemLibrary.execute_console_command(w,'HighResShot 1920x1080 filename='+str(root/'Temp'/'PlayerMountain.png'),controller)
        elif stage==1:
            u.SystemLibrary.execute_console_command(w,'FOV 42',controller)
        elif stage==2:
            u.SystemLibrary.execute_console_command(w,'HighResShot 1920x1080 filename='+str(root/'Temp'/'PlayerZoom.png'),controller)
        elif stage==3:
            u.SystemLibrary.execute_console_command(w,'FOV 90',controller)
        else:levels.editor_request_end_play()
        ready=n
        stage+=1
    except Exception:
        print('RESULT exception',traceback.format_exc())
        if not stage==5:
            levels.editor_request_end_play()
            stage=5
        else:
            u.unregister_slate_post_tick_callback(handle)
            u.SystemLibrary.quit_editor()
handle=u.register_slate_post_tick_callback(tick)
levels.editor_request_begin_play()

