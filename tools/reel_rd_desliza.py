"""Reel ciclo 2 · día 7 – 🇩🇴 RD: equipos e insumos para laboratorio dental, formato "POV + desliza".
Gancho POV en 2 s, luego 4 tarjetas que se deslizan como un swipe (escanea → fresa → imprime → insumo),
resultado real en placa impresa y cierre con WhatsApp +51 (post dirigido a RD).
Basado en tools/reel_referencia.py / reel_rd_resultados.py (mismo estilo). La marca del fabricante de la
impresora se borra de la foto (mismo recorte que reel_mcube_pistas.py).
Uso: python3 tools/reel_rd_desliza.py salida.mp4 [frames_preview,...] [dir_preview]"""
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
NAVY = (6, 10, 20); RD_BLUE = (0, 45, 98); RD_RED = (206, 17, 38)

def ease(t): t = max(0, min(1, t)); return 1 - (1 - t) ** 3
def ease_io(t): t = max(0, min(1, t)); return t * t * (3 - 2 * t)
def win(t, a, b): return (t - a) / (b - a)
def fade(t, a, b, fi=0.5, fo=0.5): return ease(win(t, a, a + fi)) * (1 - ease(win(t, b - fo, b)))

def cover(src, scale=1.18, fx=0.5, fy=0.5, size=None):
    im = (Image.open(src) if isinstance(src, str) else src).convert("RGB")
    tw, th = size or (int(W * scale), int(H * scale))
    r = max(tw / im.width, th / im.height)
    im = im.resize((int(im.width * r) + 1, int(im.height * r) + 1), Image.LANCZOS)
    x = int((im.width - tw) * fx); y = int((im.height - th) * fy)
    return im.crop((x, y, x + tw, y + th))

def kb(img, p, z0=1.0, z1=1.12):
    z = z0 + (z1 - z0) * p
    cw = min(int(W * 1.18 / z), img.width); ch = min(int(H * 1.18 / z), img.height)
    cx = (img.width - cw) / 2; cy = (img.height - ch) / 2
    return img.crop((int(cx), int(cy), int(cx) + cw, int(cy) + ch)).resize((W, H), Image.BILINEAR)

# --- máquina MCUBE recortada (flyer oscuro), sin marca del fabricante ---
_c = cv2.imread(U + "flyer_mcube_oscuro.png")[350:1070, 341:941]
_m = np.zeros(_c.shape[:2], np.uint8); _m[96:138, 80:166] = 255
_c = cv2.inpaint(_c, _m, 5, cv2.INPAINT_TELEA)
_reg = cv2.GaussianBlur(_c, (0, 0), 6); _c[96:138, 80:166] = _reg[96:138, 80:166]
MACH = Image.fromarray(cv2.cvtColor(_c, cv2.COLOR_BGR2RGB)).resize((1200, 1440), Image.LANCZOS)
_poly = [(49, 74), (58, 67), (412, 21), (432, 24), (522, 92), (530, 104), (530, 187), (578, 184), (582, 190),
         (582, 340), (576, 345), (530, 347), (530, 640), (527, 668), (487, 672), (484, 652), (446, 664), (445, 698),
         (420, 703), (398, 698), (396, 670), (93, 640), (93, 668), (54, 670), (48, 638)]
_mk = Image.new("L", (2400, 2880), 0); ImageDraw.Draw(_mk).polygon([(x * 4, y * 4) for x, y in _poly], fill=255)
MACH.putalpha(_mk.resize((1200, 1440), Image.LANCZOS).filter(ImageFilter.GaussianBlur(1.5)))

