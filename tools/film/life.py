# People and vehicles for the Niptara street, all built here (no downloaded models).
# People: a jointed skeleton wrapped by Blender's Skin modifier and smoothed, clothed in separate layers,
# posed by a walk cycle. Vehicles: bevelled bodies with coated paint, glass, rubber and chrome.
import bpy, math, random
from mathutils import Vector, Matrix, Euler
LIFE=bpy.data.collections.new('life'); S.collection.children.link(LIFE)
def _obj(name,V,E,R,mats,mod=2):
    me=bpy.data.meshes.new(name); me.from_pydata(V,E,[]); o=bpy.data.objects.new(name,me); LIFE.objects.link(o)
    sk=o.modifiers.new('sk','SKIN'); sk.use_smooth_shade=True; sk.branch_smoothing=.6
    for i,r in enumerate(R): me.skin_vertices[0].data[i].radius=r
    me.skin_vertices[0].data[0].use_root=True
    s=o.modifiers.new('sub','SUBSURF'); s.levels=mod; s.render_levels=mod
    for m in mats: me.materials.append(m)
    return o
SKIN=['#8d5a3c','#6e432b','#a06a48','#5b3826','#b07a56']
SHIRT=['#e8e4da','#2f4f6f','#8a2f2a','#d9c7a0','#4c6a4f','#f2f0ea','#6d5a8a','#c9732f','#1f2a3a','#b8b6ad']
PANT=['#2a2a2e','#4a4137','#1f2b3d','#6b6357','#3a3a34']
SARI=['#b3262e','#d1a12a','#1f6b5a','#7a2a6b','#d86a2a','#2b4f8a']
def skinmat(c):
    n='sk'+c
    if n in MM: return MM[n]
    g=N(n); g.b.inputs['Base Color'].default_value=lin(c); g.b.inputs['Roughness'].default_value=.5; g.b.inputs['Subsurface Weight'].default_value=.35; g.b.inputs['Subsurface Radius'].default_value=(1,.35,.2); g.b.inputs['Subsurface Scale'].default_value=.012; MM[n]=g.m; return g.m
def fab(c,sheen=.5):
    n='fb'+c
    if n in MM: return MM[n]
    g=N(n); P=g.n('NewGeometry').outputs['Position']; col=g.mix(g.math('MULTIPLY',g.noise(P,40,3),.25),lin(c),tuple(x*.6 for x in lin(c)[:3])+(1,)); g.l(col,g.b.inputs['Base Color']); g.b.inputs['Roughness'].default_value=.9; g.b.inputs['Sheen Weight'].default_value=sheen; MM[n]=g.m; return g.m
def pose(ph,walk,h):
    # joint positions (local, facing +x) for phase ph in [0,1) ; walk 0=standing
    s=h/1.7; a=math.sin(ph*math.tau)*walk; b=math.sin(ph*math.tau+math.pi)*walk
    hip=Vector((0,0,.95*s+.02*abs(math.cos(ph*math.tau))*walk*s)); J={}
    J['pelvis']=hip; J['chest']=hip+Vector((.02*walk*s,0,.42*s)); J['neck']=hip+Vector((.03*walk*s,0,.55*s)); J['head']=hip+Vector((.04*walk*s,0,.70*s))
    for side,sw in((1,a),(-1,b)):
        y=side*.1*s; th=sw*.45; k=max(0,-math.sin(ph*math.tau+(0 if side>0 else math.pi)))*walk*.9
        hp=hip+Vector((0,y,-.02*s)); kn=hp+Vector((math.sin(th)*.45*s,0,-math.cos(th)*.45*s)); an=kn+Vector((math.sin(th-k)*.44*s,0,-math.cos(th-k)*.44*s)); an.z=max(an.z,.07*s)
        J['hip%d'%side]=hp; J['knee%d'%side]=kn; J['ankle%d'%side]=an; J['toe%d'%side]=an+Vector((.16*s,0,-.05*s))
        sh=J['chest']+Vector((0,side*.19*s,.08*s)); at=-sw*.35; el=sh+Vector((math.sin(at)*.29*s,side*.03*s,-math.cos(at)*.29*s)); wr=el+Vector((math.sin(at+.3)*.26*s,side*.01*s,-math.cos(at+.3)*.26*s))
        J['sh%d'%side]=sh; J['el%d'%side]=el; J['wr%d'%side]=wr
    return J
