"""Reel ciclo 2 · día 2 – Impresora 3D SLM de escritorio MCUBE, formato "adivina con 3 pistas".
Máquina en silueta + palabras tapadas que se revelan en el beat; la respuesta llega con destello
y la máquina encendida. Nicho: labs que aún cuelan CoCr. La marca del fabricante se borra de la foto.
Uso: python3 tools/reel_mcube_pistas.py salida.mp4 [frames_preview,...] [dir_preview]"""
import cv2, numpy as np
import math, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS, DUR = 1080, 1920, 30, 23.0
N = int(DUR * FPS)
OUT = sys.argv[1]
PREVIEW = [int(x) for x in sys.argv[2].split(",")] if len(sys.argv) > 2 else None
U = "assets/fotos/"
F = "/usr/share/fonts/opentype/inter/"
def font(w, s): return ImageFont.truetype(F + f"Inter-{w}.otf", s)
fB = lambda s: font("Bold", s); fX = lambda s: font("ExtraBold", s); fM = lambda s: font("Medium", s)
ACC = (0, 160, 255); GOLD = (240, 195, 90); WHITE = (245, 248, 252); GREY = (175, 188, 205)

def ease(t): t = max(0, min(1, t)); return 1 - (1 - t) ** 3
def ease_io(t): t = max(0, min(1, t)); return t * t * (3 - 2 * t)
def win(t, a, b): return (t - a) / (b - a)
def fade(t, a, b, fi=0.5, fo=0.5): return ease(win(t, a, a + fi)) * (1 - ease(win(t, b - fo, b)))

def cover(src, scale=1.18, fx=0.5, fy=0.5):
    im = (Image.open(src) if isinstance(src, str) else src).convert("RGB")
    tw, th = int(W * scale), int(H * scale)
    r = max(tw / im.width, th / im.height)
    im = im.resize((int(im.width * r) + 1, int(im.height * r) + 1), Image.LANCZOS)
    x = int((im.width - tw) * fx); y = int((im.height - th) * fy)
    return im.crop((x, y, x + tw, y + th))


# --- máquina recortada (flyer oscuro), sin marca del fabricante ---
_c = cv2.imread(U + "flyer_mcube_oscuro.png")[350:1070, 341:941]
_m = np.zeros(_c.shape[:2], np.uint8); _m[96:138, 80:166] = 255
_c = cv2.inpaint(_c, _m, 5, cv2.INPAINT_TELEA)
_reg = cv2.GaussianBlur(_c, (0, 0), 6); _c[96:138, 80:166] = _reg[96:138, 80:166]
MACH = Image.fromarray(cv2.cvtColor(_c, cv2.COLOR_BGR2RGB)).resize((1200, 1440), Image.LANCZOS)
_poly = [(49, 74), (58, 67), (412, 21), (432, 24), (522, 92), (530, 104), (530, 187), (578, 184), (582, 190),
         (582, 340), (576, 345), (530, 347), (530, 640), (527, 668), (487, 672), (484, 652), (446, 664), (445, 698),
         (420, 703), (398, 698), (396, 670), (93, 640), (93, 668), (54, 670), (48, 638)]
_mk = Image.new("L", (2400, 2880), 0); ImageDraw.Draw(_mk).polygon([(x * 4, y * 4) for x, y in _poly], fill=255)
MASK = _mk.resize((1200, 1440), Image.LANCZOS).filter(ImageFilter.GaussianBlur(1.5))
MACH.putalpha(MASK)
_mm = Image.new("L", (1200, 1440), 255); ImageDraw.Draw(_mm).rounded_rectangle([236, 1170, 644, 1256], 20, fill=0)
_mm = _mm.filter(ImageFilter.GaussianBlur(10))  # tapa el nombre hasta la respuesta
MACH_H = Image.composite(MACH, MACH.filter(ImageFilter.GaussianBlur(45)), _mm); MACH_H.putalpha(MASK)
DARK = Image.merge("RGBA", [MACH_H.getchannel(c).point(lambda v, k=k: int(v * k)) for c, k in zip("RGB", (.10, .13, .20))] + [MASK])
def glow(color, size, a):
    g = Image.new("L", (270, 480), 0)
    ImageDraw.Draw(g).ellipse([135 - size, 240 - size * 1.2, 135 + size, 240 + size * 1.2], fill=int(255 * a))
    g = g.filter(ImageFilter.GaussianBlur(45)).resize((W, H), Image.BICUBIC)
    im = Image.new("RGBA", (W, H), color + (255,)); im.putalpha(g); return im
