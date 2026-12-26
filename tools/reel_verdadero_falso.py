"""Reel ciclo 2 · día 10 – Mito vs realidad "El metal impreso no sirve para metal-cerámica",
formato "¿VERDADERO o FALSO?" (quiz con cuenta atrás 3·2·1 y respuesta FALSO en el beat).
Nicho: técnicos y estudiantes de prótesis dental. Solo fotos de trabajos reales impresos (sin marcas de proveedor).
Basado en tools/reel_referencia.py / reel_mito_metal_ceramica.py (mismo estilo).
Uso: python3 tools/reel_verdadero_falso.py salida.mp4 [frames_preview,...] [dir_preview]"""
import math, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS, DUR = 1080, 1920, 30, 21.5
N = int(DUR * FPS)
OUT = sys.argv[1]
PREVIEW = [int(x) for x in sys.argv[2].split(",")] if len(sys.argv) > 2 else None
U = "assets/fotos/"
F = "/usr/share/fonts/opentype/inter/"
def font(w, s): return ImageFont.truetype(F + f"Inter-{w}.otf", s)
fB = lambda s: font("Bold", s); fX = lambda s: font("ExtraBold", s); fM = lambda s: font("Medium", s)
ACC = (0, 160, 255); GOLD = (240, 195, 90); WHITE = (245, 248, 252); GREY = (175, 188, 205)
RED = (235, 70, 70); GREEN = (40, 200, 110); INK = (10, 14, 22)
BEAT = 60 / 112; BAR = 4 * BEAT

def ease(t): t = max(0, min(1, t)); return 1 - (1 - t) ** 3
def win(t, a, b): return (t - a) / (b - a)
def fade(t, a, b, fi=0.5, fo=0.5): return ease(win(t, a, a + fi)) * (1 - ease(win(t, b - fo, b)))

def cover(path, scale=1.18, fx=0.5, fy=0.5):
    im = Image.open(path).convert("RGB")
    tw, th = int(W * scale), int(H * scale)
    r = max(tw / im.width, th / im.height)
    im = im.resize((int(im.width * r) + 1, int(im.height * r) + 1), Image.LANCZOS)
    x = int((im.width - tw) * fx); y = int((im.height - th) * fy)
    return im.crop((x, y, x + tw, y + th))

def kb(img, p, z0=1.0, z1=1.12):
    z = z0 + (z1 - z0) * p
    cw = min(int(W * 1.18 / z), img.width); ch = min(int(H * 1.18 / z), img.height)
    cx = (img.width - cw) / 2; cy = (img.height - ch) / 2
    return img.crop((int(cx), int(cy), int(cx) + cw, int(cy) + ch)).resize((W, H), Image.BILINEAR)

P_PUENTE = cover(U + "puente_impreso_slm.jpg", fy=0.5)
P_CORONAS = cover(U + "placa_coronas_impresas.jpg", fy=0.45)
P_PLACA1 = cover(U + "placa_impresa_maroco_1.jpg", fy=0.5)
P_PLACA2 = cover(U + "placa_impresa_maroco_2.jpg", fy=0.5)
B_PLACA2 = P_PLACA2.filter(ImageFilter.GaussianBlur(24))
B_PUENTE = P_PUENTE.filter(ImageFilter.GaussianBlur(24))

LOGO = Image.open("assets/logo_maroco.png").convert("RGBA")
def logo(w): return LOGO.resize((w, int(LOGO.height * w / LOGO.width)), Image.LANCZOS)
LOGO_HOOK, LOGO_SM, LOGO_MD = logo(560), logo(430), logo(760)

def grad(top, bot):
    g = Image.new("L", (1, H))
    for y in range(H): g.putpixel((0, y), int(top + (bot - top) * y / H))
    return g.resize((W, H))
G_BOT = Image.merge("RGBA", [Image.new("L", (W, H), 6)] * 3 + [grad(70, 235)])
G_FLAT = Image.new("RGBA", (W, H), (6, 10, 20, 180))

def ctext(d, y, txt, f, fill, a=1.0, dy=0, shadow=True, x=None):
    w = d.textlength(txt, font=f); x = (W - w) / 2 if x is None else x - w / 2
    al = int(255 * max(0, min(1, a)))
    if shadow: d.text((x + 3, y + dy + 4), txt, font=f, fill=(0, 0, 0, int(al * 0.6)))
    d.text((x, y + dy), txt, font=f, fill=fill + (al,))

