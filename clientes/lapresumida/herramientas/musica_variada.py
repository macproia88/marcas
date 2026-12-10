"""Pistas instrumentales originales (sin derechos de terceros), un estilo distinto para cada reel.
Uso: python3 musica_variada.py salida.wav segundos estilo [semilla]
Estilos: tarantela, swing, bossa, polka, lofi, concurso, navidad, vals, folk, disco
"""
import sys, wave
import numpy as np

SR = 44100
out, DUR, EST = sys.argv[1], float(sys.argv[2]), sys.argv[3]
SEM = int(sys.argv[4]) if len(sys.argv) > 4 else 1
rng = np.random.default_rng(SEM)
N = int(SR * DUR); L, R = np.zeros(N), np.zeros(N)
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
T = lambda d: np.arange(max(1, int(d * SR))) / SR


def poner(s, t0, pan=0.0, g=1.0):
    i = int(t0 * SR)
    if i >= N or i < 0: return
    s = s[: N - i] * g; L[i:i + len(s)] += s * (1 - pan); R[i:i + len(s)] += s * (1 + pan)

# ---- instrumentos
def piano(m, d):
    t = T(d); f = hz(m)
    return sum(np.sin(2*np.pi*f*k*t)/k**1.3 for k in range(1, 6)) * np.exp(-t*3) * np.minimum(1, t/0.005) * 0.35
def pluck(m, d, brillo=0.5):  # Karplus-Strong (guitarra / mandolina)
    f = hz(m); p = int(SR / f); n = int(d * SR); buf = rng.uniform(-1, 1, p); s = np.zeros(n)
    for i in range(n):
        s[i] = buf[i % p]; buf[i % p] = brillo * buf[i % p] + (1 - brillo) * 0.996 * buf[(i + 1) % p] if brillo < 1 else buf[i % p]
        buf[i % p] = 0.498 * (buf[i % p] + buf[(i + 1) % p])
    return s * 0.5
def organo(notas, d, trem=5.0):
    t = T(d); s = sum(np.sin(2*np.pi*hz(m)*t) + 0.5*np.sin(4*np.pi*hz(m)*t) + 0.25*np.sign(np.sin(2*np.pi*hz(m)*t)) for m in notas)
    return s * (1 + 0.1*np.sin(2*np.pi*trem*t)) * np.minimum(1, t/0.05) * np.minimum(1, (d-t)/0.08) * 0.09
def bajo(m, d, pick=False):
    t = T(d); f = hz(m)
    return (np.sin(2*np.pi*f*t) + 0.4*np.sin(4*np.pi*f*t)*(1 if pick else 0.3)) * np.exp(-t*(5 if pick else 2.5)) * 0.45
def campana(m, d):
    t = T(d); f = hz(m)
    return (np.sin(2*np.pi*f*t) + 0.5*np.sin(2*np.pi*f*2.76*t) + 0.25*np.sin(2*np.pi*f*5.4*t)) * np.exp(-t*2.2) * 0.22
def pizz(m, d):
    t = T(min(d, .35)); f = hz(m)
    return (np.sin(2*np.pi*f*t) + 0.3*np.sin(4*np.pi*f*t)) * np.exp(-t*14) * 0.4
def synth(m, d):
    t = T(d); f = hz(m); s = 2*((f*t) % 1) - 1
    return s * np.exp(-t*4) * np.minimum(1, t/0.01) * 0.12
def bombo(): t = T(.25); return np.sin(2*np.pi*(50 + 90*np.exp(-t*30))*t) * np.exp(-t*12) * 0.9
def caja(): t = T(.18); return rng.uniform(-1, 1, len(t)) * np.exp(-t*25) * 0.35 + np.sin(2*np.pi*190*t)*np.exp(-t*30)*0.3
def hat(g=1): t = T(.05); return rng.uniform(-1, 1, len(t)) * np.exp(-t*80) * 0.15 * g
def chasquido(): t = T(.08); return rng.uniform(-1, 1, len(t)) * np.exp(-t*60) * 0.3
def cascabel(): t = T(.15); s = rng.uniform(-1, 1, len(t)) * np.exp(-t*20); return np.diff(np.r_[0, s]) * 0.25
def tic(): t = T(.03); return np.sin(2*np.pi*2400*t) * np.exp(-t*150) * 0.2

