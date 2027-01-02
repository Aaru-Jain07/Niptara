from PIL import Image,ImageDraw,ImageFont,ImageFilter
import numpy as np,math
D='/home/claude/film/fonts/';F=lambda s,l=False:ImageFont.truetype(D+('mukta-latin-700-normal.ttf' if l else 'mukta-devanagari-700-normal.ttf'),s,layout_engine=ImageFont.Layout.RAQM)
def sign(name,bg,fg,a,b,fg2=None,w=1400,h=300,grad=None):
    im=Image.new('RGB',(w,h),bg);d=ImageDraw.Draw(im)
    if grad: 
        for y in range(h): t=y/h; d.line([(0,y),(w,y)],fill=tuple(int(grad[0][i]*(1-t)+grad[1][i]*t) for i in range(3)))
    fa=F(150);fb=F(58,True)
    while d.textlength(a,font=fa)>w-80: fa=F(fa.size-6)
    while d.textlength(b,font=fb)>w-80: fb=F(fb.size-3,True)
    d.text((w/2,h*.40),a,font=fa,fill=fg,anchor='mm');d.text((w/2,h*.82),b,font=fb,fill=fg2 or fg,anchor='mm')
    im.save('tx/'+name+'.png')
sign('kirana','#c8231d','#ffe27a','श्रीजी प्रिसिजन वर्क्स','SHREEJI PRECISION WORKS  ·  CNC JOB WORK','#ffffff',grad=((200,35,29),(168,24,18)))
sign('med','#f3f4ee','#0c6b39','विघ्नहर्ता पॅकेजिंग','VIGHNAHARTA PACKAGING  ·  CORRUGATED BOXES','#b3221c')
sign('tailor','#e9c22f','#20201c','साई स्टील ट्रेडर्स','SAI STEEL TRADERS  ·  MS · SS · PIPES')
sign('soc','#33271f','#e8d9a8','गणेश इंडस्ट्रियल इस्टेट','GANESH INDUSTRIAL ESTATE  ·  GALA 1 TO 24',w=1400,h=300)
sign('chai','#1f5f3a','#fff3c4','अमृततुल्य चहा','AMRUTTULYA CHAI')
sign('xerox','#123a6b','#ffffff','ओम झेरॉक्स व प्रिंटिंग','OM XEROX & PRINTING  ·  GST BILLING')
# leaves: alpha leaf shapes with a midrib
def leaf(name,ratio,col):
    W,H=512,512;im=Image.new('RGBA',(W,H),(0,0,0,0));d=ImageDraw.Draw(im)
    pts=[(W/2+math.sin(t)*W*ratio*.45*math.sin(t)**.3*(1 if t<math.pi else -1) ,H*.04+(1-math.cos(t))/2*H*.92) for t in np.linspace(0,2*math.pi,80)]
    pts=[];n=60
    for i in range(n+1):
        v=i/n; wv=math.sin(math.pi*v)**.8*(1-.35*v)*W*ratio*.5; pts.append((W/2+wv,H*.04+v*H*.92))
    for i in range(n,-1,-1):
        v=i/n; wv=math.sin(math.pi*v)**.8*(1-.35*v)*W*ratio*.5; pts.append((W/2-wv,H*.04+v*H*.92))
    d.polygon(pts,fill=col+(255,));d.line([(W/2,H*.05),(W/2,H*.96)],fill=tuple(min(255,c+40) for c in col)+(255,),width=5)
    for k in range(1,9): v=k/10; y=H*.04+v*H*.92; wv=math.sin(math.pi*v)**.8*(1-.35*v)*W*ratio*.45; d.line([(W/2,y),(W/2+wv,y-30)],fill=tuple(min(255,c+25) for c in col)+(255,),width=2);d.line([(W/2,y),(W/2-wv,y-30)],fill=tuple(min(255,c+25) for c in col)+(255,),width=2)
    im.save('tx/'+name+'.png')
leaf('leaf_mango',.34,(70,105,40));leaf('leaf_neem',.22,(80,120,45))
print('ok')
