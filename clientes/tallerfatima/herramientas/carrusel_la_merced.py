from PIL import Image, ImageDraw, ImageFont, ImageEnhance
W,H=1080,1350
SP=lambda s:ImageFont.truetype('/tmp/ttf/league-spartan-latin-700-normal.ttf',s)
LB=lambda s:ImageFont.truetype('/tmp/ttf/lato-latin-700-normal.ttf',s)
VERDE=(0,137,76); AMA=(255,203,51); MAR=(82,69,59); CREMA=(245,251,246)
LOGO_B='/home/claude/marcas/clientes/tallerfatima/marca/logo-blanco.png'
def fit(p,cy=0.5):
    im=Image.open(p).convert('RGB'); k=max(W/im.width,H/im.height); im=im.resize((int(im.width*k)+1,int(im.height*k)+1),Image.LANCZOS)
    x=(im.width-W)//2; y=int((im.height-H)*cy); return ImageEnhance.Color(im.crop((x,y,x+W,y+H))).enhance(1.06)
def grad(c,desde,maxa=225):
    g=Image.new('L',(1,H))
    for y in range(H): g.putpixel((0,y),0 if y<desde else int(maxa*min(1,(y-desde)/(H-desde)*1.3)))
    c.paste(Image.new('RGB',(W,H),(0,70,38)),(0,0),g.resize((W,H)))
# Tapa
c=fit('misa.jpg',0.45); grad(c,620); d=ImageDraw.Draw(c)
lg=Image.open(LOGO_B).convert('RGBA'); lg.thumbnail((230,110)); c.paste(lg,(60,60),lg)
t='PARROQUIA LA MERCED · SAN ISIDRO'; f=LB(32); tw=d.textlength(t,font=f)
d.rounded_rectangle([60,900,60+tw+40,956],10,fill=AMA); d.text((80,910),t,font=f,fill=MAR)
d.text((56,985),'¡Gracias por',font=SP(100),fill='white'); d.text((56,1090),'acompañarnos!',font=SP(100),fill='white')
d.text((60,1215),'Un fin de semana a beneficio del Taller',font=LB(38),fill=CREMA)
c.save('lm-1.jpg',quality=92)
def interior(p,salida,texto=None,cy=0.5):
    c=fit(p,cy); 
    if texto:
        grad(c,1000,200); d=ImageDraw.Draw(c); y=1180-(len(texto)-1)*58
        for l in texto: d.text((60,y),l,font=SP(54),fill='white'); y+=60
        d.rectangle([60,y+8,180,y+16],fill=AMA)
    c.save(salida,quality=92)
interior('stand.jpg','lm-2.jpg',['Un fin de semana','compartido 💚'.replace(' 💚','')],0.55)
interior('conservas.jpg','lm-3.jpg',['Dulces, conservas y licores','de nuestro curso de Gastronomía'],0.6)
interior('galletitas.jpg','lm-4.jpg',['Galletitas de Santa Hildegarda,','hechas por 50 voluntarias'],0.5)
interior('mesa.jpg','lm-5.jpg',None,0.35)
