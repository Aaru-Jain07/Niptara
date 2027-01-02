# New places for the Niptara film: the buyer's plant gate, the buyer's office tower, the CA's building,
# the highway godowns at dusk and the facilitation council at night. Built from set.py's parts.
def wallrun(m,x0,x1,y,h,t=.25):
    box(m,(x0+x1)/2,y,0,x1-x0,t,h)
def shed(x0,x1,y0,y1,h,clad,roofm,seed=1,lit=0):
    cx=(x0+x1)/2; w=x1-x0; d=y1-y0
    for yy in(y0,y1): box(clad,cx,yy,0,w,.2,h)
    for xx in(x0,x1): box(clad,xx,(y0+y1)/2,0,.2,d,h)
    rise=2.2
    for s in(-1,1):                                           # pitched roof sheets
        quad(roofm,(x0-.4,y0-.6,h),(x1+.4,y0-.6,h),(x1+.4,(y0+y1)/2,h+rise),(x0-.4,(y0+y1)/2,h+rise)) if s<0 else quad(roofm,(x0-.4,(y0+y1)/2,h+rise),(x1+.4,(y0+y1)/2,h+rise),(x1+.4,y1+.6,h),(x0-.4,y1+.6,h))
    box(flat('gutter','#8a8f92',.4,.6),cx,y0-.6,h-.15,w+.8,.18,.18)
    for k in range(int(w/6)+1): box(flat('col','#2e4a6b',.5,.3),x0+k*w/int(w/6),y0-.12,0,.3,.1,h)      # steel columns on the face
def clad_mat(n,c): return surf(n,'metal/painted_metal_shutter',1.4,c,metal=.25,age=.25,bev=0,bump=.5)
def people_walk(spec):
    for nm,x,y,d,ph in spec: human(nm,'walk' if (hash((nm,x))%3) else 'walk2',x,y,math.pi/2 if d>0 else -math.pi/2,ph,.17)
# ---------------------------------------------------------------- the buyer's plant gate, Chakan
def gate():
    GR[0]='gate'; wallm=surf('cwall','concrete/clay_plaster',2.2,'#cfc6b2',age=.9,peel=.4,bev=.01); band=flat('band','#2d5d8a',.6)
    for a,b in((-42,-6.2),(.2,40)):
        wallrun(wallm,a,b,.15,2.4); box(band,(a+b)/2,.02,2.2,b-a,.02,.12); box(slab,(a+b)/2,.15,2.4,b-a+.1,.4,.1)
        for x in range(int(a)+2,int(b),4): box(wallm,x,.15,0,.45,.45,2.6)
    for x in(-6.6,.6): box(wallm,x,.15,0,.9,.9,4.6); box(slab,x,.15,4.6,1.1,1.1,.15)
    box(flat('arch','#2d5d8a',.5,.3),-3,.15,4.5,8,.5,.35); sign('orion',-3,4.9,7.6,1.35,-.1,.25,0)
    gr=flat('grill','#1f3550',.45,.6)
    for i in range(40): tube(gr,[(1.1+i*.15,.3,.1),(1.1+i*.15,.3,2.1)],.012,5)
    for z in(.15,1.05,2.05): box(gr,4.1,.3,z,6,.05,.06)
    # security cabin inside the gate
    cab=surf('cabw','concrete/clay_plaster',2,'#d8d2c2',age=.5,bev=.01); box(cab,-8.6,2.2,0,2.6,2.2,2.6); box(slab,-8.6,2.2,2.6,3.0,2.6,.12)
    quad(glass,(-9.7,1.08,1.0),(-7.5,1.08,1.0),(-7.5,1.08,2.1),(-9.7,1.08,2.1)); room(-8.6,1.0,2.0,1.1,1.6,TUBE,4); sign('security',-8.6,2.75,2.6,.7,1.0,.15,0)
    box(flat('boom','#c1272d',.4),-3.0,-.4,1.0,5.6,.08,.08,0,0,0); box(flat('boomp','#e9e6de',.5),-6.2,-.4,0,.3,.3,1.1)
    # the plant: a long shed with the company name, a loading bay, a smaller office block
    clad=clad_mat('clad','#aebdc6'); roofm=surf('roof','metal/painted_metal_shutter',2.2,'#9aa5ab',metal=.35,age=.4,bev=0)
    shed(-30,22,14,48,10.5,clad,roofm); sign('orion',7,7.4,13,2.35,13.7,.1,0)
    for k in range(3): x=-22+k*9; box(flat('bay','#121416',.6),x,13.85,.3,5,.1,5.2); box(flat('bayin','#3a3d3f',.9),x,18,0,5,.1,5.6); box(flat('shutup','#9aa5ab',.4,.5),x,13.8,5.0,5.3,.35,.5)
    box(flat('dock','#6f6a62',.8),-13,11.8,0,30,4.2,1.1)
    for k in range(6): box(flat('dockb','#1b1b1b',.6),-26+k*5.2,9.6,.3,.5,.2,.6)
    ofc=surf('ofc','concrete/beige_wall_001',2.6,'#e9e3d6',age=.2,bev=.01); box(ofc,14,6,0,12,6,7.5)
    for f in range(2):
        for k in range(5): x=9.2+k*2.4; quad(glass,(x-.9,2.98,1+f*3.4),(x+.9,2.98,1+f*3.4),(x+.9,2.98,2.8+f*3.4),(x-.9,2.98,2.8+f*3.4)); room(x,1+f*3.4,1.8,1.8,1.5,TUBE if (k+f)%2 else None,60+k+f*7)
    path_=P_['path']; box(road,-3,6,.01,6.5,12,.05); box(road,-3,10.5,.01,34,3,.05)
    for x in(-15,-10,8,12,17,22): plant(x,-.7,.17,2.4,random.Random(x))
    for x in(-26,-19,13.5,21): lamp_post(x,-2.55)
