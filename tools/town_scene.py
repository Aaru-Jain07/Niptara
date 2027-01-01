import bpy, math, sys, os, random
from mathutils import Vector
T='./town/tex/'; OUT='./town/out/'
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
FRAMES=[int(x) for x in args[0].split(',')] if args else [0]
N=int(os.environ.get('NF','72')); W,H=[int(v) for v in os.environ.get('RES','1280x720').split('x')]; SAMPLES=int(os.environ.get('SAMPLES','24'))
random.seed(7)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=SAMPLES; sc.cycles.use_denoising=True
try: sc.cycles.denoiser='OPENIMAGEDENOISE'
except Exception: pass
sc.cycles.max_bounces=6; sc.cycles.diffuse_bounces=3; sc.cycles.glossy_bounces=3; sc.cycles.transmission_bounces=4; sc.cycles.volume_bounces=0
sc.cycles.caustics_reflective=False; sc.cycles.caustics_refractive=False; sc.cycles.use_adaptive_sampling=True
sc.render.resolution_x, sc.render.resolution_y = W, H; sc.render.resolution_percentage=100
sc.view_settings.view_transform='AgX'
try: sc.view_settings.look='AgX - Medium High Contrast'
except Exception: pass
sc.render.image_settings.file_format='PNG'
sc.view_settings.exposure=float(os.environ.get('EXPO','-0.6'))
sc.render.use_motion_blur=False

def nodes(m): m.use_nodes=True; return m.node_tree
def P(m): return m.node_tree.nodes['Principled BSDF']
def noise_bump(nt, b, scale, strength, detail=10, dist=0.02):
    n=nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=scale; n.inputs['Detail'].default_value=detail
    bp=nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=strength; bp.inputs['Distance'].default_value=dist
    nt.links.new(n.outputs['Fac'], bp.inputs['Height']); nt.links.new(bp.outputs['Normal'], b.inputs['Normal']); return n, bp
def mat(name, color, rough=0.6, metal=0.0, bump=None, coat=0.0, sss=0.0, sheen=0.0):
    m=bpy.data.materials.new(name); nt=nodes(m); b=P(m)
    b.inputs['Base Color'].default_value=(*color,1); b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal
    if coat: b.inputs['Coat Weight'].default_value=coat
    if sss:
        b.inputs['Subsurface Weight'].default_value=sss; b.inputs['Subsurface Radius'].default_value=(0.9,0.35,0.2); b.inputs['Subsurface Scale'].default_value=0.01
    if sheen: b.inputs['Sheen Weight'].default_value=sheen
    if bump: noise_bump(nt, b, *bump)
    return m
def img_mat(name, img, rough=0.5, emit=0.0):
    m=bpy.data.materials.new(name); nt=nodes(m); b=P(m)
    t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(T+img); t.extension='CLIP'
    nt.links.new(t.outputs['Color'], b.inputs['Base Color']); b.inputs['Roughness'].default_value=rough
    if emit: nt.links.new(t.outputs['Color'], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=emit
    return m, t

# ---------- procedural materials ----------
def asphalt():
    m=bpy.data.materials.new('asphalt'); nt=nodes(m); b=P(m)
    n=nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=180; n.inputs['Detail'].default_value=14
    cr=nt.nodes.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].color=(0.035,0.035,0.038,1); cr.color_ramp.elements[1].color=(0.11,0.105,0.1,1)
    nt.links.new(n.outputs['Fac'], cr.inputs['Fac']); nt.links.new(cr.outputs['Color'], b.inputs['Base Color'])
    # puddles: large noise -> low roughness patches (planar reflections)
    pn=nt.nodes.new('ShaderNodeTexNoise'); pn.inputs['Scale'].default_value=0.35; pn.inputs['Detail'].default_value=4
    pr=nt.nodes.new('ShaderNodeValToRGB'); pr.color_ramp.elements[0].position=0.58; pr.color_ramp.elements[0].color=(0.72,0.72,0.72,1); pr.color_ramp.elements[1].position=0.64; pr.color_ramp.elements[1].color=(0.04,0.04,0.04,1)
    nt.links.new(pn.outputs['Fac'], pr.inputs['Fac']); nt.links.new(pr.outputs['Color'], b.inputs['Roughness'])
    bp=nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=0.35; bp.inputs['Distance'].default_value=0.01; nt.links.new(n.outputs['Fac'], bp.inputs['Height']); nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    return m
