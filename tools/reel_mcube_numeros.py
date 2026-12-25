"""Reel ciclo 2 · día 9 – Ficha técnica MCUBE, formato "4 números" (contador animado por spec, uno por compás).
Gancho para labs que tercerizan su metal; la impresora (sin marca del fabricante) al centro y cada número
cae en el beat con barra 1/4 → 4/4; luego trabajo real y CTA "Comenta MCUBE".
Basado en tools/reel_referencia.py / reel_dos_caminos.py (mismo estilo).
Uso: python3 tools/reel_mcube_numeros.py salida.mp4 [frames_preview,...] [dir_preview]"""
import cv2, numpy as np
import math, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps

W, H, FPS, DUR = 1080, 1920, 30, 21.5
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
P_PLACA2 = cover(U + "placa_impresa_maroco_2.jpg", fy=0.5)
P_CORONAS = cover(U + "placa_coronas_impresas.jpg", fy=0.5)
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
MACH = MACH.resize((600, 720), Image.LANCZOS)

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


T_HOOK = (0, 3.1)
T0 = 3.0; SPEC_D = BAR            # cada spec dura un compás
T_SPECS = (T0, T0 + 4 * SPEC_D)   # 3.0 – 11.57
T_REAL = (T_SPECS[1], 15.6)
T_CTA = 15.4
# (valor animado, prefijo, sufijo, etiqueta 1, etiqueta 2)
SPECS = [(100, "Φ", " × 80 mm", "Volumen de construcción", "impresora de escritorio"),
         (500, "300 / ", " W", "Láser de fibra", "300 W o 500 W"),
         (60, "20–", " µm", "Espesor de capa", "ajustable"),
         (30, "hasta ", "%", "más aprovechamiento", "del polvo · alimentación inferior")]

