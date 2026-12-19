"""Reel ciclo 2 día 3 – Placa impresa MAROCO (formato reto "¿reconoces estas 4 piezas?" + mapa de la placa).
Uso: python3 tools/reel_placa_reto.py salida.mp4 [frames_preview,...] [dir_preview]
Basado en tools/reel_referencia.py / reel_rd_resultados.py. Cortes al beat de tools/music.py (112 BPM)."""
import math, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops

W, H, FPS = 1080, 1920, 30
BT = 60 / 112
B = [0, 6, 11, 16, 21, 26, 32, 36, 45]        # cortes en beats
S = [x * BT for x in B]
DUR = S[-1]; N = int(DUR * FPS)
OUT = sys.argv[1]
PREVIEW = [int(x) for x in sys.argv[2].split(",")] if len(sys.argv) > 2 else None
U = "assets/fotos/"; F = "/usr/share/fonts/opentype/inter/"
def font(w, s): return ImageFont.truetype(F + f"Inter-{w}.otf", s)
fB = lambda s: font("Bold", s); fX = lambda s: font("ExtraBold", s); fM = lambda s: font("Medium", s)
ACC = (0, 160, 255); GOLD = (240, 195, 90); WHITE = (245, 248, 252); GREY = (185, 197, 212); NAVY = (6, 10, 20)

def ease(t): t = max(0, min(1, t)); return 1 - (1 - t) ** 3
def ease_io(t): t = max(0, min(1, t)); return t * t * (3 - 2 * t)
def win(t, a, b): return (t - a) / (b - a)
def fade(t, a, b, fi=0.3, fo=0.2): return ease(win(t, a, a + fi)) * (1 - ease(win(t, b - fo, b)))

# Lienzo 9:16 en coordenadas de la foto: placa completa + fondo desenfocado
CW = 1659; CH = int(CW * H / W); OY = 130
def board():
    im = Image.open(U + "placa_impresa_maroco_1.jpg").convert("RGB")
    bg = im.resize((int(im.width * CH / im.height), CH)).crop((200, 0, 200 + CW, CH)).filter(ImageFilter.GaussianBlur(60))
    bg = Image.blend(bg, Image.new("RGB", bg.size, NAVY), 0.55)
    m = Image.new("L", im.size, 255); d = ImageDraw.Draw(m)
    for y in range(160):
        d.line([(0, y), (CW, y)], fill=int(255 * y / 160)); d.line([(0, im.height - 1 - y), (CW, im.height - 1 - y)], fill=int(255 * y / 160))
    bg.paste(im, (0, OY), m); return bg
K = 1659 / 1500
def pt(x, y): return (x * K, y * K + OY)
def r_(d, x, y, r): c = pt(x, y); r *= K; d.ellipse([c[0] - r, c[1] - r, c[0] + r, c[1] + r], fill=255)
def path(pts, w):
    m = Image.new("L", (CW, CH), 0); d = ImageDraw.Draw(m)
    q = [pt(*p) for p in pts]; d.line(q, fill=255, width=int(w * K), joint="curve")
    for p in pts: r_(d, *p, w / 2)
    return m
def m_ppr():
    m = Image.new("L", (CW, CH), 0); d = ImageDraw.Draw(m)
    p = [(450, 425), (560, 520), (740, 620), (765, 715), (560, 765), (500, 860), (470, 980), (375, 1130), (375, 1230),
         (475, 1335), (465, 1490), (300, 1480), (0, 1300), (0, 900), (160, 720), (190, 620), (330, 500)]
    d.polygon([pt(*q) for q in p], fill=255); return m
def m_cor():
    m = Image.new("L", (CW, CH), 0); d = ImageDraw.Draw(m)
    for x, y, r in [(570, 955, 82), (515, 1080, 82), (770, 1115, 118), (505, 1265, 88), (640, 1260, 88)]: r_(d, x, y, r)
    return m
