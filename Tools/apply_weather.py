import unreal as u
from pathlib import Path
root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
for file in ['vista','ridge_spawn','daybreak']:
    print('RESULT lighting pass',file)
    script=root/'Tools'/(file+'.py')
    exec(compile(script.read_text(encoding='utf-8-sig'),str(script),'exec'),{'__file__':str(script)})
print('RESULT snow scenes saved')

