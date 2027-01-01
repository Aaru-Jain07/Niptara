from PIL import Image, ImageDraw, ImageFont
L='/usr/share/fonts/truetype/liberation/';D='/tmp/NotoSansDevanagari.ttf'
def f(n,s): return ImageFont.truetype(L+n,s)
def sign(name,txt,sub,bg,fg,W=2048,H=400):
    im=Image.new('RGB',(W,H),bg);d=ImageDraw.Draw(im)
    ft=f('LiberationSans-Bold.ttf',190)
    while d.textlength(txt,font=ft)>W-120: ft=f('LiberationSans-Bold.ttf',ft.size-8)
    d.text((W/2,H*0.42),txt,font=ft,fill=fg,anchor='mm')
    if sub:d.text((W/2,H*0.82),sub,font=f('LiberationSans-Regular.ttf',64),fill=fg,anchor='mm')
    im.save('./town/tex/'+name)
sign('s_shreeji.png','SHREEJI PRECISION WORKS','CNC Job Work · MIDC Bhiwandi',(20,52,110),(255,214,102))
sign('s_orion.png','ORION AUTOPARTS','',(235,238,242),(18,40,92),H=300)
sign('s_council.png','MSME FACILITATION COUNCIL','Konkan Region · Thane',(246,241,228),(60,44,20))
for d_,late in [(0,0),(20,0),(45,0),(52,7),(60,15),(70,25),(76,31),(85,40),(91,46)]:
    im=Image.new('RGB',(1200,800),(250,250,246));d=ImageDraw.Draw(im)
    d.rectangle((0,0,1200,190),fill=(209,73,91) if late else (31,157,106))
    d.text((600,95),'DAY',font=f('LiberationSans-Bold.ttf',120),fill='white',anchor='mm')
    d.text((600,420),str(d_),font=f('LiberationSans-Bold.ttf',330),fill=(209,73,91) if late else (21,36,74),anchor='mm')
    d.text((600,680),f'{late} DAYS LATE' if late else 'WITHIN 45 DAYS',font=f('LiberationSans-Bold.ttf',96),fill=(209,73,91) if late else (31,157,106),anchor='mm')
    im.save(f'./town/tex/cal_{d_}.png')
# truck side
im=Image.new('RGB',(1600,600),(240,236,226));d=ImageDraw.Draw(im);d.rectangle((0,0,1600,120),fill=(242,169,59))
d.text((800,330),'SHREEJI',font=f('LiberationSans-Bold.ttf',230),fill=(20,52,110),anchor='mm');d.text((800,510),'MH 04 KX 2211 · Goods',font=f('LiberationSans-Regular.ttf',70),fill=(40,40,40),anchor='mm')
im.save('./town/tex/truck.png')
print('ok')
