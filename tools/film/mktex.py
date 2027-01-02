# Procedural stand-ins for the scanned surfaces Vachan's set used (Poly Haven is not reachable from this machine).
# Each texture is a 2k diffuse + roughness pair built from many octaves of value noise, cracks, stains and pattern.
import numpy as np, os
from PIL import Image, ImageFilter
N=2048; R=np.random.default_rng(7); OUT='/home/claude/scan/'
def vnoise(f,seed):
    r=np.random.default_rng(seed); g=r.random((f+1,f+1)).astype(np.float32); g[-1]=g[0]; g[:,-1]=g[:,0]
    im=Image.fromarray((g*255).astype(np.uint8)).resize((N,N),Image.BICUBIC); return np.asarray(im,np.float32)/255
def fbm(base,oct,seed,gain=.55):
    a=1;s=0;t=0;f=base
    for o in range(oct): s+=a*vnoise(int(f),seed+o); t+=a; a*=gain; f*=2
    return s/t
def tileable(x): return x
def blur(x,r): return np.asarray(Image.fromarray((np.clip(x,0,1)*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r)),np.float32)/255
def cracks(seed,n=60,w=2):
    im=Image.new('L',(N,N),0); from PIL import ImageDraw; d=ImageDraw.Draw(im); r=np.random.default_rng(seed)
    for _ in range(n):
        x,y=r.random(2)*N; a=r.random()*6.28; L=r.integers(40,400)
        pts=[(x,y)]
        for k in range(int(L/12)): a+=r.normal(0,.5); x+=12*np.cos(a); y+=12*np.sin(a); pts.append((x,y))
        d.line(pts,fill=255,width=w)
    return np.asarray(im.filter(ImageFilter.GaussianBlur(.8)),np.float32)/255
def save(path,diff,rough):
    nm=path.split('/')[1]; d=OUT+path+'/2k/'; os.makedirs(d,exist_ok=True)
    Image.fromarray((np.clip(diff,0,1)*255).astype(np.uint8)).save(d+nm+'_diff_2k.jpg',quality=90)
    Image.fromarray((np.clip(rough,0,1)*255).astype(np.uint8)).save(d+nm+'_rough_2k.jpg',quality=90)
def rgb(g,tint): return np.stack([g*tint[0],g*tint[1],g*tint[2]],-1)
# concrete slab wall: fine pores, formwork seams, rain streaks
f=fbm(4,8,1); p=fbm(64,3,2); streak=blur(np.repeat(vnoise(300,3)[:1],N,0)*1.0,0)*0+fbm(3,5,4)[:, :]*0
pores=(p<.32)*.25; seams=np.zeros((N,N),np.float32); seams[::512,:]=1; seams[:,::1024]=1; seams=blur(seams,1.5)
rain=blur(np.tile(vnoise(120,5)[:1,:],(N,1)),3)*fbm(2,4,6)
g=.33+.22*(f-.5)-pores*.5-seams*.12-.18*(rain-.4).clip(0)+.05*(p-.5)
save('concrete/concrete_slab_wall',rgb(g,(1,.98,.95)),.75+.2*(f-.5)+pores)
# clay plaster: soft trowel marks, hairline cracks
t=fbm(6,7,11); c=cracks(12,90,2); m=fbm(1.5,4,13)
g=.38+.2*(t-.5)-.25*c+.1*(m-.5)
save('concrete/clay_plaster',rgb(g,(1,.97,.92)),.85+.1*(t-.5))
save('concrete/beige_wall_001',rgb(.4+.15*(fbm(8,6,14)-.5),(1,.96,.9)),np.full((N,N),.8,np.float32))
# worn concrete floor: aggregate, patches, tyre marks, oil stains
a=fbm(90,3,21); b=fbm(3,6,22); oil=(fbm(2,5,23)>.62)*.18; tyre=blur(((np.arange(N)[:,None]%700<60)*1.0).repeat(N,1).astype(np.float32),18)*.08
g=.34+.18*(b-.5)+.12*(a-.5)-oil-tyre-.2*cracks(24,40,3)
save('concrete/concrete_floor_worn_001',rgb(g,(1,.99,.97)),.7+.2*(b-.5)-oil*1.5)
# floor tiles: 30cm tiles with grout and chips
y,x=np.mgrid[0:N,0:N]; S=N//6; gr=((x%S<6)|(y%S<6)).astype(np.float32); gr=blur(gr,1)
tv=np.asarray(Image.fromarray((R.random((6,6))*255).astype(np.uint8)).resize((N,N),Image.NEAREST),np.float32)/255
g=.42+.08*(tv-.5)+.1*(fbm(16,5,31)-.5)-.28*gr
save('stone/floor_tiles_06',rgb(g,(1,.97,.93)),.55+.35*gr)
save('stone/granite_tile',rgb(.35+.25*(fbm(200,2,32)-.5)-.25*gr,(1,1,1)),.35+.4*gr)
# dark wood: grain along x, boards
gy=fbm(2,6,41); grain=np.sin((y*0+x)*.0+ (y/6.0+gy*40))*.5+.5; boards=blur(((y%340)<5).astype(np.float32),1)
g=.36+.12*(grain-.5)+.1*(fbm(30,4,42)-.5)-.3*boards
save('wood/dark_wood',rgb(g,(1,.9,.8)),.6+.2*(grain-.5)+.3*boards)
# shutters: horizontal corrugation, paint wear, rust
cor=(np.sin(y/N*2*np.pi*48)*.5+.5); wear=fbm(5,7,51); rust=((fbm(4,7,52)>.58)*1.0)
for nm,base,rs in(('metal/worn_shutter',.42,.35),('metal/painted_metal_shutter',.5,.15),('metal/rusty_metal_shutter',.32,.9)):
    g=base+.15*(cor-.5)+.1*(wear-.5); col=rgb(g,(1,1,1)); rr=rust*rs
    col=col*(1-rr[...,None])+rgb(.3+.2*(fbm(40,3,53)-.5),(.62,.36,.2))*rr[...,None]
    save(nm,col,.45+.3*rr+.1*(wear-.5))
print('ok')
