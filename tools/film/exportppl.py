# Rocketbox walkers and our vehicles as glTF for the browser: walking movement baked onto each avatar's own skeleton.
import sys,os; A={}
exec(open('/home/claude/film/set.py').read()); exec(open('/home/claude/film/life.py').read()); exec(open('/home/claude/film/rbx.py').read())
OUT='/home/claude/niptara/public/img/street/3d/'; os.makedirs(OUT,exist_ok=True); TX2='/home/claude/film/web/tex/'; os.makedirs(TX2,exist_ok=True)
def only(objs):
    for o in bpy.data.objects: o.select_set(False)
    for o in objs: o.select_set(True)
def small_tex(root,size=1024):
    for o in [root]+list(root.children_recursive):
        if o.type!='MESH': continue
        for m in o.data.materials:
            for n in m.node_tree.nodes:
                if n.type=='TEX_IMAGE' and n.image and n.image.filepath:
                    src=bpy.path.abspath(n.image.filepath); base=os.path.splitext(os.path.basename(src))[0]
                    alpha='opacity' in base; dst=TX2+base+('.png' if alpha else '.jpg')
                    if os.path.exists(dst): n.image.filepath=dst; n.image.reload()
WHO=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['m17','f10','m10','f11','wood','m04','f07','m07']
VEH='veh' in WHO; WHO=[w for w in WHO if w!='veh']
for nm in WHO:
    bpy.ops.wm.read_factory_settings(use_empty=True); globals()['S']=bpy.context.scene; globals()['COL']=S.collection; MM.clear(); _AV.clear(); _ACT.clear(); _CAR.clear()
    S.render.fps=24
    e=human(nm,'walk',0,0,0,0,0); bpy.context.view_layer.update()
    arm=[o for o in e.children_recursive if o.type=='ARMATURE'][0]; helper=[o for o in bpy.data.objects if o.type=='ARMATURE' and o is not arm and o.parent is arm.parent]
    bpy.context.view_layer.objects.active=arm; only([arm]); bpy.ops.object.mode_set(mode='POSE'); bpy.ops.pose.select_all(action='SELECT')
    bpy.ops.nla.bake(frame_start=1,frame_end=37,visual_keying=True,clear_constraints=True,only_selected=False,bake_types={'POSE'})
    bpy.ops.object.mode_set(mode='OBJECT')
    if arm.animation_data and arm.animation_data.action: arm.animation_data.action.name='walk'
    for h in [o for o in bpy.data.objects if o.type=='ARMATURE' and o is not arm]: bpy.data.objects.remove(h,do_unlink=True)
    for o in list(bpy.data.objects):
        if o.name.startswith('AV_') and o is not e and not any(p is e for p in [o]): 
            if e not in [o]+list(o.children_recursive) and o not in e.children_recursive: bpy.data.objects.remove(o,do_unlink=True)
    for a in list(bpy.data.actions):
        if a.name!='walk': bpy.data.actions.remove(a)
    small_tex(e); e.location=(0,0,0)
    only([e]+list(e.children_recursive))
    bpy.ops.export_scene.gltf(filepath=OUT+'p_'+nm+'.glb',use_selection=True,export_animations=True,export_image_format='AUTO',export_jpeg_quality=82,export_yup=True,export_apply=False,export_animation_mode='ACTIONS')
    print('person',nm,os.path.getsize(OUT+'p_'+nm+'.glb'))
# vehicles
if not VEH: sys.exit(0)
for k in('auto','tempo'):
    have=set(bpy.data.objects); o=auto(0,0,0) if k=='auto' else tempo(0,0,0,'#e9e6de',.6)
    objs=[x for x in bpy.data.objects if x not in have]; only(objs)
    bpy.ops.export_scene.gltf(filepath=OUT+'v_'+k+'.glb',use_selection=True,export_yup=True,export_apply=True); print(k,os.path.getsize(OUT+'v_'+k+'.glb'))
have=set(bpy.data.objects); cc=car(0,0,0,'#c8c8c2'); objs=[x for x in bpy.data.objects if x not in have]
for o in objs:
    if o.type=='MESH' and len(o.data.polygons)>400: d=o.modifiers.new('d','DECIMATE'); d.ratio=.25
for o in bpy.data.objects:
    if o.type=='MESH':
        for m in o.data.materials:
            if not m: continue
            for n in m.node_tree.nodes:
                if n.type=='TEX_IMAGE' and n.image: n.image.scale(min(512,n.image.size[0]),min(512,n.image.size[1]))
only(objs); bpy.ops.export_scene.gltf(filepath=OUT+'v_car.glb',use_selection=True,export_yup=True,export_apply=True,export_image_format='JPEG',export_jpeg_quality=75); print('car',os.path.getsize(OUT+'v_car.glb'))
