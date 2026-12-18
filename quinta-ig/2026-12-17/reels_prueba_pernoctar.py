"""3 versiones del post que más seguidores trajo (Quinta para pernoctar, 25/11: 1.368 seguidores) como reels de prueba.
Mismo cuerpo, solo cambia el gancho del principio. Uso: python3 reels_prueba_pernoctar.py"""
import os, sys, subprocess
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(AQ, '..', '2026-12-15'))
import reel_casa_adentro as R
from PIL import Image, ImageDraw, ImageFilter
QI = R.QI; P = lambda n: os.path.join(R.TMP, n); C = lambda n: os.path.join(QI, '2026-12-15', 'casa-adentro', n)
FOTO = os.path.join(QI, 'fotos-limpias', 'limpia-09.jpg')
MUS = os.path.join(os.path.dirname(QI), 'herramientas-musica', 'biblioteca', 'alegre', '1063.mp3')
GANCHOS = {
    'a-pernoctar': (['Quinta para', 'pernoctar'], 'Llegás, te quedás a dormir y te olvidás de todo'),
    'b-dormir-aca': (['¿Te imaginás', 'dormir acá?'], 'Casa con pileta propia en General Rodríguez'),
    'c-sorteo': (['Sorteamos 2 noches', 'GRATIS acá'], 'Casa con pileta propia para 5 personas'),
}

def gancho(lineas, sub, path):
    W, H = R.W, R.H; im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im); y = 300
    for i, t in enumerate(lineas):
        fo = R.f(96 if i == 0 else 112); w = d.textlength(t, font=fo)
        d.rounded_rectangle(((W - w) / 2 - 40, y, (W + w) / 2 + 40, y + (140 if i else 125)), radius=34, fill=(255, 255, 255, 245) if i == 0 else (255, 112, 20, 245))
        d.text(((W - w) / 2, y + 8), t, font=fo, fill=(15, 40, 70) if i == 0 else (255, 255, 255)); y += 160
    fo = R.f(42, 'Regular'); w = d.textlength(sub, font=fo)
    d.rounded_rectangle(((W - w) / 2 - 28, y + 20, (W + w) / 2 + 28, y + 96), radius=24, fill=(0, 0, 0, 170)); d.text(((W - w) / 2, y + 30), sub, font=fo, fill=(255, 255, 255))
    im.save(path)

def cierre(path_png, out):
    W, H = R.W, R.H
    bg = Image.open(FOTO).convert('RGB'); s = max(W / bg.width, H / bg.height); bg = bg.resize((int(bg.width * s) + 1, int(bg.height * s) + 1))
    bg = bg.crop(((bg.width - W) // 2, (bg.height - H) // 2, (bg.width - W) // 2 + W, (bg.height - H) // 2 + H)).filter(ImageFilter.GaussianBlur(18))
    bg = Image.eval(bg, lambda v: int(v * 0.5)).convert('RGBA'); d = ImageDraw.Draw(bg)
    def c(t, y, fo, fill): w = d.textlength(t, font=fo); d.text(((W - w) / 2, y), t, font=fo, fill=fill)
    c('SORTEAMOS', 560, R.f(100), (255, 214, 0)); c('2 NOCHES GRATIS', 680, R.f(92), (255, 255, 255))
    c('en la casa con pileta para 5', 800, R.f(46, 'Regular'), (255, 255, 255))
    c('Si llegamos a 20.000 seguidores', 960, R.f(48), (255, 255, 255)); c('antes del 31/12', 1025, R.f(48), (255, 255, 255))
    t = 'Seguinos y etiquetá a tus amigos'; fo = R.f(50); w = d.textlength(t, font=fo)
    d.rounded_rectangle(((W - w) / 2 - 44, 1180, (W + w) / 2 + 44, 1280), radius=50, fill=(255, 112, 20)); d.text(((W - w) / 2, 1194), t, font=fo, fill=(255, 255, 255))
    c('@quintaelflorido', 1340, R.f(44, 'Regular'), (255, 255, 255))
    bg.convert('RGB').save(path_png.replace('.png', '.jpg'), quality=94)
    vacio = P('vacio.png'); Image.new('RGBA', (W, H), (0, 0, 0, 0)).save(vacio)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-loop', '1', '-t', '3.6', '-i', path_png.replace('.png', '.jpg'), '-i', vacio, '-filter_complex', f'[0:v][1:v]overlay=0:0,fps={R.FPS},format=yuv420p', '-frames:v', str(int(3.6 * R.FPS)), '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', out], check=True)

if __name__ == '__main__':
    R.cartel(['Pileta propia'], 1500, P('p2.png'), 'Salís de la casa y estás en el agua')
    R.cartel(['Duermen 5'], 1500, P('p3.png'), 'Camas grandes, ventilador y luz natural')
    R.cartel(['Cocina comedor'], 1500, P('p4.png'), 'Heladera, mesa y cocina')
    R.seg_video(C('video-salida-pileta.mp4'), 0, 4.0, P('p2.png'), P('b2.mp4'))
    R.seg_pan(C('habitacion-a-alfombra.jpg'), 3.4, P('p3.png'), P('b3.mp4'), 350, 2576, 1)
    R.seg_pan(C('comedor-editada-luz.jpg'), 3.0, P('p4.png'), P('b4.mp4'), 400, 2300, -1)
    cierre(P('cierre.png'), P('b5.mp4'))
    for k, (lin, sub) in GANCHOS.items():
        gancho(lin, sub, P(f'g-{k}.png')); R.seg_foto(FOTO, 3.4, P(f'g-{k}.png'), P(f'b1-{k}.mp4'))
        segs = [P(f'b1-{k}.mp4'), P('b2.mp4'), P('b3.mp4'), P('b4.mp4'), P('b5.mp4')]
        open(P('l.txt'), 'w').write(''.join(f"file '{s}'\n" for s in segs))
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', P('l.txt'), '-c', 'copy', P('v.mp4')], check=True)
        dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', P('v.mp4')], capture_output=True, text=True).stdout)
        out = os.path.join(AQ, 'prueba', f'reel-prueba-{k}.mp4')
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', P('v.mp4'), '-i', MUS, '-filter_complex', f'[1:a]atrim=0:{dur},afade=t=in:d=0.3,afade=t=out:st={dur-1.2}:d=1.2,volume=0.8[a]', '-map', '0:v', '-map', '[a]', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '160k', '-movflags', '+faststart', out], check=True)
        print(out, dur)
