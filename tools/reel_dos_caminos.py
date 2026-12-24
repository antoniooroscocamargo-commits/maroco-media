"""Reel ciclo 2 · día 8 – Antes/después: del colado a la impresión SLM, formato "dos caminos" (A vs B).
Pantalla dividida: arriba CAMINO A (colado, gris) y abajo CAMINO B (SLM, azul); los pasos aparecen en
pares con el beat y en el drop el camino A se aparta y B ocupa toda la pantalla con trabajo real.
CTA "Comenta A o B". Nicho: labs que aún cuelan CoCr. Marca del fabricante borrada de la foto de la máquina.
Basado en tools/reel_referencia.py / reel_colado_slm.py (mismo estilo).
Uso: python3 tools/reel_dos_caminos.py salida.mp4 [frames_preview,...] [dir_preview]"""
import cv2, numpy as np
import math, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps

W, H, FPS, DUR = 1080, 1920, 30, 22.0
N = int(DUR * FPS)
OUT = sys.argv[1]
PREVIEW = [int(x) for x in sys.argv[2].split(",")] if len(sys.argv) > 2 else None
U = "assets/fotos/"
F = "/usr/share/fonts/opentype/inter/"
def font(w, s): return ImageFont.truetype(F + f"Inter-{w}.otf", s)
fB = lambda s: font("Bold", s); fX = lambda s: font("ExtraBold", s); fM = lambda s: font("Medium", s)
ACC = (0, 160, 255); GOLD = (240, 195, 90); WHITE = (245, 248, 252); GREY = (175, 188, 205)
BEAT = 60 / 112; BAR = 4 * BEAT

def ease(t): t = max(0, min(1, t)); return 1 - (1 - t) ** 3
def win(t, a, b): return (t - a) / (b - a)
def fade(t, a, b, fi=0.5, fo=0.5): return ease(win(t, a, a + fi)) * (1 - ease(win(t, b - fo, b)))

def cover(src, scale=1.18, fx=0.5, fy=0.5, w=W, h=H):
    im = (Image.open(src) if isinstance(src, str) else src).convert("RGB")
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

# --- fotos ---
P_HOOK = cover(U + "puente_impreso_slm.jpg", fy=0.55)
P_PLACA1 = cover(U + "placa_impresa_maroco_1.jpg", fy=0.45)
HALF = 960
_g = ImageOps.grayscale(Image.open(U + "placa_coronas_impresas.jpg")).convert("RGB")
P_A = cover(_g.filter(ImageFilter.GaussianBlur(20)), 1.0, w=W, h=HALF).point(lambda v: int(v * 0.32))
_b = cover(U + "placa_impresa_maroco_2.jpg", 1.0, w=W, h=HALF).filter(ImageFilter.GaussianBlur(14))
P_B = Image.blend(_b, Image.new("RGB", _b.size, (0, 40, 90)), 0.55)
P_BLUR = cover(U + "placa_impresa_maroco_2.jpg").filter(ImageFilter.GaussianBlur(24))

# máquina recortada (flyer oscuro), sin marca del fabricante (mismo recorte que reel_mcube_pistas.py)
_c = cv2.imread(U + "flyer_mcube_oscuro.png")[350:1070, 341:941]
_m = np.zeros(_c.shape[:2], np.uint8); _m[96:138, 80:166] = 255
_c = cv2.inpaint(_c, _m, 5, cv2.INPAINT_TELEA)
_reg = cv2.GaussianBlur(_c, (0, 0), 6); _c[96:138, 80:166] = _reg[96:138, 80:166]
_m2 = np.zeros(_c.shape[:2], np.uint8); _m2[420:466, 58:112] = 255   # placa pequeña del fabricante en el frente
_c = cv2.inpaint(_c, _m2, 5, cv2.INPAINT_TELEA)
_reg = cv2.GaussianBlur(_c, (0, 0), 5); _c[420:466, 58:112] = _reg[420:466, 58:112]
MACH = Image.fromarray(cv2.cvtColor(_c, cv2.COLOR_BGR2RGB)).resize((1200, 1440), Image.LANCZOS)
_poly = [(49, 74), (58, 67), (412, 21), (432, 24), (522, 92), (530, 104), (530, 187), (578, 184), (582, 190),
         (582, 340), (576, 345), (530, 347), (530, 640), (527, 668), (487, 672), (484, 652), (446, 664), (445, 698),
         (420, 703), (398, 698), (396, 670), (93, 640), (93, 668), (54, 670), (48, 638)]
_mk = Image.new("L", (2400, 2880), 0); ImageDraw.Draw(_mk).polygon([(x * 4, y * 4) for x, y in _poly], fill=255)
MACH.putalpha(_mk.resize((1200, 1440), Image.LANCZOS).filter(ImageFilter.GaussianBlur(1.5)))
MACH = MACH.resize((500, 600), Image.LANCZOS)