def brick(c1=(0.42,0.17,0.1), c2=(0.3,0.12,0.07), mortar=(0.55,0.52,0.47), scale=4.0):
    m=bpy.data.materials.new('brick'); nt=nodes(m); b=P(m)
    tc=nt.nodes.new('ShaderNodeTexCoord'); bk=nt.nodes.new('ShaderNodeTexBrick'); bk.inputs['Scale'].default_value=scale
    bk.inputs['Color1'].default_value=(*c1,1); bk.inputs['Color2'].default_value=(*c2,1); bk.inputs['Mortar'].default_value=(*mortar,1); bk.inputs['Mortar Size'].default_value=0.012
    nt.links.new(tc.outputs['Object'], bk.inputs['Vector'])
    # grime: AO-ish dirt from noise
    gn=nt.nodes.new('ShaderNodeTexNoise'); gn.inputs['Scale'].default_value=1.5; gn.inputs['Detail'].default_value=8
    mx=nt.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs['Factor'].default_value=0.45
    nt.links.new(bk.outputs['Color'], mx.inputs[6]); nt.links.new(gn.outputs['Color'], mx.inputs[7]); nt.links.new(mx.outputs[2], b.inputs['Base Color'])
    bp=nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=0.6; bp.inputs['Distance'].default_value=0.02; bp.invert=True
    nt.links.new(bk.outputs['Fac'], bp.inputs['Height']); nt.links.new(bp.outputs['Normal'], b.inputs['Normal']); b.inputs['Roughness'].default_value=0.88
    return m
def corrugated(color=(0.55,0.58,0.6)):
    m=bpy.data.materials.new('tin'); nt=nodes(m); b=P(m)
    tc=nt.nodes.new('ShaderNodeTexCoord'); wv=nt.nodes.new('ShaderNodeTexWave'); wv.inputs['Scale'].default_value=9; wv.wave_profile='SIN'
    nt.links.new(tc.outputs['Object'], wv.inputs['Vector'])
    rs=nt.nodes.new('ShaderNodeTexNoise'); rs.inputs['Scale'].default_value=6; rs.inputs['Detail'].default_value=10
    cr=nt.nodes.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].color=(*color,1); cr.color_ramp.elements[1].color=(0.42,0.24,0.13,1); cr.color_ramp.elements[0].position=0.55
    nt.links.new(rs.outputs['Fac'], cr.inputs['Fac']); nt.links.new(cr.outputs['Color'], b.inputs['Base Color'])
    nt.links.new(rs.outputs['Fac'], b.inputs['Roughness']); b.inputs['Metallic'].default_value=0.75
    bp=nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=0.8; bp.inputs['Distance'].default_value=0.05; nt.links.new(wv.outputs['Fac'], bp.inputs['Height']); nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    return m
def curtain_glass():
    m=bpy.data.materials.new('curtain'); nt=nodes(m); b=P(m)
    tc=nt.nodes.new('ShaderNodeTexCoord'); bk=nt.nodes.new('ShaderNodeTexBrick'); bk.inputs['Scale'].default_value=0.55; bk.offset=0.0
    bk.inputs['Color1'].default_value=(0.05,0.09,0.14,1); bk.inputs['Color2'].default_value=(0.07,0.12,0.18,1); bk.inputs['Mortar'].default_value=(0.7,0.72,0.74,1); bk.inputs['Mortar Size'].default_value=0.03
    nt.links.new(tc.outputs['Object'], bk.inputs['Vector']); nt.links.new(bk.outputs['Color'], b.inputs['Base Color'])
    mr=nt.nodes.new('ShaderNodeMath'); mr.operation='MULTIPLY'; mr.inputs[1].default_value=0.5; nt.links.new(bk.outputs['Fac'], mr.inputs[0]); nt.links.new(mr.outputs[0], b.inputs['Roughness'])
    b.inputs['Metallic'].default_value=0.85; b.inputs['Coat Weight'].default_value=1.0; b.inputs['Coat Roughness'].default_value=0.02  # Fresnel rim from the coat
    # lit offices at dusk
    wn=nt.nodes.new('ShaderNodeTexNoise'); wn.inputs['Scale'].default_value=40; wn.inputs['Detail'].default_value=0
    wr=nt.nodes.new('ShaderNodeValToRGB'); wr.color_ramp.elements[0].position=0.62; wr.color_ramp.elements[0].color=(0,0,0,1); wr.color_ramp.elements[1].position=0.64; wr.color_ramp.elements[1].color=(1.0,0.78,0.5,1)
    nt.links.new(tc.outputs['Object'], wn.inputs['Vector']); nt.links.new(wn.outputs['Fac'], wr.inputs['Fac']); nt.links.new(wr.outputs['Color'], b.inputs['Emission Color'])
    m['emit_node']=b.name; return m
