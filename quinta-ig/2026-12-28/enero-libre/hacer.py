"""28/12: repetimos lo que funcionó (carrusel 'Enero en la quinta' 24/12: 220k vistas). Fotos reales + cartelito simple."""
import os, sys
B=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0,os.path.join(B,'2026-12-24'))
os.chdir(os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageEnhance
FU=os.path.join(B,"alertas","fuentes"); FL=os.path.join(B,"fotos-limpias"); PR=os.path.join(B,"2026-12-23","premium")
NEG,ROJO,BL=(0,0,0),(196,22,28),(255,255,255)
def foto(p,W,H,cy=0.55):
    im=ImageOps.exif_transpose(Image.open(p)).convert("RGB"); im=ImageOps.fit(im,(W,H),Image.LANCZOS,centering=(0.5,cy)); return ImageEnhance.Color(im).enhance(1.05)
def cartel(im,lineas,y,caja=NEG,s=40):
    d=ImageDraw.Draw(im); fo=ImageFont.truetype(os.path.join(FU,"Poppins-Bold.ttf"),s); W=im.width
    for t in lineas:
        w=d.textlength(t,font=fo); d.rounded_rectangle(((W-w)/2-22,y-8,(W+w)/2+22,y+s*1.5),radius=14,fill=caja); d.text(((W-w)/2,y),t,font=fo,fill=BL); y+=int(s*1.75)
    return im
P=lambda n: os.path.join(PR,n); L=lambda n: os.path.join(FL,n)
fs=[P("premium-1.jpg"),P("premium-8.jpg"),L("limpia-07.jpg"),P("premium-2.jpg"),P("premium-7.jpg"),L("hoy-caminito.jpg")]
carteles={0:(["Enero libre en la quinta!!","Lunes a jueves $150.000","Hasta 15 personas","Sale $10.000 por persona!!"],ROJO),
          1:(["Pileta, quincho y parrilla","Solo para tu grupo"],NEG),
          4:(["Casa con pileta propia","Libre del 23 al 29 de enero","Háblame!"],NEG),
          5:(["Etiquetá a tu grupo!","Las fechas vuelan"],NEG)}
for i,f in enumerate(fs):
    im=foto(f,1080,1350)
    if i in carteles: t,c=carteles[i]; cartel(im,t,830 if len(t)>2 else 1020,caja=c)
    im.save(f"c{i+1}.jpg",quality=93)
# historia
im=foto(P("premium-1.jpg"),1080,1920); cartel(im,["Enero libre en la quinta!!","Lunes a jueves $150.000","Hasta 15 personas","Escribinos!"],1180,caja=ROJO,s=46); im.save("h1.jpg",quality=93)
# 29/12: slide final con el sorteo
im=foto(os.path.join(B,"fotos-casa","casa-pileta-noche.jpg"),1080,1350,0.5)
cartel(im,["Seguinos!!","Si llegamos a 20.000","sorteamos 2 noches GRATIS","en la casa con pileta"],420,caja=ROJO,s=44); im.save("c7.jpg",quality=93)