# ---------------------------------------------------------------- the buyer's head office, Pune
def office():
    GR[0]='office'; gran=surf('gran','stone/granite_tile',1.4,'#5b5650',rough=.55,bev=.008); al=flat('alu','#5a6068',.35,.8); spd=flat('spd','#2c3036',.35,.5)
    gl=flat('tglass','#50626b',.06,.85,var=.1); X0_,X1_,Y0=-19,13,6.0; W_=X1_-X0_; NFl=11; FH_=3.7; B0=6.5
    box(gran,(X0_+X1_)/2,Y0-.3,0,W_+1,1.0,B0)                                  # podium
    quad(gl,(X0_+2,Y0-.82,.3),(X1_-2,Y0-.82,.3),(X1_-2,Y0-.82,5.6),(X0_+2,Y0-.82,5.6)); room(-3,.2,W_-5,5,4,TUBE,9)
    for k in range(17): box(al,X0_+2+k*(W_-4)/16,Y0-.84,.3,.08,.08,5.3)
    box(al,-3,Y0-5,5.2,11,8.2,.35); [tube(al,[(-3+s*5,Y0-8.6,0),(-3+s*5,Y0-8.6,5.2)],.12,12) for s in(-1,1)]; sign('orionhq',-3,5.58,8,1.9,Y0-9.05,.2,0)
    for f in range(NFl):                                                       # curtain wall with spandrels
        z=B0+f*FH_; quad(gl,(X0_,Y0,z+.9),(X1_,Y0,z+.9),(X1_,Y0,z+FH_),(X0_,Y0,z+FH_)); box(spd,(X0_+X1_)/2,Y0-.02,z,W_,.12,.9)
        q=random.Random(f*7)
        for k in range(0,int(W_/1.6)):
            x=X0_+k*1.6; box(al,x,Y0-.08,z,.07,.14,FH_)
            if q.random()<.55: box(glow('ofl','#eef2ff',14),x+.8,Y0+2.5,z+FH_-.2,1.2,.3,.03)
        box(flat('fl','#b9b6ad',.9),(X0_+X1_)/2,Y0+5,z+FH_-.05,W_,10,.05); box(flat('inw','#8d8f8c',.9),(X0_+X1_)/2,Y0+6,z,W_,.1,FH_)
    zt=B0+NFl*FH_; box(spd,(X0_+X1_)/2,Y0+10,zt,W_+.3,20,1.2); box(spd,X0_+6,Y0+8,zt+1.2,8,6,3)
    for s in(X0_,X1_): box(gran,s,Y0+10,0,.6,20,zt+1.2)
    box(gran,(X0_+X1_)/2,Y0+20,0,W_,.4,zt)
    # forecourt: paving, planters, flags
    box(P_['path'],-3,1.5,.17,40,9,.02)
    for x in(-16,-11,6,10.5): box(gran,x,-1.2,.17,3,1.0,.55); [plant(x+o,-1.2,.72,2.2,random.Random(int(x*9+o))) for o in(-1,0,1)]
    for k in range(3): x=8+k*1.6; tube(steel,[(x,-1.9,.17),(x,-1.9,9)],.05,10)
    for x in(-22,-14,8,16): lamp_post(x,-2.55)
