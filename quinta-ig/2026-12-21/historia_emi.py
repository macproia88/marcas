"""Historia: video de @elviajedeemiok en la quinta (2x) + promo martes 22 y miércoles 23 quinta de día $130.000 (pedido de Juan)."""
import os, subprocess
from PIL import Image, ImageDraw, ImageFont
A = os.path.dirname(os.path.abspath(__file__)); FU = os.path.join(A, "..", "alertas", "fuentes")
def f(s, n="Bold"): return ImageFont.truetype(os.path.join(FU, f"Poppins-{n}.ttf"), s)
W, H = 720, 1280; AMAR, NAR, BL, NEG = (255, 214, 0), (255, 112, 20), (255, 255, 255), (0, 0, 0)
im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
for y in range(420): d.line([(0, y), (W, y)], fill=(0, 0, 0, int(190 * (1 - y / 420))))
for y in range(H - 360, H): d.line([(0, y), (W, y)], fill=(0, 0, 0, int(200 * (y - H + 360) / 360)))
def c(y, t, fo, fill):
    w = d.textlength(t, font=fo); d.text(((W - w) / 2 + 3, y + 3), t, font=fo, fill=(0, 0, 0, 230)); d.text(((W - w) / 2, y), t, font=fo, fill=fill)
def pill(y, t, s, alto, fill):
    fo = f(s); w = d.textlength(t, font=fo)
    d.rounded_rectangle(((W - w) / 2 - 30, y, (W + w) / 2 + 30, y + alto), radius=alto // 2, fill=fill); d.text(((W - w) / 2, y + (alto - s * 1.25) / 2), t, font=fo, fill=BL)
pill(50, "MARTES 22 Y MIÉRCOLES 23", 32, 58, NAR)
c(125, "QUINTA DE DÍA", f(52), BL)
c(195, "$130.000", f(110), AMAR)
c(H - 255, "Pileta, quincho y parque · Gral. Rodríguez", f(28, "Regular"), BL)
pill(H - 205, "¡VENÍ YA!", 54, 92, NAR)
c(H - 90, "🎥 @elviajedeemiok".replace("🎥 ", "Video: "), f(24, "Regular"), BL)
im.save("/tmp/emi_ov.png")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(A, "emi-original.mp4"), "-i", "/tmp/emi_ov.png", "-filter_complex",
                "[0:v]crop=530:942:95:205,setpts=PTS/2,scale=720:1280,setsar=1,fps=30,eq=saturation=1.12:contrast=1.04[v];[v][1:v]overlay,format=yuv420p[o]",
                "-map", "[o]", "-an", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-profile:v", "high", "-preset", "veryfast", "-crf", "21",
                "-movflags", "+faststart", os.path.join(A, "historia-emi-promo.mp4")], check=True)
