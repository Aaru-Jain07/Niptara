# Rocketbox people (MIT, Microsoft) with Rocketbox movement, and imported cars; used by the scene scripts
import bpy,math,os,random
from mathutils import Vector,Matrix
RB='/home/claude/rbx/Assets/'
AVS={'rekha':'Adults/Female_Adult_11','neha':'Professions/Business_Female_01','vikram':'Professions/Business_Male_05','loader':'Professions/Construction_Male_08','driver':'Professions/Delivery_Male_01',
 'm15':'Adults/Male_Adult_15','m17':'Adults/Male_Adult_17','wood':'Professions/Wood_Male_01','f06':'Adults/Female_Adult_06','f10':'Adults/Female_Adult_10','m04':'Adults/Male_Adult_04',
 'm07':'Adults/Male_Adult_07','m10':'Adults/Male_Adult_10','f11':'Adults/Female_Adult_11','f07':'Adults/Female_Adult_07','bm02':'Professions/Business_Male_02','m12':'Adults/Male_Adult_12'}
FEM={'rekha','f06','f10','f11','f07','neha'}
TINT={'rekha':(.70,.53,.42)}
AN={'walk':'xy/%s_walk_neutral_01','walk2':'xy/%s_walk_neutral_02','idle':'static/%s_idle_neutral_01','phone':'static/m_cell_phone_talk_01','fphone':'xyz/f_cell_phone_talk_01','docs':'static/%s_documents_check','talk':'static/%s_gestic_talk_neutral_01','drink':'static/m_drink_idle'}
def fcs(a):
    out=[]
    for l in getattr(a,'layers',[]):
        for s in l.strips:
            for b in s.channelbags: out+=list(b.fcurves)
    return out or list(getattr(a,'fcurves',[]))
def _imp(fp):
    have=set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=fp); return [o for o in bpy.data.objects if o not in have]
_ACT={}
def action(k,sex):
    """the clip's own skeleton (kept hidden) and its action, with the object moves taken out"""
    key=(k,sex)
    if key in _ACT: return _ACT[key]
    p=AN[k]; p=p%('f' if sex else 'm') if '%s' in p else p
    new=_imp(RB+'Animations/all_animations_max_motextr_'+p+'.max.fbx')
    arm=[o for o in new if o.type=='ARMATURE'][0]; a=arm.animation_data.action; a.use_fake_user=True
    for o in new:
        if o is not arm: bpy.data.objects.remove(o,do_unlink=True)
    arm.animation_data_clear(); arm.parent=None; arm.location=(0,0,-200)
    for l in a.layers:
        for st in l.strips:
            for b in st.channelbags:
                for c in [c for c in b.fcurves if not c.data_path.startswith('pose.bones')]: b.fcurves.remove(c)
    _ACT[key]=(arm,a); return _ACT[key]
_AV={}
def _tex(m,folder):
    for n in m.node_tree.nodes:
        if n.type=='TEX_IMAGE' and n.image:
            f=os.path.basename(n.image.filepath); p=RB+'Avatars/'+folder+'/Textures/'+f
            if os.path.exists(p): n.image.filepath=p; n.image.reload()
            if 'normal' in f or 'specular' in f or 'opacity' in f: n.image.colorspace_settings.name='Non-Color'
def avatar(name):
    if name in _AV: return _AV[name]
    folder=AVS[name]; new=_imp(RB+'Avatars/'+folder+'/Export/'+folder.split('/')[1]+'.fbx')
    for o in new:
        if o.type=='MESH':
            for m in o.data.materials:
                _tex(m,folder); b=m.node_tree.nodes.get('Principled BSDF')
                if not b: continue
                b.inputs['Roughness'].default_value=.62 if 'head' in m.name else .8
                if name in TINT and ('head' in m.name or 'body' in m.name):
                    L=b.inputs['Base Color'].links
                    if L:
                        src=L[0].from_socket; mx=m.node_tree.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs[0].default_value=1
                        m.node_tree.links.new(src,mx.inputs[6]); mx.inputs[7].default_value=TINT[name]+(1,); m.node_tree.links.new(mx.outputs[2],b.inputs['Base Color'])
                for s in b.inputs['Specular IOR Level'].links: m.node_tree.links.remove(s)
                b.inputs['Specular IOR Level'].default_value=.35
                if 'head' in m.name:
                    b.inputs['Subsurface Weight'].default_value=.12; b.inputs['Subsurface Radius'].default_value=(.9,.35,.2); b.inputs['Subsurface Scale'].default_value=.008
                if 'opacity' in m.name:
                    # hair cards and lashes: colour from the texture, alpha from its alpha
                    t=[n for n in m.node_tree.nodes if n.type=='TEX_IMAGE']
                    if t: m.node_tree.links.new(t[0].outputs['Alpha'],b.inputs['Alpha']); m.node_tree.links.new(t[0].outputs['Color'],b.inputs['Base Color'])
    root=[o for o in new if o.parent is None]; e=bpy.data.objects.new('AV_'+name,None); bpy.context.scene.collection.objects.link(e)
    for o in root: o.parent=e
    e.location=(0,0,-80); _AV[name]=e; return e
