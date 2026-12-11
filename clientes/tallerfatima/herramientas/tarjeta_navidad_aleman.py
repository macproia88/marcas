from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
import math
SP=lambda s:ImageFont.truetype('/tmp/ttf/league-spartan-latin-700-normal.ttf',s)
LB=lambda s:ImageFont.truetype('/tmp/ttf/lato-latin-700-normal.ttf',s)
LR=lambda s:ImageFont.truetype('/tmp/ttf/lato-latin-400-normal.ttf',s)
LI=lambda s:ImageFont.truetype('/tmp/ttf/lato-latin-400-italic.ttf',s) if __import__('os').path.exists('/tmp/ttf/lato-latin-400-italic.ttf') else LR(s)
VERDE=(0,137,76); VOSC=(0,98,55); AMA=(255,203,51); MAR=(82,69,59); CREMA=(245,251,246); TURQ=(23,145,156); VCLARO=(120,176,42)
LOGO_V='/home/claude/marcas/clientes/tallerfatima/marca/logo-verde.png'
def recorte(path,box,w,h,fy=0.5):
    im=Image.open(path).convert('RGB'); x0,y0,x1,y1=box; bw,bh=x1-x0,y1-y0; r=w/h
    if bw/bh>r: nw=int(bh*r); x0+= (bw-nw)//2; x1=x0+nw
    else: nh=int(bw/r); y0+= int((bh-nh)*fy); y1=y0+nh
    im=im.crop((x0,y0,x1,y1)).resize((w,h),Image.LANCZOS)
    return ImageEnhance.Color(im).enhance(1.05)
def estrella(d,cx,cy,r,col,puntas=5,ri=0.42):
    pts=[]
    for i in range(puntas*2):
        a=-math.pi/2+i*math.pi/puntas; rr=r if i%2==0 else r*ri
        pts.append((cx+rr*math.cos(a),cy+rr*math.sin(a)))
    d.polygon(pts,fill=col)
def polaroid(c,foto,x,y,ang,k):
    pw,ph=foto.size; b=int(22*k); bb=int(70*k)
    p=Image.new('RGBA',(pw+2*b,ph+b+bb),(255,255,255,255)); p.paste(foto,(b,b))
    p=p.rotate(ang,resample=Image.BICUBIC,expand=True)
    sh=Image.new('RGBA',p.size,(0,0,0,0)); sh.putalpha(p.split()[3].point(lambda v:90 if v else 0))
    c.alpha_composite(sh.filter(ImageFilter.GaussianBlur(int(12*k))),(x+int(10*k),y+int(16*k)))
    c.alpha_composite(p,(x,y))
