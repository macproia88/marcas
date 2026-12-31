"""31/12 Año Nuevo: mismo formato que Nochebuena (fotos reales + cartelito, sin precios). Carrusel día enero, foto Feliz 2027 y 7 historias."""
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
# Carrusel quinta de día enero
fc=[P("premium-8.jpg"),P("premium-3.jpg"),L("limpia-06.jpg"),P("premium-2.jpg"),L("limpia-10.jpg"),L("hoy-caminito.jpg")]
for i,f in enumerate(fc):
    im=foto(f,1080,1350)
    if i==0: cartel(im,["Arrancá el 2027 en la quinta!!","Findes libres en enero:","Domingos 10, 17, 24 y 31","Sábados 23 y 30","Etiquetá a tu grupo!"],760)
    if i==5: cartel(im,["Hasta 15 personas","Escribinos y es tuya"],1020,caja=ROJO)
    g(im,f"c{i+1}.jpg")
# Post Feliz 2027
im=foto(C("casa-pileta-brindis.jpg"),1080,1350); cartel(im,["Feliz 2027!!","Gracias por elegirnos este año","Quinta El Florido"],860,caja=ROJO,s=44); g(im,"d1.jpg")
H=[("s1",P("premium-1.jpg"),["Último día del 2026!!","¿Dónde arrancás el año?"],ROJO),
   ("s2",L("limpia-02.jpg"),["Enero...","¿en casa o en una quinta?","Respondé esta historia!"],NEG),
   ("s3",P("premium-4.jpg"),["¿Para qué fecha","estás buscando quinta?","Escribinos y te pasamos info"],NEG),
   ("s4",P("premium-8.jpg"),["Enero: quinta para pasar el día","Findes libres: 10, 17, 23, 24, 30 y 31","Etiquetá a tu grupo!"],NEG),
   ("s5",C("casa-pileta-parque.jpg"),["Última semana libre de la casa","Del 25 al 29 de enero","Escribinos!"],NEG),
   ("s6",C("casa-pileta-brindis.jpg"),["Feliz 2027!!","Gracias por este año","Quinta El Florido"],ROJO),
   ("s7",L("limpia-09.jpg"),["¿Ya planeaste enero?","Casa: 25 al 29","Quinta de día: findes libres"],NEG)]
for n,f,t,c in H:
    im=foto(f,1080,1920); cartel(im,t,1180,caja=c,s=46); g(im,f"{n}.jpg")