MASKS = [m_cor(),
         path([(665, 790), (780, 805), (875, 900), (945, 975), (985, 1100), (970, 1190), (950, 1280)], 150),
         m_ppr(),
         path([(825, 565), (900, 535), (1075, 535), (1205, 580), (1320, 690), (1385, 800), (1390, 900), (1400, 1010),
               (1330, 1080), (1260, 1160), (1180, 1255)], 180)]
NAMES = ["Coronas", "Puente", "Esquelético (PPR)", "Estructura sobre implantes"]
# cámara por pieza: centro (coords. mostradas 1500x2000) y ancho de ventana
CAM = [(660, 1180, 760), (850, 1130, 860), (395, 1165, 980), (1110, 1080, 980)]
BADGE = [(770, 1115), (875, 900), (270, 900), (1350, 700)]
BOARD = board()
DARK = Image.blend(BOARD, Image.new("RGB", BOARD.size, NAVY), 0.72)
def spot(m):
    m = m.filter(ImageFilter.GaussianBlur(5)).point(lambda v: 255 if v > 127 else 0)
    im = Image.composite(BOARD, DARK, m.filter(ImageFilter.GaussianBlur(3)))
    edge = ImageChops.subtract(m.filter(ImageFilter.MaxFilter(13)), m).filter(ImageFilter.GaussianBlur(1.5))
    im.paste(Image.new("RGB", im.size, GOLD), (0, 0), edge); return im
SPOTS = [spot(m) for m in MASKS]
FULL = (CW / 2, CH / 2, CW)
CAMS = [(pt(x, y)[0], pt(x, y)[1], w * K) for x, y, w in CAM]

def lerpcam(a, b, p):
    p = ease_io(p); return (a[0] + (b[0] - a[0]) * p, a[1] + (b[1] - a[1]) * p, a[2] * (b[2] / a[2]) ** p)
def view(img, cam):
    cx, cy, w = cam; w = min(w, img.width, img.height * W / H); h = w * H / W
    x = min(max(cx - w / 2, 0), img.width - w); y = min(max(cy - h / 2, 0), img.height - h)
    return img.resize((W, H), Image.BILINEAR, box=(x, y, x + w, y + h))

BRIDGE = Image.open(U + "puente_impreso_slm.jpg").convert("RGB")
P2 = Image.open(U + "placa_impresa_maroco_2.jpg").convert("RGB").filter(ImageFilter.GaussianBlur(26))
LOGO = Image.open("assets/logo_maroco.png").convert("RGBA")
def logo(w): return LOGO.resize((w, int(LOGO.height * w / LOGO.width)), Image.LANCZOS)
LOGO_BIG, LOGO_SM, LOGO_MD = logo(820), logo(380), logo(760)

def grad(top, bot):
    g = Image.new("L", (1, H))
    for y in range(H):
        k = y / H; g.putpixel((0, y), int(min(240, 12 + top * max(0, 1 - k / 0.22) + bot * max(0, (k - 0.5) / 0.5))))
    return g.resize((W, H))
def over(top, bot): return Image.merge("RGBA", [Image.new("L", (W, H), c) for c in NAVY] + [grad(top, bot)])
G_HOOK, G_MID = over(130, 300), over(110, 200)
G_FLAT = Image.new("RGBA", (W, H), NAVY + (195,))

def ctext(d, y, txt, f, fill, a=1.0, dy=0, shadow=True, cx=W / 2):
    x = cx - d.textlength(txt, font=f) / 2; al = int(255 * max(0, min(1, a)))
    if shadow: d.text((x + 3, y + dy + 4), txt, font=f, fill=(0, 0, 0, int(al * 0.7)))
    d.text((x, y + dy), txt, font=f, fill=fill + (al,))
def paste_alpha(im, sp, xy, a):
    if a <= 0: return
    s = sp.copy(); s.putalpha(s.getchannel("A").point(lambda v: int(v * a))); im.alpha_composite(s, xy)
def pill(d, y, txt, a, col=ACC, f=None, solid=False, h=116, tc=WHITE):
    f = f or fB(58); w = d.textlength(txt, font=f); x0 = (W - w) / 2 - 48
    d.rounded_rectangle([x0, y, x0 + w + 96, y + h], h / 2, fill=(col if solid else NAVY) + (int(238 * a),), outline=col + (int(255 * a),), width=4)
    d.text((W / 2, y + h / 2), txt, font=f, fill=tc + (int(255 * a),), anchor="mm")
