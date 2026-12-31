"""31/12: última semana libre de la casa (lun 25 al vie 29/1). Repite el formato del carrusel 'Enero libre' (fotos reales + cartelito). Sin precio (regla de Juan)."""
import os
B=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.chdir(os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageEnhance
FU=os.path.join(B,"alertas","fuentes"); FC=os.path.join(B,"fotos-casa")
NEG,ROJO,BL=(0,0,0),(196,22,28),(255,255,255)
def foto(p,W,H,cy=0.55):
    im=ImageOps.exif_transpose(Image.open(p)).convert("RGB"); im=ImageOps.fit(im,(W,H),Image.LANCZOS,centering=(0.5,cy)); return ImageEnhance.Color(im).enhance(1.05)
def cartel(im,lineas,y,caja=NEG,s=40):
    d=ImageDraw.Draw(im); fo=ImageFont.truetype(os.path.join(FU,"Poppins-Bold.ttf"),s); W=im.width
    for t in lineas:
        w=d.textlength(t,font=fo); d.rounded_rectangle(((W-w)/2-22,y-8,(W+w)/2+22,y+s*1.5),radius=14,fill=caja); d.text(((W-w)/2,y),t,font=fo,fill=BL); y+=int(s*1.75)
    return im
C=lambda n: os.path.join(FC,n)
fs=[C("casa-pileta-sol.jpg"),C("casa-frente-pileta.jpg"),C("casa-pileta-quincho.jpg"),C("casa-cocina-comedor.jpg"),C("casa-dormitorio.jpg"),C("casa-pileta-noche.jpg")]
carteles={0:(["Última semana libre!!","Casa con pileta propia","Lunes 25 al viernes 29 de enero","Para 5 personas"],ROJO),
          1:(["Pileta, quincho y parrilla","Solo para ustedes"],NEG),
          3:(["Cocina-comedor equipada"],NEG),
          5:(["Se va rápido!!","Escribinos y es tuya"],ROJO)}
for i,f in enumerate(fs):
    im=foto(f,1080,1350)
    if i in carteles: t,c=carteles[i]; cartel(im,t,830 if len(t)>2 else 1020,caja=c)
    im.save(f"c{i+1}.jpg",quality=93)
im=foto(C("casa-pileta-sol.jpg"),1080,1920); cartel(im,["Última semana libre en enero!!","Casa con pileta propia","Del 25 al 29 de enero","Escribinos!"],1180,caja=ROJO,s=46); im.save("h1.jpg",quality=93)
