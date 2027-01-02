import sys,time,os,math,random; A=dict(a.split('=') for a in sys.argv[1:] if '=' in a)
exec(open('/home/claude/film/set.py').read())
M=A.get('m','morn'); t0=time.time(); globals()['EMPTY']=False
PLACE={'morn':'lane','deliv':'gate','noon':'office','late':'ca','dusk':'gd','night':'cn','next':'lane'}[M]
exec(open('/home/claude/film/places.py').read())
if PLACE=='lane':
    old_building(); street('old'); neighbours(); far(); GR[0]='street'
    tree(-13.8,-2.0,8.6,3.0,3,1500); tree(16.2,-2.1,7.8,2.7,4,1200); tree(-24,-2.0,9.5,3.4,5,1300)
    for x,rz,c in((-4.2,1.25,'#7c1d1a'),(12.6,1.3,'#1f3a33'),(13.5,1.22,'#191919'),(-10.6,1.3,'#5c5a55')): scooter(x,-2.15,rz,c)
    tapri(9.35,-1.9); q=random.Random(2); ct=flat('ctn0','#b08a5a',.85,var=.35); ct2=flat('ctn1','#9c7a4e',.85,var=.35)
    for i in range(14 if M=='morn' else 16): box(ct if i%3 else ct2,-2.2+(i%4)*.5+q.uniform(-.04,.04),-1.2-((i//4)%2)*.46,.17+(i//8)*.4,.46,.42,.4,q.uniform(-.08,.08))
elif PLACE=='gate': gate(); street('old'); backtrees(); GR[0]='street'; tree(-16,-1.2,8,2.8,11,1100); tree(12,-1.4,7.4,2.6,12,1000); tree(-30,-1.2,9,3,13,1000); tree(-12,4,9,3,14,900); tree(-21,5,8.5,3,15,900)
elif PLACE=='office': office(); street('old'); far(); GR[0]='street'; tree(-26,-1.5,9,3.2,21,1200); tree(15,-1.5,8,2.8,22,1100)
elif PLACE=='ca':
    cabuild(); street('old'); far(); GR[0]='street'; tree(-27,-2.0,8.6,3.0,31,1300); tree(9,-2.1,7.8,2.7,32,1100)
    for x,rz,c in((-8.6,1.25,'#1c1c1c'),(-7.7,1.32,'#8a1d1a'),(-6.8,1.2,'#ece9e2'),(4.6,1.3,'#1f3a33'),(5.5,1.22,'#3a3a3a')): scooter(x,-2.15,rz,c)
    tapri(-17,-1.9)
elif PLACE=='gd': godowns(); street('old'); backtrees(40); GR[0]='street'
elif PLACE=='cn': council(); street('old'); backtrees(30); GR[0]='street'
GR[0]='leaf'; leaves(); G=flush()
exec(open('/home/claude/film/life.py').read()); exec(open('/home/claude/film/rbx.py').read())
CLIP=A.get('clip')=='1'; R=random.Random(7)
def traffic(spec):
    for kind,x,y,d,col in spec:
        rz=0 if d>0 else math.pi
        if kind=='car': car(x,y,rz,col)
        elif kind=='auto': auto(x,y,rz)
        elif kind=='tempo': tempo(x,y,rz,col,.8)
W_=lambda L: [] if CLIP else L
# ---- people and traffic per moment
if M in('morn','next'):
    tempo(-3.2,-4.2,math.pi,'#e9e6de' if M=='morn' else '#2d5d8a',load=.6 if M=='morn' else .3)
    human('loader','idle',-2.4,-2.3,-1.2,.1,.17); human('rekha','docs',-.9,-1.4,-.3,.2,.17); human('driver','talk',-5.6,-3.1,.9,.4,0)
    human('f06','idle',10.2,-2.5,1.9,.5,.17); human('m15','drink',8.6,-2.4,-1.6,.3,.17)
    people_walk(W_([('m17',-15,-1.5,1,.1),('f10',-9,-.9,-1,.6),('m10',3.5,-1.8,1,.35),('f11',6.5,-1.0,-1,.8),('wood',16,-1.3,-1,.2),('m04',-20,-1.2,1,.5)]))
    traffic(W_([('auto',5.5,-5.6,1,''),('car',-17,-9.8,-1,'#c8c8c2'),('auto',-23,-9.4,-1,'')]))
if M=='deliv':
    tempo(-3.0,-1.6,math.pi/2,'#e9e6de',1.0); human('driver','docs',-1.1,-1.8,-2.4,.3,.0); human('m04','talk',-4.8,-.4,-1.0,.2,0)
    human('loader','walk',-6.5,3.5,math.pi,.3,0); human('m07','walk',2,8,-math.pi/2,.7,0); human('bm02','phone',12,2.3,-.4,.5,0)
    people_walk(W_([('m17',-14,-1.6,1,.3),('f07',9,-1.0,-1,.6),('m12',18,-1.4,-1,.1)]))
    traffic(W_([('car',9,-9.6,-1,'#d9d9d4'),('auto',-15,-5.8,1,''),('tempo',-24,-9.6,-1,'#2d5d8a')])); car(9,5.2,math.pi/2,'#3a3d40'); car(12,5.4,math.pi/2,'#b8bab6')
if M=='noon':
    for i,(x,c) in enumerate(((-13.5,'#c9c9c4'),(-10.5,'#2b2d30'),(5,'#8a8d91'),(8,'#f0efe9'),(11,'#5a1d1d'))): car(x,3.8,math.pi/2,c)
    human('vikram','phone',-1.0,-.9,-.5,.2,.17); human('bm02','walk',-4,-1.0,math.pi/2,.5,.17); human('f07','walk',1.8,.5,-math.pi/2,.1,.17); human('m04','idle',-6.2,-1.6,.6,.6,.17)
    people_walk(W_([('f11',-16,-1.4,1,.4),('m10',6,-1.7,-1,.6),('m07',-20,-.9,1,.2)]))
    traffic(W_([('car',-8,-5.8,1,'#d7d7d2'),('auto',6,-6.0,1,''),('car',-22,-9.7,-1,'#3a4a5e'),('car',12,-9.9,-1,'#9b9b96')]))
if M=='late':
    human('rekha','walk',-3.2,-1.2,-.1,.3,.17); human('f10','idle',-17.5,-2.6,1.6,.4,.17); human('m15','drink',-16.4,-2.5,-1.7,.1,.17); human('m17','phone',6.4,-2.6,.4,.5,.17)
    people_walk(W_([('m04',-12,-1.6,1,.2),('f06',2,-.9,-1,.7),('wood',10,-1.5,-1,.4),('m12',-24,-1.2,1,.6)]))
    traffic(W_([('auto',-6,-5.7,1,''),('car',6,-9.7,-1,'#8a8d91'),('auto',-20,-9.6,-1,'')]))
if M=='dusk':
    human('rekha','fphone',-3.0,-1.6,-.2,.4,.17); human('m15','idle',-5.2,-2.0,.8,.2,.17); human('loader','walk',2,-.8,-math.pi/2,.5,.17)
    people_walk(W_([('m07',-14,-1.4,1,.3),('m10',8,-1.6,-1,.1)]))
    tempo(-9,-4.3,math.pi,'#e9e6de',.5)
    traffic(W_([('car',-2,-6.0,1,'#c9c9c4'),('tempo',8,-5.8,1,'#2d5d8a'),('auto',-16,-6.2,1,''),('car',4,-9.8,-1,'#2b2d30'),('auto',14,-9.6,-1,''),('car',-20,-10,-1,'#8d1f1a'),('car',-13,-17.6,-1,'#f0efe9'),('car',10,-17.8,-1,'#5a5d61')]))
if M=='night':
    for fx in(-15,-9,-3,3,9): flood(fx,2.6,.3,fx,7,7,2600)
    flood(-3,-1,7,-3,5,4,600,(1,.85,.65),3)
    human('m04','idle',-2.4,-.8,.3,.2,.17); human('rekha','walk',-6,-1.6,math.pi/2,.4,.17); car(6.5,2.9,math.pi/2,'#f0efe9')
    traffic(W_([('auto',-14,-5.8,1,''),('car',8,-9.7,-1,'#2b2d30')]))
print('built',time.time()-t0,flush=True)
SK={'morn':dict(el=13,rot=-118,st=1.2),'deliv':dict(el=17,rot=-108,st=1.25),'noon':dict(el=52,rot=-100,st=1.0),'late':dict(el=8,rot=-128,st=1.15),'dusk':dict(el=1.6,rot=-128,st=1.0),'night':dict(el=-7,rot=-130,st=.5),'next':dict(el=11,rot=-120,st=1.2)}[M]
sky(**SK)
cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); COL.objects.link(co); S.camera=co
CAM={'lane':(-13,-17.5,1.68,-24,22,.2),'gate':(-9.5,-11.5,1.6,-19,24,.14),'office':(-17,-19.5,1.6,-28,18,.24),'ca':(-14,-16.5,1.68,-24,22,.2),'gd':(-12,-15,1.65,-24,22,.15),'cn':(-12,-16.5,1.65,-22,21,.22)}[PLACE]
co.location=CAM[:3]; co.rotation_euler=(math.pi/2,0,math.radians(float(A.get('yaw',CAM[3])))); cam.lens=CAM[4]; cam.shift_y=CAM[5]
S.render.engine='CYCLES'; c=S.cycles; c.samples=int(A.get('spp',32)); c.use_adaptive_sampling=True; c.adaptive_threshold=.03; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.max_bounces=6; c.diffuse_bounces=3; c.glossy_bounces=3; c.transparent_max_bounces=16; c.sample_clamp_indirect=6; c.use_light_tree=True; c.caustics_reflective=False
W=int(A.get('w',960)); S.render.resolution_x=W; S.render.resolution_y=int(W*9/16)
S.render.image_settings.file_format='JPEG'; S.render.image_settings.quality=90; S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - Medium High Contrast'; S.view_settings.exposure=float(A.get('ev',{'night':1.1,'dusk':.9}.get(M,0)))
S.frame_set(1); S.render.filepath='/home/claude/film/o2/'+A.get('out',M)+'.jpg'
if A.get('render','1')=='1': bpy.ops.render.render(write_still=True); print('done',time.time()-t0)
