# Printed papers and phone screens for the tabletop model, drawn as real print would be: ink grey not black, slight smudges, a stamp pressed unevenly.
from PIL import Image,ImageDraw,ImageFont,ImageFilter
import random,math
D='/usr/share/fonts/truetype/dejavu/'; O='/home/claude/film/dtx/'
F=lambda s,b=0,m=0:ImageFont.truetype(D+('DejaVuSansMono'+('-Bold' if b else '') if m else 'DejaVuSans'+('-Bold' if b else ''))+'.ttf',s)
R=random.Random(4)
def paper(w,h,tone=(244,240,230)):
    im=Image.new('RGB',(w,h),tone); px=im.load()
    n=Image.effect_noise((w,h),14).convert('L'); im=Image.blend(im,Image.merge('RGB',(n,n,n)),.06); return im
def ink(d,xy,t,f,c=(38,40,46)): d.text(xy,t,font=f,fill=c)
def stamp(im,cx,cy,lines,col,rot=-12,r=170):
    s=Image.new('RGBA',(r*2+40,r+120),(0,0,0,0)); d=ImageDraw.Draw(s); W,H=s.size
    d.rounded_rectangle((10,10,W-10,H-10),radius=18,outline=col+(230,),width=9); y=34
    for i,(t,sz) in enumerate(lines):
        f=F(sz,1); tw=d.textlength(t,font=f); d.text(((W-tw)/2,y),t,font=f,fill=col+(230,)); y+=sz+14
    m=Image.effect_noise(s.size,90).convert('L').point(lambda v:255 if v>95 else 90); a=s.split()[3]; a=Image.composite(a,Image.new('L',s.size,0),m); s.putalpha(a)
    s=s.rotate(rot,expand=1,resample=Image.BICUBIC); im.paste(s,(int(cx-s.width/2),int(cy-s.height/2)),s)
def invoice(paid=False):
    im=paper(1240,1754); d=ImageDraw.Draw(im)
    ink(d,(90,80),'Shreeji Precision Works',F(54,1)); ink(d,(90,150),'Gala 14, Ganesh Industrial Estate, Bhiwandi 421302',F(26)); ink(d,(90,188),'Udyam: UDYAM-MH-33-0000000 (sample)   GSTIN: 27AAAAA0000A1Z5 (sample)',F(22))
    d.line((90,240,1150,240),fill=(60,60,66),width=3); ink(d,(90,262),'TAX INVOICE',F(44,1)); ink(d,(780,270),'No. SPW/25-26/118',F(28,1)); ink(d,(780,310),'Date: 4 Aug 2026',F(26))
    ink(d,(90,340),'Bill to: Orion Autoparts Ltd, Chakan, Pune',F(28)); ink(d,(90,380),'Payment terms: 90 days (MSMED Act limit: 45 days)',F(26))
    y=460; d.rectangle((90,y,1150,y+56),fill=(226,222,212)); [ink(d,(x,y+12),t,F(26,1)) for x,t in((110,'Item'),(640,'Qty'),(790,'Rate'),(960,'Amount'))]; y+=70
    for it,q,r,a in(('Machined flange, EN8, 120 mm','400','600.00','2,40,000.00'),('Bearing housing, CI, turned','160','1,000.00','1,60,000.00'),('Shaft collar, MS, bored','400','200.00','80,000.00')):
        [ink(d,(x,y),t,F(26)) for x,t in((110,it),(640,q),(790,r),(960,a))]; y+=52; d.line((90,y-8,1150,y-8),fill=(200,196,186),width=2)
    y+=20; ink(d,(640,y),'Total',F(30,1)); ink(d,(900,y),'Rs 4,80,000.00',F(30,1)); y+=60
    ink(d,(90,y),'Goods delivered to buyer\'s plant, Chakan, on 4 Aug 2026.',F(24)); ink(d,(90,y+40),'Interest under Section 16 of the MSMED Act applies after the due date.',F(24))
    ink(d,(820,1560),'for Shreeji Precision Works',F(22)); d.line((820,1660,1130,1660),fill=(70,70,80),width=2); ink(d,(880,1672),'Authorised signatory',F(20))
    sig=[(840+i*6,1630+15*math.sin(i*.45)+R.uniform(-3,3)) for i in range(45)]; d.line(sig,fill=(30,45,120),width=4)
    if paid: stamp(im,760,1120,[('PAID',110),('3 NOV 2026 · Rs 4,91,397',30)],(170,30,34),rot=-14)
    im=im.filter(ImageFilter.GaussianBlur(.6)); im.save(O+('invoice_paid' if paid else 'invoice')+'.jpg',quality=92)
