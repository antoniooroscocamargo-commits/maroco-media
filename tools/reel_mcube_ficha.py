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
    im = Image.open(path).convert("RGB")
    tw, th = int(W * scale), int(H * scale)
    r = max(tw / im.width, th / im.height)
    im = im.resize((int(im.width * r) + 1, int(im.height * r) + 1), Image.LANCZOS)
    x = int((im.width - tw) * fx); y = int((im.height - th) * fy)
    return im.crop((x, y, x + tw, y + th))

def card(name, box, w):
    c = Image.open(U + name).convert("RGB").crop(box); h = int(c.height * w / c.width)
    return c.resize((w, h), Image.LANCZOS)
C_MCUBE = card("flyer_mcube_oscuro.png", (395, 380, 941, 900), 540)
C_POLVO = card("estante_frascos_5kg.png", (60, 40, 1140, 1060), 560)
P_HOOK = cover(U + "placa_coronas_impresas.jpg", fy=0.45)
P_PLACA2 = cover(U + "placa_impresa_maroco_2.jpg", fy=0.5)
P_PLACA1 = cover(U + "placa_impresa_maroco_1.jpg", fy=0.5)
P_PUENTE = cover(U + "puente_impreso_slm.jpg")
BLUR = {k: v.filter(ImageFilter.GaussianBlur(22)) for k, v in dict(placa=P_PLACA2, puente=P_PUENTE).items()}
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


DARK = Image.new("RGBA", (W, H), (14, 18, 26, 255))

C_PRINT = card("flyer_mcube_claro.png", (495, 160, 935, 640), 640)
C_FEED = card("flyer_mcube_claro.png", (36, 928, 377, 1126), 700)
P_BRIDGE = cover(U + "puente_impreso_slm.jpg", fy=0.5)
P_CORONAS = cover(U + "placa_coronas_impresas.jpg", fy=0.45)
BLUR2 = {k: v.filter(ImageFilter.GaussianBlur(24)) for k, v in
         dict(placa=P_PLACA2, puente=P_PUENTE, coronas=P_CORONAS).items()}

def showcard2(im, c, t, a, b, X, Y, z0=1.0, z1=1.06):
    x = fade(t, a, b, .45, .35); p = win(t, a, b); z = z0 + (z1 - z0) * p
    cc = c.resize((int(c.width * z), int(c.height * z)), Image.BILINEAR).convert("RGBA")
    m = Image.new("L", cc.size, 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, cc.width, cc.height], 36, fill=255)
    cc.putalpha(m)
    X = X - cc.width // 2; Y = Y - cc.height // 2 + int(30 * (1 - ease(win(t, a, a + .5))))
    fr = Image.new("RGBA", (W, H), (0, 0, 0, 0)); df = ImageDraw.Draw(fr)
    df.rounded_rectangle([X - 7, Y - 7, X + cc.width + 7, Y + cc.height + 7], 42, fill=GOLD + (int(230 * x),))
    im.alpha_composite(fr)
    paste_alpha(im, cc, (X, Y), x)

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

S = [(0, 3.2), (3.0, 6.8), (6.6, 10.8), (10.6, 14.6), (14.4, 17.8), (17.6, 22.0)]

