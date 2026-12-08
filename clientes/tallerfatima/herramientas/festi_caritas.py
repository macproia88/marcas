from PIL import Image, ImageDraw, ImageFont, ImageFilter
import random
SP=lambda s:ImageFont.truetype('/tmp/ttf/league-spartan-latin-700-normal.ttf',s)
LB=lambda s:ImageFont.truetype('/tmp/ttf/lato-latin-700-normal.ttf',s)
VERDE=(0,137,76); VOSC=(0,98,55); AMA=(255,203,51); MAR=(82,69,59); CREMA=(245,251,246); TURQ=(23,145,156); VCLARO=(120,176,42)
LOGO_V='/home/claude/marcas/clientes/tallerfatima/marca/logo-verde.png'
ARTISTAS=['Titanes del Escenario','Mauro Tessuri','Ramiro Salvucci','Ecos Folklore','Ale Quiero y Coyuyos Viajeros','Entre Barrios','Encuentro']
def ctr(d,y,t,f,col,W): d.text(((W-d.textlength(t,font=f))/2,y),t,font=f,fill=col)
def confeti(c,W,H,n,seed=3,zona=None):
    rnd=random.Random(seed); d=ImageDraw.Draw(c)
    for _ in range(n):
        x=rnd.randint(0,W); y=rnd.randint(0,H)
        if zona and zona[0]<x<zona[2] and zona[1]<y<zona[3]: continue
        col=rnd.choice([AMA,TURQ,VCLARO,CREMA,AMA]); s=rnd.randint(8,18)
        if rnd.random()<0.5: d.ellipse([x,y,x+s,y+s],fill=col)
        else:
            r=Image.new('RGBA',(s*2,s),col+(255,)).rotate(rnd.randint(0,180),expand=True); c.paste(r,(x,y),r)
def pieza(W,H,salida,story=False,badge=None):
    c=Image.new('RGB',(W,H),VERDE); d=ImageDraw.Draw(c)
    for yy in range(H):
        t=yy/H; d.line([(0,yy),(W,yy)],fill=tuple(int(VERDE[j]*(1-t*0.35)+VOSC[j]*t*0.35) for j in range(3)))
    top=170 if story else 60
    confeti(c,W,H,70 if story else 55,zona=(40,top+250,W-40,H-300))
    d=ImageDraw.Draw(c)
    # cinta
    t='¡VENITE A BAILAR CON NOSOTROS!'; f=SP(44); tw=d.textlength(t,font=f)
    cx=(W-tw)/2; d.polygon([(cx-60,top),(cx+tw+60,top),(cx+tw+30,top+40),(cx+tw+60,top+80),(cx-60,top+80),(cx-30,top+40)],fill=AMA)
    ctr(d,top+20,t,f,MAR,W)
    y=top+115
    ctr(d,y,'Festi Cáritas',SP(175 if story else 150),'white',W); y+=(180 if story else 150)
    ctr(d,y,'FESTIVAL SOLIDARIO',SP(68 if story else 58),AMA,W); y+=(110 if story else 90)
    # datos
    chips=['DOMINGO 13/12','19 H','SALÓN TATTERSALL · SAN ISIDRO']
    f=LB(32); ws=[d.textlength(x,font=f)+44 for x in chips]; tot=sum(ws)+20*2; x=(W-tot)/2
    for ch,w in zip(chips,ws):
        d.rounded_rectangle([x,y,x+w,y+60],30,fill=CREMA); d.text((x+22,y+13),ch,font=f,fill=VERDE); x+=w+20
    y+=95
    # line up
    ch=len(ARTISTAS)*(80 if story else 54)+40
    d.rounded_rectangle([80,y,W-80,y+ch],28,fill=(255,255,255))
    yy=y+24
    for i,a in enumerate(ARTISTAS):
        col=[VERDE,TURQ,MAR][i%3]; f=SP((58 if story else 46) if len(a)<24 else (48 if story else 40))
        tw=d.textlength(a,font=f); d.ellipse([(W-tw)/2-34,yy+(24 if story else 16),(W-tw)/2-18,yy+(40 if story else 32)],fill=[AMA,VCLARO,TURQ][i%3])
        d.text(((W-tw)/2,yy+4),a,font=f,fill=col); yy+=80 if story else 54
    y+=ch+(40 if story else 22)
    # mensaje taller
    for l in ['Sacando tu entrada con la Escuela Taller Fátima,','lo recaudado es para nuestra escuela 💚'.replace(' 💚','')]:
        ctr(d,y,l,LB(38 if story else 32),'white',W); y+=(48 if story else 40)
    y+=10
    if story:
        if badge:
            f=SP(70); tw=d.textlength(badge,font=f)
            d.rounded_rectangle([(W-tw)/2-40,y,(W+tw)/2+40,y+100],18,fill=AMA); ctr(d,y+20,badge,f,MAR,W); y+=125
        # espacio para el sticker de enlace
        bh=130; d.rounded_rectangle([200,y,W-200,y+bh],24,outline=AMA,width=5)
        ctr(d,y+18,'TOCÁ ACÁ PARA',SP(40),AMA,W); ctr(d,y+66,'TU ENTRADA 👇'.replace(' 👇',''),SP(40),AMA,W)
        y+=bh+30
    else:
        t='Entradas: link en nuestra historia destacada'; f=SP(40); tw=d.textlength(t,font=f)
        d.rounded_rectangle([(W-tw)/2-30,y,(W+tw)/2+30,y+70],35,fill=AMA); ctr(d,y+16,t,f,MAR,W); y+=95
    # franja de logos
    lh=170; ly=H-lh-40
    d.rounded_rectangle([80,ly,W-80,ly+lh],24,fill='white')
    lg=Image.open(LOGO_V).convert('RGBA'); lg.thumbnail((300,120)); c.paste(lg,(130,ly+(lh-lg.height)//2),lg)
    cl=Image.open('logos.png').convert('RGB'); cl.thumbnail((330,150)); c.paste(cl,(W-130-cl.width,ly+(lh-cl.height)//2))
    d.line([(W//2,ly+30),(W//2,ly+lh-30)],fill=(210,220,214),width=3)
    c.save(salida,quality=93)
pieza(1080,1350,'festival-posteo.jpg')
pieza(1080,1920,'festival-historia.jpg',story=True)
for b,n in [('FALTAN 4 DÍAS','4dias'),('FALTAN 2 DÍAS','2dias'),('¡ES MAÑANA!','manana'),('¡ES HOY!','hoy')]:
    pieza(1080,1920,f'festival-historia-{n}.jpg',story=True,badge=b)
