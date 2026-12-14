import math, random, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance

W, H, FPS, DUR = 1080, 1920, 30, 22.0
N = int(DUR * FPS)
OUT = sys.argv[1]
PREVIEW = [int(x) for x in sys.argv[2].split(",")] if len(sys.argv) > 2 else None
U = "assets/fotos/"
F = "/usr/share/fonts/opentype/inter/"
def font(w, s): return ImageFont.truetype(F + f"Inter-{w}.otf", s)
fB = lambda s: font("Bold", s); fX = lambda s: font("ExtraBold", s); fM = lambda s: font("Medium", s)
ACC = (0, 160, 255); GOLD = (240, 195, 90); WHITE = (245, 248, 252); GREY = (175, 188, 205)

def ease(t): t = max(0, min(1, t)); return 1 - (1 - t) ** 3
def win(t, a, b): return (t - a) / (b - a)
def fade(t, a, b, fi=0.5, fo=0.5): return ease(win(t, a, a + fi)) * (1 - ease(win(t, b - fo, b)))

def cover(path, scale=1.18, fx=0.5, fy=0.5):
    im = (path if isinstance(path, Image.Image) else Image.open(path)).convert("RGB")
    tw, th = int(W * scale), int(H * scale)
    r = max(tw / im.width, th / im.height)
    im = im.resize((int(im.width * r) + 1, int(im.height * r) + 1), Image.LANCZOS)
    x = int((im.width - tw) * fx); y = int((im.height - th) * fy)
    return im.crop((x, y, x + tw, y + th))

def card(name, box, w):
    c = Image.open(U + name).convert("RGB").crop(box); h = int(c.height * w / c.width)
    return c.resize((w, h), Image.LANCZOS)
P_HOOK = cover(U + "placa_coronas_impresas.jpg", fy=0.45)
P_PLACA2 = cover(U + "placa_impresa_maroco_2.jpg", fy=0.5)
P_PLACA1 = cover(U + "placa_impresa_maroco_1.jpg", fy=0.5)
LOGO = Image.open("assets/logo_maroco.png")
def logo(w):
    return LOGO.resize((w, int(LOGO.height * w / LOGO.width)), Image.LANCZOS)
LOGO_BIG, LOGO_SM, LOGO_MD = logo(900), logo(430), logo(760)

def kb(img, p, z0=1.0, z1=1.12, dx=0.0):
    """Ken Burns: crop from oversized base and resize to W,H."""
    z = z0 + (z1 - z0) * p
    cw, ch = int(img.width / 1.18 / z * 1.18 / 1.18 * 1.0), 0
    cw = int(W * 1.18 / z); ch = int(H * 1.18 / z)
    cw = min(cw, img.width); ch = min(ch, img.height)
    cx = (img.width - cw) / 2 + dx * p * (img.width - cw) / 2
    cy = (img.height - ch) / 2
    return img.crop((int(cx), int(cy), int(cx) + cw, int(cy) + ch)).resize((W, H), Image.BILINEAR)

def grad_overlay(top=0, bot=200, strength=230):
    g = Image.new("L", (1, H))
    for y in range(H):
        k = y / H
        g.putpixel((0, y), int(top + (bot - top) * k))
    return g.resize((W, H))
G_BOT = Image.merge("RGBA", [Image.new("L", (W, H), 6)] * 3 + [grad_overlay(40, 235)])
G_FLAT = Image.new("RGBA", (W, H), (6, 10, 20, 175))

def ctext(d, y, txt, f, fill, a=1.0, dy=0, shadow=True):
    w = d.textlength(txt, font=f); x = (W - w) / 2
    al = int(255 * max(0, min(1, a)))
    if shadow: d.text((x + 3, y + dy + 4), txt, font=f, fill=(0, 0, 0, int(al * 0.6)))
    d.text((x, y + dy), txt, font=f, fill=fill + (al,))

