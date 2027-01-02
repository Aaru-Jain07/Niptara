import sys,time,os,math,random; A=dict(a.split('=') for a in sys.argv[1:] if '=' in a)
exec(open('/home/claude/film/set.py').read())
M=A.get('m','morn'); t0=time.time(); globals()['EMPTY']=False
old_building(); street('old'); neighbours(); far()
GR[0]='street'
tree(-13.8,-2.0,8.6,3.0,3,1500); tree(16.2,-2.1,7.8,2.7,4,1200); tree(-24,-2.0,9.5,3.4,5,1300); tree(31,-2,9,3.2,6,900)
GR[0]='leaf'; leaves(); GR[0]='street'
for x,rz,c in((-4.2,1.25,'#7c1d1a'),(-3.3,1.32,'#2a2c2b'),(12.6,1.3,'#1f3a33'),(13.5,1.22,'#191919'),(-10.6,1.3,'#5c5a55')): scooter(x,-2.15,rz,c)
tapri(9.35,-1.9)
# cartons stacked outside Shreeji Precision Works (the red sign, left shop)
q=random.Random(2); ct=flat('ctn0','#b08a5a',.85,var=.35); ct2=flat('ctn1','#9c7a4e',.85,var=.35)
ncart={'morn':14,'deliv':4,'noon':2,'late':2,'dusk':2,'night':0,'next':16}[M]
for i in range(ncart): box(ct if i%3 else ct2,-2.2+(i%4)*.5+q.uniform(-.04,.04),-1.2-((i//4)%2)*.46,.17+(i//8)*.4,.46,.42,.4,q.uniform(-.08,.08))
G=flush()
exec(open('/home/claude/film/life.py').read())
seed=lambda *a:hash(a)%10000
# ---- life per moment
busy={'morn':1,'deliv':.8,'noon':.5,'late':.6,'dusk':.7,'night':.25,'next':1}[M]
R=random.Random(7)
if M in('morn','next'): tempo(-3.2,-4.2,math.pi,'#e9e6de' if M=='morn' else '#2d5d8a',load=.6 if M=='morn' else .3)
if M=='deliv': tempo(6.5,-5.6,math.pi,'#e9e6de',1.0)
if M in('morn','next'): person(-2.6,-2.4,-math.pi/2,11,.3,.8,carry=True); person(-1.0,-1.5,math.pi,12,0,0)
if M in('late','dusk'): person(-3.0,-1.2,-math.pi/2+.4,21,0,0,phone=True)
if M=='night': person(1.2,-1.0,-math.pi/2,31,0,0,phone=True)
if M in('deliv',): person(-2.2,-1.4,-math.pi/2-.3,12,0,0)
walkers=[(-14,-1.6,0),(-8.5,-.9,math.pi),(3,-1.7,0),(7.5,-1.1,math.pi),(16,-1.4,math.pi),(19.5,-.7,0),(-18,-1.3,math.pi),(12,-2.5,0)]
CLIP=A.get('clip')=='1'
for i,(x,y,rz) in enumerate(walkers):
    if R.random()<busy and not CLIP: person(x,y,rz,100+i,R.random(),1,sari=(i%3==1))
person(9.9,-2.5,math.pi/2+.4,61,0,0); person(8.7,-2.6,math.pi/2-.3,62,0,0,sari=True)
if busy>.4 and not CLIP: auto(5,-5.2,0)
if busy>.6 and not CLIP: auto(-19,-6.4,math.pi)

print('built',time.time()-t0,flush=True)
# ---- light: the time of day for each moment
SK={'morn':dict(el=13,rot=-118,st=1.2),'deliv':dict(el=21,rot=-112,st=1.2),'noon':dict(el=48,rot=-100,st=1.0),'late':dict(el=7,rot=-128,st=1.15),'dusk':dict(el=1.0,rot=-130,st=.9),'night':dict(el=-6,rot=-130,st=.5),'next':dict(el=11,rot=-120,st=1.2)}[M]
sky(**SK)
cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); COL.objects.link(co); S.camera=co; co.location=(13.5,-19.5,1.68); co.rotation_euler=(math.pi/2,0,math.radians(27)); cam.lens=21; cam.shift_y=.20
if A.get('cam','b')=='b': co.location=(float(A.get('cx',-13)),float(A.get('cy',-17.5)),1.68); co.rotation_euler=(math.pi/2,0,math.radians(float(A.get('yaw',-24)))); cam.lens=float(A.get('lens',22)); cam.shift_y=.2; cam.shift_x=float(A.get('sx',0))
if A.get('cam')=='near': co.location=(6,-11.5,1.6); co.rotation_euler=(math.pi/2+.03,0,math.radians(32)); cam.lens=24; cam.shift_y=.12
S.render.engine='CYCLES'; c=S.cycles; c.samples=int(A.get('spp',32)); c.use_adaptive_sampling=True; c.adaptive_threshold=.03; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.max_bounces=6; c.diffuse_bounces=3; c.glossy_bounces=3; c.transparent_max_bounces=12; c.sample_clamp_indirect=6; c.use_light_tree=True; c.caustics_reflective=False
W=int(A.get('w',960)); S.render.resolution_x=W; S.render.resolution_y=int(W*int(A.get('ah',9))/int(A.get('aw',16)))
S.render.image_settings.file_format='JPEG'; S.render.image_settings.quality=90; S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - Medium High Contrast'; S.view_settings.exposure=float(A.get('ev',{'night':1.2,'dusk':.6}.get(M,0)))
S.render.filepath='/home/claude/film/o/'+A.get('out',M)+'.jpg'
if A.get('render','1')=='1': bpy.ops.render.render(write_still=True); print('done',time.time()-t0)
