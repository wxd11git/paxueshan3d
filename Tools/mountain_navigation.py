import unreal as u
levels=u.get_editor_subsystem(u.LevelEditorSubsystem)
# This walking experience has no AI or navmesh agents. Keep full player collision.
for label in ['Aurora','FirstLight','RidgeView']:
    assert levels.load_level('/Game/Alpine/'+label)
    world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
    settings=world.get_world_settings()
    config=settings.get_editor_property('navigation_system_config')
    print('RESULT config',label,config)
    if config and config.get_class().get_name()!='NullNavSysConfig':
        empty=u.load_class(None,'/Script/Engine.NullNavSysConfig')
        assert empty
        settings.set_editor_property('navigation_system_config',u.new_object(empty,outer=settings))
        assert levels.save_current_level()
    print('RESULT no navigation',label)

