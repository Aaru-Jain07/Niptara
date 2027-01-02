import json,os,sys,glob
from PIL import Image,ImageFilter
D='/home/claude/film/clip/'; base=Image.open(D+'base.jpg').convert('RGB'); NF=len(glob.glob(D+'f*.json')); os.makedirs(D+'out',exist_ok=True)
for f in range(NF):
    im=base.copy()
    for i,b in enumerate(json.load(open(D+'f%03d.json'%f))):
        c=Image.open(D+'f%03d_%d.png'%(f,i)).convert('RGB'); w,h=b[2]-b[0],b[3]-b[1]; c=c.resize((w,h))
        m=Image.new('L',(w,h),0); m.paste(255,(4,4,w-4,h-4)); m=m.filter(ImageFilter.GaussianBlur(2.5)); im.paste(c,(b[0],b[1]),m)
    im.save(D+'out/%03d.jpg'%f,quality=92)
print(NF)