def challan():
    im=paper(1240,1754,(236,232,218)); d=ImageDraw.Draw(im)
    ink(d,(90,80),'DELIVERY CHALLAN',F(50,1)); ink(d,(90,150),'Shreeji Precision Works, Bhiwandi   No. DC-0412',F(28)); ink(d,(90,195),'To: Orion Autoparts Ltd, Plant 2, Chakan MIDC',F(28))
    ink(d,(90,240),'Vehicle: MH-04-XX-0000 (sample)   Against invoice SPW/25-26/118',F(24))
    y=320
    for t in('Machined flange, EN8, 120 mm ........ 400 nos','Bearing housing, CI, turned ......... 160 nos','Shaft collar, MS, bored .............. 400 nos','Packed in 24 cartons'): ink(d,(110,y),t,F(30,m=1)); y+=62
    ink(d,(90,y+60),'Received the above goods in good condition.',F(30)); d.line((90,y+190,520,y+190),fill=(70,70,80),width=2); ink(d,(90,y+200),'Receiver, Stores',F(24))
    d.line([(120+i*7,y+160+12*math.sin(i*.6)) for i in range(48)],fill=(25,35,110),width=4)
    stamp(im,800,y+150,[('RECEIVED',70),('ORION AUTOPARTS · STORES',26),('4 AUG 2026',34)],(34,58,150),rot=9)
    im.filter(ImageFilter.GaussianBlur(.6)).save(O+'challan.jpg',quality=92)
def calendar():
    im=paper(1200,1000,(248,246,240)); d=ImageDraw.Draw(im); d.rectangle((0,0,1200,170),fill=(32,82,72)); d.text((60,40),'SEPTEMBER 2026',font=F(84,1),fill=(245,242,232))
    days=['MON','TUE','WED','THU','FRI','SAT','SUN']; [ink(d,(70+i*160,200),t,F(30,1),(120,120,120)) for i,t in enumerate(days)]
    start=1  # 1 Sep 2026 is a Tuesday
    for n in range(1,31):
        k=n+start-1; r,c=divmod(k,7); x=60+c*160; y=260+r*140; col=(178,40,40) if c==6 else (40,42,48)
        d.text((x+30,y+20),str(n),font=F(60,1),fill=col)
        if n==18:
            for w in range(8): d.ellipse((x+4-w,y+6-w,x+140+w,y+112+w),outline=(196,34,34))
            d.text((x+6,y+94),'DUE',font=F(24,1),fill=(196,34,34))
        if n==19: d.text((x+6,y+94),'late',font=F(22),fill=(196,34,34))
    im.filter(ImageFilter.GaussianBlur(.5)).save(O+'calendar.jpg',quality=92)
def printout():
    im=paper(1240,1754); d=ImageDraw.Draw(im); ink(d,(90,80),'Joshi & Associates, Chartered Accountants, Thane',F(34,1))
    ink(d,(90,140),'Client: Shreeji Precision Works   Re: Orion Autoparts Ltd',F(26)); ink(d,(90,200),'Interest under Section 16, MSMED Act 2006',F(36,1))
    rows=[('Invoice','SPW/25-26/118'),('Principal','Rs 4,80,000'),('Accepted on','4 Aug 2026'),('Due (45-day cap)','18 Sep 2026'),('Rate','18.75% a year (3 x Bank Rate)'),('Compounding','monthly rests'),('Days late on 3 Nov','46'),('Interest','Rs 11,397'),('Total claim','Rs 4,91,397')]
    y=290
    for a,b in rows: ink(d,(110,y),a,F(30,m=1)); ink(d,(640,y),b,F(30,1,m=1)); y+=70; d.line((100,y-18,1140,y-18),fill=(210,206,196),width=2)
    ink(d,(90,y+40),'Note: the 90-day term in the order is not valid beyond 45 days.',F(26)); d.line([(150+i*7,y+200+10*math.sin(i*.5)) for i in range(40)],fill=(20,30,90),width=4)
    im.filter(ImageFilter.GaussianBlur(.6)).save(O+'printout.jpg',quality=92)