def frame(i):
    t = i / FPS
    im = Image.new("RGBA", (W, H), (8, 12, 22, 255))
    bgs = [(P_BRIDGE, S[0], G_BOT, 1.0, 1.12), (BLUR2["coronas"], S[1], G_FLAT, 1.0, 1.06),
           (BLUR2["placa"], S[2], G_FLAT, 1.06, 1.0), (BLUR2["puente"], S[3], G_FLAT, 1.0, 1.06),
           (P_PLACA1, S[4], G_BOT, 1.0, 1.10), (BLUR2["placa"], S[5], G_FLAT, 1.0, 1.06)]
    for img, (a, b), ov, z0, z1 in bgs:
        if a - 0.01 <= t <= b:
            al = ease(win(t, a, a + 0.25)) if a > 0 else 1
            frm = kb(img, win(t, a, b), z0, z1).convert("RGBA"); frm.alpha_composite(ov)
            im = frm if al >= 1 else Image.blend(im, frm, al)
    o = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(o)

    if 3.0 <= t < 17.8:
        a = fade(t, 3.0, 17.8, 0.4, 0.3)
        pl = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dd = ImageDraw.Draw(pl)
        dd.rounded_rectangle([W - LOGO_SM.width - 70, 50, W - 30, 50 + LOGO_SM.height + 30], 26,
                             fill=(6, 10, 20, int(170 * a)))
        im.alpha_composite(pl)
        paste_alpha(im, LOGO_SM, (W - LOGO_SM.width - 50, 65), a)

    # 0 gancho
    a, b = S[0]
    if a <= t < b:
        la = fade(t, a, b, 0.6, 0.4)
        sc = 0.85 + 0.15 * ease(win(t, 0, 0.8))
        lg = LOGO_BIG.resize((int(LOGO_BIG.width * sc), int(LOGO_BIG.height * sc)), Image.LANCZOS)
        pan = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dp = ImageDraw.Draw(pan)
        dp.rounded_rectangle([60, 200, W - 60, 480], 40, fill=(6, 10, 20, int(190 * la)))
        im.alpha_composite(pan)
        paste_alpha(im, lg, ((W - lg.width) // 2, 340 - lg.height // 2), la)
        ha = fade(t, 0.1, b, 0.3, 0.4); dy = 30 * (1 - ease(win(t, .1, .5)))
        ctext(d, 1150, "¿Sigues tercerizando", fX(88), WHITE, ha, dy)
        ctext(d, 1260, "tus estructuras", fX(88), WHITE, ha, dy)
        ctext(d, 1370, "de metal?", fX(104), GOLD, ha, dy)
        x2 = fade(t, 0.8, b, .4, .4)
        d.rounded_rectangle([110, 1560, 970, 1680], 60, fill=ACC + (int(235 * x2),))
        ctext(d, 1580, "Mira esta ficha en 15 s ↓", fB(58), WHITE, x2, shadow=False)

    # 1 producto
    a, b = S[1]
    if a <= t < b:
        x = fade(t, a, b)
        ctext(d, 280, "Impresora 3D SLM", fB(66), WHITE, x, 30 * (1 - ease(win(t, a, a + .5))))
        ctext(d, 360, "de escritorio", fB(66), WHITE, x, 30 * (1 - ease(win(t, a, a + .5))))
        showcard2(im, C_PRINT, t, a, b, W // 2, 900)
        x2 = fade(t, a + .4, b)
        ctext(d, 1300, "MCUBE", fX(150), GOLD, x2)
        d.rounded_rectangle([120, 1500, 960, 1610], 55, fill=(6, 10, 20, int(200 * x2)), outline=ACC + (int(230 * x2),), width=3)
        ctext(d, 1520, "Fusión láser de polvo metálico", fB(50), WHITE, x2, shadow=False)

    # 2 datos 1-2
    a, b = S[2]
    if a <= t < b:
        ctext(d, 330, "FICHA TÉCNICA", fX(92), WHITE, fade(t, a, b))
        spec(d, t, a + .3, b, 560, "1", "Volumen de construcción", "Φ100 × 80 mm")
        spec(d, t, a + 1.0, b, 880, "2", "Láser de fibra", "300 W / 500 W")
        x3 = fade(t, a + 1.7, b)
        ctext(d, 1300, "Formato de escritorio", fB(60), GOLD, x3)
        ctext(d, 1385, "para tu laboratorio", fB(60), WHITE, x3)

    # 3 datos 3-4
    a, b = S[3]
    if a <= t < b:
        ctext(d, 330, "FICHA TÉCNICA", fX(92), WHITE, fade(t, a, b))
        spec(d, t, a + .2, b, 470, "3", "Espesor de capa", "20 – 60 µm", "Ajustable")
        spec(d, t, a + .9, b, 800, "4", "Alimentación", "Inferior", "Dosificación precisa del polvo")
        x3 = fade(t, a + 1.6, b)
        if x3 > 0:
            showcard2(im, C_FEED, t, a + 1.6, b, W // 2, 1330, 1.0, 1.03)
            d.rounded_rectangle([90, 1560, 990, 1720], 50, fill=GOLD + (int(240 * x3),))
            ctext(d, 1576, "Hasta 30% más", fX(54), (10, 14, 22), x3, shadow=False)
            ctext(d, 1646, "aprovechamiento del material", fB(44), (10, 14, 22), x3, shadow=False)

    # 4 aplicaciones (foto real)
    a, b = S[4]
    if a <= t < b:
        x = fade(t, a, b)
        tag(d, "TRABAJO REAL IMPRESO", 300, GOLD, x)
        for k, txt in enumerate(["Prótesis metálicas", "Estructuras complejas", "Implantología", "Diseños reticulares"]):
            st = a + .3 + k * .3; xx = fade(t, st, b, .4, .4)
            y = 1000 + k * 165
            d.rounded_rectangle([130, y, 950, y + 130], 65, fill=ACC + (int(235 * xx),))
            ctext(d, y + 32, txt, fB(56), WHITE, xx, shadow=False)

    # 5 CTA
    a, b = S[5]
    if t >= a:
        x = ease(win(t, a, a + .5))
        pan = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dp = ImageDraw.Draw(pan)
        dp.rectangle([0, 0, W, H], fill=(6, 10, 20, int(205 * x)))
        im.alpha_composite(pan)
        paste_alpha(im, LOGO_MD, ((W - LOGO_MD.width) // 2, 300), x)
        ctext(d, 640, "IMPRIME TU METAL", fX(90), WHITE, x)
        ctext(d, 745, "EN TU LABORATORIO", fX(90), GOLD, x)
        x2 = ease(win(t, a + .4, a + .9))
        pulse = 1 + 0.035 * math.sin((t - a) * 5) if t > a + .9 else 1
        bw, bh = int(900 * pulse), int(250 * pulse); by = 930
        d.rounded_rectangle([(W - bw) // 2, by, (W + bw) // 2, by + bh], 60, fill=(37, 211, 102, int(255 * x2)))
        ctext(d, by + 30, "WhatsApp / Llamadas", fB(46), WHITE, x2, shadow=False)
        ctext(d, by + 95, "988 691 137", fX(108), WHITE, x2, shadow=False)
        x3 = ease(win(t, a + .8, a + 1.3))
        ctext(d, 1280, "Asesoría, cotización y demostración", fM(44), GREY, x3)
        ctext(d, 1440, "MAROCO IMPORTACIONES S.A.C.", fB(48), WHITE, x3)
        ctext(d, 1510, "Láser Fusión 3D · Lima, Perú", fM(42), GOLD, x3)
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
