# The whole invoice's road as one tabletop model: the six path-traced places at 1:100 on a model board on a wooden desk,
# with the real papers of each step (invoice, challan, calendar, CA's working, phone, case file) standing in front of them.
import sys; A=dict(a.split('=') for a in sys.argv if '=' in a)
exec(open('/home/claude/film/set.py').read())
import bmesh
ORDER=['morn','deliv','noon','late','dusk','night']; SP=.52; K=.01; BZ=.025; DT='/home/claude/film/dtx/'
XS=[i*SP for i in range(6)]
have_m=set(bpy.data.materials)
for i,m in enumerate(ORDER):
    with bpy.data.libraries.load('/home/claude/film/plots/'+m+'.blend',link=False) as (src,dst): dst.objects=[n for n in src.objects]
    col=bpy.data.collections.new('plot_'+m); S.collection.children.link(col)
    E=bpy.data.objects.new('E_'+m,None); col.objects.link(E); E.location=(XS[i],0,BZ); E.scale=(K,K,K)
    for o in dst.objects:
        if o is None: continue
        col.objects.link(o)
        if o.type=='LIGHT': o.data.energy*=K*K
    for o in dst.objects:
        if o is not None and o.parent is None and o is not E: o.parent=E
# textures in the sets are laid out in world metres: keep them at real size inside the scaled model
for mt in bpy.data.materials:
    if mt in have_m or not mt.use_nodes: continue
    nt=mt.node_tree
    for n in list(nt.nodes):
        if n.type=='NEW_GEOMETRY':
            tos=[l.to_socket for l in n.outputs['Position'].links]
            if tos:
                vm=nt.nodes.new('ShaderNodeVectorMath'); vm.operation='SCALE'; vm.inputs['Scale'].default_value=1/K; nt.links.new(n.outputs['Position'],vm.inputs[0])
                for ts in tos: nt.links.new(vm.outputs[0],ts)
        elif n.type=='BEVEL': n.inputs['Radius'].default_value*=K
        elif n.type=='BUMP': n.inputs['Distance'].default_value*=K
        elif n.type=='DISPLACEMENT': n.inputs['Scale'].default_value*=K
print('plots in',flush=True)
# ---- the board, the desk, the wall
def cube(name,loc,size,m,bev=.0015):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc); o=bpy.context.object; o.name=name; o.scale=size; bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    if bev: b=o.modifiers.new('b','BEVEL'); b.width=bev; b.segments=3
    o.data.materials.append(m); return o
mdf=flat('mdf','#1d1c1b',.55,var=.15); foam=flat('foam','#6e6b63',.85,var=.2)
x0,x1=XS[0]-.27,XS[-1]+.27
cube('board',((x0+x1)/2,.005,BZ/2),(x1-x0,.32,BZ),mdf,.002)
cube('boardtop',((x0+x1)/2,.005,BZ-.0012),(x1-x0-.004,.316,.0012),foam,0)
def oak():
    g=N('oak'); P=g.n('NewGeometry').outputs['Position']; mp=g.n('Mapping',i={'Vector':P,'Scale':(.6,9,1)}).outputs[0]
    wv=g.n('TexWave',wave_type='BANDS',bands_direction='Y',i={'Vector':mp,'Scale':2.2,'Distortion':7,'Detail':6,'Detail Scale':1.4,'Detail Roughness':.6}).outputs['Fac']
    fine=g.noise(g.n('Mapping',i={'Vector':P,'Scale':(8,160,8)}).outputs[0],3,6,.6)
    c=g.mix(g.math('MULTIPLY',wv,.75),lin('#5a3a24'),lin('#33200f')); c=g.mix(g.math('MULTIPLY',fine,.35),c,lin('#24160b'))
    g.l(c,g.b.inputs['Base Color']); g.l(g.math('ADD',.38,g.math('MULTIPLY',fine,.25)),g.b.inputs['Roughness'])
    B=g.n('Bump',i={'Height':fine,'Distance':.0004,'Strength':.25}); g.l(B.outputs[0],g.b.inputs['Normal']); g.b.inputs['Coat Weight'].default_value=.35; g.b.inputs['Coat Roughness'].default_value=.18; return g.m
