"""Reel ciclo 2 · día 11 – Producto: presentaciones 5 kg y 10 kg del polvo CoCrMoW.
Formato "¿EQUIPO 5 kg o EQUIPO 10 kg?" (esto o esto): pantalla dividida con VS en el beat,
cada lado ocupa la pantalla en su compás, "lo que NO cambia" con 3 datos por beat,
trabajo real y CTA "Comenta 5 o 10". Nicho: laboratorios con impresora SLM.
Marca del proveedor difuminada (no protagonista). Basado en tools/reel_referencia.py.
Uso: python3 tools/reel_polvo_equipo.py salida.mp4 [frames_preview,...] [dir_preview]"""
import math, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
BEAT = 60 / 112; BAR = 4 * BEAT
DUR = 10 * BAR  # 21.43 s
N = int(DUR * FPS)
OUT = sys.argv[1]
PREVIEW = [int(x) for x in sys.argv[2].split(",")] if len(sys.argv) > 2 else None
U = "assets/fotos/"
F = "/usr/share/fonts/opentype/inter/"
def font(w, s): return ImageFont.truetype(F + f"Inter-{w}.otf", s)
fB = lambda s: font("Bold", s); fX = lambda s: font("ExtraBold", s); fM = lambda s: font("Medium", s)
ACC = (0, 160, 255); GOLD = (240, 195, 90); WHITE = (245, 248, 252); GREY = (175, 188, 205)
GREEN = (40, 200, 110); INK = (10, 14, 22)

def ease(t): t = max(0, min(1, t)); return 1 - (1 - t) ** 3
def win(t, a, b): return (t - a) / (b - a)
def fade(t, a, b, fi=0.4, fo=0.4): return ease(win(t, a, a + fi)) * (1 - ease(win(t, b - fo, b)))

def unbrand(path, boxes):
    """Difumina la marca del proveedor (etiqueta y precinto): no debe ser protagonista."""
    im = Image.open(path).convert("RGB")
    bl = im.filter(ImageFilter.GaussianBlur(18))
    m = Image.new("L", im.size, 0); dm = ImageDraw.Draw(m)
    for b in boxes: dm.rounded_rectangle(b, 30, fill=255)
    m = m.filter(ImageFilter.GaussianBlur(14))
    return Image.composite(bl, im, m)

def cover(src, w=W, h=H, scale=1.18, fx=0.5, fy=0.5):
    im = (src if isinstance(src, Image.Image) else Image.open(src)).convert("RGB")
    tw, th = int(w * scale), int(h * scale)
    r = max(tw / im.width, th / im.height)
    im = im.resize((int(im.width * r) + 1, int(im.height * r) + 1), Image.LANCZOS)
    x = int((im.width - tw) * fx); y = int((im.height - th) * fy)
    return im.crop((x, y, x + tw, y + th))

def kb(img, p, z0=1.0, z1=1.12, w=W, h=H):
    z = z0 + (z1 - z0) * p
    cw = min(int(w * 1.18 / z), img.width); ch = min(int(h * 1.18 / z), img.height)
    cx = (img.width - cw) / 2; cy = (img.height - ch) / 2
    return img.crop((int(cx), int(cy), int(cx) + cw, int(cy) + ch)).resize((w, h), Image.BILINEAR)

IM10 = unbrand(U + "envase_10kg_placa.png", [(360, 525, 575, 610), (790, 150, 1040, 320)])
IM5 = Image.open(U + "estante_frascos_5kg.png").convert("RGB")
HALF = H // 2
P5_H = cover(IM5, W, HALF, fy=0.3)            # mitad superior (split)
P10_H = cover(IM10, W, HALF, fx=0.55, fy=0.55)  # mitad inferior (split)
P5 = cover(IM5, fy=0.4)
P10 = cover(IM10, fx=0.5, fy=0.45)
P_PLACA1 = cover(U + "placa_impresa_maroco_1.jpg", fy=0.5)
B_5 = P5.filter(ImageFilter.GaussianBlur(26))
B_PL2 = cover(U + "placa_impresa_maroco_2.jpg").filter(ImageFilter.GaussianBlur(24))