def phone(kind):
    W,H=720,1520; im=Image.new('RGB',(W,H),(236,229,221)); d=ImageDraw.Draw(im); d.rectangle((0,0,W,70),fill=(20,20,22)); d.text((40,20),'6:52',font=F(28,1),fill=(240,240,240)); d.text((W-150,20),'4G  82%',font=F(26),fill=(240,240,240))
    if kind=='chat':
        d.rectangle((0,70,W,190),fill=(18,94,82)); d.ellipse((30,95,100,165),fill=(210,170,120)); d.text((125,98),'Orion Autoparts, Accounts',font=F(32,1),fill=(255,255,255)); d.text((125,142),'last seen today at 5:10 pm',font=F(22),fill=(210,230,225))
        def bub(y,txt,me=True):
            lines=txt.split('\n'); h=40+len(lines)*38; x0=150 if me else 30; x1=W-30 if me else W-150
            d.rounded_rectangle((x0,y,x1,y+h),radius=22,fill=(217,253,211) if me else (255,255,255)); [d.text((x0+24,y+18+i*38),l,font=F(27),fill=(25,25,25)) for i,l in enumerate(lines)]; return y+h+26
        y=230; y=bub(y,'Invoice SPW/25-26/118, Rs 4,80,000,\nwas due on 18 Sep. Please\nrelease payment.',True); y=bub(y,'Will check with finance.',False)
        y=bub(y,'It is now 15 days late. Interest of\nRs 3,699 has built up under\nSection 16 of the MSMED Act.\nPlease pay Rs 4,83,699 by 10 Oct.',True)
        d.rounded_rectangle((20,H-110,W-20,H-30),radius=40,fill=(255,255,255)); d.text((60,H-88),'Message',font=F(30),fill=(150,150,150))
    else:
        im=Image.new('RGB',(W,H),(246,247,249)); d=ImageDraw.Draw(im); d.rectangle((0,0,W,70),fill=(246,247,249)); d.text((40,20),'10:14',font=F(28,1),fill=(20,20,20))
        d.ellipse((W/2-110,260,W/2+110,480),fill=(29,158,106)); d.line([(W/2-55,372),(W/2-12,418),(W/2+62,320)],fill=(255,255,255),width=22)
        for y,t,s,b in((560,'Money received',40,1),(640,'Rs 4,91,397',78,1),(760,'from Orion Autoparts Ltd',30,0),(810,'for SPW/25-26/118, with Section 16 interest',26,0),(900,'UTR 6251 8890 1123 · 3 Nov 2026',26,0)):
            f=F(s,b); tw=d.textlength(t,font=f); d.text(((W-tw)/2,y),t,font=f,fill=(24,26,30))
        d.rounded_rectangle((60,1040,W-60,1140),radius=50,fill=(29,158,106)); f=F(32,1); t='Close the invoice'; d.text(((W-d.textlength(t,font=f))/2,1070),t,font=f,fill=(255,255,255))
    im.save(O+'phone_'+kind+'.png')
def label():
    im=paper(1400,400,(233,222,196)); d=ImageDraw.Draw(im); d.rectangle((30,30,1370,370),outline=(90,60,40),width=6)
    ink(d,(70,60),'MICRO AND SMALL ENTERPRISES FACILITATION COUNCIL',F(44,1)); ink(d,(70,140),'Reference under Section 18, MSMED Act',F(40)); ink(d,(70,210),'Shreeji Precision Works  v.  Orion Autoparts Ltd',F(40,1)); ink(d,(70,290),'Filed on the MSME ODR portal · 19 Oct 2026',F(34))
    im.save(O+'label.jpg',quality=92)
def carton():
    im=Image.new('RGB',(1024,1024),(176,134,88)); n=Image.effect_noise((1024,1024),22).convert('L'); im=Image.blend(im,Image.merge('RGB',(n,n,n)),.08); d=ImageDraw.Draw(im)
    d.text((80,120),'SHREEJI PRECISION WORKS',font=F(60,1),fill=(52,38,28)); d.text((80,210),'BHIWANDI',font=F(50,1),fill=(52,38,28)); d.text((80,330),'FLANGE EN8 120 mm · 20 NOS',font=F(44),fill=(52,38,28)); d.text((80,420),'HANDLE WITH CARE',font=F(40,1),fill=(150,40,30)); im.save(O+'carton.jpg',quality=92)
invoice(); invoice(True); challan(); calendar(); printout(); phone('chat'); phone('paid'); label(); carton(); print('ok')