def frame(i):
    t = i / FPS
    im = Image.new("RGBA", (W, H), (8, 12, 22, 255))
    o = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(o)

    # ---------- 0 GANCHO ----------
    a, b = T_HOOK
    if t < b:
        frm = kb(P_HOOK, win(t, a, b), 1.14, 1.0).convert("RGBA"); frm.alpha_composite(G_BOT)
        im = frm
        la = fade(t, a, b, 0.4, 0.4)
        pan = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dp = ImageDraw.Draw(pan)
        dp.rounded_rectangle([70, 170, W - 70, 430], 40, fill=(6, 10, 20, int(190 * la)))
        im.alpha_composite(pan)
        paste_alpha(im, LOGO_BIG, ((W - LOGO_BIG.width) // 2, 300 - LOGO_BIG.height // 2), la)
        ha = fade(t, 0.05, b, 0.3, 0.4); dy = 30 * (1 - ease(win(t, .05, .45)))
        ctext(d, 1110, "¿Sigues tercerizando", fX(90), WHITE, ha, dy)
        ctext(d, 1225, "tu metal?", fX(118), GOLD, ha, dy)
        x2 = fade(t, 0.9, b, .3, .4); s2 = 0.9 + 0.1 * ease(win(t, .9, 1.2))
        bw = int(860 * s2); bh = int(130 * s2)
        d.rounded_rectangle([(W - bw) // 2, 1450, (W + bw) // 2, 1450 + bh], 65, fill=ACC + (int(240 * x2),))
        ctext(d, 1473, "4 números para hacerlo tú", fB(60), WHITE, x2, shadow=False)

    # ---------- 1 LOS 4 NÚMEROS ----------
    a, b = T_SPECS
    if a <= t < b + 0.05:
        frm = kb(P_BLUR, win(t, a, b), 1.0, 1.08).convert("RGBA")
        frm.alpha_composite(Image.new("RGBA", (W, H), (6, 10, 20, 200)))
        x = ease(win(t, a, a + .35))
        im = Image.blend(im, frm, x) if x < 1 else frm
        # resplandor azul detrás de la máquina
        gl = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dg = ImageDraw.Draw(gl)
        dg.ellipse([190, 330, 890, 1030], fill=ACC + (int(70 * x),))
        im.alpha_composite(gl.filter(ImageFilter.GaussianBlur(90)))
        bob = 8 * math.sin(t * 2.2)
        paste_alpha(im, MACH, ((W - MACH.width) // 2, 250 + bob), x)
        ctext(d, 150, "Impresora SLM de escritorio MCUBE", fB(50), WHITE, x)
        k = min(3, int((t - a) // SPEC_D)); ts = a + k * SPEC_D
        val, pre, suf, l1, l2 = SPECS[k]
        sa = fade(t, ts, ts + SPEC_D + (0.4 if k == 3 else 0), .25, .25)
        pop = 1 + 0.12 * (1 - ease(win(t, ts, ts + .3)))
        cnt = int(round(val * ease(win(t, ts, ts + .55))))
        txt = f"{pre}{cnt}{suf}"
        # panel inferior
        d.rounded_rectangle([50, 1060, W - 50, 1640], 44, fill=(6, 10, 20, int(225 * x)),
                            outline=GOLD + (int(200 * x),), width=4)
        pill(d, 90, 1010, f"{k + 1} / 4", GOLD, x, size=44)
        fsz = int(132 * pop)
        f = fX(fsz)
        while d.textlength(txt, font=f) > W - 160: fsz -= 4; f = fX(fsz)
        ctext(d, 1170 - (fsz - 132) // 2, txt, f, GOLD, sa)
        ctext(d, 1380, l1, fX(70), WHITE, sa, 20 * (1 - ease(win(t, ts + .1, ts + .45))))
        ctext(d, 1480, l2, fM(50), GREY, sa, 20 * (1 - ease(win(t, ts + .2, ts + .55))))
        # barra de progreso
        for j in range(4):
            xx = 90 + j * 235
            on = j < k or (j == k and t - ts > 0.05)
            fill_w = 205 if j < k else int(205 * ease(win(t, ts, ts + SPEC_D)))
            d.rounded_rectangle([xx, 1700, xx + 205, 1718], 9, fill=(60, 70, 90, int(220 * x)))
            if on: d.rounded_rectangle([xx, 1700, xx + max(18, fill_w), 1718], 9, fill=ACC + (int(255 * x),))

    # ---------- 2 RESULTADO REAL ----------
    a, b = T_REAL
    if a - 0.01 <= t < b:
        mid = (a + b) / 2
        src = P_PLACA2 if t < mid else P_CORONAS
        p0, p1 = (a, mid) if t < mid else (mid, b)
        frm = kb(src, win(t, p0, p1), 1.0, 1.10).convert("RGBA"); frm.alpha_composite(G_BOT)
        al = ease(win(t, a, a + .25))
        im = Image.blend(im, frm, al) if al < 1 else frm
        flash = max(0, 1 - (t - a) / 0.35) + max(0, 1 - abs(t - mid) / 0.15) * 0.6
        if flash > 0:
            im.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(140 * min(1, flash)))))
        x = fade(t, a, b, .3, .35)
        pill(d, 60, 300, "TRABAJO REAL IMPRESO EN SLM", GOLD, x, size=48)
        x2 = fade(t, a + .3, b, .4, .35); dy = 30 * (1 - ease(win(t, a + .3, a + .8)))
        ctext(d, 1290, "Tus estructuras,", fX(100), WHITE, x2, dy)
        ctext(d, 1405, "en tu laboratorio", fX(100), GOLD, x2, dy)
        x3 = fade(t, a + .9, b, .4, .35)
        ctext(d, 1560, "Coronas · puentes · barras · esqueléticos", fB(46), WHITE, x3)

    # logo en esquina
    if 3.0 <= t < T_CTA:
        a2 = fade(t, 3.0, T_CTA, 0.4, 0.3)
        pl = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dd = ImageDraw.Draw(pl)
        dd.rounded_rectangle([W - LOGO_SM.width - 60, 30, W - 24, 30 + LOGO_SM.height + 28], 24,
                             fill=(6, 10, 20, int(185 * a2)))
        im.alpha_composite(pl)
        paste_alpha(im, LOGO_SM, (W - LOGO_SM.width - 42, 44), a2)

    # ---------- 3 CTA ----------
    a = T_CTA
    if t >= a:
        x = ease(win(t, a, a + .5))
        frm = kb(P_BLUR, 1, 1.06, 1.06).convert("RGBA")
        im = Image.blend(im, frm, x) if x < 1 else frm
        im.alpha_composite(Image.new("RGBA", (W, H), (6, 10, 20, int(205 * x))))
        paste_alpha(im, LOGO_MD, ((W - LOGO_MD.width) // 2, 260), x)
        ctext(d, 600, "¿Quieres la ficha completa?", fX(70), WHITE, x)
        ctext(d, 710, "Comenta MCUBE", fX(92), GOLD, x)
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
