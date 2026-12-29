import bpy,collections
for c in bpy.data.collections:
 print(c.name,len(c.objects),[o.name for o in list(c.objects)[:6]])
for o in bpy.data.objects:
 if o.type=='CAMERA' or 'door' in o.name.lower() or o.name=='Snow basin': print(o.name,list(o.location),list(o.dimensions))
