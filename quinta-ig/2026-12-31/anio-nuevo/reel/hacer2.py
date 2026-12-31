"""Reel 1/1: 'POV: 1 de enero' con el video real 'así está hoy' de la quinta de día (recortado para sacar el cartel y el WhatsApp viejo)."""
import os, subprocess
from PIL import Image, ImageDraw, ImageFont
A=os.path.dirname(os.path.abspath(__file__)); B=os.path.dirname(os.path.dirname(os.path.dirname(A)))
FU=os.path.join(B,"alertas","fuentes"); V=os.path.join(B,"2026-11-14-asi-esta-hoy.mp4")
MUS=os.path.join(os.path.dirname(B),"herramientas-musica","biblioteca","fiestas","862.mp3")
W,H=1080,1920
textos=[(0,3.5,["POV: 1 de enero"]),(3.5,7.5,["Dormiste 3 horas..."]),(7.5,11.5,["y tu amigo consiguió","quinta con pileta"]),
        (11.5,15.5,["Arrancá el 2027 así"]),(15.5,99,["Quinta El Florido","Escribinos!"])]
fo=ImageFont.truetype(os.path.join(FU,"Poppins-Bold.ttf"),64)
for k,(a,b,ls) in enumerate(textos):
    im=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(im); y=250
    for t in ls:
        w=d.textlength(t,font=fo); d.rounded_rectangle(((W-w)/2-30,y-12,(W+w)/2+30,y+100),radius=20,fill=(196,22,28,240)); d.text(((W-w)/2,y),t,font=fo,fill="white"); y+=128
    im.save(f"/tmp/p{k}.png")
fc="[0:v]crop=1080:1060:0:580,setsar=1,fps=30,split[a][b];[a]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=30:3,eq=brightness=-0.08[bg];[bg][b]overlay=0:620,eq=saturation=1.15:contrast=1.04[v];"
cur="[v]"
for k,(a,b,_) in enumerate(textos): fc+=f"{cur}[{k+1}:v]overlay=0:0:enable='between(t,{a},{min(b,30)})'[o{k}];"; cur=f"[o{k}]"
fc+=f"{cur}format=yuv420p[vo];[{len(textos)+1}:a]afade=t=in:d=0.5,afade=t=out:st=17.5:d=1,volume=0.8[ao]"
cmd=["ffmpeg","-y","-v","error","-ss","2","-i",V]+sum([["-i",f"/tmp/p{k}.png"] for k in range(len(textos))],[])+["-i",MUS,"-filter_complex",fc,"-map","[vo]","-map","[ao]","-t","18.5",
 "-c:v","libx264","-profile:v","high","-preset","veryfast","-crf","21","-c:a","aac","-b:a","128k","-movflags","+faststart",os.path.join(A,"reel-1-enero.mp4")]
subprocess.run(cmd,check=True)