def oro(c,texto,cy,size,W):
    f=ImageFont.truetype('/tmp/fnt/great-vibes.ttf',size)
    m=Image.new('L',(W,int(size*1.6)),0); dm=ImageDraw.Draw(m)
    tw=dm.textlength(texto,font=f); dm.text(((W-tw)/2,int(size*0.15)),texto,font=f,fill=255)
    hh=m.height; g=Image.new('RGB',(W,hh))
    stops=[(0,(255,236,160)),(0.45,(232,186,74)),(0.7,(196,140,40)),(1,(240,205,110))]
    for y in range(hh):
        t=y/hh
        for i in range(len(stops)-1):
            if stops[i][0]<=t<=stops[i+1][0]:
                a=(t-stops[i][0])/(stops[i+1][0]-stops[i][0]); col=tuple(int(stops[i][1][j]+(stops[i+1][1][j]-stops[i][1][j])*a) for j in range(3)); break
        ImageDraw.Draw(g).line([(0,y),(W,y)],fill=col)
    top=cy-hh//2
    sh=Image.new('RGBA',(W,hh),(0,40,20,0)); sh.putalpha(m.filter(ImageFilter.GaussianBlur(max(2,size//28))).point(lambda v:int(v*0.65)))
    c.alpha_composite(sh,(int(size*0.03),top+int(size*0.04)))
    gg=g.convert('RGBA'); gg.putalpha(m); c.alpha_composite(gg,(0,top))
def ctr(d,y,t,f,col,W): d.text(((W-d.textlength(t,font=f))/2,y),t,font=f,fill=col)
def tarjeta(W,H,salida,k):
    c=Image.new('RGBA',(W,H),CREMA+(255,)); d=ImageDraw.Draw(c)
    # banda verde superior con estrellas
    bh=int(470*k)
    for yy in range(bh):
        t=yy/bh; col=tuple(int(VOSC[j]+(VERDE[j]-VOSC[j])*(1-abs(t-0.45)*1.6 if abs(t-0.45)<0.62 else 0)) for j in range(3))
        d.line([(0,yy),(W,yy)],fill=col)
    for (x,y,r) in [(90,80,10),(210,160,6),(980,90,9),(880,190,6),(45,430,5),(1040,425,7),(560,40,5),(330,60,4),(760,60,4)]:
        estrella(d,x*k,y*k,r*k*1.6,(255,255,255,170) if r<7 else (232,186,74))
    estrella(d,W/2,int(95*k),int(46*k),(240,200,95))
    oro(c,'Frohe Weihnachten!',int(300*k),int(140*k),W); d=ImageDraw.Draw(c)
    # fotos polaroid
    f1=recorte('cocina.jpg',(0,0,1600,728),int(480*k),int(257*k))
    f2=recorte('carpi.jpg',(0,250,1600,1150),int(380*k),int(259*k),0.6)
    f3=recorte('feria.jpg',(0,300,1600,1150),int(380*k),int(259*k),0.4)
    polaroid(c,f2,int(70*k),int(495*k),6,k)
    polaroid(c,f3,int(600*k),int(490*k),-5,k)
    polaroid(c,f1,int(280*k),int(660*k),-2,k)
    d=ImageDraw.Draw(c)
    y=int(1065*k)
    lineas=['Vor mehr als zweitausend Jahren wurde in einer','schlichten Krippe das Jesuskind geboren –','und mit ihm kam die Hoffnung in die Welt.',
            'Genau diese Hoffnung wächst jeden Tag in unseren','Werkstätten: in allen, die bei uns ein Handwerk lernen','und entdecken, was sie alles schaffen können.']
    for l in lineas: ctr(d,y,l,LR(int(30*k)),MAR,W); y+=int(38*k)
    y+=int(18*k)
    ctr(d,y,'Danke, dass ihr das möglich macht!',SP(int(46*k)),VERDE,W); y+=int(60*k)
    for l in ['Wir wünschen euch, dass die Liebe des Jesuskindes','euer Zuhause mit Frieden, Freude und Hoffnung erfüllt.']:
        ctr(d,y,l,LR(int(30*k)),MAR,W); y+=int(38*k)
    # datos para donar
    y+=int(14*k)
    bx0,bx1=int(150*k),W-int(150*k); bh=int(212*k)
    d.rounded_rectangle([bx0,y,bx1,y+bh],int(22*k),fill=VERDE)
    d.rounded_rectangle([bx0+int(8*k),y+int(8*k),bx1-int(8*k),y+bh-int(8*k)],int(16*k),outline=(232,186,74),width=max(2,int(3*k)))
    yy=y+int(20*k)
    ctr(d,yy,'Weltladen Langen',LR(int(29*k)),'white',W); yy+=int(38*k)
    ctr(d,yy,'Sparkasse Langen-Seligenstadt',LR(int(29*k)),'white',W); yy+=int(38*k)
    a='Stichwort: '; b='Ausbildungsstätte Fatima'; fa=LR(int(29*k)); fb=LB(int(29*k))
    wa=d.textlength(a,font=fa); wb=d.textlength(b,font=fb); x0=(W-wa-wb)/2
    d.text((x0,yy),a,font=fa,fill='white'); d.text((x0+wa,yy),b,font=fb,fill='white'); yy+=int(42*k)
    ctr(d,yy,'IBAN: DE54 5065 2124 0026 1231 90',LB(int(32*k)),(240,205,110),W)
    y+=bh
    # pie
    y+=int(16*k)
    lg=Image.open(LOGO_V).convert('RGBA'); lg.thumbnail((int(220*k),int(90*k))); c.alpha_composite(lg,((W-lg.width)//2,y))
    ctr(d,y+lg.height+int(4*k),'Weihnachten 2026',LB(int(30*k)),(184,138,46),W)
    for xx in range(W):
        t=abs(xx/W-0.5)*2; col=tuple(int(a+(b-a)*t) for a,b in zip((240,205,110),(190,140,45)))
        d.line([(xx,H-int(16*k)),(xx,H)],fill=col)
    c=c.convert('RGB'); c.save(salida,quality=94)
    return c
tarjeta(1080,1800,'tarjeta-navidad-aleman-v2.jpg',1.0)
im=tarjeta(1748,2913,'tarjeta-navidad-aleman-A5-v2.jpg',1.6185)
im.save('tarjeta-navidad-aleman-A5-v2.pdf','PDF',resolution=300)