def paste_alpha(im, sprite, xy, a):
    if a <= 0: return
    s = sprite.copy(); s.putalpha(s.getchannel("A").point(lambda v: int(v * a)))
    im.alpha_composite(s, xy)

def check(d, cx, cy, r, a):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(30, 200, 110, int(255 * a)))
    d.line([(cx - r * .45, cy), (cx - r * .1, cy + r * .38), (cx + r * .5, cy - r * .35)],
           fill=(255, 255, 255, int(255 * a)), width=max(4, r // 5), joint="curve")

def numdot(d, cx, cy, r, n, a, col):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col + (int(255 * a),))
    f = fX(int(r * 1.1)); tw = d.textlength(n, font=f); bb = f.getbbox(n)
    d.text((cx - tw / 2, cy - (bb[3] + bb[1]) / 2), n, font=f, fill=(10, 14, 22, int(255 * a)))

def tag(d, txt, y, col, a, fcol=(10, 14, 22)):
    f = fX(58); tw = d.textlength(txt, font=f)
    d.rounded_rectangle([(W - tw) / 2 - 40, y, (W + tw) / 2 + 40, y + 96], 48, fill=col + (int(245 * a),))
    ctext(d, y + 14, txt, f, fcol, a, shadow=False)



RED = (235, 70, 70)
def spec(d, t, st, b, y, num, label, value, sub=None):
    x = fade(t, st, b, .45, .4)
    if x <= 0: return
    x0 = 70 + int(90 * (1 - ease(win(t, st, st + .45))))
    hgt = 300 if sub else 250
    d.rounded_rectangle([x0, y, x0 + 940, y + hgt], 34, fill=(10, 18, 34, int(225 * x)), outline=ACC + (int(230 * x),), width=4)
    numdot(d, x0 + 85, y + 82, 48, num, x, GOLD)
    d.text((x0 + 165, y + 40), label, font=fM(46), fill=GREY + (int(255 * x),))
    d.text((x0 + 165, y + 105), value, font=fX(84), fill=WHITE + (int(255 * x),))
    if sub: d.text((x0 + 165, y + 215), sub, font=fB(42), fill=GOLD + (int(255 * x),))

P_PLACA2B = cover(U + "placa_impresa_maroco_2.jpg", fy=0.55)
P_SCAN = cover(U + "escaneres_lab_max_pros_intraoral.jpg")
P_FRES = cover(U + "fresadoras_maroco_linea.png", fy=0.4)
P_PUENTE = cover(U + "puente_impreso_slm.jpg")
BL = {k: v.filter(ImageFilter.GaussianBlur(26)) for k, v in dict(scan=P_SCAN, placa=P_PLACA1, fres=P_FRES, ten=P_PLACA2).items()}
C_SCAN = card("escaneres_lab_max_pros_intraoral.jpg", (0, 0, 1252, 596), 980)
C_FRES = card("fresadoras_maroco_linea.png", (0, 90, 1133, 1300), 470)
C_MCUBE = card("flyer_mcube_oscuro.png", (395, 380, 941, 900), 470)

def rcard(c, r=34):
    m = Image.new("L", c.size, 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, c.width - 1, c.height - 1], r, fill=255)
    s = c.convert("RGBA"); s.putalpha(m); return s
C_SCAN, C_FRES, C_MCUBE = rcard(C_SCAN), rcard(C_FRES), rcard(C_MCUBE)

def showcard(im, c, t, a, b, cx, y, z0=0.92, z1=1.0, d0=0.0):
    x = fade(t, a + d0, b, .45, .35)
    if x <= 0: return
    z = z0 + (z1 - z0) * ease(win(t, a + d0, a + d0 + .5)) + 0.03 * win(t, a, b)
    s = c.resize((int(c.width * z), int(c.height * z)), Image.BILINEAR)
    fr = Image.new("RGBA", (s.width + 16, s.height + 16), (0, 0, 0, 0))
    ImageDraw.Draw(fr).rounded_rectangle([0, 0, fr.width - 1, fr.height - 1], 40, fill=ACC + (255,))
    fr.alpha_composite(s, (8, 8))
    paste_alpha(im, fr, (int(cx - fr.width / 2), int(y)), x)

