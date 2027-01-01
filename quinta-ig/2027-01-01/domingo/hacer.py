"""1/1: se liberó el domingo 3 (quinta de día). Carrusel tipo 'fin de semana libre' (27 mil cuentas) + calor real (29° sábado). Fotos de la casa sin que se vea la casa (pedido de Juan)."""
import os
from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageEnhance
A=os.path.dirname(os.path.abspath(__file__)); B=os.path.dirname(os.path.dirname(A))
FU=os.path.join(B,"alertas","fuentes","Poppins-Bold.ttf"); PR=os.path.join(B,"2026-12-23","premium"); FL=os.path.join(B,"fotos-limpias"); FC=os.path.join(B,"fotos-casa")
ROJO,NEG=(196,22,28),(0,0,0)
def foto(p,W,H,cy=0.55):
    im=ImageOps.fit(ImageOps.exif_transpose(Image.open(p)).convert("RGB"),(W,H),Image.LANCZOS,centering=(0.5,cy)); return ImageEnhance.Color(im).enhance(1.08)
def c(im,lines,y,col=NEG,s=44):
    d=ImageDraw.Draw(im); fo=ImageFont.truetype(FU,s); W=im.width
    for t in lines:
        w=d.textlength(t,font=fo); d.rounded_rectangle(((W-w)/2-24,y-10,(W+w)/2+24,y+s*1.5),radius=16,fill=col); d.text(((W-w)/2,y),t,font=fo,fill="white"); y+=int(s*1.75)
    return y
P=lambda n: os.path.join(PR,n); L=lambda n: os.path.join(FL,n); C=lambda n: os.path.join(FC,n)
S=[(P("premium-1.jpg"),0.55,[(["SE LIBERÓ EL DOMINGO!!"],ROJO,62),(["Domingo 3 de enero","30 grados y pileta","Hasta 15 personas"],NEG,44)],700),
   (C("casa-pileta-pasto.jpg"),0.6,[],0),
   (P("premium-3.jpg"),0.55,[(["Pileta, quincho y parrilla"],NEG,44)],1120),
   (C("casa-pileta-quincho.jpg"),0.6,[],0),
   (P("premium-8.jpg"),0.55,[],0),
   (C("casa-pileta-brindis.jpg"),0.95,[],0),
   (L("limpia-06.jpg"),0.55,[(["El primero que escribe","se lo lleva!!"],ROJO,48)],1000)]
for i,(f,cy,bl,y) in enumerate(S):
    im=foto(f,1080,1350,cy)
    for ls,col,s in bl: y=c(im,ls,y,col,s)+10
    im.save(os.path.join(A,f"s{i+1}.jpg"),quality=93)
for n,f,ls in [("h2",C("casa-pileta-quincho.jpg"),[(["Domingo 3 libre!!"],ROJO,60),(["¿Quién se anima?","Escribinos!"],NEG,46)]),
               ("h3",L("limpia-10.jpg"),[(["Último aviso"],ROJO,60),(["Domingo 3 libre","Hasta 15 personas","Escribinos ya!"],NEG,46)])]:
    im=foto(f,1080,1920,0.6); y=1050
    for l,col,s in ls: y=c(im,l,y,col,s)+20
    im.save(os.path.join(A,f"{n}.jpg"),quality=93)

im=foto(P("premium-1.jpg"),1080,1920); y=c(im,["SE LIBERÓ EL DOMINGO!!"],1000,ROJO,60)+20
c(im,["Domingo 3 de enero","Quinta para pasar el día","Pileta, quincho y parrilla","Escribinos y es tuya!"],y,NEG,46); im.save(os.path.join(A,"h1.jpg"),quality=93)