def card(name, box, w):
    c = Image.open(U + name).convert("RGB").crop(box); h = int(c.height * w / c.width)
    return c.resize((w, h), Image.LANCZOS)
C_POLVO = card("estante_frascos_5kg.png", (60, 40, 1140, 1060), 420)

LOGO = Image.open("assets/logo_maroco.png")
def logo(w): return LOGO.resize((w, int(LOGO.height * w / LOGO.width)), Image.LANCZOS)
LOGO_BIG, LOGO_SM, LOGO_MD = logo(860), logo(380), logo(760)

def grad(top, bot):
    g = Image.new("L", (1, H))
    for y in range(H): g.putpixel((0, y), int(top + (bot - top) * y / H))
    return g.resize((W, H))
G_BOT = Image.merge("RGBA", [Image.new("L", (W, H), 6)] * 3 + [grad(60, 235)])
G_FLAT = Image.new("RGBA", (W, H), (6, 10, 20, 175))

def ctext(d, y, txt, f, fill, a=1.0, dy=0, shadow=True, cx=W / 2):
    w = d.textlength(txt, font=f); x = cx - w / 2
    al = int(255 * max(0, min(1, a)))
    if shadow: d.text((x + 3, y + dy + 4), txt, font=f, fill=(0, 0, 0, int(al * 0.6)))
    d.text((x, y + dy), txt, font=f, fill=fill + (al,))

def paste_alpha(im, sprite, xy, a):
    if a <= 0: return
    s = sprite.convert("RGBA"); s.putalpha(s.getchannel("A").point(lambda v: int(v * a)))
    im.alpha_composite(s, (int(xy[0]), int(xy[1])))

