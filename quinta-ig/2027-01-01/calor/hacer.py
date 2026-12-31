"""1/1: repetir lo que mejor rindió (carruseles de calor 'Vení a descansar', 1/1/2026 = 263 mil cuentas; '2 opciones' 27/12/2025 = 641 mil).
Temperaturas del pronóstico real de Gral. Rodríguez (31/12): sáb 29°, dom 30°, lun 31°, mar 30°. Sin precio salvo que Juan lo pida."""
import os
from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageEnhance
A=os.path.dirname(os.path.abspath(__file__)); B=os.path.dirname(os.path.dirname(A))
FU=os.path.join(B,"alertas","fuentes"); FL=os.path.join(B,"fotos-limpias"); PR=os.path.join(B,"2026-12-23","premium"); FC=os.path.join(B,"fotos-casa")
NEG,ROJO,BL=(0,0,0),(196,22,28),(255,255,255)
def foto(p,W,H,cy=0.55):
    im=ImageOps.exif_transpose(Image.open(p)).convert("RGB"); im=ImageOps.fit(im,(W,H),Image.LANCZOS,centering=(0.5,cy)); return ImageEnhance.Color(im).enhance(1.08)
def cartel(im,lineas,y,caja=NEG,s=40):
    d=ImageDraw.Draw(im); fo=ImageFont.truetype(os.path.join(FU,"Poppins-Bold.ttf"),s); W=im.width
    for t in lineas:
        w=d.textlength(t,font=fo); d.rounded_rectangle(((W-w)/2-22,y-8,(W+w)/2+22,y+s*1.5),radius=14,fill=caja); d.text(((W-w)/2,y),t,font=fo,fill=BL); y+=int(s*1.75)
    return im
P=lambda n: os.path.join(PR,n); L=lambda n: os.path.join(FL,n); C=lambda n: os.path.join(FC,n)
g=lambda im,n: im.save(os.path.join(A,n),quality=93)
# Carrusel A: calor
fa=[P("premium-8.jpg"),P("premium-3.jpg"),L("limpia-06.jpg"),P("premium-1.jpg"),L("limpia-02.jpg"),L("hoy-caminito.jpg")]
for i,f in enumerate(fa):
    im=foto(f,1080,1350)
    if i==0: cartel(im,["Se vienen 31 grados!!","Vení a descansar a la quinta","Lunes 4, martes 5, jueves 7 y viernes 8","Hasta 15 personas · Háblame!"],760,caja=ROJO,s=42)
    if i==2: cartel(im,["Pileta, quincho y parrilla"],1100)
    if i==5: cartel(im,["A 600 m de la autopista","Escribinos y es tuya"],1020,caja=ROJO)
    g(im,f"a{i+1}.jpg")
# Carrusel B: 2 opciones
fb=[P("premium-2.jpg"),C("casa-pileta-parque.jpg"),C("casa-cocina-comedor.jpg"),P("premium-4.jpg"),L("limpia-10.jpg"),C("casa-pileta-noche.jpg")]
for i,f in enumerate(fb):
    im=foto(f,1080,1350)
    if i==0: cartel(im,["Tenemos 2 opciones!!","Una con casa para dormir","y otra para pasar el día","Enero con calor: vení a descansar"],760,caja=ROJO,s=42)
    if i==1: cartel(im,["Opción 1: casa con pileta propia","Duermen 5 · 25 al 29 de enero"],1020)
    if i==3: cartel(im,["Opción 2: quinta de día","Hasta 15 personas"],1020)
    if i==5: cartel(im,["¿Cuál elegís?","Escribinos!"],1020,caja=ROJO)
    g(im,f"b{i+1}.jpg")
