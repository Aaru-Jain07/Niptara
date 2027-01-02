exec(open('/home/claude/film/mksigns.py').read().split('# leaves')[0].split("sign('kirana'")[0])
sign('orion','#f4f5f2','#0f3d7a','ओरायन ऑटोपार्ट्स','ORION AUTOPARTS PVT. LTD.  ·  PLANT 2, CHAKAN MIDC','#c1272d')
sign('orionhq','#0f3d7a','#ffffff','ORION','AUTOPARTS  ·  CORPORATE OFFICE','#cfe0f5',w=1200,h=300)
sign('ca','#f6f0e4','#10343b','जोशी अँड असोसिएट्स','JOSHI & ASSOCIATES  ·  CHARTERED ACCOUNTANTS  ·  1ST FLOOR','#1b6f73')
sign('council','#f3efe6','#1f2a44','सूक्ष्म व लघु उद्योग सुविधा परिषद','MICRO & SMALL ENTERPRISES FACILITATION COUNCIL  ·  KONKAN REGION','#7a1f1c',w=1600)
sign('godown','#d4a017','#1d1b17','श्री बालाजी लॉजिस्टिक्स','SHREE BALAJI LOGISTICS  ·  GODOWN 14 TO 22')
sign('godown2','#7a1f1c','#ffffff','महालक्ष्मी वेअरहाउसिंग','MAHALAXMI WAREHOUSING  ·  TRANSPORT','#ffe27a')
sign('security','#1f2a44','#ffffff','सुरक्षा','SECURITY  ·  ALL VEHICLES REPORT HERE',w=900,h=300)
sign('medical','#0c6b39','#ffffff','साई मेडिकल','SAI MEDICAL  ·  24 HOURS')
sign('bank','#243f7a','#ffffff','शिवशक्ती सहकारी बँक','SHIVSHAKTI SAHAKARI BANK  ·  ATM','#ffd24a')


def signL(name,bg,fg,a,b,fg2=None,w=1200,h=300):
    im=Image.new('RGB',(w,h),bg);d=ImageDraw.Draw(im); fa=F(170,True); fb=F(54,True)
    d.text((w/2,h*.40),a,font=fa,fill=fg,anchor='mm');d.text((w/2,h*.84),b,font=fb,fill=fg2 or fg,anchor='mm'); im.save('tx/'+name+'.png')
signL('orionhq','#0f3d7a','#ffffff','ORION','AUTOPARTS  ·  CORPORATE OFFICE','#cfe0f5')
print('ok')