GL_B = glow(ACC, 95, .75); GL_G = glow(GOLD, 100, .6)
BASE = Image.new("RGBA", (W, H), (8, 14, 28, 255))

def machine(lit, w, cy, gold=0.0):
    """Máquina centrada en cy; lit 0 = silueta, 1 = encendida."""
    im = BASE.copy()
    im.alpha_composite(GL_B if gold <= 0 else Image.blend(GL_B, GL_G, gold), (0, 0))
    h = int(w * 1.2)
    s = (DARK if lit <= 0 else MACH if lit >= 1 else Image.blend(DARK, MACH_H, lit)).resize((w, h), Image.BILINEAR)
    x = (W - w) // 2 - int(w * .02); y = cy - h // 2
    tmp = Image.new("RGBA", (W, H), (0, 0, 0, 0)); tmp.paste(s, (x, y)); im.alpha_composite(tmp)
    return im

P_PLACA = cover(U + "placa_impresa_maroco_1.jpg", fy=0.5)
BL_PL = P_PLACA.filter(ImageFilter.GaussianBlur(24))
LOGO = Image.open("assets/logo_maroco.png").convert("RGBA")
def logo(w): return LOGO.resize((w, int(LOGO.height * w / LOGO.width)), Image.LANCZOS)
LOGO_BIG, LOGO_SM, LOGO_MD = logo(700), logo(400), logo(760)
def kb(img, p, z0=1.0, z1=1.12):
    z = z0 + (z1 - z0) * p
    cw = min(int(W * 1.18 / z), img.width); ch = min(int(H * 1.18 / z), img.height)
    cx = (img.width - cw) / 2; cy = (img.height - ch) / 2
    return img.crop((int(cx), int(cy), int(cx) + cw, int(cy) + ch)).resize((W, H), Image.BILINEAR)

def grad(top, bot):
    g = Image.new("L", (1, H))
    for y in range(H):
        k = y / H
        v = top * max(0, 1 - k / 0.22) + bot * max(0, (k - 0.55) / 0.45)
        g.putpixel((0, y), int(min(240, 25 + v)))
    return g.resize((W, H))
G_BOT = Image.merge("RGBA", [Image.new("L", (W, H), 6)] * 3 + [grad(130, 215)])
G_TOP = Image.merge("RGBA", [Image.new("L", (W, H), 6)] * 3 + [grad(230, 120)])
G_FLAT = Image.new("RGBA", (W, H), (6, 10, 20, 190))

def ctext(d, y, txt, f, fill, a=1.0, dy=0, shadow=True):
    w = d.textlength(txt, font=f); x = (W - w) / 2
    al = int(255 * max(0, min(1, a)))
    if shadow: d.text((x + 3, y + dy + 4), txt, font=f, fill=(0, 0, 0, int(al * 0.6)))
    d.text((x, y + dy), txt, font=f, fill=fill + (al,))

def paste_alpha(im, sprite, xy, a):
    if a <= 0: return
    s = sprite.copy(); s.putalpha(s.getchannel("A").point(lambda v: int(v * a)))
    im.alpha_composite(s, xy)

def pill(d, y, txt, a, col=ACC, f=None, solid=False):
    f = f or fB(58)
    w = d.textlength(txt, font=f); x0 = (W - w) / 2 - 50
    fill = col + (int(235 * a),) if solid else (6, 10, 20, int(215 * a))
    d.rounded_rectangle([x0, y, x0 + w + 100, y + 112], 56, fill=fill, outline=col + (int(255 * a),), width=4)
    d.text((x0 + 50, y + 22), txt, font=f, fill=WHITE + (int(255 * a),))


BEAT = 60 / 112
S = [(0, 5 * BEAT), (5 * BEAT, 17 * BEAT), (17 * BEAT, 23 * BEAT), (23 * BEAT, 29 * BEAT), (29 * BEAT, 35 * BEAT), (35 * BEAT, DUR)]
CLUES = [("Trabaja con", "POLVO METÁLICO"), ("Lo funde con", "LÁSER DE FIBRA"), ("Su formato es", "DE ESCRITORIO")]

def layer(im, frm, t, a0, dur=0.25):
    al = ease(win(t, a0, a0 + dur))
    return frm if al >= 1 else Image.blend(im, frm, al)