def dup(e):
    M={}
    def cp(o,p):
        c=o.copy(); bpy.context.scene.collection.objects.link(c); c.parent=p; M[o]=c
        if p is not None: c.matrix_parent_inverse=o.matrix_parent_inverse.copy()
        for ch in o.children: cp(ch,c)
        return c
    r=cp(e,None)
    for o,c in M.items():
        for md in c.modifiers:
            if md.type=='ARMATURE': md.object=M.get(md.object,md.object)
        if c.animation_data: c.animation_data_clear()
    return r
def human(name,clip,x,y,rz,ph=0.,z=0.,scale=1.):
    """a Rocketbox person holding clip at phase ph (0..1) of the movement; faces -y at rz=0"""
    e=dup(avatar(name)); e.location=(x,y,z); e.rotation_euler=(0,0,rz); e.scale=(scale,)*3
    arm=[o for o in e.children_recursive if o.type=='ARMATURE'][0]; src,a0_=action(clip,name in FEM)
    ac=src.copy(); bpy.context.scene.collection.objects.link(ac); ac.parent=arm.parent; ac.matrix_parent_inverse=arm.matrix_parent_inverse.copy(); ac.matrix_basis=arm.matrix_basis.copy(); ac.hide_render=True
    a=a0_.copy(); a0,a1=a.frame_range; L=a1-a0; sh=-(a0+ph*L)+1
    for c in fcs(a):
        for k in c.keyframe_points: k.co.x+=sh; k.handle_left.x+=sh; k.handle_right.x+=sh
        c.modifiers.new('CYCLES')
    ac.animation_data_create(); ac.animation_data.action=a
    if getattr(a,'slots',None): ac.animation_data.action_slot=a.slots[0]
    for pb in arm.pose.bones:
        if pb.name not in ac.pose.bones: continue
        c=pb.constraints.new('COPY_ROTATION'); c.target=ac; c.subtarget=pb.name
        if pb.name=='Bip01 Pelvis': c=pb.constraints.new('COPY_LOCATION'); c.target=ac; c.subtarget=pb.name
    e['person']=name; return e
# ---- cars: the CarConcept model (Khronos glTF sample assets, CC-BY 4.0) re-painted
_CAR={}
CARPAINT=('Body','Paint','Color1','BodyColor')
def _carsrc():
    if 'c' in _CAR: return _CAR['c']
    have=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath='/home/claude/dl/CarConcept.glb'); new=[o for o in bpy.data.objects if o not in have]
    e=bpy.data.objects.new('CARSRC',None); bpy.context.scene.collection.objects.link(e)
    for o in new:
        if o.parent is None: o.parent=e
    bpy.context.view_layer.update()
    P=[o.matrix_world@Vector(c) for o in new if o.type=='MESH' for c in o.bound_box]; T=[o.matrix_world@Vector(c) for o in new if o.type=='MESH' and any(m and 'Tiretread' in m.name for m in o.data.materials) for c in o.bound_box]; mn=Vector((min(p.x for p in P),min(p.y for p in P),min(p.z for p in P))); mx=Vector((max(p.x for p in P),max(p.y for p in P),max(p.z for p in P)))
    d=mx-mn; print('car bbox',d)
    inner=bpy.data.objects.new('CARN',None); bpy.context.scene.collection.objects.link(inner); e.parent=inner
    # long axis to +x
    rot=0 if d.x>=d.y else math.pi/2; c=(mn+mx)/2
    e.location=(-c.x,-c.y,-min(p.z for p in T)); inner.rotation_euler=(0,0,rot); s=4.2/max(d.x,d.y); inner.scale=(s,s,s)
    inner.location=(0,0,-90); _CAR['c']=inner; return inner
def car(x,y,rz,col='#8f9094'):
    src=_carsrc(); e=dup(src); e.location=(x,y,0); e.rotation_euler=(0,0,rz+src.rotation_euler.z)
    for o in e.children_recursive:
        if o.type!='MESH': continue
        for i,s_ in enumerate(o.material_slots):
            m=s_.material
            if m and any(k.lower() in m.name.lower() for k in ('color1','paint','body')) and 'under' not in m.name.lower():
                b=m.node_tree.nodes.get('Principled BSDF')
                if not b: continue
                t=m.copy(); s_.link='OBJECT'; s_.material=t; bb=t.node_tree.nodes.get('Principled BSDF')
                for l in list(bb.inputs['Base Color'].links): t.node_tree.links.remove(l)
                bb.inputs['Base Color'].default_value=tuple(list(lin(col))[:3])+(1,); bb.inputs['Coat Weight'].default_value=1; bb.inputs['Roughness'].default_value=.28
    return e