def grass():
    m=bpy.data.materials.new('grass'); nt=nodes(m); b=P(m)
    n=nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=0.6; n.inputs['Detail'].default_value=12
    cr=nt.nodes.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].color=(0.24,0.19,0.12,1); cr.color_ramp.elements[1].color=(0.11,0.16,0.06,1)
    nt.links.new(n.outputs['Fac'], cr.inputs['Fac']); nt.links.new(cr.outputs['Color'], b.inputs['Base Color']); b.inputs['Roughness'].default_value=0.95
    noise_bump(nt, b, 90, 0.5); return m
def leaves():
    m=mat('leaves',(0.09,0.2,0.05),0.7,sss=0.0); b=P(m); nt=m.node_tree
    b.inputs['Transmission Weight'].default_value=0.0
    b.inputs['Subsurface Weight'].default_value=0.35; b.inputs['Subsurface Radius'].default_value=(0.3,0.9,0.2); b.inputs['Subsurface Scale'].default_value=0.05
    noise_bump(nt,b,25,0.8); return m

def obj_add(o, m, loc, rot=(0,0,0), smooth=False, bevel=0):
    o.location=loc; o.rotation_euler=[math.radians(a) for a in rot]
    if m: o.data.materials.append(m)
    if bevel: bm=o.modifiers.new('b','BEVEL'); bm.width=bevel; bm.segments=2
    if smooth:
        for p in o.data.polygons: p.use_smooth=True
    return o
def cube(sx,sy,sz,m,loc,rot=(0,0,0),bevel=0):
    bpy.ops.mesh.primitive_cube_add(size=1); o=bpy.context.object; o.scale=(sx,sy,sz); bpy.ops.object.transform_apply(scale=True); return obj_add(o,m,loc,rot,bevel=bevel)
def cyl(r,h,m,loc,rot=(0,0,0),v=24,r2=None):
    if r2 is None: bpy.ops.mesh.primitive_cylinder_add(radius=r,depth=h,vertices=v)
    else: bpy.ops.mesh.primitive_cone_add(radius1=r,radius2=r2,depth=h,vertices=v)
    return obj_add(bpy.context.object,m,loc,rot,smooth=True)
def sphere(r,m,loc,scale=(1,1,1),sub=3):
    bpy.ops.mesh.primitive_ico_sphere_add(radius=r,subdivisions=sub); o=bpy.context.object; o.scale=scale; return obj_add(o,m,loc,smooth=True)
def plane(sx,sy,m,loc,rot=(0,0,0)):
    bpy.ops.mesh.primitive_plane_add(size=1); o=bpy.context.object; o.scale=(sx,sy,1); bpy.ops.object.transform_apply(scale=True); return obj_add(o,m,loc,rot)