def redacted(d, y, txt, f, t, t_rev, a):
    """Palabra tapada por una barra dorada que se abre de izquierda a derecha."""
    w = d.textlength(txt, font=f); x0, x1 = (W - w) / 2 - 24, (W + w) / 2 + 24; h = f.size
    al = int(255 * a)
    r = ease_io(win(t, t_rev, t_rev + .35))
    if r > 0: d.text(((W - w) / 2, y), txt, font=f, fill=GOLD + (al,))
    if r < 1:
        xs = x0 + (x1 - x0) * r
        d.rectangle([xs, y - 2, x1, y + h * 1.2], fill=GOLD + (al,))
        if r == 0:
            q = "? ? ?"; qw = d.textlength(q, font=f)
            d.text(((W - qw) / 2, y), q, font=f, fill=(8, 14, 28, al))

def frame(i):
    t = i / FPS
    im = BASE.copy()
    if t < S[1][1]:
        p = t / S[1][1]
        lit = 0.16
        for k in range(3):  # cada pista enciende un poco la máquina
            lit += 0.09 * ease(win(t, S[1][0] + k * 4 * BEAT + 1.5 * BEAT, S[1][0] + k * 4 * BEAT + 2.5 * BEAT))
        if t < S[0][1]:  # parpadeos en el gancho
            lit += 0.30 * max(0, 1 - abs(t - 0.12) / .12) + 0.22 * max(0, 1 - abs(t - 4 * BEAT) / .15)
        im = machine(lit, int(900 + 120 * p), 830)
        im.alpha_composite(G_BOT)
    if S[2][0] - 0.01 <= t < S[2][1]:
        im = machine(1, int(880 + 40 * ease_io(win(t, *S[2]))), 745, ease(win(t, S[2][0], S[2][0] + .6)))
        im.alpha_composite(G_BOT)
    if S[3][0] - 0.01 <= t < S[3][1]:
        frm = kb(P_PLACA, win(t, *S[3]), 1.0, 1.12).convert("RGBA"); frm.alpha_composite(G_BOT)
        im = frm
    if S[4][0] - 0.01 <= t < S[4][1]:
        frm = kb(BL_PL, win(t, *S[4]), 1.0, 1.06).convert("RGBA"); frm.alpha_composite(G_FLAT)
        im = layer(im, frm, t, S[4][0])
    if t >= S[5][0] - 0.01:
        frm = machine(.22, int(1000 + 60 * win(t, *S[5])), 960); frm.alpha_composite(Image.new("RGBA", (W, H), (6, 10, 20, 165)))
        im = layer(im, frm, t, S[5][0], 0.3)
    for c in (S[2][0], S[3][0]):
        fl = max(0, 1 - abs(t - c) / 0.12)
        if fl > 0: im = Image.blend(im, Image.new("RGBA", (W, H), (255, 255, 255, 255)), 0.75 * fl)

    o = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(o)

    # logo en esquina
    if S[1][0] <= t < S[5][0]:
        a = fade(t, S[1][0], S[5][0], 0.4, 0.3)
        pl = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dd = ImageDraw.Draw(pl)
        dd.rounded_rectangle([W - LOGO_SM.width - 70, 50, W - 30, 50 + LOGO_SM.height + 30], 26, fill=(6, 10, 20, int(170 * a)))
        im.alpha_composite(pl)
        paste_alpha(im, LOGO_SM, (W - LOGO_SM.width - 50, 65), a)

    # 1 gancho (visible desde el primer fotograma: sirve de portada)
    a, b = S[0]
    if t < b:
        la = 1 - ease(win(t, b - .15, b))
        paste_alpha(im, LOGO_BIG, ((W - LOGO_BIG.width) // 2, 120), la)
        ctext(d, 1180, "¿Adivinas qué hace", fX(96), WHITE, la)
        ctext(d, 1292, "esta máquina?", fX(120), GOLD, la)
        pill(d, 1475, "Tienes 3 pistas", ease(win(t, .9, 1.2)) * la, solid=True, f=fB(60))

    # 2 pistas
    for k, (lead, word) in enumerate(CLUES):
        a = S[1][0] + k * 4 * BEAT; b = a + 4 * BEAT
        if a <= t < b:
            x = fade(t, a, b, .2, .15)
            pill(d, 1080, f"PISTA {k + 1} de 3", x, solid=True, f=fX(54))
            ctext(d, 1235, lead, fB(78), WHITE, x)
            redacted(d, 1350, word, fX(106), t, a + 1.5 * BEAT, x)
    if S[1][0] <= t < S[1][1]:
        x = fade(t, *S[1], .3, .2)
        for k in range(3):
            on = t >= S[1][0] + k * 4 * BEAT
            d.rounded_rectangle([240 + k * 205, 1535, 240 + k * 205 + 190, 1549], 7, fill=(GOLD if on else GREY) + (int((255 if on else 90) * x),))

    # 3 respuesta
    a, b = S[2]
    if a <= t < b:
        x = fade(t, a, b, .25, .2)
        ctext(d, 1255, "Impresora 3D de METAL", fX(78), WHITE, x)
        ctext(d, 1340, "MCUBE", fX(170), GOLD, x, 30 * (1 - ease(win(t, a, a + .4))))
        pill(d, 1555, "Tecnología SLM · de escritorio", fade(t, a + .5, b, .3, .2), solid=True, f=fB(52))

    # 4 resultado real
    a, b = S[3]
    if a <= t < b:
        x = fade(t, a, b, .25, .25)
        pan = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(pan).rounded_rectangle([60, 215, W - 60, 485], 40, fill=(6, 10, 20, int(205 * x)))
        im.alpha_composite(pan)
        ctext(d, 240, "Trabajos reales", fX(88), WHITE, x)
        ctext(d, 350, "impresos en SLM", fX(88), GOLD, x)

    # 5 dato
    a, b = S[4]
    if a <= t < b:
        x = fade(t, a, b, .35, .3)
        ctext(d, 400, "Con MCUBE, hasta", fB(80), WHITE, x)
        n = int(round(30 * ease(win(t, a + .1, a + 1.0))))
        ctext(d, 480, f"{n}%", fX(330), GOLD, x)
        ctext(d, 890, "más aprovechamiento", fX(84), WHITE, x)
        ctext(d, 990, "del material", fX(84), WHITE, x)
        for j, txt in enumerate(["Alimentación inferior del polvo", "Operación más limpia", "Bajo mantenimiento"]):
            st = a + .7 + j * .3
            pill(d, 1180 + j * 140, txt, fade(t, st, b, .3, .3), solid=True, f=fB(50))

    # 6 CTA
    a, b = S[5]
    if t >= a:
        x = ease(win(t, a, a + .4))
        paste_alpha(im, LOGO_MD, ((W - LOGO_MD.width) // 2, 230), x)
        ctext(d, 530, "¿Todavía cuelas tu CoCr?", fX(74), WHITE, x)
        ctext(d, 630, "Pide tu demostración", fX(82), GOLD, x)
        x2 = ease(win(t, a + .3, a + .7))
        pulse = 1 + 0.035 * math.sin((t - a) * 5) if t > a + .8 else 1
        bw, bh = int(900 * pulse), int(250 * pulse); by = 820
        d.rounded_rectangle([(W - bw) // 2, by, (W + bw) // 2, by + bh], 60, fill=(37, 211, 102, int(255 * x2)))
        ctext(d, by + 30, "Escríbenos por WhatsApp", fB(48), WHITE, x2, shadow=False)
        ctext(d, by + 95, "988 691 137", fX(112), WHITE, x2, shadow=False)
        x3 = ease(win(t, a + .6, a + 1.0))
        ctext(d, 1150, "Envíos a todo el Perú", fB(56), WHITE, x3)
        ctext(d, 1230, "Asesoría · Cotización · Demostración", fM(46), GREY, x3)
        ctext(d, 1410, "MAROCO IMPORTACIONES S.A.C.", fB(48), WHITE, x3)
        ctext(d, 1480, "Láser Fusión 3D · Lima, Perú", fM(44), GOLD, x3)
    im.alpha_composite(o)
    return im.convert("RGB")

if PREVIEW:
    for i in PREVIEW: frame(i).save(f"{sys.argv[3] if len(sys.argv) > 3 else '.'}/p_{i}.jpg", quality=85)
    sys.exit()
p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                      "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "19",
                      "-pix_fmt", "yuv420p", OUT], stdin=subprocess.PIPE)
for i in range(N): p.stdin.write(frame(i).tobytes())
p.stdin.close(); sys.exit(p.wait())
