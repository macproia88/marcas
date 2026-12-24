"""Reel navideño 24/12: cocina de la casa -> abrís la puerta -> parque y pileta. Textos rojos, destellos, música de fiestas."""
import os, subprocess, random
from PIL import Image, ImageDraw, ImageFont
A=os.path.dirname(os.path.abspath(__file__)); B=os.path.dirname(os.path.dirname(A))
CA=os.path.join(B,"2026-12-15","casa-adentro"); FU=os.path.join(B,"alertas","fuentes")
MUS=os.path.join(os.path.dirname(B),"herramientas-musica","biblioteca","fiestas","505.mp3")
W,H=1080,1920
textos=[(0.0,3.2,["Esta Navidad..."]),(3.2,6.6,["Abrís la puerta","de la cocina y..."]),
        (6.6,9.6,["Fiestas en familia 🎄".replace(" 🎄","")," pileta, parrilla y sol "]),
        (9.6,12.2,["Despedida de año","con tus amigos"]),(12.2,99,["Casa libre del 4 al 8 de enero","Quinta El Florido · Háblame!"])]
fo=ImageFont.truetype(os.path.join(FU,"Poppins-Bold.ttf"),58)
random.seed(4)
for k,(a,b,ls) in enumerate(textos):
    im=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(im); y=1250
    for t in ls:
        t=t.strip(); w=d.textlength(t,font=fo)
        d.rounded_rectangle(((W-w)/2-30,y-12,(W+w)/2+30,y+92),radius=20,fill=(196,22,28,240))
        d.text(((W-w)/2,y),t,font=fo,fill="white"); y+=118
    # destellos dorados y estrellitas arriba
    for _ in range(26):
        x,yy=random.randint(30,W-30),random.randint(40,520); r=random.choice([3,4,6])
        d.ellipse((x-r,yy-r,x+r,yy+r),fill=(255,214,90,random.choice([150,200,255])))
    im.save(f"/tmp/t{k}.png")
# video: interior + salida pileta, vertical 1080x1920
inp=[os.path.join(CA,"video-interior.mp4"),os.path.join(CA,"video-salida-pileta.mp4")]
fc="[0:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,setsar=1,fps=30[v0];[1:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,setsar=1,fps=30[v1];[v0][v1]concat=n=2:v=1:a=0,eq=saturation=1.18:contrast=1.05:brightness=0.02,vignette=PI/5[b];"
cur="[b]"
for k,(a,bb,_) in enumerate(textos):
    fc+=f"{cur}[{k+2}:v]overlay=0:0:enable='between(t,{a},{min(bb,30)})'[o{k}];"; cur=f"[o{k}]"
fc+=f"{cur}format=yuv420p[vo];[{len(textos)+2}:a]afade=t=in:d=0.5,afade=t=out:st=12.6:d=1,volume=0.8[ao]"
cmd=["ffmpeg","-y","-v","error"]+sum([["-i",i] for i in inp],[])+sum([["-i",f"/tmp/t{k}.png"] for k in range(len(textos))],[])+["-i",MUS,
 "-filter_complex",fc,"-map","[vo]","-map","[ao]","-t","13.6","-c:v","libx264","-profile:v","high","-preset","veryfast","-crf","22","-c:a","aac","-b:a","128k","-movflags","+faststart",os.path.join(A,"reel-navidad-casa.mp4")]
subprocess.run(cmd,check=True)