def person(x,y,rz,seed,ph=0,walk=1,sari=False,h=None,arms=None,carry=False,phone=False):
    q=random.Random(seed); h=h or q.uniform(1.58,1.78)*(.95 if sari else 1); s=h/1.7; J=pose(ph,walk,h)
    if carry:
        for side in(1,-1): J['el%d'%side]=J['chest']+Vector((.22*s,side*.2*s,-.05*s)); J['wr%d'%side]=J['chest']+Vector((.36*s,side*.17*s,.08*s))
    if phone: J['el1']=J['chest']+Vector((.05*s,.23*s,-.2*s)); J['wr1']=J['head']+Vector((.02*s,.11*s,-.02*s))
    M=Matrix.Translation((x,y,0))@Euler((0,0,rz)).to_matrix().to_4x4(); P=lambda v:tuple(M@v)
    sk=skinmat(q.choice(SKIN)); top=fab(q.choice(SARI if sari else SHIRT)); bot=fab(q.choice(PANT)) if not sari else top; hair=flat('hair','#121010',.45,var=.2)
    objs=[]
    # body core (skin): neck, head, hands; torso in shirt; legs in trousers
    V=[J['neck'],J['head']]; E=[(0,1)]; objs.append(_obj('hd',[P(v) for v in V],E,[(.055*s,)*2,(.105*s,.09*s)],[sk]))
    for side in(1,-1):
        V=[J['el%d'%side],J['wr%d'%side],J['wr%d'%side]+ (J['wr%d'%side]-J['el%d'%side]).normalized()*.08*s]; objs.append(_obj('fa',[P(v) for v in V],[(0,1),(1,2)],[(.038*s,)*2,(.03*s,)*2,(.035*s,.02*s)],[sk]))
    V=[J['pelvis'],J['chest'],J['neck'],J['sh1'],J['el1'],J['sh-1'],J['el-1']]; E=[(0,1),(1,2),(1,3),(3,4),(1,5),(5,6)]
    tw=1.15 if q.random()<.3 else 1
    objs.append(_obj('tor',[P(v) for v in V],E,[(.16*s*tw,.11*s),(.17*s*tw,.115*s),(.06*s,)*2,(.06*s,)*2,(.047*s,)*2,(.06*s,)*2,(.047*s,)*2],[top]))
    if sari:
        V=[J['pelvis'],(J['knee1']+J['knee-1'])/2,Vector(((J['ankle1'].x+J['ankle-1'].x)/2,0,.05*s))]; objs.append(_obj('sr',[P(v) for v in V],[(0,1),(1,2)],[(.17*s,.14*s),(.19*s,.16*s),(.21*s,.18*s)],[top]))
    for side in(1,-1):
        V=[J['hip%d'%side],J['knee%d'%side],J['ankle%d'%side]]; objs.append(_obj('lg',[P(v) for v in V],[(0,1),(1,2)],[(.085*s,)*2,(.06*s,)*2,(.048*s,)*2],[bot if not sari else sk]))
        V=[J['ankle%d'%side],J['toe%d'%side]]; objs.append(_obj('ft',[P(v) for v in V],[(0,1)],[(.045*s,.04*s),(.04*s,.025*s)],[flat('shoe','#1c1714',.4,var=.3)],1))
    # hair cap
    hd=J['head']; objs.append(_obj('hr',[P(hd+Vector((-.015*s,0,.03*s))),P(hd+Vector((-.03*s,0,.06*s)))],[(0,1)],[(.11*s,.1*s),(.095*s,.08*s)],[hair],1))
    if carry:
        c=flat('ctn','#b08a5a',.85,var=.35); bx=J['chest']+Vector((.34*s,0,.05*s)); b=bpy.data.meshes.new('cb'); import bmesh; bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1); bm.to_mesh(b); o=bpy.data.objects.new('cb',b); o.scale=(.42,.5,.34); o.location=P(bx); o.rotation_euler=(0,0,rz); b.materials.append(c); LIFE.objects.link(o); objs.append(o)
    if phone: o=bpy.data.objects.new('ph',bpy.data.meshes.new('ph')); import bmesh; bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1); bm.to_mesh(o.data); o.scale=(.012,.07,.14); o.location=P(J['wr1']+Vector((0,-.02*s,.02*s))); o.rotation_euler=(0,0,rz); o.data.materials.append(flat('phn','#0d0d0f',.2)); LIFE.objects.link(o); objs.append(o)
    return objs
