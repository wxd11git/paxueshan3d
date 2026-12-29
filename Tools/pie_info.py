import unreal as u
for cls in [u.LevelEditorSubsystem,u.EditorLevelLibrary,u.UnrealEditorSubsystem,u.AutomationLibrary,u.EditorLoadingAndSavingUtils,u.EditorUtilitySubsystem]:
    print('RESULT',cls.__name__,[name for name in dir(cls) if 'play' in name or 'pie_' in name or 'simul' in name or 'run_' in name])
print('RESULT', [i for i in dir(u) if 'PlaySession' in i or 'PlayInEditor' in i or 'PIEExecutor' in i])