wood=oak()
cube('desk',((x0+x1)/2,.2,-.02),(8,3.2,.04),wood,.004)
wall=flat('wallp','#27302c',.92,var=.12)
cube('wall',((x0+x1)/2,1.35,1.2),(8,.05,2.5),wall,0)
# ---- light: a big window to the left and behind, soft daylight; a weak fill from the room
def area(name,loc,rot,sz,w,c):
    ld=bpy.data.lights.new(name,'AREA'); ld.shape='RECTANGLE'; ld.size,ld.size_y=sz; ld.energy=w; ld.color=c; o=bpy.data.objects.new(name,ld); S.collection.objects.link(o); o.location=loc; o.rotation_euler=rot; return o
k=area('window',(x0-.9,.3,1.5),(math.radians(0),math.radians(-52),math.radians(-15)),(1.6,1.3),620,(1,.95,.88))
area('fill',((x0+x1)/2,-2.4,1.2),(math.radians(70),0,0),(4,1.2),55,(1,.93,.84))
area('rim',((x0+x1)/2,1.0,1.4),(math.radians(-55),0,0),(5,.6),70,(.9,.95,1))
w=bpy.data.worlds.new('room'); S.world=w; w.use_nodes=True; bg=w.node_tree.nodes['Background']; bg.inputs[0].default_value=(.42,.38,.34,1); bg.inputs[1].default_value=.12
# ---- the papers and things of each step, at real size
def mat_img(name,file,ro=.8,em=0,alpha=False):
    g=N(name); t=g.n('TexImage',image=img(file)); g.l(t.outputs[0],g.b.inputs['Base Color']); g.b.inputs['Roughness'].default_value=ro
    if em: g.l(t.outputs[0],g.b.inputs['Emission Color']); g.b.inputs['Emission Strength'].default_value=em; g.b.inputs['Coat Weight'].default_value=1; g.b.inputs['Coat Roughness'].default_value=.03
    else: g.b.inputs['Sheen Weight'].default_value=.15
    return g.m
def sheet(name,file,w,h,loc,rot,bend=.0,thick=.0003,ro=.82):
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=24,y_subdivisions=32,size=1,location=(0,0,0)); o=bpy.context.object; o.name=name; o.scale=(w,h,1); bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    for v in o.data.vertices: v.co.z=bend*((v.co.y/h+.5)**2)*h+.0015*math.sin(v.co.x*60)*math.sin(v.co.y*40)
    o.data.materials.append(mat_img(name,DT+file,ro)); s=o.modifiers.new('s','SOLIDIFY'); s.thickness=thick
    o.location=loc; o.rotation_euler=rot; bpy.ops.object.shade_smooth(); return o
steel=flat('steelp','#b9b6b0',.28,1,var=.12,bev=.0006); card=flat('card','#a9825a',.9,var=.3,bev=.001); blk=flat('plast','#1b1c1e',.42,var=.1,bev=.0008); red=flat('redtape','#8c1f1c',.6,var=.2)
def flange(x,y,z,r=.06,rot=0):
    prof=[(0,0),(r*.35,0),(r*.35,.004),(r,.004),(r,.018),(r*.55,.018),(r*.55,.05),(r*.35,.05),(r*.35,.046),(0,.046)]
    V=[];F=[];seg=64
    for j in range(seg):
        a=j/seg*tau
        for (rr,zz) in prof: V.append((x+rr*math.cos(a),y+rr*math.sin(a),z+zz))
    n=len(prof)
    for j in range(seg):
        for q in range(n-1): a=j*n+q; b=((j+1)%seg)*n+q; F.append((a,b,b+1,a+1))
    me=bpy.data.meshes.new('fl'); me.from_pydata(V,[],F); o=bpy.data.objects.new('flange',me); S.collection.objects.link(o); o.data.materials.append(steel); o.rotation_euler=(0,0,rot)
    for p in o.data.polygons: p.use_smooth=True
    b=o.modifiers.new('b','BEVEL'); b.width=.0006; b.segments=2; return o
def carton(x,y,w=.16,d=.11,h=.10):
    o=cube('carton',(x,y,h/2),(w,d,h),card,.002); cm=mat_img('cartonf',DT+'carton.jpg',.9)
    bpy.ops.mesh.primitive_plane_add(size=1,location=(x,y-d/2-.0004,h*.5),rotation=(math.pi/2,0,0)); f=bpy.context.object; f.scale=(w*.96,h*.9,1); f.data.materials.append(cm); return o
