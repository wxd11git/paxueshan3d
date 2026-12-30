import unreal as u, re, json, math
from pathlib import Path

root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
assets=u.EditorAssetLibrary
tools=u.AssetToolsHelpers.get_asset_tools()
editor=u.get_editor_subsystem(u.EditorActorSubsystem)
levels=u.get_editor_subsystem(u.LevelEditorSubsystem)
M=u.MaterialEditingLibrary
P=u.MaterialProperty
V=u.Vector
R=u.Rotator
def setp(obj,**props):
    for key,value in props.items():
        obj.set_editor_property(key,value)
route=json.loads((root/'SourceArt/trail.json').read_text())
def place(level,d,yaw,pitch):
    if assets.does_asset_exist(level):
        assert levels.load_level(level)
    else:
        assert levels.new_level_from_template(level,'/Game/Alpine/Aurora')
    actors={o.get_actor_label():o for o in editor.get_all_level_actors()}
    start=actors['Alpine Trailhead']
    x,y,z=route[round(4*(d-4))]
    start.set_actor_location(V(x,y,z+124),False,True)
    start.set_actor_rotation(R(roll=0,pitch=pitch,yaw=yaw),False)
    print('RESULT place',level,start.get_actor_location())
    return actors

existing=place('/Game/Alpine/RidgeView',45.75,-153,15)
assert levels.save_current_level()
print('RESULT ridge start saved')

