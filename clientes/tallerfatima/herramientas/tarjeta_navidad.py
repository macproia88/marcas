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
def ctr(d,y,t,f,col,W): d.text(((W-d.textlength(t,font=f))/2,y),t,font=f,fill=col)
def tarjeta(W,H,salida,k):
    c=Image.new('RGBA',(W,H),CREMA+(255,)); d=ImageDraw.Draw(c)
    # banda verde superior con estrellas
    bh=int(470*k); d.rectangle([0,0,W,bh],fill=VERDE)
    for (x,y,r) in [(90,80,10),(210,160,6),(980,90,9),(880,190,6),(130,330,5),(1010,320,7),(560,40,5),(330,60,4),(760,60,4)]:
        estrella(d,x*k,y*k,r*k*1.6,(255,255,255,170) if r<7 else AMA)
    estrella(d,W/2,int(95*k),int(46*k),AMA)
    ctr(d,int(160*k),'Feliz',SP(int(120*k)),'white',W)
    ctr(d,int(270*k),'Navidad',SP(int(150*k)),AMA,W)
    # fotos polaroid
    f1=recorte('cocina.jpg',(0,0,1600,728),int(560*k),int(300*k))
    f2=recorte('carpi.jpg',(0,250,1600,1150),int(440*k),int(300*k),0.6)
    f3=recorte('feria.jpg',(0,300,1600,1150),int(440*k),int(300*k),0.4)
    polaroid(c,f2,int(30*k),int(500*k),6,k)
    polaroid(c,f3,int(570*k),int(495*k),-5,k)
    polaroid(c,f1,int(225*k),int(740*k),-2,k)
    d=ImageDraw.Draw(c)
    y=int(1170*k)
    lineas=['Hace más de dos mil años, en un humilde pesebre,','nació el Niño Jesús y con Él llegó la esperanza.',
            'Esa misma esperanza crece cada día en nuestros talleres,','en cada alumno que aprende un oficio y descubre',
            'todo lo que es capaz de lograr.']
    for l in lineas: ctr(d,y,l,LR(int(33*k)),MAR,W); y+=int(44*k)
    y+=int(18*k)
    ctr(d,y,'¡Gracias por hacerlo posible!',SP(int(52*k)),VERDE,W); y+=int(70*k)
    for l in ['Que el amor de Jesús que nace llene sus hogares','de paz, alegría y esperanza.']:
        ctr(d,y,l,LR(int(33*k)),MAR,W); y+=int(44*k)
    # pie
    y+=int(26*k)
    lg=Image.open(LOGO_V).convert('RGBA'); lg.thumbnail((int(300*k),int(130*k))); c.alpha_composite(lg,((W-lg.width)//2,y))
    ctr(d,y+lg.height+int(10*k),'Navidad 2026',LB(int(30*k)),TURQ,W)
    d.rectangle([0,H-int(16*k),W//3,H],fill=AMA); d.rectangle([W//3,H-int(16*k),2*W//3,H],fill=TURQ); d.rectangle([2*W//3,H-int(16*k),W,H],fill=VCLARO)
    c=c.convert('RGB'); c.save(salida,quality=94)
    return c
tarjeta(1080,1800,'tarjeta-navidad.jpg',1.0)
im=tarjeta(1748,2913,'tarjeta-navidad-A5.jpg',1.6185)
im.save('tarjeta-navidad-A5.pdf','PDF',resolution=300)