Y=-.215
X=lambda i,dx: XS[i]-dx*.62
# 0: the order is loaded: a carton of flanges and one flange out on the desk, the invoice leaning on it
carton(X(0,-.15),Y+.03); flange(X(0,-.05),Y-.03,0); flange(X(0,-.035),Y+.07,0,.05)
sheet('inv',"invoice.jpg",.105,.148,(X(0,-.215),Y-.025,.068),(math.radians(72),0,math.radians(8)),.02)
# 1: delivered: the challan on a clipboard, stamped received
cb=cube('clipboard',(X(1,-.26),Y+.01,.1),(.146,.004,.205),flat('hard','#6b4d2f',.7,var=.35),.002); cb.rotation_euler=(math.radians(-24),0,math.radians(-8))
sheet('chal','challan.jpg',.13,.184,(X(1,-.26),Y+.004,.097),(math.radians(66),0,math.radians(-8)),0)
cube('clip',(X(1,-.26),Y+.05,.19),(.06,.014,.02),flat('clipm','#c7c4bc',.25,1),.002).rotation_euler=(math.radians(-24),0,math.radians(-8))
# 2: waiting: a desk calendar with the due date ringed
o=cube('calback',(X(2,-.13),Y+.03,.07),(.2,.002,.15),card,.001); o.rotation_euler=(math.radians(-22),0,math.radians(-4))
sheet('calp','calendar.jpg',.196,.163,(X(2,-.13),Y-.031,.073),(math.radians(70),0,math.radians(-4)),0,.0004,.6)
# 3: late: the CA's working on a stand, a calculator in front
st=cube('stand',(X(3,-.15),Y+.02,.1),(.22,.006,.2),blk,.002); st.rotation_euler=(math.radians(-14),0,math.radians(5))
sheet('calc','printout.jpg',.15,.212,(X(3,-.15),Y+.0,.125),(math.radians(76),0,math.radians(5)),.01)
ca=cube('calcbody',(X(3,-.06),Y-.06,.008),(.085,.15,.016),blk,.004); ca.rotation_euler=(math.radians(6),0,math.radians(-12))
# 4: chasing: the phone on a stand with the reminder sent
ps=cube('pstand',(X(4,-.14),Y+.03,.055),(.06,.003,.11),flat('alu','#9a9a98',.35,1),.0012); ps.rotation_euler=(math.radians(-38),0,math.radians(8))
ph=cube('phone',(X(4,-.14),Y-.002,.081),(.075,.0085,.158),blk,.006); ph.rotation_euler=(math.radians(-16),0,math.radians(8))
bpy.ops.mesh.primitive_plane_add(size=1); sc=bpy.context.object; sc.scale=(.069,.151,1); sc.data.materials.append(mat_img('scr1',DT+'phone_chat.png',.2,em=.55)); sc.parent=ph; sc.location=(0,-.0044,0); sc.rotation_euler=(math.pi/2,0,0)
# 5: the case: a file folder with its label and red tape
fo=cube('folder',(X(5,-.14),Y,.095),(.18,.012,.19),flat('fold','#b69a6c',.85,var=.3),.002); fo.rotation_euler=(math.radians(-10),0,math.radians(-6))
sheet('lab','label.jpg',.15,.043,(X(5,-.14),Y-.0085,.14),(math.radians(80),0,math.radians(-6)),0,.0003)
cube('tape',(X(5,-.14),Y-.0065,.065),(.19,.0035,.01),red,.001).rotation_euler=(math.radians(-10),0,math.radians(-6))
# 6: paid: back at the workshop, the stamped invoice and the phone showing the money in
invp=sheet('invp','invoice_paid.jpg',.15,.212,(X(0,-.2),Y-.02,.1),(math.radians(74),0,math.radians(8)),.015)
ph2=cube('phone2',(X(0,-.06),Y-.07,.0045),(.075,.158,.009),blk,.006); ph2.rotation_euler=(0,0,math.radians(18))
bpy.ops.mesh.primitive_plane_add(size=1); s2=bpy.context.object; s2.scale=(.069,.151,1); s2.data.materials.append(mat_img('scr2',DT+'phone_paid.png',.2,em=.5)); s2.parent=ph2; s2.location=(0,0,.0046)
def ctr(o): return sum((o.matrix_world@Vector(c) for c in o.bound_box),Vector())/8
def show(objs,on_from=None,off_from=None):
    for o in objs:
        for f,h in([(1,True),(on_from,False)] if on_from else [(1,False),(off_from,True)]):
            o.hide_render=h; o.keyframe_insert('hide_render',frame=f)
        for ch in o.children: show([ch],on_from,off_from)
