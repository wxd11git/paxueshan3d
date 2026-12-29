import unreal as u
print('ALPINE',u.SystemLibrary.get_engine_version())
for name in ['FbxImportUI','EditorLevelLibrary','StaticMeshEditorSubsystem','MaterialEditingLibrary','LevelEditorSubsystem','SkyAtmosphere','EditorAssetLibrary']:
 print('ALPINE',name,hasattr(u,name))
print('ALPINE',u.EditorAssetLibrary.load_blueprint_class('/Game/FirstPerson/Blueprints/BP_FirstPersonGameMode'))