LOGO = Image.open("assets/logo_maroco.png").convert("RGBA")
def logo(w): return LOGO.resize((w, int(LOGO.height * w / LOGO.width)), Image.LANCZOS)
LOGO_HOOK, LOGO_SM, LOGO_MD = logo(520), logo(430), logo(760)

def grad(top, bot):
    g = Image.new("L", (1, H))
    for y in range(H): g.putpixel((0, y), int(top + (bot - top) * y / H))
    return g.resize((W, H))
G_BOT = Image.merge("RGBA", [Image.new("L", (W, H), 6)] * 3 + [grad(60, 235)])
G_FLAT = Image.new("RGBA", (W, H), (6, 10, 20, 180))
G_HALF = Image.new("RGBA", (W, HALF), (6, 10, 20, 95))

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

def tag(d, txt, y, col, a, fcol=INK, fs=58):
    f = fX(fs); tw = d.textlength(txt, font=f)
    d.rounded_rectangle([(W - tw) / 2 - 40, y, (W + tw) / 2 + 40, y + fs + 38], (fs + 38) // 2, fill=col + (int(245 * a),))
    ctext(d, y + 14, txt, f, fcol, a, shadow=False)

# Escenas alineadas al compás
S = [(0, 2 * BAR), (2 * BAR, 3.5 * BAR), (3.5 * BAR, 5 * BAR), (5 * BAR, 7 * BAR), (7 * BAR, 8.5 * BAR), (8.5 * BAR, DUR)]
VS = 3 * BEAT  # el VS cae en el beat 4

def frame(i):
    t = i / FPS
    im = Image.new("RGBA", (W, H), (8, 12, 22, 255))
    # 0: pantalla dividida
    if t < S[0][1] + .3:
        p = win(t, 0, S[0][1])
        top = kb(P5_H, p, 1.0, 1.10, W, HALF).convert("RGBA"); top.alpha_composite(G_HALF)
        bot = kb(P10_H, p, 1.0, 1.10, W, HALF).convert("RGBA"); bot.alpha_composite(G_HALF)
        sl = int(W * (1 - ease(win(t, 0, .35))))  # las mitades entran deslizando
        im.alpha_composite(top, (-sl, 0)); im.alpha_composite(bot, (sl, HALF))
    bgs = [(P5, S[1], G_BOT, 1.02, 1.14), (P10, S[2], G_BOT, 1.0, 1.12), (B_5, S[3], G_FLAT, 1.0, 1.06),
           (P_PLACA1, S[4], G_BOT, 1.0, 1.12), (B_PL2, S[5], G_FLAT, 1.0, 1.06)]
    for img, (a, b), ov, z0, z1 in bgs:
        if a - 0.01 <= t <= b:
            al = ease(win(t, a, a + 0.25))
            frm = kb(img, win(t, a, b), z0, z1).convert("RGBA"); frm.alpha_composite(ov)
            im = frm if al >= 1 else Image.blend(im, frm, al)
    o = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(o)

    # logo en esquina
    if S[1][0] <= t < S[5][0]:
        a = fade(t, S[1][0], S[5][0], 0.4, 0.3)
        pl = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dd = ImageDraw.Draw(pl)
        dd.rounded_rectangle([W - LOGO_SM.width - 70, 50, W - 30, 50 + LOGO_SM.height + 30], 26, fill=(6, 10, 20, int(170 * a)))
        im.alpha_composite(pl)
        paste_alpha(im, LOGO_SM, (W - LOGO_SM.width - 50, 65), a)

    # 0 gancho: ¿EQUIPO 5 kg o EQUIPO 10 kg?
    a, b = S[0]
    if t < b:
        la = 1 - ease(win(t, b - .25, b))
        pan = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dp = ImageDraw.Draw(pan)
        dp.rounded_rectangle([60, 40, W - 60, 300], 40, fill=(6, 10, 20, int(200 * la)))
        im.alpha_composite(pan)
        paste_alpha(im, LOGO_HOOK, ((W - LOGO_HOOK.width) // 2, 170 - LOGO_HOOK.height // 2), la)
        x1 = fade(t, .05, b + 1, .3, .3) * la; s1 = 1.25 - .25 * ease(win(t, .05, .4))
        d.rounded_rectangle([90, 400, 990, 400 + int(220 * s1)], 50, fill=(6, 10, 20, int(200 * x1)), outline=ACC + (int(230 * x1),), width=5)
        ctext(d, 420, "EQUIPO", fB(int(56 * s1)), GREY, x1, shadow=False)
        ctext(d, 480, "5 kg", fX(int(120 * s1)), WHITE, x1, shadow=False)
        x2 = fade(t, BEAT, b + 1, .3, .3) * la; s2 = 1.25 - .25 * ease(win(t, BEAT, BEAT + .35))
        d.rounded_rectangle([90, 1300, 990, 1300 + int(220 * s2)], 50, fill=GOLD + (int(240 * x2),))
        ctext(d, 1320, "EQUIPO", fB(int(56 * s2)), (60, 45, 10), x2, shadow=False)
        ctext(d, 1380, "10 kg", fX(int(120 * s2)), INK, x2, shadow=False)
        # VS en el beat
        k = ease(win(t, VS, VS + .25))
        if k > 0:
            r = int(130 * (1.6 - .6 * k))
            d.ellipse([W // 2 - r, HALF - r, W // 2 + r, HALF + r], fill=ACC + (int(250 * k * la),), outline=WHITE + (int(255 * k * la),), width=8)
            fn = fX(int(r * .9)); bb = fn.getbbox("VS")
            d.text((W // 2 - d.textlength("VS", font=fn) / 2, HALF - (bb[3] + bb[1]) / 2), "VS", font=fn, fill=WHITE + (int(255 * k * la),))
        x3 = fade(t, BAR, b + 1, .3, .3) * la
        d.rounded_rectangle([70, 1620, W - 70, 1790], 40, fill=(6, 10, 20, int(215 * x3)))
        ctext(d, 1640, "¿Cuál pide tu laboratorio?", fX(62), WHITE, x3, 20 * (1 - ease(win(t, BAR, BAR + .35))), shadow=False)
        ctext(d, 1722, "Polvo CoCrMoW para SLM", fB(44), GOLD, x3, shadow=False)

    # 1 frasco 5 kg
    a, b = S[1]
    if a <= t < b:
        x = fade(t, a, b)
        tag(d, "EQUIPO 5 kg", 330, ACC, x, WHITE)
        sc = 1.3 - .3 * ease(win(t, a + .05, a + .4))
        ctext(d, 1140, "Frasco de", fB(72), WHITE, fade(t, a + .1, b))
        ctext(d, 1220, "5 kg", fX(int(240 * sc)), GOLD, fade(t, a + .1, b))
        x3 = fade(t, a + 2 * BEAT, b)
        d.rounded_rectangle([110, 1540, 970, 1670], 60, fill=(6, 10, 20, int(215 * x3)), outline=ACC + (int(230 * x3),), width=3)
        ctext(d, 1570, "Polvo CoCrMoW 15–45 µm", fB(54), WHITE, x3, shadow=False)

    # 2 envase 10 kg
    a, b = S[2]
    if a <= t < b:
        x = fade(t, a, b)
        tag(d, "EQUIPO 10 kg", 330, GOLD, x)
        sc = 1.3 - .3 * ease(win(t, a + .05, a + .4))
        ctext(d, 1140, "Envase de", fB(72), WHITE, fade(t, a + .1, b))
        ctext(d, 1220, "10 kg", fX(int(240 * sc)), GOLD, fade(t, a + .1, b))
        x3 = fade(t, a + 2 * BEAT, b)
        d.rounded_rectangle([90, 1540, 990, 1670], 60, fill=(6, 10, 20, int(215 * x3)), outline=ACC + (int(230 * x3),), width=3)
        ctext(d, 1570, "Mismo polvo, mayor volumen", fB(54), WHITE, x3, shadow=False)

    # 3 lo que NO cambia: 3 datos, uno por beat
    a, b = S[3]
    if a <= t < b:
        x = fade(t, a, b)
        ctext(d, 300, "Elijas el que elijas,", fX(70), WHITE, x)
        ctext(d, 400, "esto NO cambia:", fX(84), GOLD, x)
        rows = [("Aleación", "Co · Cr · Mo · W", None), ("Tamaño de partícula", "15 – 45 µm", None),
                ("Compatible con impresoras", "SLM dentales", "del mercado")]
        for k, (lab, val, sub) in enumerate(rows):
            st = a + BEAT * (1 + 2 * k); xx = fade(t, st, b, .35, .4)
            if xx <= 0: continue
            y = 620 + k * 320; x0 = 70 + int(90 * (1 - ease(win(t, st, st + .4))))
            hgt = 290 if sub else 250
            d.rounded_rectangle([x0, y, x0 + 940, y + hgt], 34, fill=(10, 18, 34, int(225 * xx)), outline=ACC + (int(230 * xx),), width=4)
            check(d, x0 + 85, y + 125, 46, xx)
            d.text((x0 + 165, y + 40), lab, font=fM(46), fill=GREY + (int(255 * xx),))
            d.text((x0 + 165, y + 105), val, font=fX(80), fill=WHITE + (int(255 * xx),))
            if sub: d.text((x0 + 165, y + 205), sub, font=fB(44), fill=GOLD + (int(255 * xx),))
        x4 = fade(t, a + 7 * BEAT, b, .3, .4)
        d.rounded_rectangle([110, 1600, 970, 1730], 60, fill=ACC + (int(235 * x4),))
        ctext(d, 1632, "Alta resistencia y biocompatible", fB(48), WHITE, x4, shadow=False)

    # 4 trabajo real
    a, b = S[4]
    if a <= t < b:
        x = fade(t, a, b)
        tag(d, "TRABAJO REAL IMPRESO", 300, GOLD, x, fs=56)
        items = ["Coronas y puentes", "Metal-cerámica", "Esqueléticos (PPR)", "Barras sobre implantes"]
        for k, txt in enumerate(items):
            st = a + .15 + k * BEAT * .75; xx = fade(t, st, b, .3, .4)
            if xx <= 0: continue
            y = 1000 + k * 175; x0 = 110 + int(80 * (1 - ease(win(t, st, st + .35))))
            d.rounded_rectangle([x0, y, x0 + 860, y + 145], 40, fill=(10, 18, 34, int(225 * xx)), outline=ACC + (int(230 * xx),), width=3)
            check(d, x0 + 75, y + 72, 38, xx)
            d.text((x0 + 140, y + 42), txt, font=fB(54), fill=WHITE + (int(255 * xx),))

    # 5 CTA
    a, b = S[5]
    if t >= a:
        x = ease(win(t, a, a + .5))
        pan = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(pan).rectangle([0, 0, W, H], fill=(6, 10, 20, int(205 * x)))
        im.alpha_composite(pan)
        paste_alpha(im, LOGO_MD, ((W - LOGO_MD.width) // 2, 260), x)
        ctext(d, 600, "¿Equipo 5 o equipo 10?", fX(80), WHITE, x)
        ctext(d, 705, "Comenta 5 o 10", fX(90), GOLD, x)
        x2 = ease(win(t, a + .4, a + .9))
        pulse = 1 + 0.035 * math.sin((t - a) * 5) if t > a + .9 else 1
        bw, bh = int(900 * pulse), int(250 * pulse); by = 900
        d.rounded_rectangle([(W - bw) // 2, by, (W + bw) // 2, by + bh], 60, fill=(37, 211, 102, int(255 * x2)))
        ctext(d, by + 30, "Cotiza por WhatsApp", fB(48), WHITE, x2, shadow=False)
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