# ---------------------------------------------------------------- the CA's building, Thane
def cabuild():
    GR[0]='ca'; m=surf('caw','concrete/clay_plaster',2.3,'#c9d3cf',age=.8,peel=.4,floor=(FH,BASE),bump=.4); m2=surf('caw2','concrete/clay_plaster',2.2,'#d9c6a2',age=1,peel=.8,floor=(FH,BASE)); m3=surf('caw3','concrete/clay_plaster',2.4,'#b7a6b5',age=1,peel=.7,floor=(FH,BASE))
    q=random.Random(21); facade(m,-3,5,4.0,5,31,.55,every=3)
    for i,(k,sg) in enumerate([('med','medical'),('shut',None),('ENT',None),('kirana','xerox'),('tailor','bank')]):
        x=-3-10+4.0*(i+.5)
        if k=='ENT':
            box(m,x-1.55,.1,0,.9,.4,3.4); box(m,x+1.55,.1,0,.9,.4,3.4); box(m,x,.1,2.75,2.3,.4,.7); d=flat('lob2','#8b8f7e',.8); box(d,x,5,0,3,.05,3); box(path,x,2.5,.02,2.4,5,.15)
            for j in range(6): box(slab,x+.35,3.3+j*.27,.14+j*.16,1.5,.29,.16)
        else: shop(x,3.35,k,q); box(m,x-1.85,.1,0,.32,.4,3.4); box(m,x+1.85,.1,0,.32,.4,3.4)
        if sg: sign(sg,x,2.78,3.3,.70,-.42,.35)
    box(slab,-3,-.05,3.38,20.1,.35,.14); sign('ca',-3,3.75,9.5,1.7,-.5,.25,0)
    facade(m2,-20.5,4,3.9,4,32,.6,every=2); facade(m3,13.6,4,3.8,6,33,.5,every=3)
    for i in range(4): x=-20.5-7.8+3.9*(i+.5); shop(x,3.2,['shut2','kirana','shut','tailor'][i],q); box(m2,x-1.8,.1,0,.3,.4,3.4)
    for i in range(4): x=13.6-7.6+3.8*(i+.5); shop(x,3.1,['shut','med','shut2','shut'][i],q); box(m3,x-1.75,.1,0,.3,.4,3.4)
    sign('chai',-20.5+1.95,2.8,2.6,.56,-.42,.2)
# ---------------------------------------------------------------- godowns on the Bhiwandi bypass, dusk
def godowns():
    GR[0]='gd'; c1=clad_mat('gd1','#b9b3a4'); c2=clad_mat('gd2','#9fb0b5'); roofm=surf('roof2','metal/painted_metal_shutter',2.2,'#8a8d88',metal=.35,age=.6,bev=0)
    q=random.Random(5)
    for x0,x1,cl,sg in((-44,-14,c1,'godown2'),(-13,19,c2,'godown'),(20,48,c1,None)):
        shed(x0,x1,.6,26,8.5,cl,roofm); box(cl,(x0+x1)/2,.5,0,x1-x0,.1,8.5)
        n=int((x1-x0)/4.6)
        for k in range(n):
            x=x0+2.3+k*(x1-x0-1)/n; st=q.random()
            if st<.35: box(flat('gdin','#1c1b19',.9),x,.62,.0,3.6,.1,4.2); box(glow('gdl','#ffd9a0',25),x,3,4.0,1.2,.2,.05); box(flat('shutupg','#7b817f',.4,.5),x,.3,4.2,3.8,.5,.55)
            else: box(P_['shut'] if st<.7 else P_['shut2'],x,.45,0,3.6,.08,4.2)
            tube(steel,[(x+2.1,.2,0),(x+2.1,.2,8.4)],.06,8)
        if sg: sign(sg,(x0+x1)/2,5.1,10,2.0,.3,.55,0)
    for x in(-30,-12,6,24): lamp_post(x,-2.55)
    box(flat('div','#d9d5c9',.7),0,-14.6,0,140,.5,.55)
    for i in range(70): box(flat('divy' if i%2 else 'divb','#e8c22d' if i%2 else '#1d1d1d',.6),-70+i*2,-14.34,.05,2,.02,.4)
