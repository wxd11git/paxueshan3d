import unreal as u
assets=u.EditorAssetLibrary
sub=u.get_editor_subsystem(u.StaticMeshEditorSubsystem)
print('RESULT options',sub.set_nanite_settings.__doc__,[k for k in dir(u) if 'Fallback' in k])
for key in ['FrostCrags']:
    obj=assets.load_asset('/Game/Alpine/Meshes/'+key)
    cfg=sub.get_nanite_settings(obj)
    print('RESULT pre',cfg.enabled)
    if cfg.enabled: continue
    cfg.enabled=True
    cfg.fallback_relative_error=0.0
    cfg.fallback_percent_triangles=1.0
    if hasattr(getattr(u,"NaniteFallbackTarget",None),"PERCENT_TRIANGLES"):
        cfg.fallback_target=u.NaniteFallbackTarget.PERCENT_TRIANGLES
    sub.set_nanite_settings(obj,cfg,True)
    assert assets.save_loaded_asset(obj,False)
    print('RESULT nanite',key,sub.get_nanite_settings(obj).enabled)




u.SystemLibrary.quit_editor()