def badge(d, x, y, n, r, a=1.0):
    d.ellipse([x - r, y - r, x + r, y + r], fill=GOLD + (int(255 * a),), outline=NAVY + (int(255 * a),), width=5)
    d.text((x, y), str(n), font=fX(int(r * 1.25)), fill=NAVY + (int(255 * a),), anchor="mm")

def frame(i):
    t = i / FPS
    s = max(k for k in range(len(S) - 1) if t >= S[k] - 1e-6); a, b = S[s], S[s + 1]; q = win(t, a, b)
    # fondos
    if s == 0:
        c0 = (pt(775, 1060)[0], pt(775, 1060)[1], 560); im = view(BOARD, lerpcam(c0, FULL, win(t, 0.5, b))).convert("RGBA"); im.alpha_composite(G_HOOK)
    elif s <= 4:
        k = s - 1; prev = FULL if k == 0 else CAMS[k - 1]
        p = win(t, a, a + 0.55); cam = lerpcam(prev, CAMS[k], p)
        cam = (cam[0], cam[1], cam[2] * (1 - 0.05 * max(0, q)))
        new = view(SPOTS[k], cam)
        if p < 1: new = Image.blend(view(BOARD if k == 0 else SPOTS[k - 1], cam), new, ease(p))
        im = new.convert("RGBA"); im.alpha_composite(G_MID)
    elif s == 5:
        cam = lerpcam(CAMS[3], FULL, win(t, a, a + 0.55)); im = view(BOARD, cam)
        if t < a + .5: im = Image.blend(view(SPOTS[3], cam), im, ease(win(t, a, a + .5)))
        im = im.convert("RGBA"); im.alpha_composite(G_MID)
    elif s == 6:
        im = view(BRIDGE, (540, 960, 1080 * (1 - 0.14 * ease_io(q)))).convert("RGBA"); im.alpha_composite(G_MID)
    else:
        im = view(P2, (830, 1100, 1240 - 80 * q)).convert("RGBA"); im.alpha_composite(G_FLAT)
    o = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(o)

    if 1 <= s <= 6:
        al = fade(t, S[1], S[7], 0.3, 0.2)
        d.rounded_rectangle([W - LOGO_SM.width - 70, 50, W - 30, 80 + LOGO_SM.height], 26, fill=NAVY + (int(190 * al),))
        paste_alpha(o, LOGO_SM, (W - LOGO_SM.width - 50, 65), al)
    if s == 0:
        la = 1 - ease(win(t, b - .2, b)); sc = 0.92 + 0.08 * ease(win(t, 0, .5))
        d.rounded_rectangle([80, 110, W - 80, 170 + LOGO_BIG.height], 40, fill=NAVY + (int(205 * la),))
        lg = LOGO_BIG.resize((int(LOGO_BIG.width * sc), int(LOGO_BIG.height * sc)), Image.LANCZOS)
        paste_alpha(o, lg, ((W - lg.width) // 2, 140 + (LOGO_BIG.height - lg.height) // 2), la)
        dy = 24 * (1 - ease(win(t, 0, .35)))
        d.rounded_rectangle([50, 1155, W - 50, 1735], 44, fill=NAVY + (int(205 * la),))
        ctext(d, 1180, "Técnico dental:", fX(96), GOLD, la, dy)
        ctext(d, 1295, "¿reconoces estas", fX(104), WHITE, la, dy)
        ctext(d, 1415, "4 piezas?", fX(132), WHITE, la, dy)
        pill(d, 1600, "Todas en UNA sola placa", fade(t, 1.1, b, .3, .2), solid=True, f=fB(54), h=108)
    elif s <= 4:
        k = s - 1; rv = a + 2 * BT; x = fade(t, a + .15, b, .25, .12)
        badge(d, 120, 130, s, 66, x)
        if t < rv:
            ctext(d, 1340, "¿Qué pieza es?", fX(100), WHITE, x)
            p = win(t, a, rv); d.rounded_rectangle([240, 1500, 840, 1518], 9, fill=(60, 70, 90, int(255 * x)))
            d.rounded_rectangle([240, 1500, 240 + max(18, 600 * p), 1518], 9, fill=ACC + (int(255 * x),))
        else:
            y = ease(win(t, rv, rv + .2)) * x
            pill(d, 1345, NAMES[k], y, GOLD, fX(66 if k == 3 else 84), solid=True, h=150, tc=NAVY)
        for j in range(4):
            d.rounded_rectangle([190 + j * 180, 1590, 350 + j * 180, 1604], 7, fill=(ACC if j <= k else (60, 70, 90)) + (int(255 * x),))
    elif s == 5:
        x = fade(t, a + .3, b, .3, .15); z = W / CW
        ctext(d, 225, "¿Cuántas acertaste?", fX(92), WHITE, x)
        for j, (bx, by) in enumerate(BADGE):
            px, py = pt(bx, by); badge(d, px * z, py * z, j + 1, 44, fade(t, a + .4 + j * .12, b, .25, .15))
        d.rounded_rectangle([60, 1370, W - 60, 1722], 40, fill=NAVY + (int(225 * x),), outline=ACC + (int(255 * x),), width=3)
        for j, n in enumerate(NAMES):
            y = 1418 + j * 70; badge(d, 130, y, j + 1, 27, x); d.text((180, y), n, font=fB(50), fill=WHITE + (int(255 * x),), anchor="lm")
        d.text((W / 2, 1690), "Coméntalo y guárdalo", font=fB(40), fill=GOLD + (int(255 * x),), anchor="mm")
    elif s == 6:
        x = fade(t, a, b, .3, .15)
        ctext(d, 1290, "Impreso en SLM", fX(100), WHITE, x)
        ctext(d, 1405, "con polvo Cro-Co", fX(92), GOLD, x)
        pill(d, 1550, "CoCrMoW · 15–45 µm", fade(t, a + .35, b, .3, .15), f=fB(60))
    else:
        x = ease(win(t, a, a + .35))
        paste_alpha(o, LOGO_MD, ((W - LOGO_MD.width) // 2, 280), x)
        ctext(d, 600, "Polvo Cro-Co e", fX(84), WHITE, x)
        ctext(d, 700, "impresoras SLM", fX(84), WHITE, x)
        ctext(d, 805, "para tu laboratorio", fX(84), GOLD, x)
        x2 = ease(win(t, a + .3, a + .7)); pu = 1 + (0.03 * math.sin((t - a) * 5) if t > a + .8 else 0)
        bw, bh = 940 * pu, 260 * pu; cy = 1115
        d.rounded_rectangle([(W - bw) / 2, cy - bh / 2, (W + bw) / 2, cy + bh / 2], 60, fill=(18, 140, 74, int(255 * x2)))
        ctext(d, cy - 98, "WhatsApp / Llamadas", fB(48), WHITE, x2, shadow=False)
        ctext(d, cy - 32, "988 691 137", fX(116), WHITE, x2, shadow=False)
        x3 = ease(win(t, a + .6, a + 1))
        ctext(d, 1310, "Asesoría, cotización y demostración", fM(48), WHITE, x3)
        ctext(d, 1385, "Envíos a todo el Perú", fM(48), WHITE, x3)
        ctext(d, 1510, "MAROCO IMPORTACIONES S.A.C.", fB(50), WHITE, x3)
        ctext(d, 1580, "Láser Fusión 3D · Lima, Perú", fM(44), GOLD, x3)
    im.alpha_composite(o)
    return im.convert("RGB")

if PREVIEW:
    for i in PREVIEW: frame(i).save(f"{sys.argv[3]}/p_{i}.jpg", quality=88)
    sys.exit()
p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                      "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "20",
                      "-pix_fmt", "yuv420p", OUT], stdin=subprocess.PIPE)
for i in range(N): p.stdin.write(frame(i).tobytes())
p.stdin.close(); sys.exit(p.wait())