# ---------- world: physical sky + haze ----------
w=bpy.data.worlds.new('sky'); sc.world=w; wnt=nodes(w)
sky=wnt.nodes.new('ShaderNodeTexSky')
try: sky.sky_type='MULTIPLE_SCATTERING'
except Exception: pass
try: sky.air_density=1.2; sky.aerosol_density=2.5; sky.ozone_density=1.0
except Exception: pass
bg=wnt.nodes['Background']; bg.inputs['Strength'].default_value=0.14; wnt.links.new(sky.outputs['Color'], bg.inputs['Color'])
# volumetric haze (aerial perspective)
vol=wnt.nodes.new('ShaderNodeVolumePrincipled'); vol.inputs['Density'].default_value=float(os.environ.get('FOG','0.0025')); vol.inputs['Color'].default_value=(0.85,0.8,0.75,1); vol.inputs['Anisotropy'].default_value=0.55
wnt.nodes.remove(vol)
FOGM=bpy.data.materials.new('fog'); fnt=nodes(FOGM); fnt.nodes.remove(P(FOGM)); fv=fnt.nodes.new('ShaderNodeVolumePrincipled'); fv.inputs['Density'].default_value=float(os.environ.get('FOG','0.0014')); fv.inputs['Color'].default_value=(0.9,0.85,0.8,1); fv.inputs['Anisotropy'].default_value=0.6
fnt.links.new(fv.outputs['Volume'], fnt.nodes['Material Output'].inputs['Volume'])
try: sc.cycles.volume_step_rate=8.0; sc.world.cycles.volume_step_size=3.0
except Exception: pass
bpy.ops.object.light_add(type='SUN'); sun=bpy.context.object; sun.data.angle=math.radians(1.2); sun.data.energy=4.0

# ---------- ground, road ----------
G=grass(); plane(600,600,G,(0,0,-0.02))
fogbox=cube(360,360,26,FOGM,(0,-40,13)); fogbox.visible_shadow=False
A=asphalt(); plane(220,9,A,(0,0,0))
dash=mat('paint',(0.85,0.82,0.7),0.6)
for x in range(-108,110,8): cube(3.2,0.18,0.01,dash,(x,0,0.005))
kerb=mat('kerb',(0.5,0.5,0.47),0.85,bump=(40,0.3)); concrete=mat('concrete',(0.46,0.44,0.4),0.9,bump=(30,0.4))
for s in (-1,1): cube(220,2.4,0.18,concrete,(0,s*5.7,0.09)); cube(220,0.25,0.22,kerb,(0,s*4.55,0.11))
# side lane to the council
plane(8,40,A,(0,-25,0.001))

# ---------- workshop (Shreeji) ----------
BR=brick(); TIN=corrugated(); shutter=corrugated((0.36,0.42,0.48))
wx,wy=-30,-16
def plaster_grime(col):
    m=bpy.data.materials.new('pl'); nt=nodes(m); b=P(m); tc=nt.nodes.new('ShaderNodeTexCoord'); mp=nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(3,3,0.35)
    n=nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=2.2; n.inputs['Detail'].default_value=12
    nt.links.new(tc.outputs['Object'],mp.inputs['Vector']); nt.links.new(mp.outputs['Vector'],n.inputs['Vector'])
    cr=nt.nodes.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].color=(col[0]*0.55,col[1]*0.52,col[2]*0.48,1); cr.color_ramp.elements[1].color=(*col,1); cr.color_ramp.elements[0].position=0.35
    nt.links.new(n.outputs['Fac'],cr.inputs['Fac']); nt.links.new(cr.outputs['Color'],b.inputs['Base Color']); b.inputs['Roughness'].default_value=0.9
    noise_bump(nt,b,45,0.35); return m
cube(22,12,6.5,plaster_grime((0.82,0.76,0.62)),(wx,wy,3.25)); cube(22.05,12.05,1.0,mat('dado',(0.12,0.28,0.5),0.7,bump=(40,0.3)),(wx,wy,0.5))
# compound wall (exposed brick) with a gate gap
for (x0,ln) in [(wx-9.5,7),(wx+9.5,7)]: cube(ln,0.35,1.1,BR,(x0,wy+11.2,0.55))
for i in range(4):  # sawtooth roof
    x0=wx-11+i*5.5+2.75
    bpy.ops.mesh.primitive_cone_add(vertices=3,radius1=3.2,depth=12.2); o=bpy.context.object; o.rotation_euler=(math.radians(90),0,math.radians(0)); o.scale=(1,0.6,1)
    o.location=(x0,wy,6.5+0.9); o.data.materials.append(TIN)
