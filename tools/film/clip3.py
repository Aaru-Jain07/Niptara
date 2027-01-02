# A living loop for any moment: base still without movers, then per frame only the boxes around moving
# Rocketbox walkers and traffic are path traced again (motion blur on).
import sys; M_=[a for a in sys.argv if a.startswith('m=')][0]; W_ARG=[a for a in sys.argv if a.startswith('w=')] or ['w=1280']
sys.argv=['x',M_,'clip=1','render=0',W_ARG[0],'spp=32']
exec(open('/home/claude/film/scene2.py').read())
from bpy_extras.object_utils import world_to_camera_view as w2c
import json
W=S.render.resolution_x; H=S.render.resolution_y; FPS=24; NF=60; OUT='/home/claude/film/clip3/'+M+'/'; os.makedirs(OUT,exist_ok=True); S.render.fps=FPS
r=S.render; r.use_persistent_data=True; S.render.use_motion_blur=True; S.render.motion_blur_shutter=.5
ppl=['m17','f10','m10','f11','wood','m04','f07','m07','m15','f06','m12','bm02']
R2=random.Random(hash(M)%999)
nW={'night':4,'dusk':7,'noon':7}.get(M,8)
WK=[]
for i in range(nW):
    d=1 if i%2==0 else -1; WK.append((ppl[(i+len(M))%len(ppl)],-24+i*6.3+R2.uniform(-2,2),R2.choice([-1.0,-1.35,-1.7,-2.2,-.8]),d,R2.uniform(.98,1.12),R2.random()))
busy={'night':2,'dusk':7,'noon':5}.get(M,4)
VH=[]
kinds=['auto','car','auto','car','car','auto','car','auto']
cols=['#c8c8c2','#2b2d30','#8a8d91','#f0efe9','#5a1d1d','#3a4a5e']
for i in range(busy):
    d=1 if i%2==0 else -1; y=R2.choice([-5.4,-6.2]) if d>0 else R2.choice([-9.4,-10.2])
    VH.append((kinds[i],(-30+i*11 if d>0 else 30-i*9)+R2.uniform(-3,3),y,d,R2.uniform(5,8),cols[i%len(cols)]))
MV=[]
def keyline(o,x0,y,d,v):
    for f in(1,NF+1):
        o.location.x=x0+d*v*(f-1)/FPS; o.location.y=y; o.keyframe_insert('location',frame=f)
    for c in fcs(o.animation_data.action):
        for k in c.keyframe_points: k.interpolation='LINEAR'
for nm,x0,y,d,v,ph in WK:
    e=human(nm,'walk' if R2.random()<.6 else 'walk2',x0,y,math.pi/2 if d>0 else -math.pi/2,ph,.17); keyline(e,x0,y,d,v); MV.append((e,.7,1.9))
for k,x0,y,d,v,col in VH:
    o=auto(x0,y,0 if d>0 else math.pi) if k=='auto' else car(x0,y,0 if d>0 else math.pi,col); keyline(o,x0,y,d,v); MV.append((o,2.4,1.9))
def hide(flag):
    for o,_,_ in MV:
        for c in [o]+list(o.children_recursive): c.hide_render=flag
def box_of(o,R,h):
    P=o.matrix_world.translation; Q=[w2c(S,co,Vector((P.x+sx*R,P.y+sy*R,P.z+z))) for sx in(-1,1) for sy in(-1,1) for z in(-.3,h)]
    if min(q.z for q in Q)<.5: return None
    x0=min(q.x for q in Q)*W; x1=max(q.x for q in Q)*W; y0=(1-max(q.y for q in Q))*H; y1=(1-min(q.y for q in Q))*H
    if x1<0 or x0>W: return None
    return [max(0,int(x0)-8),max(0,int(y0)-8),min(W,int(x1)+8),min(H,int(y1)+8)]
if not os.path.exists(OUT+'base.png'):
    hide(True); S.frame_set(1); S.render.image_settings.file_format='PNG'; r.filepath=OUT+'base.png'; bpy.ops.render.render(write_still=True); hide(False); print('base',time.time()-t0,flush=True)
c.samples=10; c.adaptive_threshold=.06; S.render.image_settings.file_format='PNG'
for f in range(NF):
    if os.path.exists(OUT+'f%03d.json'%f): continue
    S.frame_set(f+1); B=[b for b in (box_of(o,R,h) for o,R,h in MV) if b]
    M2=[]
    for b in sorted(B):
        if M2 and b[0]<=M2[-1][2] and not(b[3]<M2[-1][1] or b[1]>M2[-1][3]): a=M2[-1]; M2[-1]=[min(a[0],b[0]),min(a[1],b[1]),max(a[2],b[2]),max(a[3],b[3])]
        else: M2.append(b)
    for i,b in enumerate(M2):
        r.use_border=True; r.use_crop_to_border=True; r.border_min_x,r.border_max_x=b[0]/W,b[2]/W; r.border_min_y,r.border_max_y=1-b[3]/H,1-b[1]/H
        r.filepath=OUT+'f%03d_%d.png'%(f,i); bpy.ops.render.render(write_still=True)
    r.use_border=False
    json.dump(M2,open(OUT+'f%03d.json'%f,'w')); print('frame',f,len(M2),round(time.time()-t0),flush=True)