# --- tarjetas ---
CW, CH = 880, 1000
def card_from(img_rgb=None, contain=False, fx=0.5, fy=0.5, cutout=None):
    if cutout is not None:
        base = Image.new("RGBA", (CW, CH), (10, 22, 44, 255))
        g = Image.new("L", (CW, CH), 0); ImageDraw.Draw(g).ellipse([140, 160, CW - 140, CH - 160], fill=200)
        glow = Image.new("RGBA", (CW, CH), ACC + (255,)); glow.putalpha(g.filter(ImageFilter.GaussianBlur(90)))
        base.alpha_composite(glow)
        cw = 760; ch = int(cw * 1.2); s = cutout.resize((cw, ch), Image.LANCZOS)
        base.alpha_composite(s, ((CW - cw) // 2, (CH - ch) // 2 + 10))
        im = base
    elif contain:
        bg = Image.new("RGBA", (CW, CH), img_rgb.getpixel((6, 6)) + (255,))  # color de fondo de la foto
        r = min(CW / img_rgb.width, CH / img_rgb.height) * 0.98
        fg = img_rgb.resize((int(img_rgb.width * r), int(img_rgb.height * r)), Image.LANCZOS).convert("RGBA")
        bg.alpha_composite(fg, ((CW - fg.width) // 2, (CH - fg.height) // 2)); im = bg
    else:
        im = cover(img_rgb, size=(CW, CH), fx=fx, fy=fy).convert("RGBA")
    # borde dorado + esquinas redondeadas
    out = Image.new("RGBA", (CW + 24, CH + 24), (0, 0, 0, 0))
    m = Image.new("L", (CW, CH), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, CW, CH], 46, fill=255)
    im.putalpha(m)
    ImageDraw.Draw(out).rounded_rectangle([0, 0, CW + 23, CH + 23], 56, fill=GOLD + (255,))
    out.alpha_composite(im, (12, 12))
    return out

def opn(f): return Image.open(U + f).convert("RGB")
SCAN = opn("escaneres_lab_max_pros_intraoral.jpg")
CARDS = [
    dict(img=card_from(SCAN, contain=True), bg=cover(SCAN).filter(ImageFilter.GaussianBlur(26)),
         step="ESCANEA", name="Escáneres QScan", spec="MAX 5.0 MP · PRO S 3.7 MP", spec2="+ escáner intraoral"),
    dict(img=card_from(opn("fresadoras_maroco_linea.png"), fy=0.55),
         bg=cover(U + "fresadoras_maroco_linea.png").filter(ImageFilter.GaussianBlur(26)),
         step="FRESA", name="Fresadoras MAROCO", spec="X3 · X5 · X51 · X8 PRO", spec2="CAD/CAM dental"),
    dict(img=card_from(cutout=MACH), bg=cover(U + "placa_impresa_maroco_2.jpg").filter(ImageFilter.GaussianBlur(26)),
         step="IMPRIME METAL", name="Impresora SLM MCUBE", spec="Φ100×80 mm · capa 20–60 µm", spec2="Láser de fibra 300 / 500 W"),
    dict(img=card_from(opn("estante_frascos_5kg.png"), fy=0.4),
         bg=cover(U + "estante_frascos_5kg.png").filter(ImageFilter.GaussianBlur(26)),
         step="EL INSUMO", name="Polvo Cro-Co CoCrMoW", spec="Partícula 15–45 µm", spec2="Frascos de 5 kg y 10 kg"),
]
P_HOOK = cover(U + "placa_coronas_impresas.jpg", fy=0.5)
P_RES = cover(U + "placa_impresa_maroco_1.jpg", fy=0.45)
BL_END = cover(U + "placa_impresa_maroco_2.jpg").filter(ImageFilter.GaussianBlur(24))
LOGO = Image.open("assets/logo_maroco.png").convert("RGBA")
def logo(w): return LOGO.resize((w, int(LOGO.height * w / LOGO.width)), Image.LANCZOS)
LOGO_BIG, LOGO_SM, LOGO_MD = logo(820), logo(380), logo(760)

def grad(top, bot):
    g = Image.new("L", (1, H))
    for y in range(H):
        k = y / H
        v = top * max(0, 1 - k / 0.22) + bot * max(0, (k - 0.55) / 0.45)
        g.putpixel((0, y), int(min(240, 25 + v)))
    return g.resize((W, H))
G_BOT = Image.merge("RGBA", [Image.new("L", (W, H), 6)] * 3 + [grad(140, 220)])
G_FLAT = Image.new("RGBA", (W, H), NAVY + (175,))

def ctext(d, y, txt, f, fill, a=1.0, dy=0, shadow=True, x=None):
    w = d.textlength(txt, font=f); x = (W - w) / 2 if x is None else x
    al = int(255 * max(0, min(1, a)))
    if shadow: d.text((x + 3, y + dy + 4), txt, font=f, fill=(0, 0, 0, int(al * 0.6)))
    d.text((x, y + dy), txt, font=f, fill=fill + (al,))

def paste_alpha(im, sprite, xy, a):
    if a <= 0: return
    s = sprite.copy(); s.putalpha(s.getchannel("A").point(lambda v: int(v * a)))
    im.alpha_composite(s, (int(xy[0]), int(xy[1])))

def pill(d, y, txt, a, col=ACC, f=None, solid=False):
    f = f or fB(58)
    w = d.textlength(txt, font=f); x0 = (W - w) / 2 - 50; hh = f.size + 54
    fill = col + (int(235 * a),) if solid else NAVY + (int(215 * a),)
    d.rounded_rectangle([x0, y, x0 + w + 100, y + hh], hh // 2, fill=fill, outline=col + (int(255 * a),), width=4)
    d.text((x0 + 50, y + 24), txt, font=f, fill=WHITE + (int(255 * a),))

def flag(im, cx, cy, w, a):
    """Bandera RD simplificada (cuarteles azul/rojo + cruz blanca)."""
    if a <= 0: return
    h = int(w * 0.64); s = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(s)
    cw = int(w * 0.14); x0 = (w - cw) // 2; y0 = (h - cw) // 2
    d.rectangle([0, 0, w, h], fill=WHITE + (255,))
    d.rectangle([0, 0, x0, y0], fill=RD_BLUE + (255,)); d.rectangle([x0 + cw, y0 + cw, w, h], fill=RD_BLUE + (255,))
    d.rectangle([x0 + cw, 0, w, y0], fill=RD_RED + (255,)); d.rectangle([0, y0 + cw, x0, h], fill=RD_RED + (255,))
    m = Image.new("L", (w, h), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, w, h], max(6, w // 18), fill=255)
    s.putalpha(m)
    paste_alpha(im, s, (int(cx - w / 2), int(cy - h / 2)), a)

# Escenas: gancho | 4 tarjetas (3 s c/u) | resultado | CTA
T_HOOK = 2.8; T_CARD = 3.0; T0 = T_HOOK; T_RES = T0 + 4 * T_CARD; T_CTA = T_RES + 3.4
SWIPE = 0.45  # duración del deslizamiento
CARD_Y = 300

def card_pose(t, k):
    """Devuelve (dx, ang, alpha) de la tarjeta k en el tiempo t, o None si no se ve."""
    a = T0 + k * T_CARD; b = a + T_CARD
    if t < a - 0.01 or t >= b + SWIPE: return None
    if t < a + SWIPE:  # entra desde la derecha
        p = ease(win(t, a, a + SWIPE)); return (int((1 - p) * 1100), (1 - p) * -12, 1.0)
    if t >= b:  # sale a la izquierda (swipe)
        p = ease_io(win(t, b, b + SWIPE)); return (int(-p * 1250), p * 16, 1.0)
    return (0, 0.0, 1.0)

def frame(i):
    t = i / FPS
    im = Image.new("RGBA", (W, H), (8, 12, 22, 255))
    # fondos
    if t < T0:
        frm = kb(P_HOOK, win(t, 0, T0), 1.0, 1.12).convert("RGBA"); frm.alpha_composite(G_BOT); im = frm
    if T0 - 0.01 <= t < T_RES + 0.3:
        k = min(3, max(0, int((t - T0) / T_CARD)))
        frm = kb(CARDS[k]["bg"], win(t, T0 + k * T_CARD, T0 + (k + 1) * T_CARD), 1.0, 1.05).convert("RGBA")
        frm.alpha_composite(G_FLAT)
        lt = t - (T0 + k * T_CARD)
        al = ease(lt / 0.3) if lt < 0.3 else 1
        im = frm if al >= 1 else Image.blend(im, frm, al)
    if t >= T_RES - 0.01 + SWIPE * 0.5 and t < T_CTA:
        frm = kb(P_RES, win(t, T_RES, T_CTA), 1.0, 1.14).convert("RGBA"); frm.alpha_composite(G_BOT)
        al = ease(win(t, T_RES + SWIPE * 0.5, T_RES + SWIPE * 0.5 + 0.3)); im = frm if al >= 1 else Image.blend(im, frm, al)
    if t >= T_CTA - 0.01:
        frm = kb(BL_END, win(t, T_CTA, DUR), 1.0, 1.06).convert("RGBA"); frm.alpha_composite(G_FLAT)
        frm.alpha_composite(Image.new("RGBA", (W, H), NAVY + (60,)))
        al = ease(win(t, T_CTA, T_CTA + 0.3)); im = frm if al >= 1 else Image.blend(im, frm, al)

    # tarjetas (debajo del texto)
    for k, c in enumerate(CARDS):
        pose = card_pose(t, k)
        if pose is None: continue
        dx, ang, _ = pose
        spr = c["img"].rotate(ang, resample=Image.BILINEAR, expand=True) if abs(ang) > 0.05 else c["img"]
        x = (W - spr.width) // 2 + dx; y = CARD_Y + (c["img"].height - spr.height) // 2
        sh = Image.new("RGBA", spr.size, (0, 0, 0, 0)); sh.putalpha(spr.getchannel("A").point(lambda v: int(v * .45)))
        im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(18)), (x + 10, y + 24)) if -spr.width < x + 10 < W else None
        if -spr.width < x < W:
            tmp = Image.new("RGBA", (W, H), (0, 0, 0, 0)); tmp.paste(spr, (x, y), spr); im.alpha_composite(tmp)

    o = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(o)

    # logo en esquina (escenas intermedias)
    if T0 <= t < T_CTA:
        a = fade(t, T0, T_CTA, 0.4, 0.3)
        pl = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dd = ImageDraw.Draw(pl)
        dd.rounded_rectangle([W - LOGO_SM.width - 70, 50, W - 30, 50 + LOGO_SM.height + 30], 26, fill=NAVY + (int(180 * a),))
        im.alpha_composite(pl)
        paste_alpha(im, LOGO_SM, (W - LOGO_SM.width - 50, 65), a)

    # 1 gancho POV (0–2.8 s)
    if t < T0:
        la = fade(t, 0, T0, 0.3, 0.3)
        sc = 0.88 + 0.12 * ease(win(t, 0, 0.6))
        lg = LOGO_BIG.resize((int(LOGO_BIG.width * sc), int(LOGO_BIG.height * sc)), Image.LANCZOS)
        pan = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(pan).rounded_rectangle([70, 120, W - 70, 380], 40, fill=NAVY + (int(190 * la),))
        ImageDraw.Draw(pan).rounded_rectangle([60, 1040, W - 60, 1470], 44, fill=NAVY + (int(175 * fade(t, 0.05, T0, 0.25, 0.3)),))
        im.alpha_composite(pan)
        paste_alpha(im, lg, ((W - lg.width) // 2, 250 - lg.height // 2), la)
        ha = fade(t, 0.05, T0, 0.25, 0.3); dy = 30 * (1 - ease(win(t, .05, .4)))
        ctext(d, 1060, "POV:", fX(120), GOLD, ha, dy)
        ctext(d, 1205, "tienes un lab dental", fX(88), WHITE, ha, dy)
        flag(im, W // 2 + 150, 1373, int(150 * (0.7 + 0.3 * ease(win(t, .1, .45)))), ha)
        ctext(d, 1320, "en RD", fX(104), WHITE, ha, dy, x=W // 2 - 270)
        x2 = fade(t, 0.6, T0, .3, .3)
        pill(d, 1520, "y quieres ir a lo digital  →", x2, solid=True, f=fB(54))

    # 2 tarjetas
    if T0 <= t < T_RES + SWIPE:
        k = min(3, int((t - T0) / T_CARD)); c = CARDS[k]
        a = T0 + k * T_CARD; b = a + T_CARD
        xa = fade(t, a + 0.15, b + 0.05, 0.35, 0.3)
        # contador arriba izquierda
        d.rounded_rectangle([40, 60, 300, 168], 30, fill=NAVY + (int(200 * xa),), outline=GOLD + (int(230 * xa),), width=3)
        ctext(d, 76, f"{k + 1}/4", fX(64), WHITE, xa, x=90, shadow=False)
        yy = CARD_Y + CH + 60
        dy = 24 * (1 - ease(win(t, a + 0.15, a + 0.5)))
        ctext(d, yy, f"{k + 1} · {c['step']}", fX(70), GOLD, xa, dy)
        ctext(d, yy + 92, c["name"], fX(74), WHITE, xa, dy)
        xs = fade(t, a + 0.5, b + 0.05, 0.35, 0.3)
        ctext(d, yy + 190, c["spec"], fB(50), WHITE, xs)
        ctext(d, yy + 258, c["spec2"], fM(46), GREY, xs)
        # indicador de swipe
        if t < b - 0.1:
            ph = ((t - a) * 1.6) % 1
            for j in range(3):
                al = max(0, math.sin(math.pi * ((ph + j * 0.18) % 1))) * xa
                cx = W // 2 - 60 + j * 50
                d.line([(cx, 1828), (cx + 20, 1850), (cx, 1872)], fill=ACC + (int(255 * al),), width=9)
            ctext(d, 1828, "desliza", fM(36), GREY, xa * 0.9, x=W // 2 + 110, shadow=False)
            for j in range(4):
                col = GOLD if j == k else (90, 100, 120)
                d.ellipse([W // 2 - 300 + j * 34, 1840, W // 2 - 300 + j * 34 + 20, 1860], fill=col + (int(255 * xa),))

    # 3 resultado real
    if T_RES + SWIPE * 0.5 <= t < T_CTA:
        x = fade(t, T_RES + SWIPE * 0.5, T_CTA, 0.4, 0.3)
        dy = 30 * (1 - ease(win(t, T_RES + .3, T_RES + .8)))
        ctext(d, 1230, "Y esto sale de", fX(84), WHITE, x, dy)
        ctext(d, 1335, "UNA impresión", fX(100), GOLD, x, dy)
        x2 = fade(t, T_RES + .9, T_CTA, .35, .3)
        pill(d, 1500, "Coronas · barras · esqueléticos", x2, solid=True, f=fB(52))
        ctext(d, 1660, "Trabajo real impreso por MAROCO", fM(42), GREY, x2)

    # 4 CTA RD (+51)
    if t >= T_CTA:
        a = T_CTA
        x = ease(win(t, a, a + .5))
        paste_alpha(im, LOGO_MD, ((W - LOGO_MD.width) // 2, 230), x)
        ctext(d, 500, "Escáner · Fresadora", fB(60), WHITE, x)
        ctext(d, 578, "Impresora SLM · Polvo Cro-Co", fB(60), GOLD, x)
        flag(im, W // 2, 770, 150, ease(win(t, a + .2, a + .7)))
        ctext(d, 860, "COTIZA DESDE RD", fX(86), WHITE, ease(win(t, a + .2, a + .7)))
        x2 = ease(win(t, a + .4, a + .9))
        pulse = 1 + 0.035 * math.sin((t - a) * 5) if t > a + .9 else 1
        bw, bh = int(940 * pulse), int(250 * pulse); by = 1000
        d.rounded_rectangle([(W - bw) // 2, by, (W + bw) // 2, by + bh], 60, fill=(37, 211, 102, int(255 * x2)))
        ctext(d, by + 30, "WhatsApp / Llamadas", fB(46), WHITE, x2, shadow=False)
        ctext(d, by + 95, "+51 988 691 137", fX(100), WHITE, x2, shadow=False)
        x3 = ease(win(t, a + .8, a + 1.3))
        ctext(d, 1330, "Asesoría, cotización y demostración", fM(44), GREY, x3)
        ctext(d, 1490, "MAROCO IMPORTACIONES S.A.C.", fB(48), WHITE, x3)
        ctext(d, 1560, "Láser Fusión 3D · Lima, Perú", fM(44), GOLD, x3)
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