def chip(d, x0, y, txt, a, col=GOLD, fcol=(10, 14, 22), fs=64):
    f = fX(fs); tw = d.textlength(txt, font=f)
    d.rounded_rectangle([x0, y, x0 + tw + 70, y + fs + 50], (fs + 50) // 2, fill=col + (int(245 * a),))
    d.text((x0 + 35, y + 22), txt, font=f, fill=fcol + (int(255 * a),))

def step(d, t, a, b, n, title):
    x = fade(t, a, b, .35, .3)
    sc = 1.25 - .25 * ease(win(t, a, a + .4))
    chip(d, 70, 330, f"PASO {n}/3", x, ACC, WHITE, 54)
    f = fX(int(118 * sc)); d.text((70 + 3, 440 + 5), title, font=f, fill=(0, 0, 0, int(150 * x)))
    d.text((70, 440), title, font=f, fill=GOLD + (int(255 * x),))

def progress(d, t):
    # barra de progreso del flujo
    if not (3.0 <= t < 15.0): return
    a = fade(t, 3.0, 15.0, .3, .3); k = min(1, (t - 3.0) / 12.0)
    d.rounded_rectangle([70, 260, W - 70, 274], 7, fill=(255, 255, 255, int(70 * a)))
    d.rounded_rectangle([70, 260, 70 + int((W - 140) * k), 274], 7, fill=ACC + (int(255 * a),))

def cad(d, t, a, b):
    """Dibujo vectorial animado de una arcada (estilo pantalla de diseño CAD)."""
    x = fade(t, a, b, .35, .3)
    if x <= 0: return
    cx, cy, R = W // 2, 1180, 330
    d.rounded_rectangle([110, 760, W - 110, 1600], 36, fill=(6, 14, 30, int(215 * x)), outline=ACC + (int(220 * x),), width=4)
    for gx in range(150, W - 110, 60): d.line([(gx, 780), (gx, 1580)], fill=(0, 160, 255, int(35 * x)), width=1)
    for gy in range(800, 1600, 60): d.line([(130, gy), (W - 130, gy)], fill=(0, 160, 255, int(35 * x)), width=1)
    p = ease(win(t, a + .2, a + 2.2)); nt = 12
    for k in range(nt):
        if k / nt > p: break
        ang = math.pi * (0.08 + 0.84 * k / (nt - 1))
        tx = cx - R * math.cos(ang); ty = cy - 0.9 * R * math.sin(ang) + 120
        r = 44 if k in (0, 1, 10, 11) else 36 if k in (2, 3, 8, 9) else 30
        d.ellipse([tx - r, ty - r * 1.1, tx + r, ty + r * 1.1], outline=GOLD + (int(255 * x),), width=5)
        d.ellipse([tx - r * .45, ty - r * .5, tx + r * .45, ty + r * .5], outline=ACC + (int(200 * x),), width=3)
    if p > 0.95:
        xa = fade(t, a + 2.2, b, .3, .3)
        for k in range(1, nt - 1, 3):
            ang = math.pi * (0.08 + 0.84 * k / (nt - 1))
            tx = cx - R * math.cos(ang); ty = cy - 0.9 * R * math.sin(ang) + 120
            check(d, int(tx), int(ty - 70), 22, xa)

S = [(0, 3.0), (3.0, 7.0), (7.0, 10.6), (10.6, 15.0), (15.0, 18.2), (18.0, 22.0)]

def frame(i):
    t = i / FPS
    im = Image.new("RGBA", (W, H), (8, 12, 22, 255))
    bgs = [(P_PLACA2B, S[0], G_BOT, 1.0, 1.14), (BL["scan"], S[1], G_FLAT, 1.0, 1.06),
           (BL["placa"], S[2], G_FLAT, 1.0, 1.06), (BL["fres"], S[3], G_FLAT, 1.0, 1.06),
           (P_PUENTE, S[4], G_BOT, 1.0, 1.12), (BL["ten"], S[5], G_FLAT, 1.0, 1.06)]
    for img, (a, b), ov, z0, z1 in bgs:
        if a - 0.01 <= t <= b:
            al = ease(win(t, a, a + 0.25)) if a > 0 else 1
            frm = kb(img, win(t, a, b), z0, z1).convert("RGBA"); frm.alpha_composite(ov)
            im = frm if al >= 1 else Image.blend(im, frm, al)

    # tarjetas de foto (debajo del texto)
    showcard(im, C_SCAN, t, *S[1], W / 2, 900)
    a, b = S[3]
    showcard(im, C_FRES, t, a, b, W / 2 - 250, 800, d0=.3)
    showcard(im, C_MCUBE, t, a, b, W / 2 + 250, 800, d0=.9)

    o = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(o)
    if 3.0 <= t < 18.2:
        a = fade(t, 3.0, 18.2, 0.4, 0.3)
        pl = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dd = ImageDraw.Draw(pl)
        dd.rounded_rectangle([W - LOGO_SM.width - 70, 50, W - 30, 50 + LOGO_SM.height + 30], 26,
                             fill=(6, 10, 20, int(170 * a)))
        im.alpha_composite(pl)
        paste_alpha(im, LOGO_SM, (W - LOGO_SM.width - 50, 65), a)
    progress(d, t)

    # 0 gancho: el resultado primero
    a, b = S[0]
    if a <= t < b:
        la = fade(t, a, b, 0.5, 0.4)
        sc = 0.85 + 0.15 * ease(win(t, 0, 0.8))
        lg = LOGO_BIG.resize((int(LOGO_BIG.width * sc), int(LOGO_BIG.height * sc)), Image.LANCZOS)
        pan = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dp = ImageDraw.Draw(pan)
        dp.rounded_rectangle([60, 200, W - 60, 480], 40, fill=(6, 10, 20, int(190 * la)))
        im.alpha_composite(pan)
        paste_alpha(im, lg, ((W - lg.width) // 2, 340 - lg.height // 2), la)
        ha = fade(t, 0.1, b, 0.3, 0.4); dy = 30 * (1 - ease(win(t, .1, .5)))
        ctext(d, 1060, "Así se hace esto", fX(92), WHITE, ha, dy)
        ctext(d, 1170, "en tu propio laboratorio", fX(70), WHITE, ha, dy)
        x2 = fade(t, 0.9, b, .3, .4); s2 = 1.25 - .25 * ease(win(t, .9, 1.3))
        ctext(d, 1330, "en 3 pasos", fX(int(150 * s2)), GOLD, x2)
        ctext(d, 1560, "Flujo digital completo · MAROCO", fB(50), WHITE, fade(t, 1.3, b, .3, .4))

    # 1 escanear
    a, b = S[1]
    if a <= t < b:
        step(d, t, a, b, 1, "ESCANEAR")
        x3 = fade(t, a + .7, b)
        ctext(d, 1440, "Escáneres de laboratorio QScan", fB(54), WHITE, x3)
        ctext(d, 1520, "MAX 5.0 MP · PRO S 3.7 MP", fX(62), GOLD, x3)
        ctext(d, 1610, "+ escáner intraoral", fB(54), WHITE, fade(t, a + 1.1, b))

    # 2 diseñar
    a, b = S[2]
    if a <= t < b:
        step(d, t, a, b, 2, "DISEÑAR")
        cad(d, t, a + .2, b)
        ctext(d, 1650, "Diseño CAD de coronas, puentes y estructuras", fB(41), WHITE, fade(t, a + .5, b))

    # 3 fresar o imprimir
    a, b = S[3]
    if a <= t < b:
        x = fade(t, a, b, .35, .3); sc = 1.25 - .25 * ease(win(t, a, a + .4))
        chip(d, 70, 330, "PASO 3/3", x, ACC, WHITE, 54)
        f = fX(int(104 * sc))
        d.text((70, 440), "FRESAR", font=f, fill=GOLD + (int(255 * x),))
        xo = fade(t, a + .6, b, .3, .3)
        d.text((70 + d.textlength("FRESAR ", font=f), 440), "o", font=f, fill=WHITE + (int(255 * xo),))
        d.text((70, 560), "IMPRIMIR", font=f, fill=ACC + (int(255 * xo),))
        x1 = fade(t, a + .5, b); x2 = fade(t, a + 1.1, b)
        def lab(cx, y, s1, s2, al):
            for k, (s, f2, c) in enumerate([(s1, fX(42), GOLD), (s2, fB(34), WHITE)]):
                tw = d.textlength(s, font=f2); yy = y + k * 62
                d.text((cx - tw / 2 + 2, yy + 3), s, font=f2, fill=(0, 0, 0, int(150 * al)))
                d.text((cx - tw / 2, yy), s, font=f2, fill=c + (int(255 * al),))
        lab(W / 2 - 250, 1370, "Fresadoras MAROCO", "X3 · X5 · X51 · X8 PRO", x1)
        lab(W / 2 + 250, 1370, "Impresora SLM", "MCUBE de escritorio", x2)
        ctext(d, 1580, "+ polvo CoCrMoW 15–45 µm", fB(52), WHITE, fade(t, a + 1.6, b))

    # 4 resultado real
    a, b = S[4]
    if a <= t < b:
        x = fade(t, a, b)
        tag(d, "TRABAJO REAL IMPRESO", 330, GOLD, x)
        items = ["Coronas y puentes", "Estructuras metal-cerámica", "Esqueléticos y barras"]
        for k, txt in enumerate(items):
            st = a + .3 + k * .35; xx = fade(t, st, b, .4, .4)
            if xx <= 0: continue
            y = 1130 + k * 175; x0 = 90 + int(80 * (1 - ease(win(t, st, st + .4))))
            d.rounded_rectangle([x0, y, x0 + 900, y + 145], 40, fill=(10, 18, 34, int(225 * xx)), outline=ACC + (int(230 * xx),), width=3)
            check(d, x0 + 75, y + 72, 38, xx)
            d.text((x0 + 140, y + 42), txt, font=fB(54), fill=WHITE + (int(255 * xx),))

    # 5 CTA
    a, b = S[5]
    if t >= a:
        x = ease(win(t, a, a + .5))
        pan = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dp = ImageDraw.Draw(pan)
        dp.rectangle([0, 0, W, H], fill=(6, 10, 20, int(205 * x)))
        im.alpha_composite(pan)
        paste_alpha(im, LOGO_MD, ((W - LOGO_MD.width) // 2, 300), x)
        ctext(d, 620, "Arma tu flujo digital", fX(88), WHITE, x)
        ctext(d, 735, "Escáner · Fresadora · SLM", fX(66), GOLD, x)
        x2 = ease(win(t, a + .4, a + .9))
        pulse = 1 + 0.035 * math.sin((t - a) * 5) if t > a + .9 else 1
        bw, bh = int(900 * pulse), int(250 * pulse); by = 940
        d.rounded_rectangle([(W - bw) // 2, by, (W + bw) // 2, by + bh], 60, fill=(37, 211, 102, int(255 * x2)))
        ctext(d, by + 30, "Cotiza por WhatsApp", fB(48), WHITE, x2, shadow=False)
        ctext(d, by + 95, "988 691 137", fX(108), WHITE, x2, shadow=False)
        x3 = ease(win(t, a + .8, a + 1.3))
        ctext(d, 1290, "Asesoría, cotización y demostración", fM(44), GREY, x3)
        ctext(d, 1440, "MAROCO IMPORTACIONES S.A.C.", fB(48), WHITE, x3)
        ctext(d, 1510, "Láser Fusión 3D · Envíos a todo el Perú", fM(42), GOLD, x3)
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