def check(d, cx, cy, r, a):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(30, 200, 110, int(255 * a)))
    d.line([(cx - r * .45, cy), (cx - r * .1, cy + r * .38), (cx + r * .5, cy - r * .35)],
           fill=(255, 255, 255, int(255 * a)), width=max(4, r // 5), joint="curve")

def numdot(d, cx, cy, r, n, a, col, fcol=(10, 14, 22)):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col + (int(255 * a),))
    f = fX(int(r * 1.1)); tw = d.textlength(n, font=f); bb = f.getbbox(n)
    d.text((cx - tw / 2, cy - (bb[3] + bb[1]) / 2), n, font=f, fill=fcol + (int(255 * a),))

def pill(d, x, y, txt, col, a, fcol=(10, 14, 22), size=54):
    f = fX(size); tw = d.textlength(txt, font=f)
    d.rounded_rectangle([x, y, x + tw + 70, y + size + 40], (size + 40) // 2, fill=col + (int(245 * a),))
    d.text((x + 35, y + 17), txt, font=f, fill=fcol + (int(255 * a),))

# Tiempos (alineados al compás de tools/music.py, 112 BPM)
T_HOOK = (0, 3.2)
T_DUEL = (3.0, 5 * BAR)           # 3.0 – 10.71
T_DROP = 5 * BAR - 0.55           # el camino A se aparta justo antes del compás 6
T_REAL = (5 * BAR, 14.8)
T_KIT = (14.6, 18.2)
T_CTA = 18.0
STEPS_A = ["Encerado", "Revestimiento", "Fundición y colado", "Desbaste y ajuste"]
STEPS_B = ["Diseño digital", "Polvo Cro-Co 15–45 µm", "Fusión láser capa a capa", "Varias piezas por impresión"]
STEP_T = [2 * BAR + k * 2 * BEAT - 0.1 for k in range(4)]   # cada 2 beats desde el compás 3

def frame(i):
    t = i / FPS
    im = Image.new("RGBA", (W, H), (8, 12, 22, 255))
    o = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(o)

    # ---------- 0 GANCHO: primer plano misterioso ----------
    a, b = T_HOOK
    if t < b:
        frm = kb(P_HOOK, win(t, a, b), 1.12, 1.0).convert("RGBA"); frm.alpha_composite(G_BOT)
        im = frm
        la = fade(t, a, b, 0.5, 0.4)
        sc = 0.85 + 0.15 * ease(win(t, 0, 0.7))
        lg = LOGO_BIG.resize((int(LOGO_BIG.width * sc), int(LOGO_BIG.height * sc)), Image.LANCZOS)
        pan = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dp = ImageDraw.Draw(pan)
        dp.rounded_rectangle([70, 170, W - 70, 430], 40, fill=(6, 10, 20, int(190 * la)))
        im.alpha_composite(pan)
        paste_alpha(im, lg, ((W - lg.width) // 2, 300 - lg.height // 2), la)
        ha = fade(t, 0.05, b, 0.3, 0.4); dy = 30 * (1 - ease(win(t, .05, .45)))
        ctext(d, 1180, "Mismo puente.", fX(112), WHITE, ha, dy)
        h2 = fade(t, 0.55, b, 0.3, 0.4); dy2 = 30 * (1 - ease(win(t, .55, .95)))
        ctext(d, 1310, "2 caminos.", fX(124), GOLD, h2, dy2)
        x2 = fade(t, 1.1, b, .35, .4)
        d.rounded_rectangle([150, 1520, 930, 1640], 60, fill=ACC + (int(235 * x2),))
        ctext(d, 1540, "¿Cuál es el tuyo? ↓", fB(60), WHITE, x2, shadow=False)

    # ---------- 1 DUELO: pantalla dividida A vs B ----------
    a, b = T_DUEL
    if a <= t < b + 0.05:
        x = ease(win(t, a, a + .35))
        # el camino A se va hacia arriba en el drop; B sube y ocupa la pantalla
        p = ease(win(t, T_DROP, b))
        ya = int(-HALF * p)
        frm = Image.new("RGBA", (W, H), (8, 12, 22, 255))
        bh = int(HALF + (H - HALF) * p)
        frm.paste(P_B.resize((W, bh), Image.BILINEAR), (0, H - bh))
        if p < 1: frm.paste(P_A, (0, ya))
        im = Image.blend(im, frm, x) if x < 1 else frm
        # A (arriba)
        if p < 1:
            ga = x * (1 - p)
            pill(d, 60, ya + 70, "CAMINO A", GREY, ga)
            d.text((60, ya + 175), "Colado tradicional", font=fX(66), fill=WHITE + (int(255 * ga),))
            for k, txt in enumerate(STEPS_A):
                xx = fade(t, STEP_T[k], b + 1, .35, .1) * (1 - p)
                if xx <= 0: continue
                y = ya + 300 + k * 150
                d.rounded_rectangle([60, y, 1020, y + 124], 34, fill=(30, 36, 48, int(230 * xx)),
                                    outline=GREY + (int(150 * xx),), width=3)
                numdot(d, 130, y + 62, 38, str(k + 1), xx, GREY)
                d.text((200, y + 32), txt, font=fB(56), fill=WHITE + (int(255 * xx),))
        # B (abajo)
        yb = int((H - HALF) * (1 - p))
        gb = x
        pill(d, 60, yb + 60, "CAMINO B", ACC, gb, WHITE)
        d.text((60, yb + 165), "Impresión SLM", font=fX(66), fill=GOLD + (int(255 * gb),))
        for k, txt in enumerate(STEPS_B):
            xx = fade(t, STEP_T[k], b + 1, .35, .1)
            if xx <= 0: continue
            y = yb + 290 + k * 150
            d.rounded_rectangle([60, y, 1020, y + 124], 34, fill=(8, 18, 36, int(225 * xx)),
                                outline=ACC + (int(230 * xx),), width=3)
            check(d, 130, y + 62, 38, xx)
            d.text((200, y + 32), txt, font=fB(54), fill=WHITE + (int(255 * xx),))
        # separador VS
        if p < 1:
            va = x * (1 - p); cy = HALF + ya
            d.rectangle([0, cy - 4, W, cy + 4], fill=GOLD + (int(255 * va),))
            r = 62 + int(6 * math.sin(t * 7))
            d.ellipse([W // 2 - r, cy - r, W // 2 + r, cy + r], fill=(10, 14, 22, int(255 * va)),
                      outline=GOLD + (int(255 * va),), width=6)
            ctext(d, cy - 34, "VS", fX(58), GOLD, va, shadow=False)

    # ---------- 2 RESULTADO REAL (camino B gana en el drop) ----------
    a, b = T_REAL
    if a - 0.01 <= t < b:
        frm = kb(P_PLACA1, win(t, a, b), 1.0, 1.10).convert("RGBA"); frm.alpha_composite(G_BOT)
        al = ease(win(t, a, a + .25))
        im = Image.blend(im, frm, al) if al < 1 else frm
        flash = max(0, 1 - (t - a) / 0.35)
        if flash > 0:
            im.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(150 * flash))))
        x = fade(t, a, b, .3, .35)
        pill(d, 60, 300, "CAMINO B · TRABAJO REAL", GOLD, x, size=50)
        x2 = fade(t, a + .3, b, .4, .35); dy = 30 * (1 - ease(win(t, a + .3, a + .8)))
        ctext(d, 1300, "Coronas, barras", fX(96), WHITE, x2, dy)
        ctext(d, 1410, "y esqueléticos", fX(96), WHITE, x2, dy)
        x3 = fade(t, a + .8, b, .4, .35)
        ctext(d, 1550, "en una sola impresión", fX(80), GOLD, x3)

    # ---------- 3 KIT para el camino B ----------
    a, b = T_KIT
    if a - 0.01 <= t < b:
        frm = kb(P_BLUR, win(t, a, b), 1.0, 1.06).convert("RGBA"); frm.alpha_composite(G_FLAT)
        al = ease(win(t, a, a + .25))
        im = Image.blend(im, frm, al) if al < 1 else frm
        x = fade(t, a, b, .4, .3)
        ctext(d, 300, "Todo para tu camino B", fX(84), GOLD, x, 30 * (1 - ease(win(t, a, a + .5))))
        xm = fade(t, a + .2, b, .45, .3); dym = 40 * (1 - ease(win(t, a + .2, a + .7)))
        paste_alpha(im, MACH, (40, 470 + dym), xm)
        xp = fade(t, a + .6, b, .45, .3); dyp = 40 * (1 - ease(win(t, a + .6, a + 1.1)))
        pc = C_POLVO.convert("RGBA"); mk = Image.new("L", pc.size, 0)
        ImageDraw.Draw(mk).rounded_rectangle([0, 0, pc.width, pc.height], 30, fill=255); pc.putalpha(mk)
        fr = Image.new("RGBA", (W, H), (0, 0, 0, 0)); df = ImageDraw.Draw(fr)
        px, py = 600, 560 + dyp
        df.rounded_rectangle([px - 6, py - 6, px + pc.width + 6, py + pc.height + 6], 36, fill=ACC + (int(230 * xp),))
        im.alpha_composite(fr); paste_alpha(im, pc, (px, py), xp)
        x2 = fade(t, a + .9, b, .4, .3)
        d.rounded_rectangle([60, 1150, 1020, 1660], 36, fill=(6, 10, 20, int(215 * x2)),
                            outline=ACC + (int(220 * x2),), width=3)
        ctext(d, 1185, "Impresora SLM de escritorio", fB(54), WHITE, x2, shadow=False)
        ctext(d, 1255, "MCUBE", fX(84), WHITE, x2, shadow=False)
        ctext(d, 1360, "Φ100×80 mm · capa 20–60 µm", fB(50), GOLD, x2, shadow=False)
        x3 = fade(t, a + 1.3, b, .4, .3)
        ctext(d, 1460, "+ Polvo Cro-Co (CoCrMoW)", fB(54), WHITE, x3, shadow=False)
        ctext(d, 1540, "15–45 µm · 5 kg y 10 kg", fX(62), GOLD, x3, shadow=False)

    # logo en esquina
    if 3.0 <= t < T_CTA:
        a2 = fade(t, 3.0, T_CTA, 0.4, 0.3)
        pl = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dd = ImageDraw.Draw(pl)
        dd.rounded_rectangle([W - LOGO_SM.width - 60, 40, W - 24, 40 + LOGO_SM.height + 28], 24,
                             fill=(6, 10, 20, int(185 * a2)))
        im.alpha_composite(pl)
        paste_alpha(im, LOGO_SM, (W - LOGO_SM.width - 42, 54), a2)

    # ---------- 4 CTA ----------
    a = T_CTA
    if t >= a:
        x = ease(win(t, a, a + .5))
        frm = kb(P_BLUR, 1, 1.06, 1.06).convert("RGBA")
        im = Image.blend(im, frm, x) if x < 1 else frm
        im.alpha_composite(Image.new("RGBA", (W, H), (6, 10, 20, int(205 * x))))
        paste_alpha(im, LOGO_MD, ((W - LOGO_MD.width) // 2, 260), x)
        ctext(d, 600, "¿Camino A o B?", fX(96), WHITE, x)
        ctext(d, 715, "Comenta tu letra", fX(72), GOLD, x)
        x2 = ease(win(t, a + .4, a + .9))
        pulse = 1 + 0.035 * math.sin((t - a) * 5) if t > a + .9 else 1
        bw, bh = int(900 * pulse), int(250 * pulse); by = 900
        d.rounded_rectangle([(W - bw) // 2, by, (W + bw) // 2, by + bh], 60, fill=(37, 211, 102, int(255 * x2)))
        ctext(d, by + 30, "WhatsApp / Llamadas", fB(46), WHITE, x2, shadow=False)
        ctext(d, by + 95, "988 691 137", fX(108), WHITE, x2, shadow=False)
        x3 = ease(win(t, a + .8, a + 1.3))
        ctext(d, 1250, "Asesoría, cotización y demostración", fM(44), GREY, x3)
        ctext(d, 1315, "Envíos a todo el Perú", fM(44), GREY, x3)
        ctext(d, 1460, "MAROCO IMPORTACIONES S.A.C.", fB(48), WHITE, x3)
        ctext(d, 1530, "Láser Fusión 3D · Lima, Perú", fM(42), GOLD, x3)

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