glass_n=mat('nglass',(0.6,0.7,0.75),0.05,metal=0.0,coat=1.0)
cube(3.2,0.05,1.2,glass_n,(wx-3,wy+6.03,4.6)); cube(3.2,0.05,1.2,glass_n,(wx+5,wy+6.03,4.6))
cube(5,0.15,3.6,shutter,(wx-5,wy+6.05,1.8)); cube(5,0.15,3.6,shutter,(wx+4.5,wy+6.05,1.8))
SM,_=img_mat('s_shreeji','s_shreeji.png',0.4,emit=0.0); sign_w=plane(10,1.95,SM,(wx,wy+6.12,5.6),(90,0,180)); SM['sign']=1
cyl(0.5,9,mat('chimney',(0.45,0.2,0.12),0.9,bump=(12,0.5)),(wx+8,wy-3,8))
crate=mat('crate',(0.42,0.3,0.17),0.8,bump=(60,0.5))
for i,(dx,dy,dz) in enumerate([(0,0,0),(1.3,0,0),(0.6,0,1.1),(2.6,0.3,0),(-1.2,0.6,0)]): cube(1.2,1.2,1.05,crate,(wx+dx-1,wy+8.4+dy,0.55+dz),(0,0,random.uniform(-6,6)),bevel=0.02)
# ---------- truck ----------
TRUCK=[]
def truck():
    cab=mat('cab',(0.92,0.92,0.9),0.35,coat=0.6); tyre=mat('tyre',(0.02,0.02,0.02),0.8); TM,_=img_mat('truckside','truck.png',0.5)
    tg=mat('tglass',(0.1,0.13,0.15),0.05,metal=0.3,coat=1.0)
    parts=[cube(4.2,2.2,2.2,TM,(0,0,1.9),bevel=0.05), cube(1.8,2.1,1.9,cab,(3.1,0,1.55),bevel=0.15), cube(0.05,1.8,0.9,tg,(4.01,0,2.0)),
           cube(6.2,1.9,0.3,mat('chassis',(0.08,0.08,0.09),0.6),(0.9,0,0.65))]
    for x in (-1.2,-0.1,3.2):
        for s in (-1,1): parts.append(cyl(0.48,0.34,tyre,(x,s*0.95,0.48),(90,0,0)))
    for p in parts: p['base']=tuple(p.location)
    return parts
TRUCK=truck()
# ---------- Orion tower ----------
CG=curtain_glass(); tx,ty=36,-22
cube(16,16,54,CG,(tx,ty,27)); cube(17,17,1.2,mat('slab',(0.75,0.75,0.74),0.6),(tx,ty,54.6))
cube(22,10,6,mat('podium',(0.78,0.78,0.76),0.55,bump=(20,0.2)),(tx,ty+11,3))
OM,_=img_mat('s_orion','s_orion.png',0.3,emit=0.0); plane(12,1.75,OM,(tx,ty+8.06,50),(90,0,180)); OM['sign']=1
cube(10,14,32,curtain_glass(),(tx+19,ty-6,16))
# ---------- facilitation council ----------
stone=mat('stone',(0.78,0.74,0.66),0.75,bump=(14,0.3)); cx,cy=0,-50
cube(24,14,1.2,stone,(cx,cy,0.6)); cube(22,11,8,mat('plaster',(0.86,0.83,0.75),0.85,bump=(30,0.2)),(cx,cy-0.5,5.2))
for i in range(8): cyl(0.55,7.4,stone,(cx-9.8+i*2.8,cy+6.3,4.9))
bpy.ops.mesh.primitive_cone_add(vertices=3,radius1=13,depth=16); o=bpy.context.object; o.rotation_euler=(math.radians(90),0,0); o.scale=(1,0.28,1); o.location=(cx,cy+0.5,10.2); o.data.materials.append(mat('roof',(0.45,0.2,0.14),0.8,bump=(18,0.4)))
CM,_=img_mat('s_council','s_council.png',0.5,emit=0.0); plane(11,2.1,CM,(cx,cy+6.9,8.0),(90,0,180)); CM['sign']=1
cyl(0.08,12,mat('pole',(0.6,0.6,0.6),0.3,metal=1),(cx+14,cy+6,6)); cube(2.4,0.02,1.5,mat('flag',(0.95,0.55,0.15),0.8,sheen=0.5),(cx+15.2,cy+6,11.2))
# ---------- houses, shops, trees, poles, lights ----------
paints=[(0.86,0.78,0.6),(0.72,0.8,0.78),(0.85,0.66,0.55),(0.8,0.8,0.74),(0.66,0.72,0.82)]
for i,x in enumerate([-70,-58,-46,8,18,60,72,84]):
    y=21+random.uniform(0,6); h=random.uniform(5,11)
    if x in (8,18): y+=11
    cube(9,8,h,mat(f'house{i}',paints[i%5],0.85,bump=(25,0.3)),(x,y,h/2))
    cube(9.6,8.6,0.4,concrete,(x,y,h+0.2)); cyl(0.7,1.3,mat('tank',(0.03,0.03,0.03),0.35),(x+2.5,y+1.5,h+1.05),v=20)
    cube(3,0.05,2.4,shutter,(x-1.5,y-4.03,1.2))
