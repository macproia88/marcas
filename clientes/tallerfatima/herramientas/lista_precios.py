from PIL import Image, ImageDraw, ImageFont
S=2; W,H=1240*S,1754*S
SP=lambda s:ImageFont.truetype('/tmp/ttf/league-spartan-latin-700-normal.ttf',s*S)
LB=lambda s:ImageFont.truetype('/tmp/ttf/lato-latin-700-normal.ttf',s*S)
LR=lambda s:ImageFont.truetype('/tmp/ttf/lato-latin-400-normal.ttf',s*S)
GV=lambda s:ImageFont.truetype('/tmp/fnt/great-vibes.ttf',s*S)
VERDE=(0,137,76); AMA=(255,203,51); MAR=(82,69,59); CREMA=(245,251,246); TUR=(23,145,156); VCL=(120,176,42)
T='/home/claude/marcas/clientes/tallerfatima/marca/'
c=Image.new('RGB',(W,H),CREMA); d=ImageDraw.Draw(c)
# encabezado
d.rectangle([0,0,W,250*S],fill=VERDE)
for k in range(-300*S,W,70*S): d.line([(k,250*S),(k+250*S,0)],fill=(0,150,84),width=26*S)
d.rectangle([0,250*S,W,262*S],fill=AMA)
def ctr(y,t,f,col): d.text(((W-d.textlength(t,font=f))/2,y),t,font=f,fill=col)
ctr(35*S,'Nuestro',GV(100),AMA); ctr(132*S,'MENÚ',SP(110),'white')
secs=[('SÁNDWICH',VERDE,[('Sándwich de milanesa tucumana completo','+ bebida chica o vaso','10.000')]),
 ('EMPANADAS',TUR,[('3 empanadas + bebida','Carne, mondongo o pollo','10.000'),('Empanada suelta','','3.000')]),
 ('PANCHOS',MAR,[('Pancho + bebida','','5.000')]),
 ('TARTAS DE VERDURA',VCL,[('Tarta chica + bebida chica','','10.000'),('Tarta grande + bebida chica o grande','','15.000')]),
 ('TARTAS DE POLLO',VERDE,[('Tarta chica + bebida chica','','10.000'),('Tarta grande + bebida grande','','15.000')]),
 ('PIZZAS',TUR,[('Pizza individual + bebida chica','','10.000'),('Pizza grande + bebida grande','','15.000')]),
 ('SIN TACC',MAR,[('Opción sin TACC','','5.000')])]
y=305*S; X0=110*S; X1=W-110*S
for tit,col,items in secs:
    f=SP(40); tw=d.textlength(tit,font=f)
    d.rounded_rectangle([X0,y,X0+tw+44*S,y+62*S],14*S,fill=col); d.text((X0+22*S,y+13*S),tit,font=f,fill='white')
    y+=74*S
    for nom,sub,pr in items:
        fn=LB(36); fp=SP(44); p='$'+pr
        d.text((X0+10*S,y),nom,font=fn,fill=MAR)
        pw=d.textlength(p,font=fp); d.text((X1-pw,y-6*S),p,font=fp,fill=VERDE)
        a=X0+10*S+d.textlength(nom,font=fn)+16*S; b=X1-pw-16*S
        for xx in range(int(a),int(b),18*S): d.ellipse([xx,y+30*S,xx+5*S,y+35*S],fill=(185,175,165))
        y+=46*S
        if sub: d.text((X0+10*S,y-4*S),sub,font=LR(29),fill=(130,118,108)); y+=36*S
        y+=6*S
    y+=20*S
l=Image.open(T+'logo-verde.png').convert('RGBA'); l.thumbnail((280*S,125*S)); c.paste(l,((W-l.width)//2,H-l.height-45*S),l)
print(y/S)
c.save('/tmp/lp/lista-precios.jpg',quality=93); c.save('/tmp/lp/lista-precios-A4.pdf',resolution=300)
c.resize((620,877)).save('/tmp/lp/chk.jpg')
