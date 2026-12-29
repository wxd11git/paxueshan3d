import unreal as u
from pathlib import Path
root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
assets=u.EditorAssetLibrary
tools=u.AssetToolsHelpers.get_asset_tools()
u.SystemLibrary.execute_console_command(None,'Interchange.FeatureFlags.Import.FBX 0')
for name in ['Afterglow','GlacierWall','Fireside']:
    path='/Game/Alpine/Meshes/'+name
    if not assets.does_asset_exist(path):
        task=u.AssetImportTask()
        task.filename=str(root/'SourceArt'/(name+'.fbx'))
        task.destination_path='/Game/Alpine/Meshes'
        task.destination_name=name
        task.automated=True
        task.save=True
        task.replace_existing=True
        opts=u.FbxImportUI()
        opts.set_editor_property('automated_import_should_detect_type',False)
        opts.import_mesh=True
        opts.import_as_skeletal=False
        opts.mesh_type_to_import=u.FBXImportType.FBXIT_STATIC_MESH
        opts.import_materials=False
        opts.import_textures=False
        data=opts.static_mesh_import_data
        for key,val in dict(combine_meshes=True,generate_lightmap_u_vs=False,auto_generate_collision=False,build_nanite=(name!='Afterglow'),convert_scene=True,convert_scene_unit=True).items():
            data.set_editor_property(key,val)
        data.set_editor_property('normal_import_method',u.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS)
        task.options=opts
        tools.import_asset_tasks([task])
        print('RESULT',task.imported_object_paths)
    mesh=assets.load_asset(path)
    print('RESULT',name,mesh.get_bounds(),[str(s.material_slot_name) for s in mesh.static_materials])
    body=mesh.get_editor_property('body_setup')
    body.set_editor_property('collision_trace_flag',u.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
    body.set_editor_property('double_sided_geometry',True)
    assets.save_loaded_asset(mesh,False)
texpath='/Game/Alpine/Surface/WinterGlow'
if not assets.does_asset_exist(texpath):
    tex=u.AssetImportTask()
    tex.filename=str(root/'SourceArt/WinterGlow.png')
    tex.destination_path='/Game/Alpine/Surface'
    tex.automated=True
    tex.save=True
    tools.import_asset_tasks([tex])
print('RESULT sky texture',assets.load_asset(texpath))
