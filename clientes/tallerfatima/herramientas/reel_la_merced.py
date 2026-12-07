from PIL import Image, ImageDraw, ImageFont
W,H=1080,1920
SP=lambda s:ImageFont.truetype('/tmp/ttf/league-spartan-latin-700-normal.ttf',s)
LB=lambda s:ImageFont.truetype('/tmp/ttf/lato-latin-700-normal.ttf',s)
VERDE=(0,137,76); AMA=(255,203,51); MAR=(82,69,59); CREMA=(245,251,246)
LOGO_B='/home/claude/marcas/clientes/tallerfatima/marca/logo-blanco.png'
def sub(lineas,salida,amarillo=False):
    o=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(o); f=SP(62); y=1330-(len(lineas)-1)*44
    for l in lineas:
        tw=d.textlength(l,font=f); d.rounded_rectangle([(W-tw)/2-26,y-6,(W+tw)/2+26,y+80],16,fill=(0,0,0,170))
        d.text(((W-tw)/2,y+6),l,font=f,fill=AMA if amarillo else 'white'); y+=92
    lg=Image.open(LOGO_B).convert('RGBA'); lg.thumbnail((200,95)); o.alpha_composite(lg,(W-lg.width-50,210))
    o.save(salida)
sub(['Este fin de semana estuvimos','en la Parroquia La Merced'],'s1.png')
sub(['Compartimos una jornada','a beneficio del Taller Fátima'],'s2.png')
sub(['Nuestro curso de Gastronomía','sumó sus productos'],'s3.png')
sub(['Junto a las 50 voluntarias de','Galletitas de la Alegría'],'s4.png')
sub(['¡Gracias por su','colaboración!'],'s5.png',True)
c=Image.new('RGB',(W,H),VERDE); d=ImageDraw.Draw(c)
lg=Image.open(LOGO_B).convert('RGBA'); lg.thumbnail((440,230)); c.paste(lg,((W-lg.width)//2,520),lg)
def ctr(y,t,f,col): d.text(((W-d.textlength(t,font=f))/2,y),t,font=f,fill=col)
ctr(860,'¡Gracias!',SP(150),AMA)
ctr(1050,'Parroquia La Merced',SP(64),'white'); ctr(1130,'y Galletitas de la Alegría',SP(64),'white')
d.rectangle([W/2-70,1250,W/2+70,1260],fill=AMA)
ctr(1300,'por acompañarnos en el camino',LB(44),CREMA)
c.save('fin.png')
