"""Reel + historia 'faltan 3.430' para el sorteo 20k (28/12). Material real, Poppins, sin precio ni WhatsApp."""
import os, sys, subprocess
from PIL import Image, ImageDraw, ImageFilter
A = os.path.dirname(os.path.abspath(__file__)); Q = os.path.dirname(os.path.dirname(A))
sys.path.insert(0, os.path.join(Q, "2026-12-20", "reels"))
src = open(os.path.join(Q, "2026-12-20", "reels", "hacer.py")).read().split("# ---------- Reel A")[0]
src = src.replace('A = os.path.dirname(os.path.abspath(__file__))', f'A = "{os.path.join(Q,"2026-12-20","reels")}"')
exec(src); A = os.path.dirname(os.path.abspath(__file__))
FALTAN, SEG = "3.430", "16.570"
def foto(nombre, archivo, dur, carteles=()):
    im = Image.open(os.path.join(Q, "fotos-casa", archivo)).convert("RGB")
    bg = im.copy(); r = max(W / bg.width, H / bg.height); bg = bg.resize((int(bg.width*r)+1, int(bg.height*r)+1))
    bg = bg.crop(((bg.width-W)//2, (bg.height-H)//2, (bg.width-W)//2+W, (bg.height-H)//2+H)).filter(ImageFilter.GaussianBlur(28))
    r = W / im.width; fg = im.resize((W, int(im.height*r)), Image.LANCZOS)
    bg.paste(fg, (0, (H-fg.height)//2)); p = f"{T}/{nombre}.png"; bg.save(p)
    ins = ["-loop", "1", "-t", str(dur), "-i", p]; fc = f"[0:v]fps={FPS},format=rgba[v0]"; prev = "v0"
    for k, (png, a, b) in enumerate(carteles):
        ins += ["-i", png]; fc += f";[{prev}][{k+1}:v]overlay=0:0:enable='between(t,{a},{b})'[v{k+1}]"; prev = f"v{k+1}"
    out = f"{T}/{nombre}.mp4"
    subprocess.run(["ffmpeg","-v","error","-y",*ins,"-filter_complex",fc+f";[{prev}]format=yuv420p[o]","-map","[o]","-t",str(dur),
                    "-c:v","libx264","-preset","veryfast","-crf","20",out],check=True); return out
c1 = cartel("s1", [("Nos faltan "+FALTAN+" personas", 54, NEG), ("para regalar esto 👇".replace(" 👇",""), 50, NEG)], 190)
c2 = cartel("s2", [("2 noches GRATIS", 60, NEG), ("en la casa con pileta", 44, NEG)], 190)
c3 = cartel("s3", [("para vos y 4 más", 50, NEG)], 190)
c4 = cartel("s4", [("Es todo o nada:", 50, NEG), ("si no llegamos a 20.000", 44, NEG), ("antes del 31, nadie gana", 44, NEG)], 190)
c5 = cartel("s5", [("Seguinos", 58, NEG), ("y etiquetá con quién vendrías", 44, NEG)], 170)
c6 = cartel("s6", [("Compartilo: cada amigo", 44, NEG), ("que se suma te acerca", 44, NEG)], 170)
p = [clip("r1","pileta",0.2,3.4,1.0,[(c1,0,3.4)]),
     foto("r2","casa-pileta-noche.jpg",2.8,[(c2,0,2.8)]),
     foto("r3","casa-pileta-quincho.jpg",2.4,[(c3,0,2.4)]),
     clip("r4","camino",0,3.6,1.15,[(c4,0,3.6)]),
     clip("r5","parque",22,3.0,1.1,[(c5,0,3.0)]),
     clip("r6","pileta",8.3,3.2,1.0,[(c6,0.1,3.2)])]
unir(p, "energico/1077.mp3", 0, os.path.join(A, "reel-faltan-3430.mp4"))
# historia
im = Image.open(os.path.join(Q,"fotos-casa","casa-pileta-noche.jpg")).convert("RGB")
Hs, Ws = 1920, 1080; r = max(Ws/im.width, Hs/im.height); im = im.resize((int(im.width*r)+1,int(im.height*r)+1), Image.LANCZOS)
im = im.crop(((im.width-Ws)//2,(im.height-Hs)//2,(im.width-Ws)//2+Ws,(im.height-Hs)//2+Hs))
ov = Image.new("RGBA",(Ws,Hs),(0,0,0,0)); d = ImageDraw.Draw(ov)
d.rectangle((0,0,Ws,640),fill=(0,0,0,150)); d.rectangle((0,1380,Ws,Hs),fill=(0,0,0,150))
def ct(t,y,s,col=BL,n="Bold"):
    fo=f(s,n); w=d.textlength(t,font=fo); d.text(((Ws-w)/2,y),t,font=fo,fill=col)
ct("FALTAN",120,70,AMAR); ct(FALTAN,200,220,BL); ct("para regalar 2 noches gratis",470,54)
ct("Somos "+SEG+" · meta 20.000",1420,50,AMAR); ct("Seguinos y compartí esta historia",1510,50)
ct("Si no llegamos antes del 31, nadie gana",1600,42,BL,"Regular")
Image.alpha_composite(im.convert("RGBA"),ov).convert("RGB").save(os.path.join(A,"historia-faltan-3430.jpg"),quality=92)
