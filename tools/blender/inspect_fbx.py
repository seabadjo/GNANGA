import bpy, sys
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=sys.argv[-1])
for o in bpy.context.scene.objects:
    print('OBJ', o.type, o.name, tuple(round(x,3) for x in o.scale), tuple(round(x,3) for x in o.rotation_euler))
arm=[o for o in bpy.context.scene.objects if o.type=='ARMATURE'][0]
M=arm.matrix_world
for b in arm.data.bones:
    h=M@b.head_local; t=M@b.tail_local
    print('B', b.name, b.parent.name if b.parent else '-', tuple(round(x,3) for x in h), tuple(round(x,3) for x in t))