# ---- estilos: (bpm, pulsos por compás, tónica, progresión en grados, escala)
MAY, MEN = [0, 2, 4, 5, 7, 9, 11], [0, 2, 3, 5, 7, 8, 10]
EST_DEF = {
 "tarantela": (150, 6, 57, [0, 4, 0, 4, 5, 3, 4, 0], MEN),
 "swing": (112, 4, 53, [0, 5, 1, 4], MAY),
 "bossa": (88, 4, 55, [0, 1, 4, 0, 3, 4], MAY),
 "polka": (168, 2, 60, [0, 0, 4, 4, 4, 4, 0, 0], MAY),
 "lofi": (78, 4, 63, [0, 5, 3, 4], MAY),
 "concurso": (124, 4, 52, [0, 5, 3, 4], MEN),
 "navidad": (100, 3, 58, [0, 3, 4, 0, 5, 1, 4, 0], MAY),
 "vals": (100, 3, 62, [0, 4, 5, 3], MAY),
 "folk": (120, 4, 50, [0, 3, 0, 4], MAY),
 "disco": (118, 4, 57, [0, 5, 3, 4], MEN),
}
bpm, pc, ton, prog, esc = EST_DEF[EST]
ton += int(rng.integers(-2, 3)); bpm *= rng.uniform(0.96, 1.04); B = 60 / bpm
def grado(g, oct=0): return ton + esc[g % 7] + 12 * (g // 7 + oct)
def acorde(g): return [grado(g), grado(g + 2), grado(g + 4)]

t0, c = 0.0, 0
while t0 < DUR:
    g = prog[c % len(prog)]; ac = acorde(g); raiz = grado(g, -2)
    mel_on = c >= 1
    if EST == "tarantela":
        for b in range(6):
            poner(pluck(ac[b % 3] + 12, B, 0.5), t0 + b*B, -0.3, 0.7)
            if b in (0, 3): poner(bajo(raiz, B*1.5, True), t0 + b*B, 0.1)
            else: poner(organo(ac, B*0.6), t0 + b*B, 0.3, 0.7)
            if b % 3 == 0: poner(cascabel(), t0 + b*B, 0.4)
        if mel_on:
            for b in range(6): poner(pluck(grado(g + int(rng.choice([0, 2, 4, 7])), 1), B*0.9, 0.3), t0 + b*B, -0.1, 0.8)
    elif EST == "swing":
        for b in range(4):
            poner(bajo(grado(g + [0, 2, 4, 5][b], -2), B, True), t0 + b*B)
            poner(hat(), t0 + b*B, 0.3); poner(hat(0.6), t0 + (b + 0.66)*B, 0.3)
            if b % 2: poner(sum(piano(m, B*0.6) for m in ac), t0 + (b + 0.66)*B, -0.2, 0.6); poner(chasquido(), t0 + b*B, -0.4)
        if mel_on:
            for b in range(4):
                if rng.random() < 0.8: poner(piano(grado(g + int(rng.choice([0, 2, 4, 6])), 1), B*0.9), t0 + (b + (0.66 if rng.random() < .4 else 0))*B, 0.2, 0.8)
    elif EST == "bossa":
        for k, st in enumerate([0, 1.5, 3, 2.5]):
            poner(bajo(raiz + (7 if k % 2 else 0), B), t0 + [0, 1.5, 2, 3.5][k]*B, 0.0, 0.8)
        for st in [0, 1, 1.5, 2.5, 3]:
            poner(sum(pluck(m, B*0.7, .7) for m in ac) * 0.6, t0 + st*B, -0.3)
        for b in range(8): poner(hat(0.7), t0 + b*B/2, 0.4)
        if mel_on and c % 2 == 0:
            for b in range(4): poner(piano(grado(g + int(rng.choice([2, 4, 6, 7])), 1), B*1.6), t0 + b*B, 0.25, 0.7)
    elif EST == "polka":
        poner(bajo(raiz, B*0.8, True), t0); poner(bajo(raiz + 7, B*0.8, True), t0 + B)
        for b in (0.5, 1.5): poner(organo(ac, B*0.35), t0 + b*B, 0.3, 0.8)
        poner(bombo()*0.6, t0); poner(caja()*0.6, t0 + B)
        if mel_on:
            for k in range(4): poner(organo([grado(g + int(rng.choice([0, 2, 4, 7, 9])), 1)], B*0.45, 6), t0 + k*B/2, -0.25, 1.4)
    elif EST == "lofi":
        poner(bombo()*0.7, t0); poner(bombo()*0.5, t0 + 2.5*B); poner(caja()*0.5, t0 + B); poner(caja()*0.5, t0 + 3*B)
        for b in range(8): poner(hat(0.5), t0 + b*B/2 + (0.04 if b % 2 else 0), 0.3)
        poner(sum(piano(m, B*3.5) for m in ac + [grado(g + 6)]) * 0.5, t0, -0.2)
        poner(bajo(raiz, B*3.5), t0)
        if mel_on:
            for b in (0, 1.5, 2.5): poner(piano(grado(g + int(rng.choice([4, 6, 7, 9])), 1), B*1.5) * 0.7, t0 + b*B, 0.3)
    elif EST == "concurso":
        for b in range(8): poner(tic(), t0 + b*B/2, 0.5)
        poner(bombo()*0.5, t0); poner(bombo()*0.5, t0 + 2*B)
        for b in range(4): poner(pizz(grado(g, -1) + (0 if b % 2 == 0 else 7), B), t0 + b*B, -0.2)
        if mel_on:
            for b in range(8):
                if rng.random() < .7: poner(pizz(grado(g + int(rng.choice([0, 2, 4, 7])), 1), B/2), t0 + b*B/2, 0.25, 0.9)
    elif EST == "navidad":
        poner(bajo(raiz, B*0.9), t0)
        for b in (1, 2): poner(sum(piano(m, B*0.7) for m in ac) * 0.5, t0 + b*B, -0.2)
        for b in range(6): poner(cascabel()*0.7, t0 + b*B/2, 0.4)
        if mel_on:
            for b in range(3): poner(campana(grado(g + int(rng.choice([0, 2, 4, 7])), 1), B*2), t0 + b*B, 0.2, 0.9)
    elif EST == "vals":
        poner(bajo(raiz, B), t0)
        for b in (1, 2): poner(organo(ac, B*0.7), t0 + b*B, 0.3)
        if mel_on:
            for b in range(3): poner(pluck(grado(g + int(rng.choice([0, 2, 4, 7])), 1), B, 0.6), t0 + b*B, -0.3, 0.8)
    elif EST == "folk":
        for b in range(4):
            poner(sum(pluck(m, B*0.9, .6) for m in ac) * 0.5, t0 + b*B, -0.3); poner(pluck(ac[b % 3], B/2, .6)*0.4, t0 + (b + .5)*B, -0.3)
            if b % 2 == 0: poner(bajo(raiz, B*1.8), t0 + b*B)
            else: poner(chasquido(), t0 + b*B, 0.3)
        if mel_on:
            for b in range(4): poner(organo([grado(g + int(rng.choice([0, 2, 4])), 1)], B*0.9, 3), t0 + b*B, 0.3, 0.9)
    elif EST == "disco":
        for b in range(4):
            poner(bombo()*0.8, t0 + b*B); poner(hat(), t0 + (b + .5)*B, 0.3)
            if b % 2: poner(caja()*0.6, t0 + b*B)
            poner(bajo(raiz + (12 if b % 2 else 0), B/2, True), t0 + b*B); poner(bajo(raiz + 12, B/2, True)*0.7, t0 + (b + .5)*B)
        poner(sum(synth(m, B*0.4) for m in ac), t0 + 1.5*B, -0.2); poner(sum(synth(m, B*0.4) for m in ac), t0 + 3.5*B, -0.2)
        if mel_on:
            for b in range(4): poner(synth(grado(g + int(rng.choice([0, 2, 4, 7])), 1), B*0.9)*1.6, t0 + b*B, 0.25)
    t0 += pc * B; c += 1

st = np.stack([L, R], 1); st = st / (np.max(np.abs(st)) or 1) * 0.85
fade = int(SR * 1.2); st[-fade:] *= np.linspace(1, 0, fade)[:, None]; st[:int(SR*.05)] *= np.linspace(0, 1, int(SR*.05))[:, None]
with wave.open(out, "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((st * 32767).astype(np.int16).tobytes())
print("ok", EST, DUR)