show([invp,ph2],on_from=57)
print('HIDE',[o.name for o in bpy.data.objects if o.name.startswith(('carton','flange','inv','Plane')) and o.name!='invp' and not o.parent and abs(ctr(o).x-XS[0])<.35 and ctr(o).y<-.1])
for o in bpy.data.objects:
    if o.name.startswith('Plane') or o.name.startswith('phone'): print('OBJ',o.name,tuple(round(v,3) for v in o.matrix_world.translation),o.parent.name if o.parent else None,[m.name for m in o.data.materials] if o.data else None)
show([o for o in bpy.data.objects if o.name.startswith(('carton','flange','inv','Plane')) and o.name!='invp' and not o.parent and abs(ctr(o).x-XS[0])<.35 and ctr(o).y<-.1],off_from=57)
# ---- the camera: stops at each place, then rises to see the whole road
cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); S.collection.objects.link(co); S.camera=co; cam.lens=50; cam.dof.use_dof=True; cam.dof.aperture_fstop=float(A.get('f',7)); cam.sensor_width=36
tg=bpy.data.objects.new('tg',None); S.collection.objects.link(tg); t=co.constraints.new('TRACK_TO'); t.target=tg; t.track_axis='TRACK_NEGATIVE_Z'; t.up_axis='UP_Y'
N_=61; STEP=10
KEYS=[((XS[i]-.08,-1.0,.19),(XS[i]-.06,0,.068),.86) for i in range(6)]
KEYS=[(1+j*STEP,)+k for j,k in enumerate(KEYS)]+[(56,((XS[0]+XS[5])/2-.35,-1.85,.5),((XS[0]+XS[5])/2-.35,.0,.06),1.9),(61,(XS[0]-.08,-1.0,.19),(XS[0]-.06,0,.068),.86)]
for (f,p,q,fd) in KEYS:
 cam.lens=32 if f==56 else 50; cam.keyframe_insert('lens',frame=f); co.location=p; co.keyframe_insert('location',frame=f); tg.location=q; tg.keyframe_insert('location',frame=f); cam.dof.focus_distance=fd; cam.dof.keyframe_insert('focus_distance',frame=f)
S.frame_start=1; S.frame_end=N_
S.render.engine='CYCLES'; c=S.cycles; c.samples=int(A.get('spp',40)); c.use_adaptive_sampling=True; c.adaptive_threshold=.03; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.max_bounces=6; c.diffuse_bounces=3; c.glossy_bounces=3; c.transparent_max_bounces=12; c.sample_clamp_indirect=6; c.use_light_tree=True; c.caustics_reflective=False
S.render.resolution_x=int(A.get('w',1280)); S.render.resolution_y=int(int(A.get('w',1280))*9/16); S.render.use_persistent_data=True
S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - Medium High Contrast'; S.view_settings.exposure=float(A.get('ev',0))
S.render.image_settings.file_format='JPEG'; S.render.image_settings.quality=88
OUT=A.get('out','/home/claude/film/dio/'); os.makedirs(OUT,exist_ok=True)
import time
fr=[] if A.get('frames')=='none' else [int(x) for x in A.get('frames','1').split(',')] if A.get('frames')!='all' else list(range(1,N_+1))
if A.get('shard'): k_,n_=map(int,A['shard'].split('/')); fr=[f for f in range(1,N_+1) if (f-1)%n_==k_]
if A.get('dbgcam'):
    co.animation_data_clear(); tg.animation_data_clear(); cam.animation_data_clear(); i_=int(A['dbgcam']); co.location=(X(i_,-.14),-.55,.12); tg.location=(X(i_,-.14),Y,.08); cam.dof.use_dof=False
if A.get('save'): bpy.ops.wm.save_as_mainfile(filepath='/home/claude/film/dio.blend')
for f in fr:
    t0=time.time(); S.frame_set(f); S.render.filepath=OUT+'f%03d.jpg'%(f-1); bpy.ops.render.render(write_still=True); print('frame',f,round(time.time()-t0,1),flush=True)
