# Camera pass: composite the movers, then the cues that make footage read as filmed: handheld sway,
# lens glow, a touch of colour fringing, vignette, moving film grain. Loops seamlessly; encodes wide and phone clips.
import json,os,sys,glob,subprocess,math
import numpy as np,cv2
m=sys.argv[1]; D='/home/claude/film/clip3/'+m+'/'; WEB='/home/claude/niptara/public/img/street/'
CEN={'morn':.6,'deliv':.6,'noon':.6,'late':.58,'dusk':.55,'night':.5,'next':.6}[m]
base=cv2.imread(D+'base.png').astype(np.float32)/255; H,W=base.shape[:2]; NF=len(glob.glob(D+'f*.json'))
fr=[]
for f in range(NF):
    im=base.copy()
    for i,b in enumerate(json.load(open(D+'f%03d.json'%f))):
        c=cv2.imread(D+'f%03d_%d.png'%(f,i)).astype(np.float32)/255; h,w=b[3]-b[1],b[2]-b[0]; c=cv2.resize(c,(w,h))
        k=np.zeros((h,w),np.float32); k[5:h-5,5:w-5]=1; k=cv2.GaussianBlur(k,(0,0),3)[...,None]; im[b[1]:b[3],b[0]:b[2]]=im[b[1]:b[3],b[0]:b[2]]*(1-k)+c*k
    fr.append(im)
X=10; L=NF-X; out=[]
for k in range(L):
    im=fr[k] if k>=X else fr[L+k]*(1-(k+.5)/X)+fr[k]*((k+.5)/X)
    out.append(im)
yy,xx=np.mgrid[0:H,0:W].astype(np.float32); r2=((xx-W/2)/(W/2))**2+((yy-H/2)/(H/2))**2; vig=(1-.22*r2)[...,None]
rng=np.random.default_rng(7); os.makedirs(D+'out',exist_ok=True)
night=m in('night','dusk')
for k,im in enumerate(out):
    t=k/L*2*math.pi
    # lens glow from the highlights
    hi=np.clip(im-.78,0,None); glow=cv2.GaussianBlur(hi,(0,0),W/70); im=im+glow*(.55 if night else .3)*np.array([.85,.95,1.15],np.float32)
    # a touch of colour fringing toward the edges
    Mr=cv2.getRotationMatrix2D((W/2,H/2),0,1.0012); Mb=cv2.getRotationMatrix2D((W/2,H/2),0,.9988)
    im[...,2]=cv2.warpAffine(im[...,2],Mr,(W,H),borderMode=cv2.BORDER_REFLECT); im[...,0]=cv2.warpAffine(im[...,0],Mb,(W,H),borderMode=cv2.BORDER_REFLECT)
    im=im*vig
    # handheld sway: two slow loops so the clip still repeats cleanly
    dx=2.6*math.sin(t)+1.1*math.sin(2*t+1.3); dy=1.8*math.cos(t+.4)+.8*math.sin(2*t); a=.07*math.sin(t+2.1)
    Ms=cv2.getRotationMatrix2D((W/2,H/2),a,1.025); Ms[0,2]+=dx; Ms[1,2]+=dy; im=cv2.warpAffine(im,Ms,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
    # moving grain, stronger in the shadows as on a real sensor
    g=rng.normal(0,1,(H,W,1)).astype(np.float32); g=cv2.GaussianBlur(g,(0,0),.7)[...,None]; lum=im.mean(2,keepdims=True)
    im=im+g*(.016+.03*(1-np.clip(lum,0,1)))*(1.5 if night else 1)
    cv2.imwrite(D+'out/%03d.jpg'%k,np.clip(im*255,0,255).astype(np.uint8),[cv2.IMWRITE_JPEG_QUALITY,94])
cw=int(H*.8); x0=max(0,min(W-cw,int(W*CEN-cw/2)))
subprocess.run(['ffmpeg','-y','-loglevel','error','-framerate','24','-i',D+'out/%03d.jpg','-c:v','libx264','-preset','slow','-crf','25','-pix_fmt','yuv420p','-movflags','+faststart','-an',WEB+'v/'+m+'.mp4'],check=True)
subprocess.run(['ffmpeg','-y','-loglevel','error','-framerate','24','-i',D+'out/%03d.jpg','-vf','crop=%d:%d:%d:0,scale=480:600'%(cw,H,x0),'-c:v','libx264','-preset','slow','-crf','26','-pix_fmt','yuv420p','-movflags','+faststart','-an',WEB+'v/m-'+m+'.mp4'],check=True)
p=cv2.imread(D+'out/000.jpg'); cv2.imwrite(WEB+m+'.jpg',p,[cv2.IMWRITE_JPEG_QUALITY,84]); cv2.imwrite(WEB+'m/'+m+'.jpg',cv2.resize(p[:,x0:x0+cw],(640,800),interpolation=cv2.INTER_AREA),[cv2.IMWRITE_JPEG_QUALITY,84])
print(m,L,os.path.getsize(WEB+'v/'+m+'.mp4'),os.path.getsize(WEB+'v/m-'+m+'.mp4'))