LV=leaves(); bark=mat('bark',(0.2,0.14,0.09),0.9,bump=(8,1.0))
for (x,y) in [(-44,8),(-14,8),(14,-8),(26,8),(-52,-9),(52,8),(-6,-30),(8,-34),(-64,-20),(70,-12)]:
    s=random.uniform(0.8,1.3); cyl(0.3*s,5*s,bark,(x,y,2.5*s),v=12,r2=0.18*s)
    for k in range(4):
        o=sphere(1.9*s,LV,(x+random.uniform(-1.3,1.3),y+random.uniform(-1.3,1.3),5*s+random.uniform(0,2.0)),(1,1,0.8),sub=4)
        tx_=bpy.data.textures.get('leafn') or bpy.data.textures.new('leafn','CLOUDS'); tx_.noise_scale=0.35; tx_.noise_depth=3
        dm=o.modifiers.new('d','DISPLACE'); dm.texture=tx_; dm.strength=0.9; dm.mid_level=0.5
metal=mat('metal',(0.5,0.5,0.52),0.4,metal=1.0); LAMPS=[]
for x in range(-60,70,20):
    cyl(0.1,8,metal,(x,-6.6,4)); cube(1.6,0.2,0.12,metal,(x,-5.9,8))
    lm=mat(f'lamp{x}',(1,0.9,0.7),0.2); P(lm).inputs['Emission Color'].default_value=(1.0,0.72,0.38,1); P(lm).inputs['Emission Strength'].default_value=0.0; LAMPS.append(lm)
    cube(0.6,0.3,0.06,lm,(x,-5.3,7.92))
for x in range(-70,80,14): cyl(0.14,9,mat('wood',(0.25,0.18,0.12),0.9),(x,6.6,4.5))
# wires
for s in (0,1):
    bpy.ops.curve.primitive_bezier_curve_add(); c=bpy.context.object; c.data.bevel_depth=0.015; c.data.materials.append(mat('wire',(0.02,0.02,0.02),0.5))
    sp=c.data.splines[0]; sp.bezier_points[0].co=(-70,6.6,8.6-s*0.5); sp.bezier_points[1].co=(80,6.6,8.6-s*0.5)
    sp.bezier_points[0].handle_right=(0,6.6,6.5); sp.bezier_points[1].handle_left=(10,6.6,6.5); c.location=(0,0,0)
# auto-rickshaws
def rickshaw(x,y,rot):
    yl=mat('rk_y',(0.9,0.72,0.08),0.35,coat=0.5); gr=mat('rk_g',(0.05,0.3,0.15),0.4,coat=0.4); tyre=mat('tyre2',(0.02,0.02,0.02),0.8)
    cube(2.6,1.4,0.9,gr,(x,y,0.75),(0,0,rot),bevel=0.15); sphere(1.0,yl,(x,y,1.75),(1.35,0.75,0.55),sub=2).rotation_euler=(0,0,math.radians(rot))
    for dx in (-0.8,0.9): cyl(0.28,0.2,tyre,(x+dx*math.cos(math.radians(rot)),y+dx*math.sin(math.radians(rot)),0.28),(90,0,rot))