# ---------- vehicles
def vglass():
    if 'vg' in MM: return MM['vg']
    g=N('vg'); g.b.inputs['Base Color'].default_value=lin('#1e2327'); g.b.inputs['Roughness'].default_value=.03; g.b.inputs['Metallic'].default_value=.0; g.b.inputs['Coat Weight'].default_value=1; MM['vg']=g.m; return g.m
def _mesh(name,V,F,mats,bev=.04,sub=0):
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in V],[],F); o=bpy.data.objects.new(name,me); LIFE.objects.link(o)
    for m in mats: me.materials.append(m)
    if bev: b=o.modifiers.new('bv','BEVEL'); b.width=bev; b.segments=3; b.limit_method='ANGLE'
    if sub: s=o.modifiers.new('s','SUBSURF'); s.levels=sub; s.render_levels=sub
    for p in me.polygons: p.use_smooth=True
    return o
def cube(name,c,sz,m,bev=.04,rz=0):
    V=[Vector((c[0]+i*sz[0]/2,c[1]+j*sz[1]/2,c[2]+k*sz[2]/2)) for i in(-1,1) for j in(-1,1) for k in(-1,1)]; return _mesh(name,V,BF,[m],bev)
def paint(c):
    n='pt'+c
    if n in MM: return MM[n]
    g=N(n); g.b.inputs['Base Color'].default_value=lin(c); g.b.inputs['Roughness'].default_value=.35; g.b.inputs['Metallic'].default_value=.25; g.b.inputs['Coat Weight'].default_value=1; g.b.inputs['Coat Roughness'].default_value=.04; P=g.n('NewGeometry').outputs['Position']; g.l(g.math('ADD',.3,g.math('MULTIPLY',g.noise(P,6,5),.25)),g.b.inputs['Roughness']); MM[n]=g.m; return g.m
def wheel(x,y,z,r,w,rot=0,ax='y'):
    tyre=flat('tyre','#141414',.8,var=.2); rim=flat('rim','#8d8b86',.3,.9)
    for m,rr,ww in((tyre,r,w),(rim,r*.6,w*1.02)):
        bpy.ops.mesh.primitive_cylinder_add(vertices=28,radius=rr,depth=ww,location=(x,y,z),rotation=(math.pi/2,0,rot)); o=bpy.context.active_object; o.data.materials.append(m); bpy.ops.object.shade_smooth()
        for c in o.users_collection: c.objects.unlink(o)
        LIFE.objects.link(o); b=o.modifiers.new('b','BEVEL'); b.width=.015; b.segments=2
    return
def group(objs,name):
    e=bpy.data.objects.new(name,None); LIFE.objects.link(e)
    for o in objs: o.parent=e
    return e
def _take(fn):
    have=set(LIFE.objects); fn(); return [o for o in LIFE.objects if o not in have]