def paste_alpha(im, sprite, xy, a):
    if a <= 0: return
    s = sprite.copy(); s.putalpha(s.getchannel("A").point(lambda v: int(v * a)))
    im.alpha_composite(s, xy)

def check(d, cx, cy, r, a):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=GREEN + (int(255 * a),))
    d.line([(cx - r * .45, cy), (cx - r * .1, cy + r * .38), (cx + r * .5, cy - r * .35)],
           fill=(255, 255, 255, int(255 * a)), width=max(4, r // 5), joint="curve")

def xmark(d, cx, cy, r, a):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=RED + (int(255 * a),))
    k = r * .42; w = max(4, r // 5)
    d.line([(cx - k, cy - k), (cx + k, cy + k)], fill=(255, 255, 255, int(255 * a)), width=w)
    d.line([(cx - k, cy + k), (cx + k, cy - k)], fill=(255, 255, 255, int(255 * a)), width=w)

def pill(d, box, col, a, outline=None):
    d.rounded_rectangle(box, (box[3] - box[1]) // 2, fill=col + (int(245 * a),),
                        outline=(outline + (int(255 * a),)) if outline else None, width=5 if outline else 0)

# Escenas alineadas al compás (112 BPM → 1 compás = 2.14 s)
S = [(0, 2 * BAR), (2 * BAR, 4 * BAR), (4 * BAR, 6 * BAR), (6 * BAR, 8 * BAR), (8 * BAR, DUR)]
REVEAL = 2 * BAR - 2 * BEAT  # la respuesta cae en el beat 7 del compás 2 y se ve ~1 s

def frame(i):
    t = i / FPS
    im = Image.new("RGBA", (W, H), (8, 12, 22, 255))
    bgs = [(P_PUENTE, (0, REVEAL + .4), G_FLAT, 1.0, 1.10), (P_CORONAS, (REVEAL + .2, S[1][1]), G_BOT, 1.02, 1.14),
           (B_PLACA2, S[2], G_FLAT, 1.0, 1.06), (P_PLACA1, S[3], G_BOT, 1.0, 1.12), (B_PUENTE, S[4], G_FLAT, 1.0, 1.06)]
    for img, (a, b), ov, z0, z1 in bgs:
        if a - 0.01 <= t <= b:
            al = ease(win(t, a, a + 0.25)) if a > 0 else 1
            frm = kb(img, win(t, a, b), z0, z1).convert("RGBA"); frm.alpha_composite(ov)
            im = frm if al >= 1 else Image.blend(im, frm, al)
    o = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(o)

    # logo en esquina
    if S[1][0] <= t < S[4][0]:
        a = fade(t, S[1][0], S[4][0], 0.4, 0.3)
        pl = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dd = ImageDraw.Draw(pl)
        dd.rounded_rectangle([W - LOGO_SM.width - 70, 50, W - 30, 50 + LOGO_SM.height + 30], 26, fill=(6, 10, 20, int(170 * a)))
        im.alpha_composite(pl)
        paste_alpha(im, LOGO_SM, (W - LOGO_SM.width - 50, 65), a)

    # 0 gancho: ¿VERDADERO o FALSO?
    a, b = S[0]
    if t < b:
        la = 1 - ease(win(t, b - .2, b))
        paste_alpha(im, LOGO_HOOK, ((W - LOGO_HOOK.width) // 2, 70), la)
        ctext(d, 250, "TÉCNICO DENTAL:", fB(52), GOLD, la)
        sc = 1.25 - .25 * ease(win(t, 0, .35))
        f = fX(int(104 * sc))
        ctext(d, 330 - int(30 * (sc - 1)), "¿VERDADERO", f, WHITE, la)
        ctext(d, 450 - int(10 * (sc - 1)), "o FALSO?", f, WHITE, la)
        x = fade(t, .25, b + 1, .35, .3) * la; dy = 30 * (1 - ease(win(t, .25, .6)))
        d.rounded_rectangle([60, 650, W - 60, 1050], 44, fill=(6, 10, 20, int(215 * x)), outline=ACC + (int(230 * x),), width=4)
        ctext(d, 700, "“El metal impreso", fX(80), WHITE, x, dy)
        ctext(d, 800, "NO sirve para", fX(80), WHITE, x, dy)
        ctext(d, 905, "metal-cerámica”", fX(90), GOLD, x, dy)
        # botones V / F
        rev = t >= REVEAL
        k = ease(win(t, REVEAL, REVEAL + .25))
        bx = fade(t, .6, b + 1, .35, .3) * la
        dimV = 1 - .65 * k
        pill(d, [70, 1130, 520, 1290], (30, 60, 100), bx * dimV, outline=ACC)
        ctext(d, 1176, "VERDADERO", fX(52), WHITE, bx * dimV, shadow=False, x=295)
        fcol = RED if rev else (30, 60, 100)
        grow = 1 + .12 * math.sin(math.pi * min(1, k)) if rev else 1
        cx, cy, hw, hh = 785, 1210, 205 * grow, 80 * grow
        pill(d, [cx - hw, cy - hh, cx + hw, cy + hh], fcol, bx, outline=WHITE if rev else ACC)
        ctext(d, 1170, "FALSO", fX(int(62 * grow)), WHITE, bx, shadow=False, x=785)
        # cuenta atrás 3·2·1 en los beats previos a la respuesta
        if not rev:
            for n, st in ((3, REVEAL - 3 * BEAT), (2, REVEAL - 2 * BEAT), (1, REVEAL - BEAT)):
                if st <= t < st + BEAT:
                    p = win(t, st, st + BEAT); r = int(130 * (1.25 - .25 * ease(p * 3)))
                    d.ellipse([W // 2 - r, 1530 - r, W // 2 + r, 1530 + r], fill=GOLD + (235,))
                    d.arc([W // 2 - r - 14, 1530 - r - 14, W // 2 + r + 14, 1530 + r + 14], -90, -90 + 360 * (1 - p), fill=WHITE + (255,), width=10)
                    fn = fX(150); bb = fn.getbbox(str(n))
                    d.text((W // 2 - d.textlength(str(n), font=fn) / 2, 1530 - (bb[3] + bb[1]) / 2), str(n), font=fn, fill=INK + (255,))
            if t < REVEAL - 3 * BEAT:
                ctext(d, 1480, "Responde antes del 1…", fB(54), GREY, fade(t, .9, REVEAL - 3 * BEAT + .2, .3, .2))
        else:
            r = int(120 * (1.5 - .5 * ease(win(t, REVEAL, REVEAL + .3))))
            xmark(d, W // 2, 1530, r, ease(win(t, REVEAL, REVEAL + .15)) * la)

    # 1 FALSO → explicación
    a, b = S[1]
    if a <= t < b:
        x = fade(t, a, b, .3, .4)
        sc = 1.3 - .3 * ease(win(t, a, a + .3))
        f = fX(int(70 * sc)); tw = d.textlength("ES FALSO", font=f)
        d.rounded_rectangle([(W - tw) / 2 - 50, 300, (W + tw) / 2 + 50, 300 + 70 * sc + 50], 50, fill=RED + (int(245 * x),))
        ctext(d, 320, "ES FALSO", f, WHITE, x, shadow=False)
        x2 = fade(t, a + .35, b, .4, .4); dy = 30 * (1 - ease(win(t, a + .35, a + .8)))
        d.rounded_rectangle([60, 1120, W - 60, 1640], 44, fill=(6, 10, 20, int(205 * x2)))
        ctext(d, 1160, "El CoCrMoW impreso", fX(76), WHITE, x2, dy, shadow=False)
        ctext(d, 1255, "en SLM se usa para", fX(76), WHITE, x2, dy, shadow=False)
        x3 = fade(t, a + BAR - .1, b, .3, .4)
        sc3 = 1.1 - .1 * ease(win(t, a + BAR - .1, a + BAR + .2))
        bw = int(900 * sc3)
        d.rounded_rectangle([(W - bw) // 2, 1410, (W + bw) // 2, 1560], 70, fill=GOLD + (int(245 * x3),))
        ctext(d, 1440, "estructuras metal-cerámica", fX(int(60 * sc3)), INK, x3, shadow=False)

    # 2 por qué: el material
    a, b = S[2]
    if a <= t < b:
        x = fade(t, a, b, .4, .4)
        ctext(d, 300, "¿Por qué funciona?", fX(80), WHITE, x)
        ctext(d, 440, "POLVO METÁLICO", fM(50), GREY, x)
        ctext(d, 505, "CoCrMoW", fX(150), GOLD, x, 30 * (1 - ease(win(t, a, a + .5))))
        rows = [("Aleación", "Co · Cr · Mo · W"), ("Tamaño de partícula", "15 – 45 µm")]
        for k, (lab, val) in enumerate(rows):
            st = a + BEAT * (1 + 2 * k); xx = fade(t, st, b, .35, .4)
            if xx <= 0: continue
            y = 780 + k * 290; x0 = 70 + int(90 * (1 - ease(win(t, st, st + .4))))
            d.rounded_rectangle([x0, y, x0 + 940, y + 250], 34, fill=(10, 18, 34, int(225 * xx)), outline=ACC + (int(230 * xx),), width=4)
            check(d, x0 + 85, y + 125, 46, xx)
            d.text((x0 + 165, y + 40), lab, font=fM(46), fill=GREY + (int(255 * xx),))
            d.text((x0 + 165, y + 105), val, font=fX(84), fill=WHITE + (int(255 * xx),))
        x3 = fade(t, a + 5 * BEAT, b, .35, .4)
        d.rounded_rectangle([90, 1420, 990, 1560], 60, fill=ACC + (int(235 * x3),))
        ctext(d, 1452, "Alta resistencia y biocompatible", fB(50), WHITE, x3, shadow=False)

    # 3 trabajo real + aplicaciones, una por beat
    a, b = S[3]
    if a <= t < b:
        x = fade(t, a, b, .4, .4)
        f = fX(56); tw = d.textlength("TRABAJO REAL IMPRESO", font=f)
        d.rounded_rectangle([(W - tw) / 2 - 40, 300, (W + tw) / 2 + 40, 396], 48, fill=GOLD + (int(245 * x),))
        ctext(d, 314, "TRABAJO REAL IMPRESO", f, INK, x, shadow=False)
        ctext(d, 460, "Del mismo polvo salen:", fX(70), WHITE, x)
        items = ["Coronas y puentes", "Estructuras metal-cerámica", "Esqueléticos (PPR)", "Barras sobre implantes"]
        for k, txt in enumerate(items):
            st = a + .2 + k * BEAT; xx = fade(t, st, b, .3, .4)
            if xx <= 0: continue
            y = 1000 + k * 175; x0 = 90 + int(80 * (1 - ease(win(t, st, st + .35))))
            hi = k == 1
            d.rounded_rectangle([x0, y, x0 + 900, y + 145], 40, fill=(GOLD if hi else (10, 18, 34)) + (int(238 * xx),),
                                outline=ACC + (int(230 * xx),), width=0 if hi else 4)
            check(d, x0 + 75, y + 72, 38, xx)
            d.text((x0 + 140, y + 40), txt, font=fB(56 if len(txt) < 22 else 50), fill=(INK if hi else WHITE) + (int(255 * xx),))

    # 4 CTA
    a, b = S[4]
    if t >= a:
        x = ease(win(t, a, a + .5))
        pan = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(pan).rectangle([0, 0, W, H], fill=(6, 10, 20, int(200 * x)))
        im.alpha_composite(pan)
        paste_alpha(im, LOGO_MD, ((W - LOGO_MD.width) // 2, 260), x)
        ctext(d, 600, "¿Acertaste?", fX(96), WHITE, x)
        ctext(d, 715, "Comenta V o F", fX(84), GOLD, x)
        x2 = ease(win(t, a + .4, a + .9))
        pulse = 1 + 0.035 * math.sin((t - a) * 5) if t > a + .9 else 1
        bw, bh = int(900 * pulse), int(250 * pulse); by = 900
        d.rounded_rectangle([(W - bw) // 2, by, (W + bw) // 2, by + bh], 60, fill=(37, 211, 102, int(255 * x2)))
        ctext(d, by + 30, "Pregúntanos por WhatsApp", fB(46), WHITE, x2, shadow=False)
        ctext(d, by + 95, "988 691 137", fX(108), WHITE, x2, shadow=False)
        x3 = ease(win(t, a + .8, a + 1.3))
        ctext(d, 1250, "Asesoría, cotización y demostración", fM(44), GREY, x3)
        ctext(d, 1420, "MAROCO IMPORTACIONES S.A.C.", fB(48), WHITE, x3)
        ctext(d, 1490, "Láser Fusión 3D · Envíos a todo el Perú", fM(42), GOLD, x3)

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