rickshaw(8,-2.2,0); rickshaw(-52,2.4,180); rickshaw(44,-2.0,8)
# ---------- calendar board ----------
bx,by=6,7.8
cyl(0.12,3,metal,(bx-2.2,by,1.5)); cyl(0.12,3,metal,(bx+2.2,by,1.5))
CALM,CALT=img_mat('cal','cal_0.png',0.5,emit=0.0); cal_board=plane(5.4,3.6,CALM,(bx,by,4.6),(90,0,180))
cube(5.7,0.12,3.9,mat('frame',(0.15,0.15,0.16),0.5),(bx,by-0.1,4.6))
# ---------- people (SSS skin, sheen fabrics) ----------
skins=[(0.48,0.3,0.2),(0.38,0.24,0.15),(0.56,0.37,0.25),(0.33,0.2,0.13)]
cloth=[(0.75,0.2,0.25),(0.9,0.9,0.88),(0.15,0.3,0.6),(0.95,0.6,0.15),(0.2,0.45,0.35),(0.55,0.15,0.45),(0.85,0.82,0.7)]
PEOPLE=[]
def person(x,y,rot,k,walk=0.0,sari=False,h=1.7):
    sk=mat(f'skin{k}',skins[k%4],0.45,sss=0.6); c1=mat(f'c{k}a',cloth[k%7],0.8,sheen=0.6); c2=mat(f'c{k}b',cloth[(k+3)%7],0.85,sheen=0.4); hair=mat('hair',(0.02,0.015,0.01),0.4)
    s=h/1.7; parts=[]
    if sari: parts.append(cyl(0.2*s,0.95*s,c1,(0,0,0.48*s),v=20,r2=0.15*s))
    else:
        for side in (-1,1):
            lg=cyl(0.075*s,0.88*s,c2,(0,side*0.1*s,0.45*s),v=12); lg.rotation_euler=(0,math.radians(side*walk*22),0); parts.append(lg)
    parts.append(cyl(0.2*s,0.62*s,c1,(0,0,1.18*s),v=16,r2=0.16*s))
    parts.append(sphere(0.13*s,sk,(0,0,1.62*s),(0.9,0.85,1.1),sub=2)); parts.append(sphere(0.135*s,hair,(-0.02*s,0,1.67*s),(0.95,0.9,0.75),sub=2))
    for side in (-1,1):
        a=cyl(0.055*s,0.6*s,c1 if not sari else sk,(0,side*0.25*s,1.15*s),v=10); a.rotation_euler=(0,math.radians(-side*walk*25),0); parts.append(a)
    bpy.ops.object.empty_add(location=(x,y,0)); root=bpy.context.object; root.rotation_euler=(0,0,math.radians(rot))
    for p in parts: p.parent=root
    root['walk']=walk; root['base']=(x,y); root['dir']=rot; PEOPLE.append(root); return root
k=0
for (x,y,r,wk,sa) in [(-27,-7.2,90,0,False),(-25.5,-7.5,-90,0,True),(-33,-6.9,20,0,False),(-20,5.6,0,1,False),(-10,-5.4,180,1,True),(2,-5.6,0,1,False),(12,5.2,180,1,False),
                     (22,-5.5,0,1,True),(30,-11.5,90,0,False),(33,-11,-90,0,False),(-2,-42,90,1,False),(3,-42.5,-90,0,True),(-40,5.5,0,1,False),(48,5.4,180,1,True)]:
    person(x,y,r,k,walk=wk,sari=sa,h=random.uniform(1.55,1.8)); k+=1
for i in range(34):
    x=random.uniform(-170,170); y=random.uniform(-150,-85); h=random.uniform(12,48)
    bm=curtain_glass() if i%4==0 else plaster_grime(random.choice(paints)); cube(random.uniform(10,22),random.uniform(10,18),h,bm,(x,y,h/2))