def tempo(x,y,rz,col='#e9e6de',load=1.0):
    def b():
        p=paint(col); gl=vglass(); blk=flat('vb','#1a1a1a',.5); chrome=flat('chr','#c9c6bd',.2,.95)
        cube('cab',(1.35,0,.95),(1.0,1.5,1.2),p,.09); cube('ws',(1.86,0,1.1),(.04,1.34,.62),gl,.02); cube('bump',(1.87,0,.42),(.08,1.5,.22),blk,.03)
        for s in(-1,1): cube('hl',(1.88,s*.55,.62),(.03,.18,.12),glow('hl','#fff1d0',8),.01); cube('dw',(1.35,s*.76,1.15),(.7,.02,.45),gl,.01)
        cube('chs',(-.35,0,.5),(2.5,1.4,.12),blk,.02); bed=flat('bed','#6b7a86',.5,.4); cube('bedf',(-.35,0,.58),(2.5,1.5,.05),bed,.01)
        for s in(-1,1): cube('rail',(-.35,s*.74,.82),(2.5,.04,.5),bed,.01)
        cube('tail',(-1.6,0,.82),(.04,1.5,.5),bed,.01)
        q=random.Random(3); c=flat('ctn','#b08a5a',.85,var=.35)
        for i in range(int(18*load)):
            cube('ctn',(-1.4+(i%4)*.52+q.uniform(-.03,.03),-.45+((i//4)%3)*.45,.82+(i//12)*.42+.2),(.48,.42,.4),c,.01)
        for xx in(1.35,-1.05):
            for s in(-1,1): wheel(xx,s*.68,.3,.3,.2)
    o=group(_take(b),'tempo'); o.location=(x,y,0); o.rotation_euler=(0,0,rz); return o
def auto(x,y,rz):
    def b():
        p=paint('#f1c617'); g=paint('#1f6b3a'); blk=flat('vb','#1a1a1a',.5); gl=vglass()
        cube('abody',(0,0,.6),(2.3,1.25,.55),g,.12); cube('afront',(1.05,0,.75),(.35,.8,.9),g,.12); cube('acan',(-.15,0,1.45),(2.1,1.3,.08),blk,.08)
        for s in(-1,1): cube('apost',(.85,s*.5,1.1),(.05,.05,.7),blk,.01); cube('apost2',(-1.15,s*.6,1.1),(.05,.05,.75),blk,.01)
        cube('acanT',(-.15,0,1.5),(2.0,1.2,.05),p,.06); cube('aws',(.95,0,1.15),(.04,.8,.45),gl,.01); cube('ahl',(1.24,0,.9),(.03,.16,.12),glow('hl','#fff1d0',8),.01)
        cube('aseat',(-.55,0,.95),(.6,1.1,.3),flat('seat','#2a2220',.6),.05)
        wheel(1.05,0,.25,.23,.14); [wheel(-.75,s*.55,.25,.23,.14) for s in(-1,1)]
    o=group(_take(b),'auto'); o.location=(x,y,0); o.rotation_euler=(0,0,rz); return o
def car(x,y,rz,col='#8f8d86'):
    def b():
        p=paint(col); gl=vglass(); blk=flat('vb','#1a1a1a',.5)
        V=[];F=[]
        prof=[(-1.9,.35,.95),(-1.95,.55,1.0),(-1.8,1.0,.95),(-1.3,1.45,.82),(0.2,1.48,.82),(.9,1.05,.92),(1.9,.85,.95),(2.0,.45,.95),(1.95,.32,.95)]
        for i,(px,pz,hw) in enumerate(prof):
            V+=[Vector((px,-hw,pz)),Vector((px,hw,pz)),Vector((px,-hw,.3)),Vector((px,hw,.3))]
        n=len(prof)
        for i in range(n-1):
            a=4*i;b_=4*(i+1); F+=[(a,b_,b_+1,a+1),(a+2,a+3,b_+3,b_+2),(a,a+2,b_+2,b_),(a+1,b_+1,b_+3,a+3)]
        F+=[(0,1,3,2),(4*(n-1),4*(n-1)+2,4*(n-1)+3,4*(n-1)+1)]
        _mesh('car',V,F,[p],.06,1)
        cube('cws',(.55,0,1.2),(.6,1.5,.02),gl,.01,0);
        for s in(-1,1): cube('cwin',(-.55,s*.9,1.13),(1.9,.04,.36),gl,.01)
        cube('croof',(-.45,0,1.2),(2.0,1.55,.34),gl,.02)
        cube('chl',(1.98,0,.75),(.04,1.4,.1),glow('hl','#fff1d0',6),.01); cube('ctl',(-1.93,0,.8),(.04,1.4,.08),glow('tl','#ff2010',3),.01)
        for xx in(1.3,-1.25):
            for s in(-1,1): wheel(xx,s*.8,.31,.31,.2)
    o=group(_take(b),'car'); o.location=(x,y,0); o.rotation_euler=(0,0,rz); return o
def bike(x,y,rz,col='#7c1d1a',rider=True,seed=1,ph=0):
    def b():
        p=paint(col); blk=flat('vb','#1a1a1a',.5)
        cube('bk',(0,0,.55),(1.2,.35,.35),p,.1); cube('bks',(-.2,0,.78),(.6,.3,.08),flat('seat','#2a2220',.6),.04); cube('bkf',(.55,0,.8),(.12,.3,.5),p,.05)
        wheel(.62,0,.27,.27,.09); wheel(-.55,0,.27,.27,.1)
        if rider: person(-.15,0,0,seed,ph,0,h=1.68)
    objs=_take(b)
    o=group(objs,'bike'); o.location=(x,y,0); o.rotation_euler=(0,0,rz)
    return o
