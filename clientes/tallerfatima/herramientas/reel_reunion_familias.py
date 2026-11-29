from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
W,H=1080,1920
SP=lambda s:ImageFont.truetype('/tmp/ttf/league-spartan-latin-700-normal.ttf',s)
LB=lambda s:ImageFont.truetype('/tmp/ttf/lato-latin-700-normal.ttf',s)
VERDE=(0,137,76); AMA=(255,203,51); MAR=(82,69,59); CREMA=(245,251,246); TURQ=(23,145,156)
LOGO_B='/home/claude/marcas/clientes/tallerfatima/marca/logo-blanco.png'; LOGO_V='/home/claude/marcas/clientes/tallerfatima/marca/logo-verde.png'
def ctr(d,y,t,f,col): d.text(((W-d.textlength(t,font=f))/2,y),t,font=f,fill=col)
# Portada
im=Image.open('still.png').convert('RGB'); k=max(W/im.width,H/im.height); im=im.resize((int(im.width*k)+1,int(im.height*k)+1))
x=(im.width-W)//2; im=im.crop((x,0,x+W,H)); im=ImageEnhance.Brightness(im).enhance(0.8)
c=im.convert('RGBA'); d=ImageDraw.Draw(c)
cw,ch=900,560; cx,cy=(W-cw)//2,1080
sh=Image.new('RGBA',(W,H),(0,0,0,0)); ImageDraw.Draw(sh).rounded_rectangle([cx+8,cy+16,cx+cw+8,cy+ch+16],40,fill=(0,0,0,120))
c.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14)))
d.rounded_rectangle([cx,cy,cx+cw,cy+ch],40,fill=CREMA)
lg=Image.open(LOGO_V).convert('RGBA'); lg.thumbnail((260,110)); c.alpha_composite(lg,((W-lg.width)//2,cy+40))
d=ImageDraw.Draw(c)
ctr(d,cy+175,'Reunión de',SP(110),VERDE); ctr(d,cy+290,'Familias',SP(130),VERDE)
t='MIÉRCOLES 25 DE NOVIEMBRE'; f=LB(34); tw=d.textlength(t,font=f)
d.rounded_rectangle([(W-tw)/2-24,cy+455,(W+tw)/2+24,cy+511],12,fill=AMA); ctr(d,cy+465,t,f,MAR)
c.convert('RGB').save('portada.png')
# Etiqueta sobre los videos
o=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(o); t='Reunión de Familias'; f=SP(54); tw=d.textlength(t,font=f)
d.rounded_rectangle([(W-tw)/2-30,230,(W+tw)/2+30,320],18,fill=(0,137,76,235)); ctr(d,248,t,f,'white')
lg=Image.open(LOGO_B).convert('RGBA'); lg.thumbnail((210,100)); o.alpha_composite(lg,(W-lg.width-50,H-lg.height-90))
o.save('etiqueta.png')
# Cierre
c=Image.new('RGB',(W,H),VERDE); d=ImageDraw.Draw(c)
lg=Image.open(LOGO_B).convert('RGBA'); lg.thumbnail((420,220)); c.paste(lg,((W-lg.width)//2,430),lg)
ctr(d,760,'¡Gracias por',SP(112),'white'); ctr(d,880,'venir!',SP(112),'white')
d.rectangle([W/2-70,1035,W/2+70,1045],fill=AMA)
ctr(d,1100,'Los esperamos en la',LB(46),CREMA)
ctr(d,1165,'Entrega de Certificados',SP(70),AMA)
ctr(d,1270,'Jueves 10 de diciembre · 18 h',LB(46),'white'); ctr(d,1335,'Mozart 550',LB(46),'white')
c.save('cierre.png')
