import unreal as u
assets=u.EditorAssetLibrary
sub=u.get_editor_subsystem(u.StaticMeshEditorSubsystem)
mesh=assets.load_asset('/Game/Alpine/Meshes/FrostVale')
cfg=sub.get_nanite_settings(mesh)
try:
    cfg.set_editor_property("minimum_residency",32768)
    print('RESULT tree preload',cfg.get_editor_property("minimum_residency"))
except Exception as err:
    print('RESULT tree fallback',err)
    cfg.enabled=False
sub.set_nanite_settings(mesh,cfg,True)
assert assets.save_loaded_asset(mesh,False)
print('RESULT finished',sub.get_nanite_settings(mesh).enabled)