for i in range(9):
    x=random.uniform(-60,60); y=random.choice([-6.0,6.1]); bc=mat(f'bike{i}',random.choice(cloth),0.35,coat=0.6)
    cube(1.5,0.35,0.5,bc,(x,y,0.6),(0,0,random.uniform(-10,10)),bevel=0.08); cyl(0.3,0.1,mat('btyre',(0.02,0.02,0.02),0.8),(x-0.6,y,0.3),(90,0,0)); cyl(0.3,0.1,mat('btyre',(0.02,0.02,0.02),0.8),(x+0.6,y,0.3),(90,0,0))
# ---------- camera path ----------
cam_data=bpy.data.cameras.new('cam'); cam=bpy.data.objects.new('cam',cam_data); sc.collection.objects.link(cam); sc.camera=cam; cam_data.lens=30; cam_data.clip_end=1200; cam_data.dof.use_dof=True; cam_data.dof.aperture_fstop=4.0
KEYS=[((-6,52,34),(6,-14,6)),((-19,12,4.2),(-30,-12,3.5)),((-4,13,3.6),(22,-4,3)),((18,8,5),(36,-20,22)),((9,21,4.2),(6,7.8,4.2)),((10,-18,7),(0,-50,6)),((-10,14,9),(-30,-14,4))]
def cr(p0,p1,p2,p3,t):
    return [0.5*((2*p1[i])+(-p0[i]+p2[i])*t+(2*p0[i]-5*p1[i]+4*p2[i]-p3[i])*t*t+(-p0[i]+3*p1[i]-3*p2[i]+p3[i])*t*t*t) for i in range(3)]
def campose(p):
    f=p*(len(KEYS)-1); i=min(len(KEYS)-2,int(f)); u=f-i; u=u*u*(3-2*u)
    g=lambda j:KEYS[max(0,min(len(KEYS)-1,j))]
    loc=cr(g(i-1)[0],g(i)[0],g(i+1)[0],g(i+2)[0],u); tgt=cr(g(i-1)[1],g(i)[1],g(i+1)[1],g(i+2)[1],u); return Vector(loc),Vector(tgt)
DAYS=[0,0,45,46,60,76,91]
def day_at(p):
    f=p*6; i=min(5,int(f)); return DAYS[i]+(DAYS[i+1]-DAYS[i])*(f-i)
CALS=[0,20,45,52,60,70,76,85,91]
for fr in FRAMES:
    p=fr/(N-1); loc,tgt=campose(p); cam.location=loc; cam.rotation_euler=(tgt-loc).to_track_quat('-Z','Y').to_euler(); cam_data.dof.focus_distance=(tgt-loc).length
    # time of day: morning sun -> golden evening
    el=math.radians(38-33*p); az=math.radians(110+140*p)
    try: sky.sun_elevation=el; sky.sun_rotation=az
    except Exception: pass
    sun.rotation_euler=(math.pi/2-el,0,az+math.pi/2); sun.data.energy=4.5*max(0.25,math.sin(el)*1.6); sun.data.color=(1,0.9-0.25*p,0.8-0.45*p)
    dusk=max(0,(p-0.62)/0.38)
    for lm in LAMPS: P(lm).inputs['Emission Strength'].default_value=18*dusk
    for m in bpy.data.materials:
        if m.get('sign'): P(m).inputs['Emission Strength'].default_value=1.2*dusk; nt=m.node_tree; t=[n for n in nt.nodes if n.type=='TEX_IMAGE'][0]; nt.links.new(t.outputs['Color'],P(m).inputs['Emission Color'])
        if m.name.startswith('curtain'): P(m).inputs['Emission Strength'].default_value=3.0*dusk
    d=day_at(p); cd=max([c for c in CALS if c<=d+0.5]); CALT.image=bpy.data.images.load(T+f'cal_{cd}.png',check_existing=True)
    tx_=-27+max(0,min(1,(p-0.12)/0.3))*60
    for part in TRUCK: b=part['base']; part.location=(b[0]+tx_,b[1]+(-8.3 if tx_<-20 else -2.3),b[2])
    for r in PEOPLE:
        if r['walk']:
            dirx=math.cos(math.radians(r['dir'])); b=r['base']; r.location=(b[0]+dirx*p*14,b[1],0)
    sc.render.filepath=OUT+f'f{fr:03d}.png'; bpy.ops.render.render(write_still=True); print('rendered',fr,flush=True)
