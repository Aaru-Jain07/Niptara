# The living street, Vachan's way: the morning still as the base, then each frame only the boxes around
# moving Rocketbox people (walking with Rocketbox movement) and vehicles are path traced again.
import sys; sys.argv=['x','m=morn','clip=1','render=0','w=960','spp=32']
exec(open('/home/claude/film/scene2.py').read())
from bpy_extras.object_utils import world_to_camera_view as w2c
import json
W=S.render.resolution_x; H=S.render.resolution_y; FPS=24; NF=132; OUT='/home/claude/film/clip2/'; os.makedirs(OUT,exist_ok=True); S.render.fps=FPS
r=S.render; r.use_persistent_data=True; S.render.use_motion_blur=True; S.render.motion_blur_shutter=.5
WK=[('m17',-17,-1.5,1,1.05,.1),('f10',-6,-.95,-1,1.0,.6),('m10',2.5,-1.75,1,1.08,.35),('f11',10,-1.05,-1,1.0,.8),('wood',16.5,-1.3,-1,1.05,.2),('m04',-22,-1.25,1,1.1,.5),('f07',-11,-2.55,1,1.0,.7),('m07',21,-.9,-1,1.02,.4)]
VH=[('auto',-26,-5.4,1,5.0,''),('car',30,-9.8,-1,6.5,'#c8c8c2'),('auto',40,-9.4,-1,5.5,''),('car',-44,-6.0,1,6.0,'#2b2d30')]
MV=[]
def keyline(o,x0,y,d,v):
    for f in(1,NF+1):
        o.location.x=x0+d*v*(f-1)/FPS; o.location.y=y; o.keyframe_insert('location',frame=f)
    for c in fcs(o.animation_data.action):
        for k in c.keyframe_points: k.interpolation='LINEAR'
for nm,x0,y,d,v,ph in WK:
    e=human(nm,'walk',x0,y,math.pi/2 if d>0 else -math.pi/2,ph,.17); keyline(e,x0,y,d,v); MV.append((e,.7,1.9))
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
if not os.path.exists(OUT+'base.jpg'):
    hide(True); S.frame_set(1); r.filepath=OUT+'base.jpg'; bpy.ops.render.render(write_still=True); hide(False); print('base',time.time()-t0,flush=True)
c.samples=12; c.adaptive_threshold=.06; S.render.image_settings.file_format='PNG'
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
    json.dump(M2,open(OUT+'f%03d.json'%f,'w')); print('frame',f,len(M2),round(time.time()-t0),flush=True)