# ---------------------------------------------------------------- the facilitation council office, night
def council():
    GR[0]='cn'; st=surf('cst','concrete/beige_wall_001',2.4,'#e6dcc6',age=.5,bev=.01); st2=surf('cst2','stone/granite_tile',1.2,'#a09582',rough=.7,bev=.01)
    X0_,X1_=-20,14; cx=(X0_+X1_)/2; Y0=7.0; H3=3.8
    for f in range(3):
        z=.9+f*H3; holes=[]
        for k in range(12):
            x=X0_+1.5+k*(X1_-X0_-3)/11
            if abs(x-cx)<4.2 and f==0: continue
            holes.append((x,z+.8,1.3,1.9)); L=[None,None,TUBE,None,DIM,None,None][(k*3+f*5)%7]
            room(x,z+Y0-.0+.0-Y0+.8,1.3,1.9,2.6,L,200+k+f*20) if 0 else None
        wall_with_holes(st,X0_,X1_,z,z+H3,holes,Y0,.35)
        for (x,zz,w,h) in holes:
            quad(glass,(x-w/2,Y0+.2,zz),(x+w/2,Y0+.2,zz),(x+w/2,Y0+.2,zz+h),(x-w/2,Y0+.2,zz+h)); box(wood,x,Y0+.18,zz+h*.62,w,.06,.06); box(slab,x,Y0-.1,zz-.08,w+.3,.3,.08); box(slab,x,Y0-.15,zz+h+.05,w+.4,.35,.1)
            L=[None,None,TUBE,None,DIM,None,TUBE,None][int(x*3+zz)%8]
            if L: box(glow('cnl'+L[0],L[0],L[1]*.6),x,Y0+2.2,zz+h-.1,1.0,.2,.04); box(flat('cnr','#d8d1bd',.9),x,Y0+2.6,zz-.2,1.6,.05,h+.4)
            else: box(flat('cnd','#25231f',.9),x,Y0+1.2,zz-.2,1.6,.05,h+.4)
        box(st2,cx,Y0-.15,z+H3-.3,X1_-X0_+.4,.5,.3)
    box(st2,cx,Y0,0,X1_-X0_+.6,.6,.9); box(st,cx,Y0+9,.9,X1_-X0_,18,11.4)
    box(st,cx,Y0-.2,12.3,X1_-X0_+.8,.6,1.2); box(st2,cx,Y0-.25,13.5,X1_-X0_+1,.7,.2)
    # portico with columns and a pediment band, steps
    for k in range(6): x=cx-5+k*2; lathe(st,[(0,0),(.42,0),(.42,.3),(.33,.35),(.30,4.2),(.40,4.3),(.42,4.6),(0,4.6)],x,Y0-3.3,.9,22)
    box(st,cx,Y0-1.8,5.5,12.6,3.6,1.1); box(st2,cx,Y0-3.6,6.6,12.8,.3,.25); sign('council',cx,5.55,11.2,1.0,Y0-3.66,.55,0)
    for j in range(5): box(st2,cx,Y0-3.9-j*.42,.0+j*.0,12.6-j*.0+j*.6,.45,.9-j*.18)
    box(glow('door','#ffd9a0',40),cx,Y0-.1,.9,2.2,.05,3.0); box(wood,cx,Y0-.15,.9,2.4,.05,3.2) if 0 else None
    for s in(-1,1): box(glow('lampc','#ffe2b0',120),cx+s*6.6,Y0-3.4,4.4,.25,.25,.5)
    # compound: low wall with railing, gate posts, a flag pole, a guard booth
    for a,b in((-40,cx-4),(cx+4,40)):
        box(st2,(a+b)/2,.2,0,b-a,.35,.9)
        for x in range(int(a),int(b),1): tube(iron,[(x+.5,.2,.9),(x+.5,.2,1.9)],.015,5)
        box(iron,(a+b)/2,.2,1.85,b-a,.05,.05)
    for x in(cx-4.2,cx+4.2): box(st,x,.2,0,.8,.8,2.6); lathe(glow('gpl','#ffe2b0',60),[(0,0),(.18,0),(.2,.2),(.12,.32),(0,.33)],x,.2,2.6,14)
    tube(steel,[(cx+9,3,0),(cx+9,3,12)],.06,10)
    box(P_['path'],cx,3.0,.17,8.4,6.4,.02)
    for x in(-24,-10,10,24): lamp_post(x,-2.55)
    for x in(-14,-8,7,13): tree(x,3.6,7.5,2.6,int(x*3)+40,700)

def backtrees(y=60):
    GR[0]='bt'; q=random.Random(y)
    for i in range(26): tree(-60+i*5+q.uniform(-2,2),y+q.uniform(0,25),q.uniform(8,13),q.uniform(3,4.5),300+i,500)
    hill=surf('hill','concrete/clay_plaster',8,'#6f7a5c',bev=0); 
    from mathutils import noise as nz
    nx=80; V=[]; F=[]
    for i in range(nx+1):
        x=-220+440*i/nx; h=18+14*nz.noise(Vector((i*.08,3,1)))+8*nz.noise(Vector((i*.3,1,2))); V+=[Vector((x,260,-1)),Vector((x,260,h))]
    for i in range(nx): F.append((2*i,2*i+2,2*i+3,2*i+1))
    add(hill,V,F); box(surf('gnd2','concrete/clay_plaster',6,'#7a6e58',bev=0),0,140,-.4,500,250,.3)

def flood(x,y,z,tx,ty,tz,w=800,c=(1,.78,.52),size=1.5):
    L=bpy.data.lights.new('fl','AREA'); L.energy=w; L.color=c; L.size=size; o=bpy.data.objects.new('fl',L); COL.objects.link(o); o.location=(x,y,z)
    d=Vector((tx-x,ty-y,tz-z)); o.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
