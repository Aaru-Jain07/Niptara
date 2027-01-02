# Copy the model frames to the site: 1600 wide for computers, 800 wide for phones, JPEG and WebP; a light grain so they read as photographs.
import os,glob
from PIL import Image
import numpy as np
import sys; S=sys.argv[1] if len(sys.argv)>1 else '/home/claude/film/dio1600/'; D='/home/claude/niptara/public/img/model/'; os.makedirs(D+'m',exist_ok=True)
rng=np.random.default_rng(3)
for f in sorted(glob.glob(S+'f*.jpg')):
    im=Image.open(f).convert('RGB'); a=np.asarray(im).astype(np.float32)
    g=rng.normal(0,2.2,a.shape[:2])[...,None]; a=np.clip(a+g,0,255).astype(np.uint8); im=Image.fromarray(a)
    n=os.path.basename(f); im.save(D+n,quality=80,optimize=True,progressive=True)
    sm=im.resize((800,450),Image.LANCZOS); sm.save(D+'m/'+n,quality=78,optimize=True,progressive=True)
    w=n.replace('.jpg','.webp'); im.save(D+w,'WEBP',quality=74,method=5); sm.save(D+'m/'+w,'WEBP',quality=72,method=5)
print(len(glob.glob(D+'f*.jpg')),sum(os.path.getsize(x) for x in glob.glob(D+'f*.jpg'))//1024,'KB jpg',sum(os.path.getsize(x) for x in glob.glob(D+'f*.webp'))//1024,'KB webp',sum(os.path.getsize(x) for x in glob.glob(D+'m/f*.webp'))//1024,'KB phone webp')
