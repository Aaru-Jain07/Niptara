# The living street: the morning still as a base, then only the boxes around moving people and vehicles rendered per frame.
import sys; sys.argv=['x','m=morn','clip=1','render=0','w='+sys.argv[-1] if sys.argv[-1].isdigit() else 'w=960','spp=32']
exec(open('/home/claude/film/scene.py').read())
from bpy_extras.object_utils import world_to_camera_view as w2c
import json
W=S.render.resolution_x; H=S.render.resolution_y; FPS=24; NF=int(A.get('nf',150)); OUT='/home/claude/film/clip/'; os.makedirs(OUT,exist_ok=True)
r=S.render; r.use_persistent_data=True
if not os.path.exists(OUT+'base.jpg'):
    r.filepath=OUT+'base.jpg'; bpy.ops.render.render(write_still=True); print('base',time.time()-t0,flush=True)
# movers: walkers (x0,y,dir,speed,seed,sari), vehicles (kind,x0,y,dir,speed,colour)
WK=[(-16,-1.6,1,1.25,100,0),(-6,-0.9,-1,1.15,101,1),(2,-1.7,1,1.3,102,0),(9,-1.1,-1,1.2,103,0),(14,-0.7,1,1.1,105,1),(20,-1.4,-1,1.3,104,0),(-11,-2.5,1,1.2,107,0)]
VH=[('auto',-22,-5.2,1,4.5,''),('auto',30,-6.6,-1,5.0,'')]
live=[]
def clear():
    for o in live:
        for c in [o]+list(o.children_recursive):
            bpy.data.objects.remove(c,do_unlink=True)
    live.clear()
def pts_box(P):
    Q=[w2c(S,co,Vector(p)) for p in P]
    if min(q.z for q in Q)<.5: return None
    x0=min(q.x for q in Q)*W; x1=max(q.x for q in Q)*W; y0=(1-max(q.y for q in Q))*H; y1=(1-min(q.y for q in Q))*H
    if x1<0 or x0>W: return None
    return [max(0,int(x0)-6),max(0,int(y0)-6),min(W,int(x1)+6),min(H,int(y1)+6)]
c.samples=int(A.get('cspp',14)); c.adaptive_threshold=.06
for f in range(NF):
    t=f/FPS; clear(); boxes=[]
    for (x0,y,d,v,sd,sa) in WK:
        x=x0+d*v*t; have=set(LIFE.objects); person(x,y,0 if d>0 else math.pi,sd,(t*v/1.35)%1,1,sari=bool(sa))
        e=bpy.data.objects.new('p',None); LIFE.objects.link(e); [setattr(o,'parent',e) for o in LIFE.objects if o not in have and o is not e]; live.append(e)
        b=pts_box([(x-.6,y-.6,0),(x+.6,y+.6,0),(x-.6,y-.6,1.9),(x+.6,y+.6,1.9),(x-1.2,y,0)])
        if b: boxes.append(b)
    for (k,x0,y,d,v,col) in VH:
        x=x0+d*v*t; rz=0 if d>0 else math.pi
        o=auto(x,y,rz) if k=='auto' else car(x,y,rz,col) if k=='car' else bike(x,y,rz,col,True,71,(t*2)%1); live.append(o)
        L=2.3 if k!='bike' else 1.0
        b=pts_box([(x-L,y-1,0),(x+L,y+1,0),(x-L,y-1,1.9),(x+L,y+1,1.9),(x-L-1,y+1.2,0)])
        if b: boxes.append(b)
    # merge overlapping boxes
    M2=[]
    for b in sorted(boxes):
        if M2 and b[0]<=M2[-1][2] and not(b[3]<M2[-1][1] or b[1]>M2[-1][3]): a=M2[-1]; M2[-1]=[min(a[0],b[0]),min(a[1],b[1]),max(a[2],b[2]),max(a[3],b[3])]
        else: M2.append(b)
    meta=[]
    for i,b in enumerate(M2):
        r.use_border=True; r.use_crop_to_border=True; r.border_min_x,r.border_max_x=b[0]/W,b[2]/W; r.border_min_y,r.border_max_y=1-b[3]/H,1-b[1]/H
        r.filepath=OUT+'f%03d_%d.png'%(f,i); S.render.image_settings.file_format='PNG'; bpy.ops.render.render(write_still=True); meta.append(b)
    json.dump(meta,open(OUT+'f%03d.json'%f,'w')); print('frame',f,len(M2),round(time.time()-t0),flush=True)
