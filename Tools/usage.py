import unreal as u
lib=u.EditorAssetLibrary
M=u.MaterialEditingLibrary
print('RESULT usage', [k for k in dir(u.MaterialUsage) if 'NANITE' in k])
usage=next((getattr(u.MaterialUsage,k) for k in dir(u.MaterialUsage) if 'NANITE' in k),None)
count=0
for asset in lib.list_assets('/Game/Alpine/Materials'):
    name=asset.split('.')[-1]
    if name in ['M_Clear_insulated_glass','M_Afterglow','M_Flurries']:continue
    mat=lib.load_asset(asset)
    if not isinstance(mat,u.Material):continue
    if usage is not None:
        M.set_material_usage(mat,usage)

    else:
        mat.set_editor_property('used_with_nanite',True)
    assert lib.save_loaded_asset(mat,False)
    count+=1
    print('RESULT saved',name)
print('RESULT usage saved',count)
