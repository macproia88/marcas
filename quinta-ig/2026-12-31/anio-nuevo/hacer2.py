"""31/12 noche y 1/1: más historias y carrusel (pedido de Juan: publicar más, como en Navidad). Sin precios."""
import os
from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageEnhance
A=os.path.dirname(os.path.abspath(__file__)); B=os.path.dirname(os.path.dirname(A))
FU=os.path.join(B,"alertas","fuentes"); FL=os.path.join(B,"fotos-limpias"); PR=os.path.join(B,"2026-12-23","premium"); FC=os.path.join(B,"fotos-casa")
NEG,ROJO,BL=(0,0,0),(196,22,28),(255,255,255)
def foto(p,W,H,cy=0.55):
    im=ImageOps.exif_transpose(Image.open(p)).convert("RGB"); im=ImageOps.fit(im,(W,H),Image.LANCZOS,centering=(0.5,cy)); return ImageEnhance.Color(im).enhance(1.05)
def cartel(im,lineas,y,caja=NEG,s=40):
    d=ImageDraw.Draw(im); fo=ImageFont.truetype(os.path.join(FU,"Poppins-Bold.ttf"),s); W=im.width
    for t in lineas:
        w=d.textlength(t,font=fo); d.rounded_rectangle(((W-w)/2-22,y-8,(W+w)/2+22,y+s*1.5),radius=14,fill=caja); d.text(((W-w)/2,y),t,font=fo,fill=BL); y+=int(s*1.75)
    return im
P=lambda n: os.path.join(PR,n); L=lambda n: os.path.join(FL,n); C=lambda n: os.path.join(FC,n)
g=lambda im,n: im.save(os.path.join(A,n),quality=93)
H=[("n1",P("premium-3.jpg"),["Esta noche brindamos...","¿y mañana pileta?"],ROJO),
   ("n2",L("limpia-07.jpg"),["¿Quién se suma","a la primera juntada del año?","Etiquetalo!"],NEG),
   ("n3",P("premium-2.jpg"),["Últimos minutos del 2026","Gracias por acompañarnos!!"],ROJO),
   ("n4",C("casa-pileta-noche.jpg"),["Arrancó el 2027!!","¿Primera escapada del año?"],ROJO),
   ("m1",P("premium-1.jpg"),["Buen día 2027!!","¿Resaca? Pileta."],ROJO),
   ("m2",L("limpia-05.jpg"),["Quinta para pasar el día","Findes libres en enero","Escribinos!"],NEG),
   ("m3",C("casa-pileta-parque.jpg"),["Casa con pileta propia","Del 25 al 29 de enero","Para 5 personas"],NEG),
   ("m4",P("premium-4.jpg"),["Etiquetá al amigo","que tiene que alquilarla"],NEG),
   ("m5",L("limpia-08.jpg"),["¿Domingo 10 con tu grupo?","Está libre!!","Escribinos y es tuya"],ROJO),
   ("m6",L("limpia-10.jpg"),["¿Para qué fecha","estás buscando quinta?","Escribinos!"],NEG),
   ("m7",P("premium-8.jpg"),["Gracias por este arranque de año!!","Quinta El Florido"],ROJO)]
for n,f,t,c in H:
    im=foto(f,1080,1920); cartel(im,t,1180,caja=c,s=46); g(im,f"{n}.jpg")
fc=[P("premium-1.jpg"),L("limpia-01.jpg"),L("limpia-02.jpg"),L("limpia-09.jpg"),P("premium-3.jpg")]
for i,f in enumerate(fc):
    im=foto(f,1080,1350)
    if i==0: cartel(im,["1 de enero...","¿Plan? Pileta, parrilla y sol","Hasta 15 personas","Etiquetá a tu grupo!"],830,caja=ROJO)
    if i==4: cartel(im,["Findes libres en enero","Escribinos y es tuya"],1020)
    g(im,f"e{i+1}.jpg")
