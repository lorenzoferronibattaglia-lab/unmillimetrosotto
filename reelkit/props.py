"""
Oggetti di scena riutilizzabili (pentola, fornello, spargisale, bottiglia d'olio,
mestolo, spaghetti, bolle, molecole, ioni, gocce d'olio, granuli d'amido).
Tutti i colori vengono letti dal modulo engine a runtime, così il tema è intercambiabile.
"""
import math
import random

import cairo

import engine as E

OIL = (0.98, 0.80, 0.25)
OIL_DARK = (0.85, 0.62, 0.10)
PASTA = (0.98, 0.84, 0.42)
PASTA_DARK = (0.80, 0.62, 0.22)
STARCH = (0.97, 0.97, 0.92)


def stove(cr, cx, y, w):
    E.rounded_rect(cr, cx - w / 2, y, w, 70, 14)
    cr.set_source_rgb(0.20, 0.22, 0.26)
    cr.fill_preserve()
    cr.set_source_rgb(*E.INK)
    cr.set_line_width(5)
    cr.stroke()


def flames(cr, cx, y, w, t, intensity=1.0):
    n = 7
    for i in range(n):
        fx = cx - w / 2 + (i + 0.5) * w / n
        hgt = (55 + 18 * math.sin(t * 13 + i * 1.7)) * intensity
        for col, k in ((E.RED, 1.0), (E.YELLOW, 0.55)):
            cr.move_to(fx - 22 * k, y)
            cr.curve_to(fx - 20 * k, y - hgt * 0.5 * k, fx, y - hgt * k * 0.9, fx, y - hgt * k)
            cr.curve_to(fx, y - hgt * k * 0.9, fx + 20 * k, y - hgt * 0.5 * k, fx + 22 * k, y)
            cr.close_path()
            cr.set_source_rgb(*col)
            cr.fill()


def pot(cr, cx, top, w, h, water_level=0.72, t=0.0, wave=1.0, liquid=None):
    """Pentola in sezione. Ritorna (ix0, ix1, superficie_y, fondo_y) dell'interno."""
    x0, x1 = cx - w / 2, cx + w / 2
    bottom = top + h
    for sx in (-1, 1):
        hx = cx + sx * (w / 2 + 10) - (50 if sx < 0 else 0)
        E.rounded_rect(cr, hx, top + 40, 60, 34, 14)
        cr.set_source_rgb(*E.STEEL_DARK)
        cr.fill_preserve()
        cr.set_source_rgb(*E.INK)
        cr.set_line_width(5)
        cr.stroke()
    E.rounded_rect(cr, x0, top, w, h, 30)
    cr.set_source_rgb(*E.STEEL)
    cr.fill_preserve()
    cr.set_source_rgb(*E.INK)
    cr.set_line_width(6)
    cr.stroke()
    ix0, ix1, itop, ibot = x0 + 22, x1 - 22, top + 10, bottom - 22
    E.rounded_rect(cr, ix0, itop, ix1 - ix0, ibot - itop, 18)
    cr.set_source_rgb(0.86, 0.89, 0.92)
    cr.fill()
    surf_y = ibot - (ibot - itop) * water_level
    cr.save()
    E.rounded_rect(cr, ix0, itop, ix1 - ix0, ibot - itop, 18)
    cr.clip()
    cr.move_to(ix0, ibot)
    for i in range(31):
        xx = E.lerp(ix0, ix1, i / 30)
        cr.line_to(xx, surf_y + wave * 7 * math.sin(xx * 0.03 + t * 4))
    cr.line_to(ix1, ibot)
    cr.close_path()
    g = cairo.LinearGradient(0, surf_y, 0, ibot)
    c0, c1 = (E.WATER, E.WATER_DEEP) if liquid is None else liquid
    g.add_color_stop_rgb(0, *c0)
    g.add_color_stop_rgb(1, *c1)
    cr.set_source(g)
    cr.fill()
    cr.restore()
    return ix0, ix1, surf_y, ibot


def pot_rim(cr, cx, top, w):
    """Bordo della pentola: va disegnato DOPO il contenuto che sporge."""
    E.rounded_rect(cr, cx - w / 2 - 14, top - 8, w + 28, 26, 12)
    cr.set_source_rgb(*E.STEEL_DARK)
    cr.fill_preserve()
    cr.set_source_rgb(*E.INK)
    cr.set_line_width(5)
    cr.stroke()


def kitchen_pot(cr, t, cx=540, top=840, w=560, h=380, water_level=0.72, liquid=None, fire=1.0):
    """Fornello + fiamme + pentola: la composizione standard. fire in [0,1] = intensita' della fiamma (0 = spenta)."""
    stove(cr, cx, top + h + 35, w + 60)
    if fire > 0.02:
        flames(cr, cx, top + h + 35, w * 0.68, t, intensity=fire)
    inner = pot(cr, cx, top, w, h, water_level, t, liquid=liquid)
    return inner


def shaker(cr, x, y, angle, label="SALE"):
    """Spargisale. Il tappo forato è in alto a riposo (asse -y).
    ATTENZIONE FISICA: per versare verso sinistra usare angle NEGATIVO."""
    cr.save()
    cr.translate(x, y)
    cr.rotate(angle)
    E.rounded_rect(cr, -55, -80, 110, 150, 30)
    cr.set_source_rgb(0.95, 0.96, 0.98)
    cr.fill_preserve()
    cr.set_source_rgb(*E.INK)
    cr.set_line_width(6)
    cr.stroke()
    E.rounded_rect(cr, -58, -120, 116, 52, 16)
    cr.set_source_rgb(*E.STEEL)
    cr.fill_preserve()
    cr.set_source_rgb(*E.INK)
    cr.stroke()
    for hx in (-25, 0, 25):
        E.circle(cr, hx, -120, 6, E.INK, lw=0)
    lsz = 36
    while lsz > 18 and E.text_extents(cr, label, lsz).x_advance > 100:
        lsz -= 2
    E.outlined_text(cr, label, 0, 12, lsz, fill=E.INK, lw=0)
    cr.restore()


def oil_bottle(cr, x, y, angle):
    """Bottiglia d'olio. Il collo è in alto a riposo (asse -y).
    Per versare verso sinistra usare angle NEGATIVO."""
    cr.save()
    cr.translate(x, y)
    cr.rotate(angle)
    # corpo
    E.rounded_rect(cr, -55, -60, 110, 190, 26)
    cr.set_source_rgba(0.75, 0.88, 0.70, 0.95)
    cr.fill_preserve()
    cr.set_source_rgb(*E.INK)
    cr.set_line_width(6)
    cr.stroke()
    # olio dentro
    E.rounded_rect(cr, -45, -10, 90, 130, 20)
    cr.set_source_rgb(*OIL)
    cr.fill()
    # collo
    cr.move_to(-55, -40)
    cr.curve_to(-55, -90, -22, -100, -22, -130)
    cr.line_to(22, -130)
    cr.curve_to(22, -100, 55, -90, 55, -40)
    cr.close_path()
    cr.set_source_rgba(0.75, 0.88, 0.70, 0.95)
    cr.fill_preserve()
    cr.set_source_rgb(*E.INK)
    cr.stroke()
    E.rounded_rect(cr, -26, -158, 52, 32, 8)
    cr.set_source_rgb(*E.RED)
    cr.fill_preserve()
    cr.set_source_rgb(*E.INK)
    cr.stroke()
    # etichetta
    E.rounded_rect(cr, -46, 30, 92, 54, 10)
    cr.set_source_rgb(1, 1, 1)
    cr.fill()
    E.outlined_text(cr, "OLIO", 0, 68, 30, fill=E.INK, lw=0)
    cr.restore()


def mouth_point(x, y, angle, dist):
    """Posizione dell'apertura di un contenitore ruotato di `angle`,
    con l'apertura a distanza `dist` lungo l'asse -y a riposo."""
    return x + dist * math.sin(angle), y - dist * math.cos(angle)


def falling_grains(cr, t, t0, origin, until_y, n=26, spread=18, drift=-40, size=16, gap=0.09, seed=3):
    rnd = random.Random(seed)
    ox, oy = origin
    for i in range(n):
        k = t - (t0 + i * gap)
        if k < 0:
            continue
        gx = ox + rnd.uniform(-spread, spread) + k * drift
        gy = oy + 900 * k * k
        if gy < until_y:
            E_salt(cr, gx, gy, size, k * 4)


def E_salt(cr, x, y, s, angle=0.0, alpha=1.0):
    cr.save()
    cr.translate(x, y)
    cr.rotate(angle)
    E.rounded_rect(cr, -s / 2, -s / 2, s, s, s * 0.15)
    cr.set_source_rgba(1, 1, 1, alpha)
    cr.fill_preserve()
    cr.set_source_rgba(0.55, 0.6, 0.68, alpha)
    cr.set_line_width(max(2, s * 0.08))
    cr.stroke()
    cr.restore()


def oil_stream(cr, t, t0, t1, origin, surf_y):
    """Filo d'olio che scende dall'apertura fino alla superficie."""
    p = E.prog(t, t0, t0 + 0.3)
    q = E.prog(t, t1, t1 + 0.3)
    if p <= 0 or q >= 1:
        return
    ox, oy = origin
    top = E.lerp(oy, surf_y, q)
    bot = E.lerp(oy, surf_y, p)
    cr.move_to(ox, top)
    cr.line_to(ox - 6, bot)
    cr.set_source_rgb(*OIL)
    cr.set_line_width(12)
    cr.set_line_cap(cairo.LINE_CAP_ROUND)
    cr.stroke()
    cr.set_line_cap(cairo.LINE_CAP_BUTT)


def oil_slick(cr, ix0, ix1, surf_y, t, amount, thickness=18):
    """Strato d'olio che galleggia sulla superficie (amount 0..1)."""
    if amount <= 0:
        return
    cx = (ix0 + ix1) / 2
    half = (ix1 - ix0) / 2 * amount
    cr.move_to(cx - half, surf_y)
    for i in range(21):
        xx = E.lerp(cx - half, cx + half, i / 20)
        cr.line_to(xx, surf_y - 4 + 4 * math.sin(xx * 0.03 + t * 4))
    for i in range(20, -1, -1):
        xx = E.lerp(cx - half, cx + half, i / 20)
        cr.line_to(xx, surf_y + thickness * amount + 3 * math.sin(xx * 0.05 + t * 3))
    cr.close_path()
    cr.set_source_rgba(*OIL, 0.95)
    cr.fill_preserve()
    cr.set_source_rgb(*OIL_DARK)
    cr.set_line_width(3)
    cr.stroke()


def spaghetti(cr, ix0, ix1, bot, t, n=14, clump=0.0, separate=0.0, height=300, seed=8):
    """Spaghetti in pentola. clump 0..1 li stringe in un mazzo, separate 0..1 li apre e li muove."""
    rnd = random.Random(seed)
    cr.set_line_width(9)
    cr.set_line_cap(cairo.LINE_CAP_ROUND)
    cx = (ix0 + ix1) / 2
    for i in range(n):
        x0 = rnd.uniform(ix0 + 30, ix1 - 30)
        a = rnd.uniform(-0.5, 0.5)
        x0 = E.lerp(x0, cx + (x0 - cx) * 0.15, clump)
        a = E.lerp(a, a * 0.1, clump)
        if separate > 0:
            a += separate * 0.35 * math.sin(t * 2.5 + i)
        x1 = x0 + height * math.sin(a)
        y1 = bot - 15 - height * math.cos(a)
        cr.move_to(x0, bot - 15)
        cr.line_to(x1, y1)
        cr.set_source_rgb(*PASTA)
        cr.stroke()
    cr.set_line_cap(cairo.LINE_CAP_BUTT)


def spoon(cr, x, y, angle):
    """Mestolo di legno, impugnatura in alto."""
    cr.save()
    cr.translate(x, y)
    cr.rotate(angle)
    E.rounded_rect(cr, -12, -420, 24, 380, 12)
    cr.set_source_rgb(0.72, 0.50, 0.28)
    cr.fill_preserve()
    cr.set_source_rgb(*E.INK)
    cr.set_line_width(5)
    cr.stroke()
    cr.save()
    cr.scale(1, 1.4)
    cr.arc(0, -10, 40, 0, 2 * math.pi)
    cr.restore()
    cr.set_source_rgb(0.72, 0.50, 0.28)
    cr.fill_preserve()
    cr.set_source_rgb(*E.INK)
    cr.stroke()
    cr.restore()


def bubble(cr, x, y, r, alpha=1.0):
    cr.arc(x, y, r, 0, 2 * math.pi)
    cr.set_source_rgba(0.85, 0.95, 1.0, 0.55 * alpha)
    cr.fill_preserve()
    cr.set_source_rgba(1, 1, 1, alpha)
    cr.set_line_width(3)
    cr.stroke()


def water_molecule(cr, x, y, scale=1.0, angle=0.0, alpha=1.0):
    cr.save()
    cr.translate(x, y)
    cr.rotate(angle)
    cr.scale(scale, scale)
    for s in (-1, 1):
        a = math.pi / 2 + s * math.radians(52)
        E.circle(cr, 30 * math.cos(a), 30 * math.sin(a), 15, E.WHITE, lw=3.5, alpha=alpha)
    E.circle(cr, 0, 0, 25, E.O_RED, lw=3.5, alpha=alpha)
    cr.restore()


def oil_molecule(cr, x, y, scale=1.0, angle=0.0, alpha=1.0, length=6):
    """Molecola grassa stilizzata: testa + lunga catena a zig-zag."""
    cr.save()
    cr.translate(x, y)
    cr.rotate(angle)
    cr.scale(scale, scale)
    cr.move_to(-length * 14 / 2, 0)
    for i in range(length + 1):
        cr.line_to(-length * 14 / 2 + i * 14, -8 if i % 2 else 8)
    cr.set_source_rgba(*OIL_DARK, alpha)
    cr.set_line_width(7)
    cr.set_line_join(cairo.LINE_JOIN_ROUND)
    cr.stroke()
    for i in range(length + 1):
        E.circle(cr, -length * 14 / 2 + i * 14, -8 if i % 2 else 8, 9, OIL, lw=2.5, alpha=alpha)
    cr.restore()


def starch_grain(cr, x, y, r, alpha=1.0):
    cr.arc(x, y, r, 0, 2 * math.pi)
    cr.set_source_rgba(*STARCH, alpha)
    cr.fill_preserve()
    cr.set_source_rgba(0.7, 0.68, 0.55, alpha)
    cr.set_line_width(3)
    cr.stroke()


def check_card(cr, x, y, text, ok, t, t0, w=880):
    p = E.ease_out_back(E.prog(t, t0, t0 + 0.4))
    if p <= 0:
        return
    cr.save()
    cr.translate(x, y)
    cr.scale(p, p)
    E.rounded_rect(cr, -w / 2, -85, w, 170, 40)
    cr.set_source_rgb(*E.WHITE)
    cr.fill_preserve()
    cr.set_source_rgb(*E.INK)
    cr.set_line_width(7)
    cr.stroke()
    # il testo si restringe per non toccare l'icona
    size = 80
    while size > 34 and E.text_extents(cr, text, size).x_advance > w - 60 - 190:
        size -= 4
    E.outlined_text(cr, text, -w / 2 + 60, size * 0.37, size, fill=E.INK, lw=0, anchor="left")
    col = (0.2, 0.75, 0.35) if ok else E.RED
    E.circle(cr, w / 2 - 110, 0, 58, col, lw=6)
    cr.set_source_rgb(*E.WHITE)
    cr.set_line_width(16)
    cr.set_line_cap(cairo.LINE_CAP_ROUND)
    bx = w / 2 - 110
    if ok:
        cr.move_to(bx - 30, 2)
        cr.line_to(bx - 8, 26)
        cr.line_to(bx + 32, -22)
    else:
        cr.move_to(bx - 24, -24)
        cr.line_to(bx + 24, 24)
        cr.move_to(bx + 24, -24)
        cr.line_to(bx - 24, 24)
    cr.stroke()
    cr.set_line_cap(cairo.LINE_CAP_BUTT)
    cr.restore()


def pointer(cr, x0, y0, x1, y1, t, t0, color=None):
    """Freccia curva che compare (stile 'cerchio + freccia')."""
    p = E.ease(E.prog(t, t0, t0 + 0.35))
    if p <= 0:
        return
    color = color or E.RED
    xe, ye = E.lerp(x0, x1, p), E.lerp(y0, y1, p)
    mx, my = (x0 + xe) / 2 + 60, (y0 + ye) / 2
    cr.move_to(x0, y0)
    cr.curve_to(mx, my, mx, my, xe, ye)
    cr.set_source_rgb(*E.INK)
    cr.set_line_width(20)
    cr.set_line_cap(cairo.LINE_CAP_ROUND)
    cr.stroke_preserve()
    cr.set_source_rgb(*color)
    cr.set_line_width(11)
    cr.stroke()
    if p >= 1:
        ang = math.atan2(ye - my, xe - mx)
        cr.move_to(xe + 10 * math.cos(ang), ye + 10 * math.sin(ang))
        cr.line_to(xe - 34 * math.cos(ang - 0.5), ye - 34 * math.sin(ang - 0.5))
        cr.line_to(xe - 34 * math.cos(ang + 0.5), ye - 34 * math.sin(ang + 0.5))
        cr.close_path()
        cr.set_source_rgb(*color)
        cr.fill_preserve()
        cr.set_source_rgb(*E.INK)
        cr.set_line_width(4)
        cr.stroke()
    cr.set_line_cap(cairo.LINE_CAP_BUTT)


def microwave(cr, cx, cy, w, h, t, on=0.0, food="lasagna", heat=0.0):
    """Forno a microonde frontale. on 0..1 accende la luce interna, heat 0..1 colora il cibo."""
    x0, y0 = cx - w / 2, cy - h / 2
    E.rounded_rect(cr, x0, y0, w, h, 34)
    cr.set_source_rgb(0.86, 0.88, 0.91)
    cr.fill_preserve()
    cr.set_source_rgb(*E.INK)
    cr.set_line_width(7)
    cr.stroke()
    # finestra
    wx0, wy0, ww, wh = x0 + 34, y0 + 34, w * 0.66, h - 68
    E.rounded_rect(cr, wx0, wy0, ww, wh, 22)
    light = 0.18 + 0.55 * on
    cr.set_source_rgb(0.12 + light * 0.9, 0.12 + light * 0.8, 0.10 + light * 0.35)
    cr.fill_preserve()
    cr.set_source_rgb(*E.INK)
    cr.set_line_width(6)
    cr.stroke()
    # piatto girevole + cibo
    pcx, pcy = wx0 + ww / 2, wy0 + wh - 70
    cr.save()
    cr.translate(pcx, pcy)
    cr.scale(1, 0.28)
    cr.arc(0, 0, ww * 0.38, 0, 2 * math.pi)
    cr.restore()
    cr.set_source_rgb(0.92, 0.94, 0.96)
    cr.fill_preserve()
    cr.set_source_rgb(*E.INK)
    cr.set_line_width(4)
    cr.stroke()
    fw, fh = ww * 0.46, 90
    fx, fy = pcx - fw / 2, pcy - fh - 6
    col = (E.lerp(0.95, 0.93, heat), E.lerp(0.80, 0.45, heat), E.lerp(0.55, 0.20, heat))
    E.rounded_rect(cr, fx, fy, fw, fh, 14)
    cr.set_source_rgb(*col)
    cr.fill_preserve()
    cr.set_source_rgb(*E.INK)
    cr.set_line_width(5)
    cr.stroke()
    for k in (1, 2):
        cr.move_to(fx + 10, fy + k * fh / 3)
        cr.line_to(fx + fw - 10, fy + k * fh / 3)
        cr.set_source_rgba(0.75, 0.25, 0.15, 0.8)
        cr.set_line_width(6)
        cr.stroke()
    # onde se acceso
    if on > 0.05:
        for i in range(3):
            ph = (t * 1.6 + i / 3) % 1.0
            cr.arc(pcx, fy + fh / 2, 40 + ph * 160, math.pi * 1.1, math.pi * 1.9)
            cr.set_source_rgba(1, 1, 1, 0.5 * (1 - ph) * on)
            cr.set_line_width(5)
            cr.stroke()
    # pannello comandi
    px = wx0 + ww + 30
    E.rounded_rect(cr, px, wy0, x0 + w - 34 - px, 70, 12)
    cr.set_source_rgb(0.15, 0.17, 0.2)
    cr.fill()
    secs = max(0, 90 - int(t * 6) % 90)
    E.outlined_text(cr, f"{secs // 60}:{secs % 60:02d}", px + (x0 + w - 34 - px) / 2, wy0 + 50, 38,
                    fill=(0.4, 1.0, 0.5), lw=0)
    for j in range(2):
        E.circle(cr, px + (x0 + w - 34 - px) / 2, wy0 + 150 + j * 110, 34, E.STEEL, lw=5)
    E.rounded_rect(cr, x0 + w - 40, y0 + 60, 14, h - 120, 7)
    cr.set_source_rgb(*E.STEEL_DARK)
    cr.fill()


def field_plates(cr, cx, cy, r, level, alpha=1.0):
    """Piastre sopra e sotto la lente. level in [-1, 1] varia in modo continuo:
    i colori sfumano (mai scatti rosso/blu) per non creare lampeggiamenti."""
    pos, neg = (0.85, 0.42, 0.40), (0.40, 0.55, 0.85)  # toni smorzati, non saturi
    for k, yy in ((1, cy - r - 70), (-1, cy + r + 70)):
        v = k * level  # +1 = piastra positiva
        mix = (1 - v) / 2
        col = tuple(E.lerp(p0, n0, mix) for p0, n0 in zip(pos, neg))
        E.rounded_rect(cr, cx - 230, yy - 26, 460, 52, 26)
        cr.set_source_rgba(*col, alpha)
        cr.fill_preserve()
        cr.set_source_rgba(*E.INK, alpha)
        cr.set_line_width(5)
        cr.stroke()
        if abs(v) > 0.35:
            E.outlined_text(cr, "+ + + +" if v > 0 else "− − − −", cx, yy + 16, 44, fill=E.WHITE, lw=0,
                            alpha=alpha * min(1.0, (abs(v) - 0.35) / 0.4))


GREEN_OK = (0.20, 0.72, 0.38)
ICE = (0.84, 0.94, 1.0)


def ice_cube(cr, x, y, s, angle=0.0, alpha=0.9):
    cr.save()
    cr.translate(x, y)
    cr.rotate(angle)
    E.rounded_rect(cr, -s / 2, -s / 2, s, s, s * 0.22)
    cr.set_source_rgba(*ICE, alpha)
    cr.fill_preserve()
    cr.set_source_rgba(0.45, 0.65, 0.85, alpha)
    cr.set_line_width(4)
    cr.stroke()
    cr.move_to(-s * 0.25, -s * 0.2)
    cr.line_to(s * 0.05, -s * 0.3)
    cr.set_source_rgba(1, 1, 1, alpha)
    cr.set_line_width(5)
    cr.stroke()
    cr.restore()


def wine_bottle(cr, x, y, scale=1.0, angle=0.0, label="VINO", cork=True):
    """Bottiglia di vino, fondo in (x, y) a riposo; collo verso l'alto."""
    cr.save()
    cr.translate(x, y)
    cr.rotate(angle)
    cr.scale(scale, scale)
    cr.move_to(-60, 0)
    cr.line_to(-60, -330)
    cr.curve_to(-60, -400, -24, -410, -22, -470)
    cr.line_to(-22, -560)
    cr.line_to(22, -560)
    cr.line_to(22, -470)
    cr.curve_to(24, -410, 60, -400, 60, -330)
    cr.line_to(60, 0)
    cr.close_path()
    cr.set_source_rgb(0.16, 0.32, 0.20)
    cr.fill_preserve()
    cr.set_source_rgb(*E.INK)
    cr.set_line_width(6)
    cr.stroke()
    E.rounded_rect(cr, -48, -260, 96, 120, 10)
    cr.set_source_rgb(0.96, 0.93, 0.85)
    cr.fill()
    lsz = 30
    while lsz > 16 and E.text_extents(cr, label, lsz).x_advance > 86:
        lsz -= 2
    E.outlined_text(cr, label, 0, -190, lsz, fill=E.INK, lw=0)
    if cork:
        E.rounded_rect(cr, -24, -585, 48, 40, 6)
        cr.set_source_rgb(0.55, 0.12, 0.18)
        cr.fill()
    cr.move_to(-40, -320)
    cr.line_to(-40, -40)
    cr.set_source_rgba(1, 1, 1, 0.25)
    cr.set_line_width(10)
    cr.stroke()
    cr.restore()


def ice_bucket(cr, cx, top, w, h, t, frost=0.0, salt_t=None, water_level=0.62):
    """Secchiello in sezione con acqua, cubetti e bottiglia. Ritorna (ix0, ix1, superficie, fondo)."""
    x0, x1 = cx - w / 2, cx + w / 2
    bot = top + h
    inset = 40
    # bottiglia dietro (sporge dal secchiello)
    wine_bottle(cr, cx + 30, bot - 30, scale=0.95, angle=0.08)
    # acqua dentro il secchiello (trapezio)
    surf = bot - (h - 20) * water_level
    def side(y):
        k = (y - top) / h
        return E.lerp(x0, x0 + inset, k), E.lerp(x1, x1 - inset, k)
    l0, r0 = side(surf)
    l1, r1 = side(bot - 12)
    cr.move_to(l0, surf)
    for i in range(21):
        xx = E.lerp(l0, r0, i / 20)
        cr.line_to(xx, surf + 5 * math.sin(xx * 0.03 + t * 3))
    cr.line_to(r1, bot - 12)
    cr.line_to(l1, bot - 12)
    cr.close_path()
    cr.set_source_rgba(0.55, 0.78, 0.95, 0.75)
    cr.fill()
    # cubetti galleggianti
    rnd = random.Random(12)
    for i in range(9):
        xx = rnd.uniform(l0 + 40, r0 - 40)
        yy = surf + rnd.uniform(-10, 60) + 4 * math.sin(t * 2 + i)
        ice_cube(cr, xx, yy, rnd.uniform(50, 70), angle=rnd.uniform(-0.5, 0.5) + 0.05 * math.sin(t + i))
    # secchiello in metallo (pareti), davanti
    cr.move_to(x0, top)
    cr.line_to(x1, top)
    cr.line_to(x1 - inset, bot)
    cr.line_to(x0 + inset, bot)
    cr.close_path()
    cr.set_source_rgba(0.75, 0.79, 0.84, 0.28)
    cr.fill_preserve()
    cr.set_source_rgb(*E.INK)
    cr.set_line_width(7)
    cr.stroke()
    E.rounded_rect(cr, x0 - 14, top - 14, w + 28, 28, 14)
    cr.set_source_rgb(*E.STEEL)
    cr.fill_preserve()
    cr.set_source_rgb(*E.INK)
    cr.set_line_width(5)
    cr.stroke()
    # brina sulle pareti
    if frost > 0:
        rnd = random.Random(3)
        for i in range(60):
            fy = rnd.uniform(top + 20, bot - 20)
            fl, fr = side(fy)
            fx = fl + 8 if i % 2 else fr - 8
            E.circle(cr, fx + rnd.uniform(-6, 6), fy, rnd.uniform(3, 7), (1, 1, 1), lw=0, alpha=0.8 * frost)
    return l0, r0, surf, bot


def lid(cr, cx, y, w, lift=0.0, angle=0.0):
    """Coperchio appoggiato sul bordo della pentola (y = bordo). lift lo solleva."""
    cr.save()
    cr.translate(cx, y - lift)
    cr.rotate(angle)
    cr.move_to(-w / 2 - 16, 0)
    cr.curve_to(-w / 2, -70, w / 2, -70, w / 2 + 16, 0)
    cr.close_path()
    cr.set_source_rgb(*E.STEEL)
    cr.fill_preserve()
    cr.set_source_rgb(*E.INK)
    cr.set_line_width(6)
    cr.stroke()
    E.rounded_rect(cr, -40, -82, 80, 26, 12)
    cr.set_source_rgb(*E.STEEL_DARK)
    cr.fill_preserve()
    cr.set_source_rgb(*E.INK)
    cr.stroke()
    cr.restore()


def steam(cr, x, y, t, n=4, alpha=0.7, spread=120):
    for i in range(n):
        ph = (t * 0.5 + i / n) % 1.0
        xx = x + math.sin(ph * 6 + i) * 25 + (i - n / 2) * spread / n
        yy = y - ph * 220
        cr.arc(xx, yy, 18 + ph * 22, 0, 2 * math.pi)
        cr.set_source_rgba(1, 1, 1, alpha * (1 - ph) * 0.6)
        cr.fill()


WINE = (0.50, 0.06, 0.14)


def wine_glass(cr, cx, base_y, scale=1.0, fill=0.45, t=0.0):
    """Calice da rosso: base in base_y."""
    cr.save()
    cr.translate(cx, base_y)
    cr.scale(scale, scale)
    # coppa
    def bowl_path():
        cr.move_to(-150, -560)
        cr.curve_to(-170, -380, -120, -260, 0, -250)
        cr.curve_to(120, -260, 170, -380, 150, -560)
    # vino (parte bassa della coppa)
    cr.save()
    bowl_path()
    cr.close_path()
    cr.clip()
    top = -250 - 310 * fill
    cr.move_to(-200, top + 6 * math.sin(t * 2))
    cr.curve_to(-60, top - 8, 60, top + 8, 200, top + 6 * math.sin(t * 2 + 1))
    cr.line_to(200, 0)
    cr.line_to(-200, 0)
    cr.close_path()
    cr.set_source_rgb(*WINE)
    cr.fill()
    cr.restore()
    bowl_path()
    cr.set_source_rgba(1, 1, 1, 0.9)
    cr.set_line_width(8)
    cr.stroke()
    # gambo e piede
    cr.move_to(0, -250)
    cr.line_to(0, -20)
    cr.set_line_width(12)
    cr.stroke()
    cr.save()
    cr.scale(1, 0.22)
    cr.arc(0, -20 / 0.22, 110, 0, 2 * math.pi)
    cr.restore()
    cr.set_line_width(8)
    cr.stroke()
    # riflesso
    cr.move_to(-110, -520)
    cr.curve_to(-125, -420, -100, -350, -70, -320)
    cr.set_source_rgba(1, 1, 1, 0.35)
    cr.set_line_width(10)
    cr.stroke()
    cr.restore()
    return cx, base_y - (250 + 310 * fill) * scale


def ethanol(cr, x, y, scale=1.0, angle=0.0, alpha=1.0):
    """Etanolo stilizzato: due carboni scuri, ossigeno rosso, idrogeni bianchi."""
    cr.save()
    cr.translate(x, y)
    cr.rotate(angle)
    cr.scale(scale, scale)
    for hx, hy in ((-62, -18), (-58, 22), (-30, -34), (10, 34), (66, 22)):
        E.circle(cr, hx, hy, 12, E.WHITE, lw=3, alpha=alpha)
    E.circle(cr, -36, 0, 22, (0.25, 0.27, 0.30), lw=3.5, alpha=alpha)
    E.circle(cr, 6, 0, 22, (0.25, 0.27, 0.30), lw=3.5, alpha=alpha)
    E.circle(cr, 46, 6, 22, E.O_RED, lw=3.5, alpha=alpha)
    cr.restore()


def co2(cr, x, y, scale=1.0, angle=0.0, alpha=1.0):
    """CO2: carbonio scuro al centro, due ossigeni rossi ai lati."""
    cr.save()
    cr.translate(x, y)
    cr.rotate(angle)
    cr.scale(scale, scale)
    for sx in (-1, 1):
        E.circle(cr, sx * 30, 0, 19, E.O_RED, lw=3.5, alpha=alpha)
    E.circle(cr, 0, 0, 20, (0.25, 0.27, 0.30), lw=3.5, alpha=alpha)
    cr.restore()


VIT = (1.0, 0.62, 0.12)


def vitamin(cr, x, y, r=22, alpha=1.0, label="C"):
    """Vitamina stilizzata: esagono arancione con lettera."""
    cr.save()
    cr.translate(x, y)
    for i in range(6):
        a = math.pi / 6 + i * math.pi / 3
        (cr.move_to if i == 0 else cr.line_to)(r * math.cos(a), r * math.sin(a))
    cr.close_path()
    cr.set_source_rgba(*VIT, alpha)
    cr.fill_preserve()
    cr.set_source_rgba(*E.INK, alpha)
    cr.set_line_width(3.5)
    cr.stroke()
    E.outlined_text(cr, label, 0, r * 0.45, r * 1.2, fill=E.WHITE, lw=0, alpha=alpha)
    cr.restore()


def glass_of(cr, cx, base_y, liquid=(0.62, 0.82, 0.97), fill=0.6, t=0.0, ice=0, scale=1.0, bubbles=False):
    """Bicchiere dritto con liquido; ice = numero di cubetti che GALLEGGIANO in superficie."""
    cr.save()
    cr.translate(cx, base_y)
    cr.scale(scale, scale)
    w_top, w_bot, h = 300, 230, 480
    top = -h
    lvl = -h * fill
    cr.move_to(-w_bot / 2, 0)
    cr.line_to(w_bot / 2, 0)
    cr.line_to(w_top / 2 - (w_top - w_bot) / 2 * (1 - fill), lvl)
    cr.line_to(-w_top / 2 + (w_top - w_bot) / 2 * (1 - fill), lvl)
    cr.close_path()
    cr.set_source_rgba(*liquid, 0.85)
    cr.fill()
    if bubbles:
        for i in range(10):
            ph = (t * 0.5 + i * 0.1) % 1.0
            bx = -80 + (i * 37) % 160
            E.circle(cr, bx + 6 * math.sin(t * 3 + i), -10 - ph * (-lvl - 20), 5 + 3 * ph, (1, 1, 1), lw=0, alpha=0.8 * (1 - ph * 0.5))
    rnd = random.Random(5)
    for i in range(ice):
        ice_cube(cr, -90 + i * 75 + rnd.uniform(-8, 8), lvl + 8 + 5 * math.sin(t * 2 + i), 66, angle=rnd.uniform(-0.4, 0.4))
    cr.move_to(-w_top / 2, top)
    cr.line_to(-w_bot / 2, 0)
    cr.line_to(w_bot / 2, 0)
    cr.line_to(w_top / 2, top)
    cr.set_source_rgba(1, 1, 1, 0.95)
    cr.set_line_width(8)
    cr.stroke()
    cr.restore()


def teaspoon(cr, x, y, scale=1.0):
    """Cucchiaino d'acciaio verticale: manico verso il basso da (x, y), conca in alto."""
    cr.save()
    cr.translate(x, y)
    cr.scale(scale, scale)
    steel = (0.80, 0.83, 0.87)
    E.rounded_rect(cr, -9, -10, 18, 200, 9)
    cr.set_source_rgb(*steel)
    cr.fill_preserve()
    cr.set_source_rgb(*E.INK)
    cr.set_line_width(5)
    cr.stroke()
    cr.save()
    cr.translate(0, -50)
    cr.scale(1, 1.45)
    cr.arc(0, 0, 34, 0, 2 * math.pi)
    cr.restore()
    cr.set_source_rgb(*steel)
    cr.fill_preserve()
    cr.set_source_rgb(*E.INK)
    cr.stroke()
    cr.save()
    cr.translate(-10, -62)
    cr.scale(1, 1.8)
    cr.arc(0, 0, 8, 0, 2 * math.pi)
    cr.restore()
    cr.set_source_rgba(1, 1, 1, 0.7)
    cr.fill()
    cr.restore()


SUGAR = (1.0, 0.98, 0.92)
H_ION = (0.60, 0.34, 0.95)
EGG_SHELL = (0.96, 0.89, 0.76)
EGG_WHITE = (0.98, 0.97, 0.90)
EGG_YOLK = (1.0, 0.76, 0.18)
AIR = (0.80, 0.90, 0.98)


def sugar_ring(cr, x, y, r=26, angle=0.0, alpha=1.0):
    """Zucchero stilizzato: anello esagonale ambra (glucosio/fruttosio)."""
    cr.save()
    cr.translate(x, y)
    cr.rotate(angle)
    for i in range(6):
        a = math.pi / 6 + i * math.pi / 3
        (cr.move_to if i == 0 else cr.line_to)(r * math.cos(a), r * math.sin(a))
    cr.close_path()
    cr.set_source_rgba(*SUGAR, alpha)
    cr.fill_preserve()
    cr.set_source_rgba(*E.INK, alpha)
    cr.set_line_width(5)
    cr.stroke()
    cr.arc(0, 0, r * 0.32, 0, 2 * math.pi)
    cr.set_source_rgba(1, 1, 1, 0.55 * alpha)
    cr.fill()
    cr.restore()


def microbe(cr, x, y, scale=1.0, shrink=0.0, t=0.0, angle=0.25):
    """Batterio a bastoncello. shrink in [0,1]: perde acqua, si rimpicciolisce e si raggrinzisce."""
    cr.save()
    cr.translate(x, y)
    cr.rotate(angle)
    k = scale * (1 - 0.38 * shrink)
    L, R = 120 * k, 44 * k * (1 - 0.15 * shrink)
    n = 48
    for i in range(n + 1):
        a = 2 * math.pi * i / n
        wob = 1 + 0.10 * shrink * math.sin(7 * a + 1.3)
        px = (L / 2 * (1 if math.cos(a) > 0 else -1) + R * math.cos(a)) if abs(math.cos(a)) > 0 else R * math.cos(a)
        px = (L / 2) * math.copysign(1, math.cos(a)) + R * math.cos(a) * wob
        py = R * math.sin(a) * wob
        (cr.move_to if i == 0 else cr.line_to)(px, py)
    cr.close_path()
    g = (E.lerp(0.45, 0.62, shrink), E.lerp(0.80, 0.66, shrink), E.lerp(0.36, 0.40, shrink))
    cr.set_source_rgb(*g)
    cr.fill_preserve()
    cr.set_source_rgb(*E.INK)
    cr.set_line_width(6)
    cr.stroke()
    # flagello
    cr.move_to(-(L / 2 + R), 0)
    for i in range(1, 9):
        cr.line_to(-(L / 2 + R) - i * 10 * k, 10 * k * math.sin(i * 1.2 + t * 6))
    cr.set_line_width(4)
    cr.stroke()
    cr.restore()


def h_ion(cr, x, y, alpha=1.0, scale=1.0):
    """Ione idrogeno (acidita'): pallina rossa con H+."""
    E.circle(cr, x, y, 32 * scale, H_ION, lw=5, alpha=alpha)
    E.outlined_text(cr, "H+", x, y + 13 * scale, 34 * scale, fill=E.WHITE, lw=0, alpha=alpha)


def _egg_path(cr, rx, ry):
    n = 64
    for i in range(n + 1):
        th = 2 * math.pi * i / n
        x = rx * math.sin(th) * (1 + 0.12 * math.cos(th))
        y = -ry * math.cos(th)
        (cr.move_to if i == 0 else cr.line_to)(x, y)
    cr.close_path()


def egg_whole(cr, x, y, scale=1.0, angle=0.0, rx=50, ry=66):
    """Uovo intero, parte larga in alto a riposo (angle in radianti)."""
    cr.save()
    cr.translate(x, y)
    cr.rotate(angle)
    cr.scale(scale, scale)
    _egg_path(cr, rx, ry)
    cr.set_source_rgb(*EGG_SHELL)
    cr.fill_preserve()
    cr.set_source_rgb(*E.INK)
    cr.set_line_width(5 / scale)
    cr.stroke()
    cr.save()
    cr.translate(-rx * 0.35, -ry * 0.35)
    cr.scale(1, 1.7)
    cr.arc(0, 0, rx * 0.16, 0, 2 * math.pi)
    cr.restore()
    cr.set_source_rgba(1, 1, 1, 0.6)
    cr.fill()
    cr.restore()


def egg_section(cr, cx, cy, air=0.08, rx=230, ry=300, green=0.0, cooked=False):
    """Uovo in sezione, parte larga in alto: guscio, albume, tuorlo, camera d'aria (air = frazione dell'altezza)."""
    cr.save()
    cr.translate(cx, cy)
    _egg_path(cr, rx, ry)
    cr.set_source_rgb(*EGG_WHITE)
    cr.fill()
    cr.save()
    _egg_path(cr, rx - 4, ry - 4)
    cr.clip()
    yl = -ry + air * 2 * ry
    cr.move_to(-rx - 20, -ry - 20)
    cr.line_to(rx + 20, -ry - 20)
    cr.line_to(rx + 20, yl - 18)
    cr.curve_to(rx * 0.4, yl + 22, -rx * 0.4, yl + 22, -rx - 20, yl - 18)
    cr.close_path()
    cr.set_source_rgb(*AIR)
    cr.fill_preserve()
    cr.set_source_rgba(*E.INK, 0.6)
    cr.set_line_width(4)
    cr.stroke()
    cr.restore()
    if green > 0:
        E.circle(cr, 0, ry * 0.18, rx * 0.46 + 16, (0.42, 0.50, 0.30), lw=0, alpha=green)
    E.circle(cr, 0, ry * 0.18, rx * 0.46, (1.0, 0.82, 0.35) if cooked else EGG_YOLK, lw=5)
    _egg_path(cr, rx, ry)
    cr.set_source_rgb(*EGG_SHELL)
    cr.set_line_width(22)
    cr.stroke_preserve()
    cr.set_source_rgb(*E.INK)
    cr.set_line_width(5)
    cr.stroke()
    # pori
    for i in range(22):
        th = 2 * math.pi * (i + 0.5) / 22
        x = rx * math.sin(th) * (1 + 0.12 * math.cos(th))
        y = -ry * math.cos(th)
        cr.arc(x, y, 3.5, 0, 2 * math.pi)
        cr.set_source_rgb(*E.INK)
        cr.fill()
    cr.restore()


def egg_point(th, rx=230, ry=300):
    """Punto del guscio all'angolo th (0 = cima) e normale uscente."""
    x = rx * math.sin(th) * (1 + 0.12 * math.cos(th))
    y = -ry * math.cos(th)
    d = math.hypot(x, y) or 1
    return x, y, x / d, y / d


def ethylene(cr, x, y, scale=1.0, angle=0.0, alpha=1.0):
    """Etilene C2H4: due carboni scuri con doppio legame, quattro idrogeni bianchi."""
    cr.save()
    cr.translate(x, y)
    cr.rotate(angle)
    cr.scale(scale, scale)
    cr.set_source_rgba(*E.INK, alpha)
    cr.set_line_width(5)
    for dy in (-5, 5):
        cr.move_to(-18, dy)
        cr.line_to(18, dy)
    for sx in (-1, 1):
        for sy in (-1, 1):
            cr.move_to(sx * 18, 0)
            cr.line_to(sx * 36, sy * 26)
    cr.stroke()
    for sx in (-1, 1):
        for sy in (-1, 1):
            E.circle(cr, sx * 36, sy * 26, 11, (1, 1, 1), lw=4, alpha=alpha)
    for sx in (-1, 1):
        E.circle(cr, sx * 18, 0, 18, (0.25, 0.27, 0.30), lw=4, alpha=alpha)
    cr.restore()


def o2(cr, x, y, scale=1.0, angle=0.0, alpha=1.0):
    """Ossigeno O2: due sfere rosse unite."""
    cr.save()
    cr.translate(x, y)
    cr.rotate(angle)
    cr.scale(scale, scale)
    for sx in (-1, 1):
        E.circle(cr, sx * 15, 0, 20, (0.93, 0.30, 0.30), lw=4, alpha=alpha)
    cr.restore()


def frozen_bag(cr, x, y, w=300, h=190, frost=1.0, angle=0.0):
    """Sacchetto gelo con dentro un pezzo di carne congelata (brina = frost)."""
    cr.save()
    cr.translate(x, y)
    cr.rotate(angle)
    E.rounded_rect(cr, -w / 2, -h / 2, w, h, 26)
    cr.set_source_rgba(0.92, 0.96, 1.0, 0.85)
    cr.fill_preserve()
    cr.set_source_rgb(*E.INK)
    cr.set_line_width(5)
    cr.stroke()
    E.rounded_rect(cr, -w / 2 + 30, -h / 2 + 30, w - 60, h - 60, 30)
    cr.set_source_rgb(0.78, 0.36, 0.36)
    cr.fill_preserve()
    cr.set_source_rgb(*E.INK)
    cr.set_line_width(4)
    cr.stroke()
    if frost > 0:
        rnd = random.Random(7)
        for _ in range(40):
            E.circle(cr, rnd.uniform(-w / 2 + 12, w / 2 - 12), rnd.uniform(-h / 2 + 12, h / 2 - 12), rnd.uniform(3, 8), (1, 1, 1), lw=0, alpha=0.8 * frost)
    E.rounded_rect(cr, -w / 2 - 6, -h / 2 - 14, w + 12, 22, 8)
    cr.set_source_rgb(0.30, 0.55, 0.95)
    cr.fill()
    cr.restore()


def pressure_lid(cr, cx, y, w, t=0.0, jet=1.0):
    """Coperchio della pentola a pressione: piatto, chiuso, con valvola e getto di vapore."""
    E.rounded_rect(cr, cx - w / 2 - 20, y - 34, w + 40, 40, 14)
    cr.set_source_rgb(*E.STEEL)
    cr.fill_preserve()
    cr.set_source_rgb(*E.INK)
    cr.set_line_width(6)
    cr.stroke()
    E.rounded_rect(cr, cx + w / 2 - 20, y - 30, 170, 30, 12)
    cr.set_source_rgb(0.15, 0.15, 0.18)
    cr.fill()
    E.rounded_rect(cr, cx - 26, y - 92, 52, 60, 12)
    cr.set_source_rgb(*E.STEEL_DARK)
    cr.fill_preserve()
    cr.set_source_rgb(*E.INK)
    cr.stroke()
    if jet > 0:
        for i in range(6):
            ph = (t * 1.6 + i / 6) % 1.0
            E.circle(cr, cx + 12 * math.sin(t * 7 + i), y - 100 - ph * 220, 14 + 26 * ph, (1, 1, 1), lw=0, alpha=0.65 * (1 - ph) * jet)


def frying_pan(cr, cx, y, w=640):
    """Padella vista di lato: fondo spesso, manico a destra. y = fondo interno."""
    E.rounded_rect(cr, cx + w / 2 - 10, y - 40, 260, 34, 16)
    cr.set_source_rgb(0.18, 0.18, 0.20)
    cr.fill()
    cr.move_to(cx - w / 2, y - 60)
    cr.line_to(cx - w / 2 + 30, y + 20)
    cr.line_to(cx + w / 2 - 30, y + 20)
    cr.line_to(cx + w / 2, y - 60)
    cr.set_source_rgb(0.22, 0.23, 0.26)
    cr.set_line_width(22)
    cr.stroke()


def steak(cr, x, y, w=380, h=110, brown=0.0, wet=0.0, t=0.0):
    """Bistecca di lato; brown = crosticina sul fondo, wet = goccioline d'acqua in superficie."""
    E.rounded_rect(cr, x - w / 2, y - h, w, h, 40)
    cr.set_source_rgb(0.80, 0.33, 0.33)
    cr.fill_preserve()
    cr.set_source_rgb(*E.INK)
    cr.set_line_width(6)
    cr.stroke()
    cr.move_to(x - w / 2 + 40, y - h * 0.55)
    cr.curve_to(x - 40, y - h * 0.8, x + 40, y - h * 0.3, x + w / 2 - 40, y - h * 0.55)
    cr.set_source_rgba(1, 0.9, 0.85, 0.7)
    cr.set_line_width(10)
    cr.stroke()
    if brown > 0:
        E.rounded_rect(cr, x - w / 2 + 4, y - 26, w - 8, 24, 12)
        cr.set_source_rgba(0.40, 0.20, 0.08, 0.9 * brown)
        cr.fill()
    if wet > 0:
        rnd = random.Random(3)
        for i in range(9):
            px = x - w / 2 + 40 + i * (w - 80) / 8
            E.circle(cr, px, y - h - 6 + 2 * math.sin(t * 4 + i), 10, (0.70, 0.88, 1.0), lw=3, alpha=wet)


CHLORO = (0.20, 0.72, 0.28)
OLIVE = (0.55, 0.55, 0.22)


def chlorophyll(cr, x, y, k_olive=0.0, scale=1.0, alpha=1.0):
    """Clorofilla stilizzata: anello verde con Mg al centro; k_olive>0 perde il Mg e diventa verde oliva."""
    col = tuple(E.lerp(a, b, k_olive) for a, b in zip(CHLORO, OLIVE))
    cr.save()
    cr.translate(x, y)
    cr.scale(scale, scale)
    for i in range(4):
        a = i * math.pi / 2 + math.pi / 4
        E.circle(cr, 26 * math.cos(a), 26 * math.sin(a), 14, col, lw=4, alpha=alpha)
    E.circle(cr, 0, 0, 30, col, lw=5, alpha=alpha)
    if k_olive < 0.95:
        E.circle(cr, 0, 0, 13, (0.80, 0.85, 0.90), lw=3, alpha=alpha * (1 - k_olive))
        E.outlined_text(cr, "Mg", 0, 6, 16, fill=E.INK, lw=0, alpha=alpha * (1 - k_olive))
    cr.restore()


def atom_tag(cr, x, y, text, col, r=24, alpha=1.0):
    E.circle(cr, x, y, r, col, lw=4, alpha=alpha)
    E.outlined_text(cr, text, x, y + r * 0.38, r * 0.95, fill=E.WHITE if sum(col) < 2.0 else E.INK, lw=0, alpha=alpha)


def fridge_box(cr, cx, top, w=560, h=640, t=0.0):
    """Frigo aperto visto di fronte: interno bianco con ripiani e luce fredda."""
    E.rounded_rect(cr, cx - w / 2 - 24, top - 24, w + 48, h + 48, 36)
    cr.set_source_rgb(0.86, 0.89, 0.93)
    cr.fill_preserve()
    cr.set_source_rgb(*E.INK)
    cr.set_line_width(6)
    cr.stroke()
    E.rounded_rect(cr, cx - w / 2, top, w, h, 24)
    cr.set_source_rgb(0.93, 0.97, 1.0)
    cr.fill_preserve()
    cr.set_source_rgb(*E.INK)
    cr.set_line_width(4)
    cr.stroke()
    for k in (0.38, 0.72):
        y = top + h * k
        cr.move_to(cx - w / 2 + 10, y)
        cr.line_to(cx + w / 2 - 10, y)
        cr.set_source_rgba(0.55, 0.70, 0.85, 0.9)
        cr.set_line_width(8)
        cr.stroke()
    for i in range(6):
        ph = (t * 0.3 + i / 6) % 1.0
        E.circle(cr, cx - w / 2 + 60 + i * 85, top + 40 + ph * 60, 5, (0.7, 0.85, 1.0), lw=0, alpha=0.6 * (1 - ph))


def tomato(cr, x, y, r=60, dull=0.0):
    col = (E.lerp(0.90, 0.75, dull), E.lerp(0.22, 0.35, dull), E.lerp(0.18, 0.30, dull))
    E.circle(cr, x, y, r, col, lw=5)
    cr.save()
    cr.translate(x - r * 0.35, y - r * 0.35)
    cr.scale(1, 0.6)
    cr.arc(0, 0, r * 0.22, 0, 2 * math.pi)
    cr.restore()
    cr.set_source_rgba(1, 1, 1, 0.5)
    cr.fill()
    for i in range(5):
        a = -math.pi / 2 + (i - 2) * 0.55
        cr.move_to(x, y - r + 4)
        cr.line_to(x + math.cos(a) * r * 0.45, y - r + 4 + math.sin(a) * r * 0.25 + 8)
    cr.set_source_rgb(0.20, 0.55, 0.22)
    cr.set_line_width(9)
    cr.set_line_cap(1)
    cr.stroke()
    cr.set_line_cap(0)


def salad_bowl(cr, cx, y, w=560, t=0.0, wet=1.0, oil=0.0):
    """Ciotola d'insalata: foglie verdi; wet = goccioline d'acqua; oil = gocce d'olio che scivolano (se bagnate) o restano."""
    rnd = random.Random(29)
    for i in range(16):
        lx, ly = cx + rnd.uniform(-w * 0.38, w * 0.38), y - 40 - rnd.uniform(0, 150)
        cr.save()
        cr.translate(lx, ly)
        cr.rotate(rnd.uniform(-1.2, 1.2))
        cr.scale(1, 0.5)
        cr.arc(0, 0, 70, 0, 2 * math.pi)
        cr.restore()
        cr.set_source_rgb(0.35 + 0.1 * (i % 3), 0.72, 0.30)
        cr.fill_preserve()
        cr.set_source_rgb(*E.INK)
        cr.set_line_width(4)
        cr.stroke()
        if wet > 0:
            E.circle(cr, lx + 20, ly - 6, 9, (0.75, 0.90, 1.0), lw=2, alpha=wet)
    cr.move_to(cx - w / 2, y - 60)
    cr.curve_to(cx - w / 2 + 40, y + 160, cx + w / 2 - 40, y + 160, cx + w / 2, y - 60)
    cr.close_path()
    cr.set_source_rgb(0.95, 0.93, 0.88)
    cr.fill_preserve()
    cr.set_source_rgb(*E.INK)
    cr.set_line_width(6)
    cr.stroke()


def _appliance_body(cr, cx, top, w, h):
    """Corpo bianco di un elettrodomestico da incasso visto di fronte."""
    E.rounded_rect(cr, cx - w / 2, top, w, h, 30)
    cr.set_source_rgb(0.95, 0.96, 0.97)
    cr.fill_preserve()
    cr.set_source_rgb(*E.INK)
    cr.set_line_width(7)
    cr.stroke()


def _display(cr, x, y, w, h, text, sub=None):
    """Display digitale scuro con testo verde chiaro."""
    E.rounded_rect(cr, x, y, w, h, 14)
    cr.set_source_rgb(0.10, 0.13, 0.16)
    cr.fill_preserve()
    cr.set_source_rgb(*E.INK)
    cr.set_line_width(4)
    cr.stroke()
    E.outlined_text(cr, text, x + w / 2, y + h / 2 + (2 if sub else 16), 50 if sub else 56, fill=(0.55, 0.95, 0.70), lw=0)
    if sub:
        E.outlined_text(cr, sub, x + w / 2, y + h - 14, 26, fill=(0.55, 0.95, 0.70), lw=0)


def washing_machine(cr, cx, top, t=0.0, w=640, h=560, spin=1.0, display="30°"):
    """Lavatrice a oblò: cestello con acqua e panni che girano, display della temperatura."""
    _appliance_body(cr, cx, top, w, h)
    # pannello comandi
    cr.move_to(cx - w / 2 + 6, top + 120)
    cr.line_to(cx + w / 2 - 6, top + 120)
    cr.set_source_rgb(*E.INK)
    cr.set_line_width(5)
    cr.stroke()
    _display(cr, cx - 40, top + 26, 190, 70, display)
    E.circle(cr, cx - w / 2 + 80, top + 61, 34, (0.85, 0.87, 0.90), lw=5)
    cr.move_to(cx - w / 2 + 80, top + 61)
    cr.line_to(cx - w / 2 + 80, top + 33)
    cr.set_line_width(5)
    cr.stroke()
    # oblò
    ocx, ocy, r = cx, top + 120 + (h - 120) / 2, min(w, h - 120) * 0.38
    E.circle(cr, ocx, ocy, r + 28, (0.80, 0.83, 0.87), lw=7)
    cr.save()
    cr.arc(ocx, ocy, r, 0, 2 * math.pi)
    cr.clip()
    cr.set_source_rgb(0.20, 0.27, 0.36)
    cr.paint()
    # acqua
    lvl = ocy + r * 0.15 + 6 * math.sin(t * 4)
    cr.rectangle(ocx - r, lvl, 2 * r, 2 * r)
    cr.set_source_rgba(0.45, 0.72, 0.95, 0.85)
    cr.fill()
    # panni che girano
    cols = [(0.90, 0.35, 0.35), (0.98, 0.80, 0.30), (0.40, 0.65, 0.90), (0.95, 0.95, 0.95)]
    ang0 = t * 2.2 * spin
    for i, col in enumerate(cols):
        a = ang0 + i * math.pi / 2
        px, py = ocx + math.cos(a) * r * 0.48, ocy + math.sin(a) * r * 0.48
        cr.save()
        cr.translate(px, py)
        cr.rotate(a)
        E.rounded_rect(cr, -58, -26, 116, 52, 22)
        cr.set_source_rgb(*col)
        cr.fill_preserve()
        cr.set_source_rgb(*E.INK)
        cr.set_line_width(4)
        cr.stroke()
        cr.restore()
    cr.restore()
    cr.arc(ocx, ocy, r, 0, 2 * math.pi)
    cr.set_source_rgb(*E.INK)
    cr.set_line_width(7)
    cr.stroke()
    # riflesso del vetro
    cr.arc(ocx, ocy, r * 0.82, math.pi * 1.1, math.pi * 1.45)
    cr.set_source_rgba(1, 1, 1, 0.45)
    cr.set_line_width(10)
    cr.stroke()


def dishwasher(cr, cx, top, t=0.0, w=640, h=560, display="3:30", sub="ECO 50°", open_k=0.0):
    """Lavastoviglie chiusa con display del programma; open_k 0..1 mostra i piatti nel cestello."""
    _appliance_body(cr, cx, top, w, h)
    # fascia comandi
    E.rounded_rect(cr, cx - w / 2 + 6, top + 6, w - 12, 120, 24)
    cr.set_source_rgb(0.82, 0.85, 0.89)
    cr.fill_preserve()
    cr.set_source_rgb(*E.INK)
    cr.set_line_width(5)
    cr.stroke()
    _display(cr, cx - 110, top + 22, 220, 88, display, sub=sub)
    for k, x in enumerate((cx - w / 2 + 60, cx - w / 2 + 120, cx + w / 2 - 120, cx + w / 2 - 60)):
        E.circle(cr, x, top + 66, 16, (0.95, 0.96, 0.97), lw=4)
    # maniglia
    E.rounded_rect(cr, cx - 140, top + 150, 280, 26, 13)
    cr.set_source_rgb(0.62, 0.67, 0.72)
    cr.fill_preserve()
    cr.set_source_rgb(*E.INK)
    cr.set_line_width(4)
    cr.stroke()
    # finestra con i piatti (stilizzata) e vapore leggero
    wx0, wy0, ww, wh = cx - w / 2 + 50, top + 210, w - 100, h - 260
    E.rounded_rect(cr, wx0, wy0, ww, wh, 22)
    cr.set_source_rgb(0.25, 0.32, 0.42)
    cr.fill_preserve()
    cr.set_source_rgb(*E.INK)
    cr.set_line_width(5)
    cr.stroke()
    cr.save()
    E.rounded_rect(cr, wx0, wy0, ww, wh, 22)
    cr.clip()
    for row, yy in enumerate((wy0 + wh * 0.27, wy0 + wh * 0.72)):
        for i in range(7):
            px = wx0 + 50 + i * (ww - 100) / 6
            cr.save()
            cr.translate(px, yy)
            cr.scale(0.32, 1)
            cr.arc(0, 0, wh * 0.19, 0, 2 * math.pi)
            cr.restore()
            cr.set_source_rgb(0.97, 0.97, 0.95)
            cr.fill_preserve()
            cr.set_source_rgb(*E.INK)
            cr.set_line_width(4)
            cr.stroke()
        cr.move_to(wx0 + 10, yy + wh * 0.2)
        cr.line_to(wx0 + ww - 10, yy + wh * 0.2)
        cr.set_source_rgb(0.62, 0.67, 0.72)
        cr.set_line_width(8)
        cr.stroke()
    # goccioline d'acqua che scendono
    rnd = random.Random(5)
    for j in range(22):
        ph = (t * 0.8 + rnd.random()) % 1.0
        E.circle(cr, wx0 + rnd.uniform(20, ww - 20), wy0 + ph * wh, 6, (0.60, 0.82, 1.0), lw=0, alpha=0.8 * (1 - ph))
    cr.restore()


def air_fryer(cr, cx, top, t=0.0, w=440, h=520, display="200°"):
    """Friggitrice ad aria vista di fronte: corpo scuro, display, cassetto con patatine e aria calda che gira."""
    E.rounded_rect(cr, cx - w / 2, top, w, h, 70)
    cr.set_source_rgb(0.20, 0.22, 0.26)
    cr.fill_preserve()
    cr.set_source_rgb(*E.INK)
    cr.set_line_width(7)
    cr.stroke()
    _display(cr, cx - 95, top + 40, 190, 70, display)
    # cassetto
    dx0, dy0, dw, dh = cx - w / 2 + 40, top + h * 0.42, w - 80, h * 0.48
    E.rounded_rect(cr, dx0, dy0, dw, dh, 30)
    cr.set_source_rgb(0.30, 0.33, 0.38)
    cr.fill_preserve()
    cr.set_source_rgb(*E.INK)
    cr.set_line_width(5)
    cr.stroke()
    # finestra con patatine
    wx0, wy0, ww, wh = dx0 + 40, dy0 + 30, dw - 80, dh * 0.55
    E.rounded_rect(cr, wx0, wy0, ww, wh, 18)
    cr.set_source_rgb(0.95, 0.55, 0.20)
    cr.fill_preserve()
    cr.set_source_rgb(*E.INK)
    cr.set_line_width(4)
    cr.stroke()
    cr.save()
    E.rounded_rect(cr, wx0, wy0, ww, wh, 18)
    cr.clip()
    rnd = random.Random(11)
    for j in range(16):
        px = wx0 + rnd.uniform(10, ww - 10)
        py = wy0 + wh - rnd.uniform(5, wh * 0.7) + 4 * math.sin(t * 6 + j)
        cr.save()
        cr.translate(px, py)
        cr.rotate(rnd.uniform(-1.2, 1.2))
        E.rounded_rect(cr, -40, -9, 80, 18, 6)
        cr.restore()
        cr.set_source_rgb(0.99, 0.82, 0.35)
        cr.fill_preserve()
        cr.set_source_rgb(*E.INK)
        cr.set_line_width(3)
        cr.stroke()
    cr.restore()
    # maniglia
    E.rounded_rect(cr, cx - 70, dy0 + dh - 50, 140, 30, 15)
    cr.set_source_rgb(0.12, 0.13, 0.15)
    cr.fill()
    # aria calda che gira sopra
    for k in range(3):
        ph = (t * 0.7 + k / 3) % 1.0
        a = 1 - ph
        cr.arc(cx, top - 10, 60 + ph * 120, math.pi * (1.15 + ph), math.pi * (1.55 + ph))
        cr.set_source_rgba(1.0, 0.55, 0.25, 0.7 * a)
        cr.set_line_width(10)
        cr.stroke()


def radiator(cr, cx, top, t=0.0, w=620, h=420, heat=1.0):
    """Termosifone a elementi con onde di calore e banconote che volano via (perdita)."""
    n = 9
    ew = w / n
    for i in range(n):
        x = cx - w / 2 + i * ew
        E.rounded_rect(cr, x + 4, top, ew - 8, h, 22)
        cr.set_source_rgb(0.95, 0.95, 0.93)
        cr.fill_preserve()
        cr.set_source_rgb(*E.INK)
        cr.set_line_width(5)
        cr.stroke()
    for y in (top + 50, top + h - 50):
        E.rounded_rect(cr, cx - w / 2 - 20, y - 14, w + 40, 28, 14)
        cr.set_source_rgb(0.85, 0.86, 0.84)
        cr.fill_preserve()
        cr.set_source_rgb(*E.INK)
        cr.set_line_width(4)
        cr.stroke()
    # valvola
    E.circle(cr, cx + w / 2 + 40, top + h - 50, 30, (0.85, 0.20, 0.25), lw=5)
    # onde di calore
    for k in range(4):
        ph = (t * 0.6 + k / 4) % 1.0
        x = cx - w / 3 + k * w / 4.5
        cr.move_to(x, top - 20 - ph * 160)
        for j in range(6):
            cr.rel_curve_to(18, -12, -18, -24, 0, -36)
        cr.set_source_rgba(1.0, 0.55, 0.25, 0.7 * (1 - ph) * heat)
        cr.set_line_width(7)
        cr.stroke()


def banknote(cr, x, y, angle=0.0, alpha=1.0, label="€"):
    cr.save()
    cr.translate(x, y)
    cr.rotate(angle)
    E.rounded_rect(cr, -70, -38, 140, 76, 10)
    cr.set_source_rgba(0.55, 0.80, 0.55, alpha)
    cr.fill_preserve()
    cr.set_source_rgba(*E.INK, alpha)
    cr.set_line_width(4)
    cr.stroke()
    E.outlined_text(cr, label, 0, 16, 46, fill=(0.15, 0.40, 0.20), lw=0, alpha=alpha)
    cr.restore()


def flying_money(cr, cx, y0, t, n=5, seed=4):
    """Banconote che salgono e svaniscono lentamente (niente lampeggi)."""
    rnd = random.Random(seed)
    for j in range(n):
        ph = (t * 0.25 + j / n) % 1.0
        x = cx + rnd.uniform(-260, 260) + 40 * math.sin(t + j)
        banknote(cr, x, y0 - ph * 420, angle=0.4 * math.sin(t * 1.3 + j), alpha=E.clamp(1.2 - ph * 1.2))


def tv_standby(cr, cx, top, t=0.0, w=640, h=380):
    """Televisore spento con la lucina rossa di standby che pulsa piano."""
    E.rounded_rect(cr, cx - w / 2, top, w, h, 24)
    cr.set_source_rgb(0.10, 0.11, 0.13)
    cr.fill_preserve()
    cr.set_source_rgb(*E.INK)
    cr.set_line_width(8)
    cr.stroke()
    E.rounded_rect(cr, cx - w / 2 + 22, top + 22, w - 44, h - 70, 10)
    cr.set_source_rgb(0.18, 0.20, 0.24)
    cr.fill()
    cr.move_to(cx - w / 2 + 60, top + 60)
    cr.line_to(cx - w / 2 + 160, top + 60)
    cr.set_source_rgba(1, 1, 1, 0.15)
    cr.set_line_width(14)
    cr.stroke()
    # piede
    cr.move_to(cx - 90, top + h + 60)
    cr.line_to(cx + 90, top + h + 60)
    cr.line_to(cx + 30, top + h)
    cr.line_to(cx - 30, top + h)
    cr.close_path()
    cr.set_source_rgb(0.20, 0.21, 0.24)
    cr.fill_preserve()
    cr.set_source_rgb(*E.INK)
    cr.set_line_width(5)
    cr.stroke()
    # lucina: pulsazione lenta (periodo 2 s, niente lampeggio)
    g = 0.55 + 0.45 * (0.5 + 0.5 * math.sin(t * math.pi))
    E.circle(cr, cx + w / 2 - 50, top + h - 24, 26 * g, (1.0, 0.25, 0.25), lw=0, alpha=0.35)
    E.circle(cr, cx + w / 2 - 50, top + h - 24, 11, (1.0, 0.20, 0.20), lw=3)


def shower(cr, cx, top, t=0.0, flow=1.0, saver=False):
    """Soffione con getto d'acqua; saver=True getto più fine."""
    cr.move_to(cx - 260, top - 120)
    cr.line_to(cx - 260, top)
    cr.line_to(cx - 40, top)
    cr.set_source_rgb(0.75, 0.78, 0.82)
    cr.set_line_width(26)
    cr.stroke()
    cr.move_to(cx - 260, top - 120)
    cr.line_to(cx - 260, top)
    cr.line_to(cx - 40, top)
    cr.set_source_rgb(*E.INK)
    cr.set_line_width(4)
    cr.stroke()
    cr.save()
    cr.translate(cx, top + 20)
    cr.scale(1, 0.45)
    cr.arc(0, 0, 130, 0, 2 * math.pi)
    cr.restore()
    cr.set_source_rgb(0.86, 0.88, 0.91)
    cr.fill_preserve()
    cr.set_source_rgb(*E.INK)
    cr.set_line_width(6)
    cr.stroke()
    rnd = random.Random(9)
    nd = 14 if saver else 34
    for j in range(nd):
        x0 = cx + rnd.uniform(-110, 110)
        ph = (t * 1.4 + rnd.random()) % 1.0
        y = top + 70 + ph * 520
        x = x0 + (x0 - cx) * ph * 0.5
        E.circle(cr, x, y, 7 if saver else 10, (0.55, 0.80, 1.0), lw=0, alpha=0.85 * flow * (1 - ph * 0.6))


def bread_loaf(cr, x, y, w=300, h=150, stale=0.0):
    """Pagnotta vista di lato con tagli sulla crosta; stale 0..1 la rende più chiara e opaca."""
    col = (E.lerp(0.80, 0.86, stale), E.lerp(0.55, 0.72, stale), E.lerp(0.25, 0.50, stale))
    cr.save()
    cr.translate(x, y)
    cr.move_to(-w / 2, h / 2)
    cr.curve_to(-w / 2, -h * 0.9, w / 2, -h * 0.9, w / 2, h / 2)
    cr.close_path()
    cr.set_source_rgb(*col)
    cr.fill_preserve()
    cr.set_source_rgb(*E.INK)
    cr.set_line_width(6)
    cr.stroke()
    for k in (-1, 0, 1):
        cr.move_to(k * w * 0.25 - 30, -h * 0.05)
        cr.line_to(k * w * 0.25 + 30, -h * 0.30)
        cr.set_source_rgba(1, 0.92, 0.75, 0.9)
        cr.set_line_width(8)
        cr.stroke()
    cr.restore()


def _bowl(cr, cx, y, w, h, fill=(0.95, 0.95, 0.93)):
    cr.move_to(cx - w / 2, y)
    cr.curve_to(cx - w / 2, y + h * 1.3, cx + w / 2, y + h * 1.3, cx + w / 2, y)
    cr.close_path()
    cr.set_source_rgb(*fill)
    cr.fill_preserve()
    cr.set_source_rgb(*E.INK)
    cr.set_line_width(6)
    cr.stroke()


def phone(cr, x, y, w=150, h=290, angle=0.0, wet=0.0, t=0.0):
    cr.save()
    cr.translate(x, y)
    cr.rotate(angle)
    E.rounded_rect(cr, -w / 2, -h / 2, w, h, 26)
    cr.set_source_rgb(0.12, 0.13, 0.16)
    cr.fill_preserve()
    cr.set_source_rgb(*E.INK)
    cr.set_line_width(6)
    cr.stroke()
    E.rounded_rect(cr, -w / 2 + 12, -h / 2 + 16, w - 24, h - 32, 16)
    cr.set_source_rgb(0.30, 0.45, 0.65)
    cr.fill()
    for k in range(5):
        ph = (t * 0.6 + k / 5) % 1.0
        E.circle(cr, -w / 2 + 20 + k * 27, h / 2 + 8 + ph * 60, 8, (0.55, 0.80, 1.0), lw=0, alpha=wet * (1 - ph))
    cr.restore()


def rice_bowl_phone(cr, cx, y, t=0.0):
    """Ciotola di riso con un telefono infilato dentro."""
    phone(cr, cx + 20, y - 40, angle=0.25, wet=1.0, t=t)
    _bowl(cr, cx, y + 40, 480, 170, fill=(0.93, 0.92, 0.88))
    rnd = random.Random(21)
    for j in range(70):
        gx = cx + rnd.uniform(-220, 220)
        gy = y + 40 + rnd.uniform(-14, 6)
        cr.save()
        cr.translate(gx, gy)
        cr.rotate(rnd.uniform(0, 3.1))
        cr.scale(1, 0.45)
        cr.arc(0, 0, 9, 0, 2 * math.pi)
        cr.restore()
        cr.set_source_rgb(1, 1, 0.97)
        cr.fill()


def vinegar_soda(cr, cx, y, t=0.0, foam=1.0):
    """Bottiglia di aceto, barattolo di bicarbonato e bicchiere che schiuma."""
    wine_bottle(cr, cx - 240, y, scale=1.0, angle=0.0, label="ACETO", cork=False)
    E.rounded_rect(cr, cx + 140, y - 230, 190, 230, 22)
    cr.set_source_rgb(0.95, 0.96, 0.98)
    cr.fill_preserve()
    cr.set_source_rgb(*E.INK)
    cr.set_line_width(6)
    cr.stroke()
    E.outlined_text(cr, "BICARB.", cx + 235, y - 110, 30, fill=(0.15, 0.35, 0.75), lw=0)
    glass_of(cr, cx - 20, y, liquid=(0.92, 0.88, 0.70), fill=0.5, t=t, scale=1.0)
    rnd = random.Random(31)
    for j in range(26):
        ph = (t * 0.5 + rnd.random()) % 1.0
        bx = cx - 20 + rnd.uniform(-70, 70)
        by = y - 150 - ph * 160 * foam
        E.circle(cr, bx, by, rnd.uniform(10, 22), (1, 1, 0.97), lw=3, alpha=foam * (1 - ph * 0.7))


def potato_pot(cr, t=0.0):
    """Pentola di sugo con fette di patata che galleggiano."""
    ix0, ix1, surf, bot = kitchen_pot(cr, t, top=860, w=560, h=380, liquid=((0.82, 0.18, 0.12), (0.62, 0.10, 0.08)), fire=0.6)
    rnd = random.Random(8)
    for j in range(6):
        px = rnd.uniform(ix0 + 70, ix1 - 70)
        py = surf + 22 + 6 * math.sin(t * 2 + j)
        cr.save()
        cr.translate(px, py)
        cr.scale(1, 0.5)
        cr.arc(0, 0, 44, 0, 2 * math.pi)
        cr.restore()
        cr.set_source_rgb(0.98, 0.92, 0.62)
        cr.fill_preserve()
        cr.set_source_rgb(*E.INK)
        cr.set_line_width(4)
        cr.stroke()
    pot_rim(cr, 540, 860, 560)


def beach_clock(cr, cx, y, t=0.0):
    """Mare con onde, ombrellone e un orologio con '3 ORE'."""
    for k in range(3):
        yy = y + k * 60
        cr.move_to(cx - 480, yy)
        for i in range(12):
            x0 = cx - 480 + i * 80
            cr.curve_to(x0 + 20, yy - 18 + 4 * math.sin(t * 2 + k), x0 + 60, yy + 18, x0 + 80, yy)
        cr.line_to(cx + 480, y + 260)
        cr.line_to(cx - 480, y + 260)
        cr.close_path()
        cr.set_source_rgba(0.30 + 0.1 * k, 0.60 + 0.08 * k, 0.90, 0.9)
        cr.fill()
    # sabbia
    cr.rectangle(cx - 480, y + 200, 960, 80)
    cr.set_source_rgb(0.96, 0.86, 0.60)
    cr.fill()
    # ombrellone
    cr.move_to(cx + 280, y + 220)
    cr.line_to(cx + 280, y - 200)
    cr.set_source_rgb(*E.INK)
    cr.set_line_width(8)
    cr.stroke()
    cr.move_to(cx + 120, y - 180)
    cr.curve_to(cx + 160, y - 300, cx + 400, y - 300, cx + 440, y - 180)
    cr.close_path()
    cr.set_source_rgb(0.90, 0.25, 0.27)
    cr.fill_preserve()
    cr.set_source_rgb(*E.INK)
    cr.set_line_width(6)
    cr.stroke()
    # orologio
    ox, oy, r = cx - 200, y - 200, 110
    E.circle(cr, ox, oy, r, (1, 1, 1), lw=8)
    ang = -math.pi / 2 + (t * 0.8) % (2 * math.pi)
    cr.move_to(ox, oy)
    cr.line_to(ox + 80 * math.cos(ang), oy + 80 * math.sin(ang))
    cr.set_source_rgb(*E.INK)
    cr.set_line_width(8)
    cr.stroke()
    cr.move_to(ox, oy)
    cr.line_to(ox + 55, oy)
    cr.stroke()


def faucet_plate(cr, cx, y, t=0.0):
    """Rubinetto aperto su un piatto sporco: acqua che scorre via."""
    cr.move_to(cx - 260, y - 320)
    cr.line_to(cx - 260, y - 380)
    cr.line_to(cx + 20, y - 380)
    cr.line_to(cx + 20, y - 330)
    cr.set_source_rgb(0.72, 0.75, 0.80)
    cr.set_line_width(40)
    cr.stroke()
    rnd = random.Random(14)
    for j in range(30):
        ph = (t * 1.6 + rnd.random()) % 1.0
        E.circle(cr, cx + 20 + rnd.uniform(-14, 14), y - 300 + ph * 280, 9, (0.55, 0.80, 1.0), lw=0, alpha=0.85)
    cr.save()
    cr.translate(cx, y)
    cr.scale(1, 0.3)
    cr.arc(0, 0, 230, 0, 2 * math.pi)
    cr.restore()
    cr.set_source_rgb(0.97, 0.97, 0.95)
    cr.fill_preserve()
    cr.set_source_rgb(*E.INK)
    cr.set_line_width(6)
    cr.stroke()
    for j in range(7):
        E.circle(cr, cx + rnd.uniform(-120, 120), y + rnd.uniform(-25, 20), rnd.uniform(8, 16), (0.75, 0.30, 0.15), lw=0)


def moka(cr, cx, base_y, scale=1.0, t=0.0, steam_on=True, crust=0.0):
    """Moka ottagonale stilizzata sul fornello, con vapore e caffè che sale."""
    s = scale
    cr.save()
    cr.translate(cx, base_y)
    cr.scale(s, s)
    alu = (0.80, 0.82, 0.85)
    def poly(pts, fill):
        cr.move_to(*pts[0])
        for p in pts[1:]:
            cr.line_to(*p)
        cr.close_path()
        cr.set_source_rgb(*fill)
        cr.fill_preserve()
        cr.set_source_rgb(*E.INK)
        cr.set_line_width(6)
        cr.stroke()
    # caldaia
    poly([(-130, 0), (130, 0), (95, -170), (-95, -170)], alu)
    # vita
    poly([(-80, -170), (80, -170), (80, -195), (-80, -195)], (0.62, 0.65, 0.70))
    # raccoglitore
    poly([(-95, -195), (95, -195), (125, -380), (-125, -380)], alu)
    # coperchio e pomello
    poly([(-125, -380), (125, -380), (70, -430), (-70, -430)], (0.70, 0.73, 0.77))
    cr.move_to(-20, -430); cr.line_to(20, -430); cr.line_to(14, -460); cr.line_to(-14, -460); cr.close_path()
    cr.set_source_rgb(*E.INK); cr.fill()
    # becco
    poly([(-125, -360), (-185, -390), (-122, -330)], alu)
    # manico
    cr.move_to(118, -350)
    cr.curve_to(230, -350, 230, -220, 110, -220)
    cr.set_source_rgb(0.12, 0.12, 0.14)
    cr.set_line_width(26)
    cr.stroke()
    # riflessi
    for xx in (-60, 40):
        cr.move_to(xx, -20); cr.line_to(xx + 10, -150)
        cr.set_source_rgba(1, 1, 1, 0.5); cr.set_line_width(8); cr.stroke()
    # crosta scura sul bordo (patina)
    if crust > 0:
        cr.move_to(-120, -370); cr.line_to(120, -370)
        cr.set_source_rgba(0.30, 0.18, 0.08, crust); cr.set_line_width(22); cr.stroke()
    cr.restore()
    if steam_on:
        steam(cr, cx - 185 * s, base_y - 400 * s, t, n=3, alpha=0.55, spread=70)


def chicken_leg(cr, x, y, scale=1.0, angle=-0.3):
    """Coscia di pollo cruda (rosata), centro della parte carnosa in (x, y)."""
    cr.save()
    cr.translate(x, y)
    cr.rotate(angle)
    cr.scale(scale, scale)
    # osso
    cr.move_to(90, -10); cr.line_to(210, -10)
    cr.set_source_rgb(0.97, 0.94, 0.86); cr.set_line_width(34); cr.stroke()
    for dy in (-22, 2):
        E.circle(cr, 222, dy, 20, (0.97, 0.94, 0.86), lw=5)
    # carne
    cr.move_to(-150, 0)
    cr.curve_to(-150, -120, 40, -110, 110, -30)
    cr.curve_to(130, -5, 130, 15, 110, 25)
    cr.curve_to(40, 110, -150, 120, -150, 0)
    cr.close_path()
    cr.set_source_rgb(0.98, 0.76, 0.72); cr.fill_preserve()
    cr.set_source_rgb(*E.INK); cr.set_line_width(7); cr.stroke()
    for (a, b) in ((-80, -30), (-20, 20), (-90, 40)):
        cr.move_to(a, b); cr.curve_to(a + 20, b - 12, a + 40, b - 12, a + 60, b)
        cr.set_source_rgba(0.85, 0.55, 0.52, 0.9); cr.set_line_width(5); cr.stroke()
    cr.restore()


def faucet_chicken(cr, cx, y, t=0.0, splash=1.0, microbes=True):
    """Rubinetto aperto sul pollo crudo: schizzi che portano batteri tutto intorno."""
    cr.move_to(cx - 260, y - 360); cr.line_to(cx - 260, y - 420)
    cr.line_to(cx + 20, y - 420); cr.line_to(cx + 20, y - 370)
    cr.set_source_rgb(0.72, 0.75, 0.80); cr.set_line_width(40); cr.stroke()
    rnd = random.Random(14)
    for j in range(26):
        ph = (t * 1.6 + rnd.random()) % 1.0
        E.circle(cr, cx + 20 + rnd.uniform(-14, 14), y - 340 + ph * 270, 9, (0.55, 0.80, 1.0), lw=0, alpha=0.85)
    chicken_leg(cr, cx - 30, y, scale=1.55)
    if splash > 0:
        rnd = random.Random(77)
        for j in range(22):
            ang = rnd.uniform(math.pi * 1.05, math.pi * 1.95)
            spd = rnd.uniform(0.6, 1.0)
            ph = (t * 1.2 + rnd.random()) % 1.0
            d = ph * 520 * spd * splash
            px = cx + 20 + math.cos(ang) * d
            py = y - 60 + math.sin(ang) * d * 0.7 + 420 * ph * ph
            al = (1 - ph) * splash
            E.circle(cr, px, py, 15, (0.55, 0.80, 1.0), lw=0, alpha=0.9 * al)
            if microbes and j % 3 == 0:
                cr.save(); cr.translate(px, py); cr.scale(0.32, 0.32)
                microbe(cr, 0, 0, scale=1.0, t=t)
                cr.restore()


def window_draft(cr, cx, cy, t=0.0, wind=1.0):
    """Finestra aperta con tenda che svolazza e righe di vento (corrente d'aria)."""
    w, h = 460, 560
    x0, y0 = cx - w / 2, cy - h / 2
    # cielo
    E.rounded_rect(cr, x0, y0, w, h, 16)
    cr.set_source_rgb(0.62, 0.80, 0.95); cr.fill_preserve()
    cr.set_source_rgb(*E.INK); cr.set_line_width(10); cr.stroke()
    # anta aperta (in prospettiva)
    cr.move_to(x0 + w, y0); cr.line_to(x0 + w + 150, y0 + 50)
    cr.line_to(x0 + w + 150, y0 + h - 50); cr.line_to(x0 + w, y0 + h); cr.close_path()
    cr.set_source_rgba(0.85, 0.92, 0.98, 0.9); cr.fill_preserve()
    cr.set_source_rgb(*E.INK); cr.set_line_width(8); cr.stroke()
    # davanzale
    E.rounded_rect(cr, x0 - 40, y0 + h - 10, w + 80, 36, 10)
    cr.set_source_rgb(0.92, 0.90, 0.86); cr.fill_preserve()
    cr.set_source_rgb(*E.INK); cr.set_line_width(6); cr.stroke()
    # tenda che svolazza verso l'interno (a sinistra)
    for k in range(2):
        cr.move_to(x0 + 20 + k * 60, y0 + 10)
        pts = []
        for i in range(1, 9):
            yy = y0 + 10 + i * (h - 60) / 8
            xx = x0 + 20 + k * 60 - wind * (i * 22) * (0.8 + 0.2 * math.sin(t * 5 + i * 0.7 + k))
            pts.append((xx, yy))
        for p in pts:
            cr.line_to(*p)
        cr.line_to(pts[-1][0] + 90, pts[-1][1])
        cr.line_to(x0 + 110 + k * 60, y0 + 10)
        cr.close_path()
        cr.set_source_rgba(0.98, 0.96, 0.90, 0.95); cr.fill_preserve()
        cr.set_source_rgb(*E.INK); cr.set_line_width(5); cr.stroke()
    # righe di vento
    for j in range(5):
        ph = (t * 0.9 + j / 5.0) % 1.0
        yy = cy - 180 + j * 85
        xs = cx + 200 - ph * 900
        cr.move_to(xs, yy)
        cr.curve_to(xs - 60, yy - 20 * wind, xs - 120, yy + 20 * wind, xs - 200, yy)
        cr.set_source_rgba(1, 1, 1, 0.8 * (1 - abs(ph - 0.5) * 2) * wind)
        cr.set_line_width(8); cr.stroke()


def virus(cr, x, y, r=40, t=0.0, alpha=1.0):
    """Virus stilizzato: sfera con spine."""
    for i in range(12):
        a = i * math.pi / 6 + t * 0.6
        cr.move_to(x + math.cos(a) * r, y + math.sin(a) * r)
        cr.line_to(x + math.cos(a) * (r + 18), y + math.sin(a) * (r + 18))
        cr.set_source_rgba(*E.INK, alpha); cr.set_line_width(5); cr.stroke()
        E.circle(cr, x + math.cos(a) * (r + 20), y + math.sin(a) * (r + 20), 7, (0.95, 0.45, 0.35), lw=3, alpha=alpha)
    E.circle(cr, x, y, r, (0.40, 0.75, 0.45), lw=6, alpha=alpha)


def egg_carton(cr, cx, base_y, t=0.0, n=6, scale=1.0, drops=0.0):
    """Cartone di uova aperto (2 file da 3), opzionale condensa sui gusci."""
    cr.save(); cr.translate(cx, base_y); cr.scale(scale, scale)
    # coperchio aperto dietro
    cr.move_to(-250, -120); cr.line_to(250, -120); cr.line_to(220, -300); cr.line_to(-220, -300); cr.close_path()
    cr.set_source_rgb(0.80, 0.72, 0.60); cr.fill_preserve()
    cr.set_source_rgb(*E.INK); cr.set_line_width(6); cr.stroke()
    rnd = random.Random(3)
    for i in range(n):
        x = -160 + (i % 3) * 160
        y = -150 - (i // 3) * 0
        egg_whole(cr, x, y - (40 if i >= 3 else 0), scale=1.0)
        if drops > 0:
            for k in range(4):
                E.circle(cr, x + rnd.uniform(-30, 30), y - 40 + rnd.uniform(-40, 40) - (40 if i >= 3 else 0), 6, (0.75, 0.88, 1.0), lw=2, alpha=drops)
    # vaschetta
    cr.move_to(-270, -120); cr.line_to(270, -120); cr.line_to(240, 0); cr.line_to(-240, 0); cr.close_path()
    cr.set_source_rgb(0.86, 0.78, 0.66); cr.fill_preserve()
    cr.set_source_rgb(*E.INK); cr.set_line_width(6); cr.stroke()
    for k in range(4):
        cr.move_to(-240 + k * 160, -110); cr.line_to(-230 + k * 160, -10)
        cr.set_source_rgba(*E.INK, 0.4); cr.set_line_width(3); cr.stroke()
    cr.restore()


def tv_on_kid(cr, cx, top, t=0.0, approach=0.0):
    """TV accesa (schermo che cambia colore) con la sagoma di un bambino che si avvicina."""
    s = 1.0 + 0.25 * approach
    w, h = 640 * s, 380 * s
    x0 = cx - w / 2
    E.rounded_rect(cr, x0 - 20, top - 20, w + 40, h + 40, 28)
    cr.set_source_rgb(0.10, 0.11, 0.13); cr.fill()
    hue = (t * 0.25) % 1.0
    r = 0.35 + 0.35 * math.sin(2 * math.pi * hue)
    g = 0.55 + 0.30 * math.sin(2 * math.pi * (hue + 0.33))
    b = 0.75 + 0.20 * math.sin(2 * math.pi * (hue + 0.66))
    E.rounded_rect(cr, x0, top, w, h, 14)
    cr.set_source_rgb(r, g, b); cr.fill()
    # cartone animato astratto sullo schermo
    E.circle(cr, cx - w * 0.2 + 40 * math.sin(t * 2), top + h * 0.55, 50 * s, (1.0, 0.85, 0.30), lw=4)
    E.circle(cr, cx + w * 0.22, top + h * 0.45 + 25 * math.cos(t * 2.5), 38 * s, (0.95, 0.40, 0.40), lw=4)
    # piede TV
    cr.move_to(cx - 90, top + h + 20); cr.line_to(cx + 90, top + h + 20); cr.line_to(cx + 60, top + h + 60); cr.line_to(cx - 60, top + h + 60); cr.close_path()
    cr.set_source_rgb(0.18, 0.19, 0.22); cr.fill()
    # bambino di spalle (sagoma) che si avvicina
    ky = top + h + 260 - 120 * approach
    ks = 1.0 + 0.35 * approach
    cr.save(); cr.translate(cx, ky); cr.scale(ks, ks)
    cr.move_to(-150, 220); cr.curve_to(-150, 60, -80, 40, 0, 40); cr.curve_to(80, 40, 150, 60, 150, 220); cr.close_path()
    cr.set_source_rgb(0.20, 0.35, 0.60); cr.fill_preserve()
    cr.set_source_rgb(*E.INK); cr.set_line_width(6); cr.stroke()
    E.circle(cr, 0, -40, 85, (0.30, 0.20, 0.14), lw=6)
    cr.restore()


def fruit_plate(cr, cx, y, t=0.0):
    """Piatto con mela e pera, a fine pasto."""
    cr.save(); cr.translate(cx, y); cr.scale(1, 0.32)
    cr.arc(0, 0, 300, 0, 2 * math.pi); cr.restore()
    cr.set_source_rgb(0.97, 0.97, 0.95); cr.fill_preserve()
    cr.set_source_rgb(*E.INK); cr.set_line_width(6); cr.stroke()
    bob = 6 * math.sin(t * 2)
    # mela
    ax, ay = cx - 100, y - 110 + bob
    cr.move_to(ax, ay - 70)
    cr.curve_to(ax + 120, ay - 140, ax + 140, ay + 60, ax, ay + 90)
    cr.curve_to(ax - 140, ay + 60, ax - 120, ay - 140, ax, ay - 70)
    cr.set_source_rgb(0.86, 0.18, 0.20); cr.fill_preserve()
    cr.set_source_rgb(*E.INK); cr.set_line_width(6); cr.stroke()
    cr.move_to(ax, ay - 70); cr.line_to(ax + 10, ay - 120)
    cr.set_source_rgb(0.40, 0.25, 0.12); cr.set_line_width(10); cr.stroke()
    cr.move_to(ax + 12, ay - 105); cr.curve_to(ax + 60, ay - 140, ax + 90, ay - 110, ax + 60, ay - 95); cr.close_path()
    cr.set_source_rgb(0.30, 0.65, 0.30); cr.fill()
    # pera
    px, py = cx + 120, y - 120 - bob
    cr.move_to(px, py - 120)
    cr.curve_to(px + 50, py - 120, px + 40, py - 30, px + 90, py + 30)
    cr.curve_to(px + 120, py + 110, px - 120, py + 110, px - 90, py + 30)
    cr.curve_to(px - 40, py - 30, px - 50, py - 120, px, py - 120)
    cr.set_source_rgb(0.80, 0.82, 0.30); cr.fill_preserve()
    cr.set_source_rgb(*E.INK); cr.set_line_width(6); cr.stroke()
    cr.move_to(px, py - 120); cr.line_to(px - 5, py - 160)
    cr.set_source_rgb(0.40, 0.25, 0.12); cr.set_line_width(9); cr.stroke()


def carrot(cr, x, y, scale=1.0, angle=-0.5, t=0.0):
    """Carota con ciuffo verde; punta in basso a destra."""
    cr.save(); cr.translate(x, y); cr.rotate(angle); cr.scale(scale, scale)
    cr.move_to(-60, -150); cr.curve_to(-70, 0, -20, 120, 0, 200)
    cr.curve_to(20, 120, 70, 0, 60, -150); cr.close_path()
    cr.set_source_rgb(0.98, 0.52, 0.12); cr.fill_preserve()
    cr.set_source_rgb(*E.INK); cr.set_line_width(7); cr.stroke()
    for k in range(5):
        yy = -100 + k * 55
        cr.move_to(-40 + k * 6, yy); cr.line_to(-10 + k * 4, yy + 8)
        cr.set_source_rgba(*E.INK, 0.6); cr.set_line_width(4); cr.stroke()
    for k in range(3):
        a = -0.5 + k * 0.5 + 0.08 * math.sin(t * 3 + k)
        cr.save(); cr.translate(0, -150); cr.rotate(a)
        cr.move_to(0, 0); cr.curve_to(-40, -60, -20, -140, 0, -170); cr.curve_to(20, -140, 40, -60, 0, 0)
        cr.set_source_rgb(0.30, 0.68, 0.28); cr.fill_preserve()
        cr.set_source_rgb(*E.INK); cr.set_line_width(5); cr.stroke()
        cr.restore()
    cr.restore()


def gum(cr, x, y, scale=1.0, t=0.0):
    """Gomma da masticare rosa (pallina) con incarto aperto accanto."""
    cr.save(); cr.translate(x, y); cr.scale(scale, scale)
    # incarto
    cr.save(); cr.rotate(-0.2)
    E.rounded_rect(cr, 60, -40, 220, 90, 12)
    cr.set_source_rgb(0.30, 0.65, 0.95); cr.fill_preserve()
    cr.set_source_rgb(*E.INK); cr.set_line_width(6); cr.stroke()
    E.outlined_text(cr, "GUM", 170, 22, 46, fill=E.WHITE, lw=6)
    cr.restore()
    # bolla che si gonfia
    r = 110 + 12 * math.sin(t * 2.2)
    E.circle(cr, -60, 0, r, (0.98, 0.55, 0.72), lw=7)
    E.circle(cr, -95, -40, r * 0.18, (1.0, 0.85, 0.92), lw=0)
    cr.restore()


def open_hand(cr, cx, cy, scale=1.0, mirror=False, tint=(0.96, 0.78, 0.62)):
    """Mano aperta stilizzata (palmo + 5 dita)."""
    cr.save(); cr.translate(cx, cy); cr.scale(-scale if mirror else scale, scale)
    E.rounded_rect(cr, -90, -40, 180, 170, 50)
    cr.set_source_rgb(*tint); cr.fill_preserve()
    cr.set_source_rgb(*E.INK); cr.set_line_width(6); cr.stroke()
    for i, (dx, h) in enumerate(((-70, 120), (-25, 150), (20, 145), (62, 115))):
        E.rounded_rect(cr, dx - 20, -40 - h, 40, h + 20, 20)
        cr.set_source_rgb(*tint); cr.fill_preserve()
        cr.set_source_rgb(*E.INK); cr.set_line_width(6); cr.stroke()
    cr.save(); cr.translate(95, 40); cr.rotate(-0.7)
    E.rounded_rect(cr, -20, -100, 40, 110, 20)
    cr.set_source_rgb(*tint); cr.fill_preserve()
    cr.set_source_rgb(*E.INK); cr.set_line_width(6); cr.stroke()
    cr.restore()
    cr.restore()


def knuckle_pops(cr, cx, cy, t=0.0, period=1.4):
    """Mani intrecciate con bollicine che scoppiano (il 'crack')."""
    for side in (-1, 1):
        cr.save(); cr.translate(cx + side * 90, cy); cr.rotate(side * 0.25)
        E.rounded_rect(cr, -110, -90, 220, 180, 60)
        cr.set_source_rgb(0.96, 0.78, 0.62); cr.fill_preserve()
        cr.set_source_rgb(*E.INK); cr.set_line_width(7); cr.stroke()
        for k in range(4):
            cr.move_to(-80 + k * 50, -90); cr.line_to(-80 + k * 50, -40)
            cr.set_line_width(5); cr.stroke()
        cr.restore()
    ph = (t % period) / period
    rnd = random.Random(int(t / period))
    for k in range(6):
        a = rnd.uniform(-2.6, -0.5)
        d = 60 + 160 * ph
        E.circle(cr, cx + math.cos(a) * d, cy - 90 + math.sin(a) * d, 16 * (1 - ph) + 4, (0.75, 0.88, 1.0), lw=3, alpha=1 - ph)
    if ph < 0.45:
        E.outlined_text(cr, "CRACK!", cx, cy - 210, 80, fill=E.YELLOW, lw=10, alpha=1 - ph / 0.45)


def storm_cloud(cr, cx, cy, t=0.0):
    """Nuvola temporalesca con fulmine che pulsa lentamente (niente flash)."""
    for (dx, dy, r) in ((-120, 20, 90), (-20, -30, 120), (100, 10, 95), (0, 50, 100)):
        E.circle(cr, cx + dx, cy + dy, r, (0.38, 0.40, 0.48), lw=0)
    glow = 0.55 + 0.45 * (0.5 + 0.5 * math.sin(t * 2.0))
    cr.move_to(cx - 10, cy + 110); cr.line_to(cx - 60, cy + 250); cr.line_to(cx - 5, cy + 250)
    cr.line_to(cx - 50, cy + 400); cr.line_to(cx + 60, cy + 210); cr.line_to(cx + 5, cy + 210); cr.line_to(cx + 40, cy + 110); cr.close_path()
    cr.set_source_rgba(1.0, 0.85, 0.20, glow); cr.fill_preserve()
    cr.set_source_rgb(*E.INK); cr.set_line_width(6); cr.stroke()


def burn_remedies(cr, cx, y, t=0.0, cross=0.0):
    """Burro, dentifricio e ghiaccio in fila; cross 0..1 li barra in rosso."""
    # burro
    E.rounded_rect(cr, cx - 370, y - 95, 190, 110, 14)
    cr.set_source_rgb(1.0, 0.92, 0.55); cr.fill_preserve(); cr.set_source_rgb(*E.INK); cr.set_line_width(6); cr.stroke()
    E.outlined_text(cr, "BURRO", cx - 280, y - 22, 40, fill=E.INK, lw=0)
    # dentifricio
    cr.save(); cr.translate(cx, y - 40); cr.rotate(-0.3)
    E.rounded_rect(cr, -110, -40, 200, 80, 30)
    cr.set_source_rgb(0.95, 0.97, 1.0); cr.fill_preserve(); cr.set_source_rgb(*E.INK); cr.set_line_width(6); cr.stroke()
    E.rounded_rect(cr, 90, -20, 40, 40, 8); cr.set_source_rgb(0.20, 0.55, 0.95); cr.fill()
    E.outlined_text(cr, "PASTA", -10, 14, 34, fill=(0.20, 0.55, 0.95), lw=0)
    cr.restore()
    # ghiaccio
    ice_cube(cr, cx + 280, y - 40, 90, angle=0.2)
    if cross > 0:
        for x0 in (cx - 280, cx, cx + 280):
            cr.move_to(x0 - 90 * cross, y - 120); cr.line_to(x0 - 90 * cross + 180 * cross, y + 40)
            cr.set_source_rgb(*E.RED); cr.set_line_width(14); cr.stroke()


def oven(cr, cx, top, t=0.0, w=600, h=480, temp_text="180°", glow=0.6, waiting=0.0):
    """Forno da incasso: vetro con luce arancio, manopole, display temperatura."""
    _appliance_body(cr, cx, top, w, h)
    # pannello comandi
    E.rounded_rect(cr, cx - w / 2 + 20, top + 20, w - 40, 80, 14)
    cr.set_source_rgb(0.18, 0.19, 0.22); cr.fill()
    for k in (-1, 1):
        E.circle(cr, cx + k * 200, top + 60, 26, (0.85, 0.86, 0.88), lw=4)
    E.rounded_rect(cr, cx - 80, top + 35, 160, 50, 8)
    cr.set_source_rgb(0.05, 0.05, 0.06); cr.fill()
    E.outlined_text(cr, temp_text, cx, top + 75, 40, fill=(1.0, 0.55, 0.20), lw=0)
    # porta a vetro
    E.rounded_rect(cr, cx - w / 2 + 40, top + 130, w - 80, h - 170, 20)
    cr.set_source_rgb(0.12, 0.10, 0.10); cr.fill_preserve()
    cr.set_source_rgb(*E.INK); cr.set_line_width(6); cr.stroke()
    g = glow * (0.85 + 0.15 * math.sin(t * 2))
    E.rounded_rect(cr, cx - w / 2 + 60, top + 150, w - 120, h - 210, 14)
    cr.set_source_rgba(1.0, 0.55, 0.15, 0.55 * g); cr.fill()
    # maniglia
    E.rounded_rect(cr, cx - 160, top + 110, 320, 18, 9)
    cr.set_source_rgb(0.80, 0.82, 0.85); cr.fill()
    # forno vuoto che aspetta: orologio che gira
    if waiting > 0:
        ox, oy = cx + w / 2 - 40, top - 40
        E.circle(cr, ox, oy, 60, E.WHITE, lw=6)
        a = -math.pi / 2 + t * 2.0
        cr.move_to(ox, oy); cr.line_to(ox + 42 * math.cos(a), oy + 42 * math.sin(a))
        cr.set_source_rgb(*E.RED); cr.set_line_width(7); cr.stroke()


def foam_over(cr, cx, cy, t=0.0, amount=1.0, w=520):
    """Schiuma che trabocca (detersivo in eccesso)."""
    rnd = random.Random(12)
    for i in range(int(40 * amount)):
        x = cx + rnd.uniform(-w / 2, w / 2)
        y = cy + rnd.uniform(-60, 140) * amount + 6 * math.sin(t * 2 + i)
        E.circle(cr, x, y, rnd.uniform(18, 42), (0.97, 0.98, 1.0), lw=3, alpha=0.95)


def dog(cr, cx, cy, scale=1.0, t=0.0):
    """Cane seduto stilizzato (beagle), coda che scodinzola."""
    cr.save(); cr.translate(cx, cy); cr.scale(scale, scale)
    brown, cream = (0.72, 0.45, 0.22), (0.98, 0.93, 0.84)
    # coda
    a = 0.5 * math.sin(t * 8)
    cr.save(); cr.translate(150, 120); cr.rotate(-0.6 + a)
    E.rounded_rect(cr, -14, -130, 28, 140, 14); cr.set_source_rgb(*brown); cr.fill_preserve()
    cr.set_source_rgb(*E.INK); cr.set_line_width(6); cr.stroke(); cr.restore()
    # corpo
    cr.save(); cr.scale(1.0, 1.1); E.circle(cr, 40, 120, 140, brown, lw=6); cr.restore()
    E.circle(cr, 10, 160, 80, cream, lw=0)
    # zampe
    for dx in (-60, 40):
        E.rounded_rect(cr, dx, 220, 60, 110, 26); cr.set_source_rgb(*cream); cr.fill_preserve()
        cr.set_source_rgb(*E.INK); cr.set_line_width(6); cr.stroke()
    # testa
    E.circle(cr, -10, -110, 120, brown, lw=6)
    cr.save(); cr.translate(-10, -60); cr.scale(1.0, 0.75); E.circle(cr, 0, 0, 80, cream, lw=0); cr.restore()
    # orecchie
    for sx in (-1, 1):
        cr.save(); cr.translate(-10 + sx * 105, -120); cr.rotate(sx * 0.15 + 0.05 * math.sin(t * 3))
        E.rounded_rect(cr, -38, -20, 76, 190, 38); cr.set_source_rgb(0.45, 0.26, 0.12); cr.fill_preserve()
        cr.set_source_rgb(*E.INK); cr.set_line_width(6); cr.stroke(); cr.restore()
    # occhi e naso
    for sx in (-1, 1):
        E.circle(cr, -10 + sx * 45, -135, 16, (0.08, 0.08, 0.10), lw=0)
        E.circle(cr, -10 + sx * 45 + 5, -140, 5, (1, 1, 1), lw=0)
    E.circle(cr, -10, -70, 26, (0.10, 0.08, 0.08), lw=0)
    cr.move_to(-10, -46); cr.curve_to(-30, -20, -55, -25, -60, -40)
    cr.move_to(-10, -46); cr.curve_to(10, -20, 35, -25, 40, -40)
    cr.set_source_rgb(*E.INK); cr.set_line_width(5); cr.stroke()
    cr.restore()


def birthday_cake(cr, cx, y, label="1", t=0.0):
    E.rounded_rect(cr, cx - 120, y - 110, 240, 110, 18)
    cr.set_source_rgb(0.98, 0.75, 0.80); cr.fill_preserve(); cr.set_source_rgb(*E.INK); cr.set_line_width(6); cr.stroke()
    E.rounded_rect(cr, cx - 18, y - 200, 36, 90, 10); cr.set_source_rgb(0.40, 0.70, 0.95); cr.fill()
    fl = 1 + 0.15 * math.sin(t * 9)
    cr.save(); cr.translate(cx, y - 225); cr.scale(fl, 1.0)
    cr.move_to(0, -35); cr.curve_to(22, -5, 14, 20, 0, 20); cr.curve_to(-14, 20, -22, -5, 0, -35)
    cr.set_source_rgb(1.0, 0.75, 0.20); cr.fill(); cr.restore()
    E.outlined_text(cr, label, cx, y - 40, 70, fill=E.WHITE, lw=8)


def _bottle(cr, cx, base_y, w, h, body, cap, label, label_col=None, angle=0.0):
    """Flacone detersivo generico con tappo ed etichetta."""
    cr.save(); cr.translate(cx, base_y); cr.rotate(angle)
    E.rounded_rect(cr, -w / 2, -h, w, h, 36)
    cr.set_source_rgb(*body); cr.fill_preserve(); cr.set_source_rgb(*E.INK); cr.set_line_width(6); cr.stroke()
    E.rounded_rect(cr, -w * 0.22, -h - 70, w * 0.44, 80, 14)
    cr.set_source_rgb(*cap); cr.fill_preserve(); cr.set_source_rgb(*E.INK); cr.set_line_width(6); cr.stroke()
    E.rounded_rect(cr, -w / 2 + 22, -h * 0.68, w - 44, h * 0.40, 14)
    cr.set_source_rgb(1, 1, 1); cr.fill()
    E.outlined_text(cr, label, 0, -h * 0.68 + h * 0.24, int(w * 0.115), fill=label_col or E.INK, lw=0)
    cr.restore()


def toxic_cloud(cr, cx, cy, t=0.0, amount=1.0, col=(0.62, 0.85, 0.30), label=None):
    """Nube di gas che sale e si allarga."""
    if amount <= 0:
        return
    rnd = random.Random(31)
    for i in range(22):
        ph = (t * 0.35 + rnd.random()) % 1.0
        x = cx + rnd.uniform(-160, 160) * (0.5 + ph) * amount
        y = cy - 420 * ph * amount
        r = (40 + 70 * ph) * (0.6 + 0.4 * amount)
        E.circle(cr, x, y, r, col, lw=0, alpha=0.55 * (1 - ph) * amount + 0.1)
    if label and amount > 0.5:
        E.outlined_text(cr, label, cx, cy - 260, 76, fill=col, lw=10)


def bleach_mix(cr, cx, base_y, t=0.0, mix=1.0):
    """Candeggina e anticalcare versati nello stesso secchio: nube verdastra di cloro."""
    # secchio
    cr.move_to(cx - 200, base_y - 230); cr.line_to(cx + 200, base_y - 230)
    cr.line_to(cx + 160, base_y); cr.line_to(cx - 160, base_y); cr.close_path()
    cr.set_source_rgb(0.30, 0.62, 0.95); cr.fill_preserve(); cr.set_source_rgb(*E.INK); cr.set_line_width(7); cr.stroke()
    cr.save(); cr.translate(cx, base_y - 230); cr.scale(1, 0.18); E.circle(cr, 0, 0, 200, (0.80, 0.90, 0.55), lw=7); cr.restore()
    tilt = 0.55 * E.ease(E.clamp(mix * 1.5))
    _bottle(cr, cx - 300, base_y - 330, 230, 340, (0.98, 0.95, 0.80), (0.95, 0.30, 0.25), "CANDEGGINA", angle=tilt)
    _bottle(cr, cx + 300, base_y - 330, 230, 340, (0.55, 0.80, 0.98), (0.20, 0.35, 0.85), "ANTICALCARE", angle=-tilt)
    toxic_cloud(cr, cx, base_y - 260, t=t, amount=mix, label="CLORO")


def gas_heater_bed(cr, cx, base_y, t=0.0, co=1.0):
    """Letto con persona che dorme e stufetta a gas accesa; nube grigia di CO."""
    # letto
    E.rounded_rect(cr, cx - 420, base_y - 170, 560, 130, 20)
    cr.set_source_rgb(0.62, 0.45, 0.30); cr.fill_preserve(); cr.set_source_rgb(*E.INK); cr.set_line_width(6); cr.stroke()
    E.rounded_rect(cr, cx - 400, base_y - 250, 520, 110, 40)
    cr.set_source_rgb(0.55, 0.70, 0.95); cr.fill_preserve(); cr.set_source_rgb(*E.INK); cr.set_line_width(6); cr.stroke()
    E.rounded_rect(cr, cx - 420, base_y - 280, 140, 80, 30)
    cr.set_source_rgb(1, 1, 1); cr.fill_preserve(); cr.set_source_rgb(*E.INK); cr.set_line_width(5); cr.stroke()
    E.circle(cr, cx - 340, base_y - 300, 52, (0.96, 0.78, 0.62), lw=6)
    # zzz
    for i in range(3):
        ph = (t * 0.6 + i / 3) % 1.0
        E.outlined_text(cr, "z", cx - 300 + 60 * ph, base_y - 380 - 140 * ph, int(40 + 30 * ph), fill=E.WHITE, lw=6)
    # stufetta a gas
    hx = cx + 300
    E.rounded_rect(cr, hx - 110, base_y - 360, 220, 340, 20)
    cr.set_source_rgb(0.85, 0.86, 0.88); cr.fill_preserve(); cr.set_source_rgb(*E.INK); cr.set_line_width(6); cr.stroke()
    E.rounded_rect(cr, hx - 85, base_y - 330, 170, 170, 12)
    cr.set_source_rgb(0.15, 0.10, 0.08); cr.fill()
    for k in range(3):
        gl = 0.7 + 0.3 * math.sin(t * 5 + k)
        E.rounded_rect(cr, hx - 75, base_y - 320 + k * 55, 150, 40, 8)
        cr.set_source_rgba(1.0, 0.45 + 0.1 * k, 0.15, gl); cr.fill()
    for dx in (-60, 60):
        E.rounded_rect(cr, hx + dx - 18, base_y - 20, 36, 20, 6); cr.set_source_rgb(*E.INK); cr.fill()
    toxic_cloud(cr, cx, base_y - 380, t=t, amount=co, col=(0.55, 0.57, 0.62), label="CO")


def phone_pillow(cr, cx, base_y, t=0.0, heat=1.0):
    """Cuscino con il telefono in carica sotto: cavo, onde di calore, bordo rosso."""
    # cavo
    cr.move_to(cx + 330, base_y + 40); cr.curve_to(cx + 480, base_y + 20, cx + 420, base_y - 120, cx + 230, base_y - 110)
    cr.set_source_rgb(0.95, 0.95, 0.95); cr.set_line_width(14); cr.stroke()
    cr.move_to(cx + 330, base_y + 40); cr.curve_to(cx + 480, base_y + 20, cx + 420, base_y - 120, cx + 230, base_y - 110)
    cr.set_source_rgb(*E.INK); cr.set_line_width(3); cr.stroke()
    # telefono che spunta
    glow = heat * (0.6 + 0.4 * math.sin(t * 4))
    cr.save(); cr.translate(cx + 330, base_y - 110); cr.rotate(-0.15)
    E.rounded_rect(cr, -120, -60, 240, 120, 22)
    cr.set_source_rgb(0.15 + 0.6 * glow, 0.15, 0.18); cr.fill_preserve(); cr.set_source_rgb(*E.INK); cr.set_line_width(6); cr.stroke()
    cr.restore()
    # cuscino sopra
    cr.save(); cr.translate(cx - 60, base_y - 170)
    cr.move_to(-330, -120); cr.curve_to(-120, -170, 120, -170, 330, -120)
    cr.curve_to(370, -40, 370, 40, 330, 120)
    cr.curve_to(120, 170, -120, 170, -330, 120)
    cr.curve_to(-370, 40, -370, -40, -330, -120); cr.close_path()
    cr.set_source_rgb(0.97, 0.97, 1.0); cr.fill_preserve(); cr.set_source_rgb(*E.INK); cr.set_line_width(7); cr.stroke()
    cr.restore()
    # onde di calore
    for k in range(3):
        x0 = cx + 60 + k * 110
        cr.move_to(x0, base_y - 330)
        for j in range(6):
            cr.line_to(x0 + 18 * math.sin(t * 4 + j + k), base_y - 330 - j * 40)
        cr.set_source_rgba(1.0, 0.35, 0.15, 0.8 * heat); cr.set_line_width(9); cr.stroke()


def honey_baby(cr, cx, base_y, t=0.0, cross=0.0):
    """Barattolo di miele con cucchiaino che gocciola verso un biberon; croce rossa opzionale."""
    # barattolo
    E.rounded_rect(cr, cx - 330, base_y - 300, 260, 300, 40)
    cr.set_source_rgb(0.98, 0.70, 0.15); cr.fill_preserve(); cr.set_source_rgb(*E.INK); cr.set_line_width(7); cr.stroke()
    E.rounded_rect(cr, cx - 345, base_y - 350, 290, 70, 16)
    cr.set_source_rgb(0.85, 0.55, 0.25); cr.fill_preserve(); cr.set_source_rgb(*E.INK); cr.set_line_width(6); cr.stroke()
    E.rounded_rect(cr, cx - 300, base_y - 220, 200, 100, 12); cr.set_source_rgb(1, 1, 1); cr.fill()
    E.outlined_text(cr, "MIELE", cx - 200, base_y - 152, 46, fill=(0.80, 0.45, 0.05), lw=0)
    # cucchiaino con goccia
    cr.save(); cr.translate(cx - 20, base_y - 440); cr.rotate(0.35)
    E.rounded_rect(cr, -150, -10, 200, 20, 10); cr.set_source_rgb(0.80, 0.82, 0.86); cr.fill()
    cr.save(); cr.translate(70, 0); cr.scale(1, 0.6); E.circle(cr, 0, 0, 45, (0.98, 0.70, 0.15), lw=6); cr.restore()
    cr.restore()
    ph = (t * 0.7) % 1.0
    E.circle(cr, cx + 70, base_y - 390 + 160 * ph, 16 + 6 * ph, (0.98, 0.70, 0.15), lw=4)
    # biberon
    bx = cx + 220
    E.rounded_rect(cr, bx - 90, base_y - 300, 180, 300, 40)
    cr.set_source_rgb(0.95, 0.97, 1.0); cr.fill_preserve(); cr.set_source_rgb(*E.INK); cr.set_line_width(7); cr.stroke()
    E.rounded_rect(cr, bx - 90, base_y - 160, 180, 160, 40); cr.set_source_rgb(1.0, 0.98, 0.92); cr.fill()
    E.rounded_rect(cr, bx - 100, base_y - 340, 200, 50, 12)
    cr.set_source_rgb(0.55, 0.80, 0.98); cr.fill_preserve(); cr.set_source_rgb(*E.INK); cr.set_line_width(6); cr.stroke()
    cr.move_to(bx - 40, base_y - 340); cr.curve_to(bx - 40, base_y - 430, bx + 40, base_y - 430, bx + 40, base_y - 340)
    cr.set_source_rgb(1.0, 0.85, 0.65); cr.fill_preserve(); cr.set_source_rgb(*E.INK); cr.set_line_width(6); cr.stroke()
    if cross > 0:
        cr.move_to(bx - 160 * cross, base_y - 460); cr.line_to(bx - 160 * cross + 320 * cross, base_y + 20)
        cr.move_to(bx + 160 * cross, base_y - 460); cr.line_to(bx + 160 * cross - 320 * cross, base_y + 20)
        cr.set_source_rgb(*E.RED); cr.set_line_width(18); cr.stroke()


def rice_left_out(cr, cx, base_y, t=0.0, hours=1.0):
    """Pentola di riso lasciata sul fornello spento con orologio che corre e spore."""
    stove(cr, cx, base_y, 620)
    kitchen_pot(cr, t, top=base_y - 330, w=520, h=300, water_level=0.0, fire=0.0)
    # cumulo di riso
    rnd = random.Random(5)
    for j in range(90):
        gx = cx + rnd.uniform(-220, 220)
        gy = base_y - 335 - rnd.uniform(0, 60) * (1 - abs(gx - cx) / 260)
        cr.save(); cr.translate(gx, gy); cr.rotate(rnd.uniform(0, math.pi)); cr.scale(1, 0.45)
        cr.arc(0, 0, 15, 0, 2 * math.pi); cr.set_source_rgb(0.98, 0.98, 0.96); cr.fill_preserve()
        cr.set_source_rgb(0.55, 0.55, 0.55); cr.set_line_width(2); cr.stroke(); cr.restore()
    # orologio
    ox, oy = cx + 300, base_y - 620
    E.circle(cr, ox, oy, 95, E.WHITE, lw=7)
    a = -math.pi / 2 + t * 1.6
    cr.move_to(ox, oy); cr.line_to(ox + 70 * math.cos(a), oy + 70 * math.sin(a))
    cr.set_source_rgb(*E.RED); cr.set_line_width(8); cr.stroke()
    cr.move_to(ox, oy); cr.line_to(ox + 45 * math.cos(a / 12), oy + 45 * math.sin(a / 12))
    cr.set_source_rgb(*E.INK); cr.set_line_width(10); cr.stroke()
    # spore che compaiono
    n = int(10 * hours)
    for i in range(n):
        x = cx + rnd.uniform(-200, 200); y = base_y - 380 - rnd.uniform(0, 160) + 8 * math.sin(t * 2 + i)
        E.circle(cr, x, y, 14, (0.55, 0.80, 0.30), lw=4, alpha=0.9)


def storm_tree_car(cr, cx, base_y, t=0.0, bolt=1.0):
    """Nuvola col fulmine che colpisce un albero isolato; a destra un'auto chiusa al sicuro."""
    # prato
    E.rounded_rect(cr, 80, base_y - 10, 920, 40, 14); cr.set_source_rgb(0.35, 0.62, 0.30); cr.fill()
    # albero
    tx = cx - 220
    E.rounded_rect(cr, tx - 30, base_y - 260, 60, 260, 10)
    cr.set_source_rgb(0.50, 0.32, 0.18); cr.fill_preserve(); cr.set_source_rgb(*E.INK); cr.set_line_width(6); cr.stroke()
    for (dx, dy, r) in ((0, -360, 130), (-90, -290, 95), (90, -290, 95)):
        E.circle(cr, tx + dx, base_y + dy, r, (0.30, 0.58, 0.28), lw=6)
    # auto
    ax = cx + 250
    cr.move_to(ax - 200, base_y - 40); cr.line_to(ax - 200, base_y - 120); cr.line_to(ax - 120, base_y - 130)
    cr.line_to(ax - 70, base_y - 210); cr.line_to(ax + 80, base_y - 210); cr.line_to(ax + 140, base_y - 130)
    cr.line_to(ax + 200, base_y - 120); cr.line_to(ax + 200, base_y - 40); cr.close_path()
    cr.set_source_rgb(0.90, 0.30, 0.25); cr.fill_preserve(); cr.set_source_rgb(*E.INK); cr.set_line_width(6); cr.stroke()
    for (x0, x1) in ((ax - 60, ax), (ax + 15, ax + 110)):
        cr.move_to(x0, base_y - 135); cr.line_to(x0 + 10, base_y - 195); cr.line_to(x1, base_y - 195); cr.line_to(x1 + 15, base_y - 135); cr.close_path()
        cr.set_source_rgb(0.75, 0.88, 0.98); cr.fill_preserve(); cr.set_source_rgb(*E.INK); cr.set_line_width(4); cr.stroke()
    for wx in (ax - 120, ax + 120):
        E.circle(cr, wx, base_y - 35, 42, (0.15, 0.15, 0.17), lw=6)
        E.circle(cr, wx, base_y - 35, 16, (0.75, 0.76, 0.80), lw=0)
    # nuvola sopra l'albero e fulmine che lo colpisce
    storm_cloud(cr, tx + 40, base_y - 780, t=t)
    if bolt > 0:
        g = bolt * (0.6 + 0.4 * (0.5 + 0.5 * math.sin(t * 3)))
        cr.move_to(tx + 20, base_y - 620); cr.line_to(tx - 30, base_y - 560); cr.line_to(tx + 10, base_y - 555); cr.line_to(tx - 20, base_y - 480)
        cr.set_source_rgba(1.0, 0.90, 0.25, g); cr.set_line_width(14); cr.stroke()


def comment_bubble(cr, cx, cy, text, w=820, t=0.0, user="utente"):
    """Fumetto commento stile Instagram con avatar e testo."""
    h = 170
    E.rounded_rect(cr, cx - w / 2, cy - h / 2, w, h, 34)
    cr.set_source_rgb(1, 1, 1); cr.fill_preserve(); cr.set_source_rgb(*E.INK); cr.set_line_width(6); cr.stroke()
    E.circle(cr, cx - w / 2 + 75, cy, 45, (0.80, 0.84, 0.90), lw=4)
    E.circle(cr, cx - w / 2 + 75, cy - 12, 16, (0.55, 0.60, 0.68), lw=0)
    cr.save(); cr.translate(cx - w / 2 + 75, cy + 25); cr.scale(1, 0.55); E.circle(cr, 0, 0, 30, (0.55, 0.60, 0.68), lw=0); cr.restore()
    E.outlined_text(cr, text, cx + 50, cy + 20, 58, fill=E.INK, lw=0)
    # cuore
    hx, hy = cx + w / 2 - 50, cy - 40
    cr.move_to(hx, hy + 18); cr.curve_to(hx - 30, hy - 5, hx - 15, hy - 30, hx, hy - 12)
    cr.curve_to(hx + 15, hy - 30, hx + 30, hy - 5, hx, hy + 18)
    cr.set_source_rgb(*E.RED); cr.fill()


def power_strips(cr, cx, base_y, t=0.0, heat=1.0):
    """Tre ciabatte collegate a cascata, la prima che si scalda e fuma."""
    def strip(x, y, w=300, glow=0.0):
        E.rounded_rect(cr, x - w / 2, y - 40, w, 80, 20)
        cr.set_source_rgb(0.95 + 0.05 * glow, 0.95 - 0.5 * glow, 0.95 - 0.6 * glow); cr.fill_preserve()
        cr.set_source_rgb(*E.INK); cr.set_line_width(6); cr.stroke()
        for k in range(4):
            sx = x - w / 2 + 50 + k * 67
            E.circle(cr, sx, y, 18, (0.25, 0.25, 0.28), lw=0)
    # presa a muro
    E.rounded_rect(cr, 90, base_y - 520, 130, 130, 20)
    cr.set_source_rgb(1, 1, 1); cr.fill_preserve(); cr.set_source_rgb(*E.INK); cr.set_line_width(6); cr.stroke()
    pos = [(cx - 150, base_y - 380), (cx + 60, base_y - 200), (cx + 170, base_y - 20)]
    prev = (155, base_y - 455)
    for i, (x, y) in enumerate(pos):
        cr.move_to(*prev); cr.curve_to(prev[0] + 60, prev[1] + 80, x - 220, y - 60, x - 150, y)
        cr.set_source_rgb(*E.INK); cr.set_line_width(10); cr.stroke()
        g = heat * (0.9 + 0.1 * math.sin(t * 4)) if i == 0 else 0.0
        strip(x, y, glow=g)
        prev = (x + 120, y)
    # spine attaccate
    for (x, y) in pos:
        for k in (1, 2, 3):
            E.rounded_rect(cr, x - 150 + 50 + k * 67 - 22, y - 90, 44, 60, 8)
            cr.set_source_rgb(0.15, 0.15, 0.17); cr.fill()
    # fumo dalla prima
    steam(cr, pos[0][0], pos[0][1] - 100, t, n=4, alpha=0.6 * heat, spread=160)


def sponge_germs(cr, cx, base_y, t=0.0, germs=1.0):
    """Spugna gialla/verde con germi che compaiono."""
    cr.save(); cr.translate(cx, base_y - 180); cr.rotate(-0.08)
    E.rounded_rect(cr, -260, -60, 520, 150, 26)
    cr.set_source_rgb(1.0, 0.85, 0.25); cr.fill_preserve(); cr.set_source_rgb(*E.INK); cr.set_line_width(7); cr.stroke()
    E.rounded_rect(cr, -260, -110, 520, 60, 20)
    cr.set_source_rgb(0.25, 0.65, 0.35); cr.fill_preserve(); cr.set_source_rgb(*E.INK); cr.set_line_width(7); cr.stroke()
    rnd = random.Random(8)
    for i in range(22):
        E.circle(cr, rnd.uniform(-230, 230), rnd.uniform(-30, 70), rnd.uniform(6, 14), (0.85, 0.65, 0.15), lw=0)
    cr.restore()
    rnd = random.Random(3)
    n = int(14 * germs)
    for i in range(n):
        x = cx + rnd.uniform(-300, 300); y = base_y - 320 - rnd.uniform(0, 300) + 10 * math.sin(t * 2 + i)
        virus(cr, x, y, r=rnd.uniform(22, 40), t=t, alpha=0.95)


def toast_slices(cr, cx, base_y, t=0.0, burnt=1.0):
    """Due fette di pane: una dorata, una bruciata con fumo."""
    def slice_(x, col, crust):
        cr.save(); cr.translate(x, base_y - 230)
        cr.move_to(-140, 150); cr.line_to(-140, -60); cr.curve_to(-170, -170, -40, -200, 0, -150)
        cr.curve_to(40, -200, 170, -170, 140, -60); cr.line_to(140, 150); cr.close_path()
        cr.set_source_rgb(*crust); cr.fill_preserve(); cr.set_source_rgb(*E.INK); cr.set_line_width(7); cr.stroke()
        cr.move_to(-110, 125); cr.line_to(-110, -50); cr.curve_to(-135, -140, -30, -165, 0, -120)
        cr.curve_to(30, -165, 135, -140, 110, -50); cr.line_to(110, 125); cr.close_path()
        cr.set_source_rgb(*col); cr.fill()
        cr.restore()
    slice_(cx - 190, (0.95, 0.80, 0.50), (0.75, 0.50, 0.25))
    b = burnt
    slice_(cx + 190, (0.95 - 0.8 * b, 0.80 - 0.7 * b, 0.50 - 0.45 * b), (0.30, 0.18, 0.10))
    steam(cr, cx + 190, base_y - 480, t, n=4, alpha=0.6 * b, spread=140)


def book_dark(cr, cx, base_y, t=0.0, dark=1.0):
    """Libro aperto al buio con piccola lampada fioca e occhio."""
    # alone di buio
    cr.rectangle(60, base_y - 760, 960, 760); cr.set_source_rgba(0.02, 0.02, 0.05, 0.55 * dark); cr.fill()
    # lampada
    E.circle(cr, cx + 300, base_y - 600, 45, (1.0, 0.92, 0.55), lw=5, alpha=0.4 + 0.3 * (1 - dark))
    # libro
    for s in (-1, 1):
        cr.move_to(cx, base_y - 120); cr.curve_to(cx + s * 120, base_y - 170, cx + s * 250, base_y - 150, cx + s * 320, base_y - 120)
        cr.line_to(cx + s * 320, base_y - 420); cr.curve_to(cx + s * 250, base_y - 450, cx + s * 120, base_y - 470, cx, base_y - 420); cr.close_path()
        cr.set_source_rgb(0.97, 0.95, 0.88); cr.fill_preserve(); cr.set_source_rgb(*E.INK); cr.set_line_width(6); cr.stroke()
        for k in range(6):
            y = base_y - 380 + k * 40
            cr.move_to(cx + s * 40, y); cr.line_to(cx + s * 280, y)
            cr.set_source_rgba(0.4, 0.4, 0.45, 0.7); cr.set_line_width(5); cr.stroke()
    # occhio che strizza
    sq = 0.5 + 0.5 * math.sin(t * 2.5)
    ex, ey = cx - 250, base_y - 620
    cr.save(); cr.translate(ex, ey); cr.scale(1, 0.25 + 0.35 * sq)
    E.circle(cr, 0, 0, 80, E.WHITE, lw=6); cr.restore()
    E.circle(cr, ex, ey, 26 * (0.4 + 0.6 * sq), (0.25, 0.45, 0.70), lw=0)


def tap_vs_bottle(cr, cx, base_y, t=0.0):
    """Rubinetto che riempie un bicchiere contro bottiglia di plastica."""
    # rubinetto
    fx = cx - 220
    E.rounded_rect(cr, fx - 40, base_y - 620, 80, 160, 16)
    cr.set_source_rgb(0.80, 0.82, 0.86); cr.fill_preserve(); cr.set_source_rgb(*E.INK); cr.set_line_width(6); cr.stroke()
    E.rounded_rect(cr, fx - 40, base_y - 640, 200, 60, 20)
    cr.set_source_rgb(0.80, 0.82, 0.86); cr.fill_preserve(); cr.set_source_rgb(*E.INK); cr.set_line_width(6); cr.stroke()
    # getto
    w = 18 + 3 * math.sin(t * 8)
    E.rounded_rect(cr, fx + 120 - w / 2, base_y - 580, w, 330, w / 2)
    cr.set_source_rgba(0.55, 0.78, 0.97, 0.9); cr.fill()
    glass_of(cr, fx + 120, base_y, liquid=(0.62, 0.82, 0.97), fill=0.55 + 0.1 * math.sin(t), t=t, scale=0.9)
    # bottiglia
    bx = cx + 250
    cr.move_to(bx - 90, base_y); cr.line_to(bx - 90, base_y - 380); cr.curve_to(bx - 90, base_y - 450, bx - 40, base_y - 470, bx - 40, base_y - 520)
    cr.line_to(bx + 40, base_y - 520); cr.curve_to(bx + 40, base_y - 470, bx + 90, base_y - 450, bx + 90, base_y - 380); cr.line_to(bx + 90, base_y); cr.close_path()
    cr.set_source_rgba(0.70, 0.88, 1.0, 0.85); cr.fill_preserve(); cr.set_source_rgb(*E.INK); cr.set_line_width(6); cr.stroke()
    E.rounded_rect(cr, bx - 45, base_y - 570, 90, 55, 10); cr.set_source_rgb(0.20, 0.45, 0.90); cr.fill()
    E.rounded_rect(cr, bx - 90, base_y - 300, 180, 110, 6); cr.set_source_rgb(1, 1, 1); cr.fill()
    E.outlined_text(cr, "€€", bx, base_y - 225, 56, fill=(0.20, 0.45, 0.90), lw=0)


def toothbrush_rinse(cr, cx, base_y, t=0.0, rinse=1.0):
    """Dente con scudo di fluoro che si dissolve mentre l'acqua del bicchiere lo sciacqua via."""
    # dente
    tx, ty = cx - 150, base_y - 420
    cr.move_to(tx - 130, ty - 120); cr.curve_to(tx - 150, ty - 220, tx - 40, ty - 240, tx, ty - 190)
    cr.curve_to(tx + 40, ty - 240, tx + 150, ty - 220, tx + 130, ty - 120)
    cr.curve_to(tx + 120, ty + 20, tx + 90, ty + 160, tx + 60, ty + 200)
    cr.curve_to(tx + 30, ty + 220, tx + 20, ty + 80, tx, ty + 60)
    cr.curve_to(tx - 20, ty + 80, tx - 30, ty + 220, tx - 60, ty + 200)
    cr.curve_to(tx - 90, ty + 160, tx - 120, ty + 20, tx - 130, ty - 120); cr.close_path()
    cr.set_source_rgb(0.98, 0.98, 0.95); cr.fill_preserve(); cr.set_source_rgb(*E.INK); cr.set_line_width(7); cr.stroke()
    # scudo di fluoro (alone azzurro) che svanisce
    a = max(0.0, 1.0 - rinse)
    if a > 0.02:
        for k in range(3):
            E.circle(cr, tx, ty - 40, 210 + k * 18, (0.45, 0.80, 1.0), lw=0, alpha=0.18 * a)
        E.outlined_text(cr, "F", tx + 150, ty - 210, 70, fill=(0.35, 0.70, 1.0), lw=8, alpha=a)
    # bicchiere d'acqua inclinato e goccioline che portano via il fluoro
    glass_of(cr, cx + 230, base_y, liquid=(0.62, 0.82, 0.97), fill=0.6, t=t, scale=1.0)
    rnd = random.Random(4)
    for i in range(int(14 * rinse)):
        ph = (t * 0.8 + rnd.random()) % 1.0
        x = tx + rnd.uniform(-120, 120); y = ty - 120 + 420 * ph
        E.circle(cr, x, y, 12, (0.45, 0.75, 1.0), lw=3, alpha=0.9 * (1 - ph))
    # spazzolino
    cr.save(); cr.translate(cx + 120, base_y - 620); cr.rotate(0.5)
    E.rounded_rect(cr, -30, -20, 360, 40, 20); cr.set_source_rgb(0.30, 0.60, 0.95); cr.fill_preserve()
    cr.set_source_rgb(*E.INK); cr.set_line_width(5); cr.stroke()
    E.rounded_rect(cr, -30, -60, 110, 40, 10); cr.set_source_rgb(1, 1, 1); cr.fill_preserve(); cr.stroke()
    cr.restore()


def car_idle_frost(cr, cx, base_y, t=0.0, smoke=1.0, temp="-7°"):
    """Auto ferma col motore acceso: fumo dallo scarico, brina, termometro dell'olio che non sale."""
    # brina a terra
    E.rounded_rect(cr, 80, base_y - 10, 920, 40, 14); cr.set_source_rgb(0.85, 0.92, 1.0); cr.fill()
    ax = cx - 40
    cr.move_to(ax - 300, base_y - 60); cr.line_to(ax - 300, base_y - 180); cr.line_to(ax - 180, base_y - 195)
    cr.line_to(ax - 100, base_y - 310); cr.line_to(ax + 120, base_y - 310); cr.line_to(ax + 210, base_y - 195)
    cr.line_to(ax + 300, base_y - 180); cr.line_to(ax + 300, base_y - 60); cr.close_path()
    cr.set_source_rgb(0.25, 0.50, 0.85); cr.fill_preserve(); cr.set_source_rgb(*E.INK); cr.set_line_width(7); cr.stroke()
    # finestrini ghiacciati
    for (x0, x1) in ((ax - 90, ax), (ax + 20, ax + 160)):
        cr.move_to(x0, base_y - 200); cr.line_to(x0 + 15, base_y - 290); cr.line_to(x1, base_y - 290); cr.line_to(x1 + 20, base_y - 200); cr.close_path()
        cr.set_source_rgb(0.88, 0.95, 1.0); cr.fill_preserve(); cr.set_source_rgb(*E.INK); cr.set_line_width(5); cr.stroke()
    for wx in (ax - 180, ax + 180):
        E.circle(cr, wx, base_y - 55, 60, (0.15, 0.15, 0.17), lw=7)
        E.circle(cr, wx, base_y - 55, 24, (0.75, 0.76, 0.80), lw=0)
    # scarico e fumo
    E.rounded_rect(cr, ax + 290, base_y - 95, 50, 22, 8); cr.set_source_rgb(0.4, 0.4, 0.45); cr.fill()
    rnd = random.Random(9)
    for i in range(10):
        ph = (t * 0.5 + i / 10) % 1.0
        E.circle(cr, ax + 360 + 160 * ph + rnd.uniform(-10, 10), base_y - 90 - 120 * ph, 25 + 45 * ph, (0.75, 0.77, 0.82), lw=0, alpha=0.6 * (1 - ph) * smoke)
    # termometro olio
    th_x, th_y = cx + 300, base_y - 700
    E.rounded_rect(cr, th_x - 30, th_y - 230, 60, 260, 30); cr.set_source_rgb(1, 1, 1); cr.fill_preserve()
    cr.set_source_rgb(*E.INK); cr.set_line_width(6); cr.stroke()
    lvl = 0.18 + 0.04 * math.sin(t * 2)
    E.rounded_rect(cr, th_x - 14, th_y + 10 - 230 * lvl, 28, 230 * lvl, 12); cr.set_source_rgb(0.25, 0.55, 0.95); cr.fill()
    E.circle(cr, th_x, th_y + 40, 42, (0.25, 0.55, 0.95), lw=6)
    E.outlined_text(cr, temp, th_x - 130, th_y - 60, 64, fill=E.WHITE, lw=8)
    E.outlined_text(cr, "OLIO", th_x - 130, th_y + 10, 40, fill=(0.75, 0.85, 1.0), lw=6)


def toilet_plume(cr, cx, base_y, t=0.0, plume=1.0, lid_open=True):
    """WC visto di lato con coperchio alzato e nuvola di goccioline che sale fino a 1,5 m."""
    # pavimento
    E.rounded_rect(cr, 80, base_y - 10, 920, 30, 12); cr.set_source_rgb(0.80, 0.84, 0.90); cr.fill()
    x0 = cx - 60
    # base
    cr.move_to(x0 - 120, base_y); cr.line_to(x0 - 90, base_y - 200); cr.line_to(x0 + 110, base_y - 200); cr.line_to(x0 + 140, base_y); cr.close_path()
    cr.set_source_rgb(0.97, 0.97, 0.99); cr.fill_preserve(); cr.set_source_rgb(*E.INK); cr.set_line_width(7); cr.stroke()
    # tazza
    E.rounded_rect(cr, x0 - 230, base_y - 290, 460, 110, 50)
    cr.set_source_rgb(0.97, 0.97, 0.99); cr.fill_preserve(); cr.set_source_rgb(*E.INK); cr.set_line_width(7); cr.stroke()
    E.rounded_rect(cr, x0 - 190, base_y - 300, 380, 34, 16); cr.set_source_rgb(0.55, 0.75, 0.95); cr.fill()
    # cassetta
    E.rounded_rect(cr, x0 + 170, base_y - 620, 150, 360, 24)
    cr.set_source_rgb(0.97, 0.97, 0.99); cr.fill_preserve(); cr.set_source_rgb(*E.INK); cr.set_line_width(7); cr.stroke()
    E.circle(cr, x0 + 245, base_y - 560, 26, (0.75, 0.78, 0.85), lw=5)
    # coperchio alzato
    if lid_open:
        E.rounded_rect(cr, x0 + 130, base_y - 660, 40, 380, 18)
        cr.set_source_rgb(0.92, 0.93, 0.97); cr.fill_preserve(); cr.set_source_rgb(*E.INK); cr.set_line_width(6); cr.stroke()
    # pennacchio di goccioline
    rnd = random.Random(21)
    n = int(70 * plume)
    for i in range(n):
        ph = (t * 0.45 + rnd.random()) % 1.0
        h = 600 * ph * (0.6 + 0.4 * plume)
        x = x0 + rnd.uniform(-1, 1) * (60 + 260 * ph)
        y = base_y - 300 - h
        E.circle(cr, x, y, rnd.uniform(5, 11), (0.35, 0.95, 0.45), lw=0, alpha=0.85 * (1 - 0.6 * ph))
    # metro 1,5 m
    mx = 150
    cr.set_source_rgb(1, 1, 1); cr.set_line_width(5)
    cr.move_to(mx, base_y); cr.line_to(mx, base_y - 900); cr.stroke()
    for k in range(4):
        y = base_y - k * 900 / 3
        cr.move_to(mx - 20, y); cr.line_to(mx + 20, y); cr.stroke()
    E.outlined_text(cr, "1,5 m", mx + 30, base_y - 880, 54, fill=E.WHITE, lw=7, alpha=min(1.0, plume * 1.5))


def shoes_floor(cr, cx, base_y, t=0.0, germs=1.0):
    """Paio di scarpe sul pavimento di casa con impronte e germi che si spargono."""
    # pavimento in parquet
    for k in range(5):
        E.rounded_rect(cr, 80, base_y - 60 - k * 70, 920, 64, 8)
        cr.set_source_rgb(0.72 - 0.03 * (k % 2), 0.52, 0.32); cr.fill()
    def shoe(x, y, flip):
        cr.save(); cr.translate(x, y); cr.scale(flip, 1)
        cr.move_to(-150, 0); cr.line_to(-150, -110); cr.curve_to(-140, -170, -60, -170, -40, -120)
        cr.curve_to(20, -100, 120, -90, 160, -40); cr.curve_to(175, -15, 170, 0, 150, 0); cr.close_path()
        cr.set_source_rgb(0.20, 0.45, 0.85); cr.fill_preserve(); cr.set_source_rgb(*E.INK); cr.set_line_width(7); cr.stroke()
        E.rounded_rect(cr, -160, -12, 330, 30, 12); cr.set_source_rgb(0.95, 0.95, 0.95); cr.fill_preserve()
        cr.set_source_rgb(*E.INK); cr.set_line_width(6); cr.stroke()
        for j in range(3):
            cr.move_to(-90 + j * 35, -125 + j * 6); cr.line_to(-60 + j * 35, -118 + j * 6)
            cr.set_source_rgb(1, 1, 1); cr.set_line_width(6); cr.stroke()
        cr.restore()
    shoe(cx - 170, base_y - 120, 1)
    shoe(cx + 170, base_y - 150, 1)
    # impronte sporche che avanzano
    steps = int(5 * germs) + 1
    for k in range(steps):
        x = cx - 380 + k * 160; y = base_y - 330 - (k % 2) * 40
        cr.save(); cr.translate(x, y); cr.scale(1.0, 0.5)
        E.circle(cr, 0, 0, 34, (0.35, 0.25, 0.15), lw=0, alpha=0.55); cr.restore()
    rnd = random.Random(6)
    for i in range(int(12 * germs)):
        x = cx + rnd.uniform(-360, 360); y = base_y - 420 - rnd.uniform(0, 320) + 10 * math.sin(t * 2 + i)
        virus(cr, x, y, r=rnd.uniform(22, 38), t=t, alpha=0.95)


def drying_rack(cr, cx, base_y, t=0.0, vapor=1.0, mold=0.0):
    """Stendino con panni bagnati che gocciolano vapore verso il soffitto; muffa che compare nell'angolo."""
    # parete e angolo con muffa
    if mold > 0.01:
        rnd = random.Random(12)
        for i in range(int(26 * mold)):
            E.circle(cr, 860 + rnd.uniform(-90, 120), 470 + rnd.uniform(-40, 160), rnd.uniform(8, 22), (0.22, 0.30, 0.20), lw=0, alpha=0.8)
    # gambe
    cr.set_source_rgb(*E.INK); cr.set_line_width(9)
    cr.move_to(cx - 330, base_y); cr.line_to(cx + 330, base_y - 420); cr.stroke()
    cr.move_to(cx + 330, base_y); cr.line_to(cx - 330, base_y - 420); cr.stroke()
    # barra superiore
    E.rounded_rect(cr, cx - 380, base_y - 440, 760, 22, 10); cr.set_source_rgb(0.85, 0.87, 0.92); cr.fill_preserve()
    cr.set_source_rgb(*E.INK); cr.set_line_width(6); cr.stroke()
    cols = [(0.95, 0.45, 0.40), (0.35, 0.65, 0.95), (0.98, 0.82, 0.30), (0.45, 0.80, 0.55)]
    for k in range(4):
        x = cx - 300 + k * 200
        sway = 6 * math.sin(t * 2 + k)
        cr.save(); cr.translate(x + sway, base_y - 430)
        if k % 2 == 0:  # maglietta
            cr.move_to(-70, 0); cr.line_to(70, 0); cr.line_to(95, 50); cr.line_to(65, 60); cr.line_to(60, 200)
            cr.line_to(-60, 200); cr.line_to(-65, 60); cr.line_to(-95, 50); cr.close_path()
        else:  # asciugamano
            E.rounded_rect(cr, -70, 0, 140, 230, 10)
        cr.set_source_rgb(*cols[k]); cr.fill_preserve(); cr.set_source_rgb(*E.INK); cr.set_line_width(6); cr.stroke()
        cr.restore()
        # gocce
        ph = (t * 1.2 + k * 0.3) % 1.0
        E.circle(cr, x + sway, base_y - 220 + 160 * ph, 9, (0.45, 0.75, 1.0), lw=0, alpha=1 - ph)
    # vapore che sale
    rnd = random.Random(31)
    for i in range(int(40 * vapor)):
        ph = (t * 0.35 + rnd.random()) % 1.0
        x = cx + rnd.uniform(-360, 360) + 30 * math.sin(t + i)
        y = base_y - 470 - 520 * ph
        E.circle(cr, x, y, 10 + 22 * ph, (0.80, 0.90, 1.0), lw=0, alpha=0.55 * (1 - ph))


def window_tilt(cr, cx, cy, t=0.0, heat=1.0):
    """Finestra a vasistas socchiusa: frecce rosse di calore che escono per ore, orologio che gira."""
    w, h = 440, 560
    x0, y0 = cx - w / 2, cy - h / 2
    E.rounded_rect(cr, x0, y0, w, h, 16); cr.set_source_rgb(0.30, 0.42, 0.62); cr.fill_preserve()
    cr.set_source_rgb(*E.INK); cr.set_line_width(10); cr.stroke()
    # anta inclinata in alto (vasistas)
    cr.move_to(x0 + 20, y0 + h - 20); cr.line_to(x0 + w - 20, y0 + h - 20); cr.line_to(x0 + w - 5, y0 + 50); cr.line_to(x0 + 5, y0 + 50); cr.close_path()
    cr.set_source_rgba(0.80, 0.92, 1.0, 0.55); cr.fill_preserve(); cr.set_source_rgb(*E.INK); cr.set_line_width(8); cr.stroke()
    # fessura in alto
    cr.rectangle(x0 + 5, y0 + 10, w - 10, 40); cr.set_source_rgb(0.08, 0.10, 0.18); cr.fill()
    # calore che esce dalla fessura
    for i in range(6):
        ph = (t * 0.7 + i / 6) % 1.0
        x = x0 + 60 + i * 65
        y = y0 + 30 - 220 * ph
        cr.save(); cr.translate(x, y)
        cr.move_to(0, 0); cr.curve_to(-18, -30, 18, -60, 0, -90)
        cr.set_source_rgba(1.0, 0.40, 0.25, 0.9 * (1 - ph) * heat); cr.set_line_width(10); cr.stroke()
        cr.restore()
    # orologio che gira
    ox, oy = cx + 330, cy + 230
    E.circle(cr, ox, oy, 90, (1, 1, 1), lw=7)
    a = t * 2.5
    cr.set_source_rgb(*E.INK); cr.set_line_width(8)
    cr.move_to(ox, oy); cr.line_to(ox + 62 * math.sin(a), oy - 62 * math.cos(a)); cr.stroke()
    cr.set_line_width(10)
    cr.move_to(ox, oy); cr.line_to(ox + 40 * math.sin(a / 12), oy - 40 * math.cos(a / 12)); cr.stroke()
    # termosifone sotto che lavora
    radiator(cr, cx - 40, cy + h / 2 + 40, t=t, w=420, h=200)


def charger_socket(cr, cx, base_y, t=0.0, meter=1.0):
    """Presa a muro con caricabatterie inserito senza telefono e contatore che gira lentissimo."""
    # placca
    E.rounded_rect(cr, cx - 260, base_y - 640, 300, 380, 30); cr.set_source_rgb(0.96, 0.96, 0.98); cr.fill_preserve()
    cr.set_source_rgb(*E.INK); cr.set_line_width(8); cr.stroke()
    # caricabatterie
    E.rounded_rect(cr, cx - 190, base_y - 560, 160, 200, 26); cr.set_source_rgb(1, 1, 1); cr.fill_preserve()
    cr.set_source_rgb(*E.INK); cr.set_line_width(7); cr.stroke()
    E.rounded_rect(cr, cx - 135, base_y - 380, 50, 26, 6); cr.set_source_rgb(0.75, 0.76, 0.80); cr.fill()
    # cavo che penzola senza telefono
    cr.move_to(cx - 110, base_y - 355)
    cr.curve_to(cx - 110 + 20 * math.sin(t * 2), base_y - 220, cx - 40, base_y - 120, cx - 20 + 10 * math.sin(t * 2), base_y - 80)
    cr.set_source_rgb(*E.INK); cr.set_line_width(10); cr.stroke()
    E.rounded_rect(cr, cx - 40 + 10 * math.sin(t * 2), base_y - 90, 40, 50, 8); cr.set_source_rgb(0.85, 0.85, 0.88); cr.fill()
    # contatore
    mx, my = cx + 250, base_y - 470
    E.circle(cr, mx, my, 150, (1, 1, 1), lw=8)
    for k in range(9):
        a = math.pi * (0.75 + 1.5 * k / 8)
        cr.move_to(mx + 120 * math.cos(a), my + 120 * math.sin(a)); cr.line_to(mx + 140 * math.cos(a), my + 140 * math.sin(a))
        cr.set_source_rgb(*E.INK); cr.set_line_width(5); cr.stroke()
    a = math.pi * (0.78 + 0.02 * math.sin(t * 3)) 
    cr.move_to(mx, my); cr.line_to(mx + 115 * math.cos(a), my + 115 * math.sin(a))
    cr.set_source_rgb(0.90, 0.25, 0.25); cr.set_line_width(10); cr.stroke()
    E.circle(cr, mx, my, 16, (0.2, 0.2, 0.22), lw=0)
    E.outlined_text(cr, "0,1 W", mx - 70, my + 215, 56, fill=E.WHITE, lw=7, alpha=meter)


def jeans_bacteria(cr, cx, base_y, t=0.0, germs=1.0):
    """Paio di jeans appeso con calendario che sfoglia i mesi e pochi batteri attorno."""
    jx, jy = cx - 120, base_y - 700
    cr.save(); cr.translate(jx, jy); cr.rotate(0.03 * math.sin(t * 1.5))
    cr.move_to(-170, 0); cr.line_to(170, 0); cr.line_to(190, 560); cr.line_to(30, 560); cr.line_to(0, 160)
    cr.line_to(-30, 560); cr.line_to(-190, 560); cr.close_path()
    cr.set_source_rgb(0.22, 0.38, 0.68); cr.fill_preserve(); cr.set_source_rgb(*E.INK); cr.set_line_width(8); cr.stroke()
    E.rounded_rect(cr, -175, -10, 350, 50, 8); cr.set_source_rgb(0.18, 0.32, 0.60); cr.fill_preserve(); cr.set_source_rgb(*E.INK); cr.stroke()
    E.circle(cr, 0, 15, 12, (0.85, 0.70, 0.30), lw=4)
    for sx in (-1, 1):
        cr.move_to(sx * 150, 70); cr.curve_to(sx * 110, 120, sx * 60, 120, sx * 40, 70)
        cr.set_source_rgb(0.95, 0.75, 0.35); cr.set_line_width(4); cr.stroke()
    cr.restore()
    # calendario
    kx, ky = cx + 300, base_y - 620
    E.rounded_rect(cr, kx - 130, ky - 120, 260, 250, 22); cr.set_source_rgb(1, 1, 1); cr.fill_preserve()
    cr.set_source_rgb(*E.INK); cr.set_line_width(7); cr.stroke()
    E.rounded_rect(cr, kx - 130, ky - 120, 260, 70, 22); cr.set_source_rgb(0.90, 0.30, 0.30); cr.fill()
    month = min(15, 1 + int(t * 2.2))
    E.outlined_text(cr, str(month), kx - (40 if month < 10 else 70), ky + 90, 120, fill=E.INK, lw=0)
    E.outlined_text(cr, "MESI", kx - 70, ky - 65, 44, fill=E.WHITE, lw=0)
    rnd = random.Random(15)
    for i in range(int(6 * germs)):
        x = jx + rnd.uniform(-260, 260); y = jy + rnd.uniform(60, 520) + 10 * math.sin(t * 2 + i)
        virus(cr, x, y, r=rnd.uniform(20, 30), t=t, alpha=0.9)


def mite(cr, x, y, r=18, t=0.0, alpha=1.0):
    """Acaro stilizzato: corpo ovale beige con 8 zampette."""
    cr.save(); cr.translate(x, y); cr.rotate(0.3 * math.sin(t * 3 + x))
    cr.set_source_rgba(0.35, 0.25, 0.18, alpha); cr.set_line_width(3)
    for k in range(4):
        for s in (-1, 1):
            a = s * (0.5 + 0.35 * k)
            cr.move_to(0, -r * 0.4 + k * r * 0.3); cr.line_to(s * r * 1.5, -r * 0.6 + k * r * 0.45 + 2 * math.sin(t * 8 + k)); cr.stroke()
    cr.save(); cr.scale(1.0, 1.3); cr.arc(0, 0, r, 0, 2 * math.pi); cr.restore()
    cr.set_source_rgba(0.93, 0.82, 0.62, alpha); cr.fill_preserve()
    cr.set_source_rgba(0.35, 0.25, 0.18, alpha); cr.stroke()
    cr.restore()


def bed_mites(cr, cx, base_y, t=0.0, made=1.0, mites=1.0):
    """Letto visto di lato: piumone rifatto (tirato su) o sfatto, acari che compaiono/scompaiono, goccioline di umidità."""
    # struttura
    E.rounded_rect(cr, cx - 400, base_y - 200, 800, 120, 18); cr.set_source_rgb(0.55, 0.38, 0.25); cr.fill_preserve()
    cr.set_source_rgb(*E.INK); cr.set_line_width(7); cr.stroke()
    E.rounded_rect(cr, cx - 430, base_y - 420, 50, 340, 14); cr.set_source_rgb(0.55, 0.38, 0.25); cr.fill_preserve(); cr.stroke()
    for lx in (cx - 380, cx + 360):
        E.rounded_rect(cr, lx, base_y - 90, 30, 90, 8); cr.set_source_rgb(0.45, 0.30, 0.20); cr.fill()
    # materasso + cuscino
    E.rounded_rect(cr, cx - 380, base_y - 270, 760, 80, 24); cr.set_source_rgb(0.97, 0.97, 1.0); cr.fill_preserve()
    cr.set_source_rgb(*E.INK); cr.set_line_width(6); cr.stroke()
    E.rounded_rect(cr, cx - 360, base_y - 340, 200, 80, 34); cr.set_source_rgb(1, 1, 1); cr.fill_preserve(); cr.stroke()
    # piumone: rifatto = piatto che copre tutto; sfatto = ripiegato verso i piedi
    m = made
    x0 = cx - 150 + (1 - m) * 380
    cr.move_to(x0, base_y - 285); cr.line_to(cx + 395, base_y - 285); cr.line_to(cx + 395, base_y - 170)
    cr.line_to(x0, base_y - 170 - (1 - m) * 60); cr.close_path()
    cr.set_source_rgb(0.40, 0.62, 0.92); cr.fill_preserve(); cr.set_source_rgb(*E.INK); cr.set_line_width(7); cr.stroke()
    if m < 0.98:
        E.rounded_rect(cr, x0 - 10, base_y - 360 * (1 - m) - 280 * m, 120, 360 * (1 - m) + 10, 30)
        cr.set_source_rgb(0.40, 0.62, 0.92); cr.fill_preserve(); cr.set_source_rgb(*E.INK); cr.stroke()
    # umidità che esce (solo sfatto) / resta (rifatto)
    rnd = random.Random(5)
    for i in range(14):
        ph = (t * 0.5 + rnd.random()) % 1.0
        x = cx - 300 + rnd.uniform(0, 600)
        if m > 0.5:
            y = base_y - 240 - 30 * math.sin(t * 2 + i)
            E.circle(cr, x, y, 8, (0.55, 0.80, 1.0), lw=0, alpha=0.7)
        else:
            y = base_y - 290 - 420 * ph
            E.circle(cr, x, y, 8 + 10 * ph, (0.75, 0.88, 1.0), lw=0, alpha=0.6 * (1 - ph))
    # acari
    for i in range(int(16 * mites)):
        x = cx - 330 + rnd.uniform(0, 660); y = base_y - 420 - rnd.uniform(0, 260) + 8 * math.sin(t * 2 + i)
        mite(cr, x, y, r=rnd.uniform(14, 22), t=t, alpha=min(1.0, mites * 1.2))


def towel_germs(cr, cx, base_y, t=0.0, germs=1.0, uses=1):
    """Asciugamano appeso a un gancio, umido, con germi che aumentano e contatore utilizzi."""
    E.rounded_rect(cr, cx - 330, base_y - 900, 660, 24, 10); cr.set_source_rgb(0.75, 0.76, 0.80); cr.fill_preserve()
    cr.set_source_rgb(*E.INK); cr.set_line_width(6); cr.stroke()
    sway = 8 * math.sin(t * 1.5)
    cr.move_to(cx - 260, base_y - 880); cr.line_to(cx + 260, base_y - 880)
    cr.line_to(cx + 250 + sway, base_y - 300); cr.line_to(cx - 250 + sway, base_y - 300); cr.close_path()
    cr.set_source_rgb(0.98, 0.62, 0.55); cr.fill_preserve(); cr.set_source_rgb(*E.INK); cr.set_line_width(8); cr.stroke()
    for k in range(2):
        y = base_y - 400 - k * 30
        cr.move_to(cx - 245 + sway, y); cr.line_to(cx + 245 + sway, y); cr.set_source_rgb(1, 1, 1); cr.set_line_width(8); cr.stroke()
    # macchie di umido
    for k in range(5):
        E.circle(cr, cx - 150 + k * 75 + sway, base_y - 600 + 40 * math.sin(k), 30, (0.85, 0.48, 0.45), lw=0, alpha=0.6)
    # gocce
    for k in range(3):
        ph = (t * 1.1 + k * 0.33) % 1.0
        E.circle(cr, cx - 150 + k * 150 + sway, base_y - 290 + 140 * ph, 10, (0.45, 0.75, 1.0), lw=0, alpha=1 - ph)
    rnd = random.Random(19)
    for i in range(int(18 * germs)):
        x = cx + rnd.uniform(-240, 240) + sway; y = base_y - rnd.uniform(340, 860) + 8 * math.sin(t * 2 + i)
        virus(cr, x, y, r=rnd.uniform(18, 30), t=t, alpha=0.95)
    # contatore utilizzi
    E.rounded_rect(cr, cx + 300, base_y - 300, 190, 120, 26); cr.set_source_rgb(1, 1, 1); cr.fill_preserve()
    cr.set_source_rgb(*E.INK); cr.set_line_width(6); cr.stroke()
    E.outlined_text(cr, f"x{uses}", cx + 330, base_y - 210, 80, fill=(0.90, 0.25, 0.25), lw=0)


def shower_calendar(cr, cx, base_y, t=0.0, days=7):
    """Doccia che scorre e calendario settimanale con 7 crocette che diventano 3."""
    shower(cr, cx - 180, base_y - 1000, t=t)
    kx, ky = cx + 250, base_y - 560
    E.rounded_rect(cr, kx - 170, ky - 170, 340, 330, 24); cr.set_source_rgb(1, 1, 1); cr.fill_preserve()
    cr.set_source_rgb(*E.INK); cr.set_line_width(7); cr.stroke()
    E.rounded_rect(cr, kx - 170, ky - 170, 340, 70, 24); cr.set_source_rgb(0.30, 0.55, 0.95); cr.fill()
    E.outlined_text(cr, "SETTIMANA", kx - 120, ky - 120, 40, fill=E.WHITE, lw=0)
    for k in range(7):
        x = kx - 130 + (k % 4) * 85; y = ky - 40 + (k // 4) * 110
        E.rounded_rect(cr, x - 30, y - 30, 64, 64, 12); cr.set_source_rgb(0.93, 0.94, 0.97); cr.fill()
        if k < days:
            cr.set_source_rgb(0.20, 0.55, 0.95); cr.set_line_width(9)
            cr.move_to(x - 16, y); cr.line_to(x - 3, y + 14); cr.line_to(x + 18, y - 16); cr.stroke()


def moth(cr, x, y, t=0.0, s=1.0, alpha=1.0):
    """Farfallina grigio-ramata che sbatte le ali."""
    flap = 0.55 + 0.45 * abs(math.sin(t * 9 + x * 0.01))
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    for sd in (-1, 1):
        cr.save(); cr.scale(sd * flap, 1)
        cr.move_to(0, -4); cr.curve_to(30, -38, 58, -18, 52, 8); cr.curve_to(40, 22, 14, 14, 0, 6); cr.close_path()
        cr.set_source_rgba(0.62, 0.52, 0.42, alpha); cr.fill_preserve()
        cr.set_source_rgba(0.20, 0.16, 0.12, alpha); cr.set_line_width(3); cr.stroke()
        cr.move_to(16, -6); cr.line_to(40, 0); cr.set_source_rgba(0.75, 0.45, 0.25, alpha); cr.set_line_width(4); cr.stroke()
        cr.restore()
    E.rounded_rect(cr, -6, -14, 12, 36, 6); cr.set_source_rgba(0.30, 0.24, 0.18, alpha); cr.fill()
    cr.restore()


def flour_moths(cr, cx, base_y, t=0.0, moths=1.0, eggs=1.0):
    """Pacco di farina aperto, lente con le uova già dentro, farfalline che escono."""
    bx, by = cx - 110, base_y
    cr.move_to(bx - 170, by); cr.line_to(bx - 160, by - 420); cr.line_to(bx + 160, by - 420); cr.line_to(bx + 170, by); cr.close_path()
    cr.set_source_rgb(0.96, 0.93, 0.86); cr.fill_preserve(); cr.set_source_rgb(*E.INK); cr.set_line_width(7); cr.stroke()
    # bordo aperto con farina
    cr.move_to(bx - 160, by - 420); cr.curve_to(bx - 80, by - 470, bx + 80, by - 470, bx + 160, by - 420)
    cr.set_source_rgb(1, 1, 1); cr.fill_preserve(); cr.set_source_rgb(*E.INK); cr.set_line_width(6); cr.stroke()
    E.rounded_rect(cr, bx - 140, by - 310, 280, 120, 14); cr.set_source_rgb(0.30, 0.50, 0.85); cr.fill()
    E.outlined_text(cr, "FARINA", bx, by - 228, 62, fill=E.WHITE, lw=6)
    # lente con uova
    lx, ly = cx + 230, base_y - 560
    E.circle(cr, lx, ly, 140, (0.96, 0.93, 0.86), lw=9)
    rnd = random.Random(7)
    for i in range(int(14 * eggs)):
        a = rnd.uniform(0, 2 * math.pi); r = rnd.uniform(0, 100)
        cr.save(); cr.translate(lx + r * math.cos(a), ly + r * math.sin(a)); cr.scale(1.0, 0.7)
        cr.arc(0, 0, 13, 0, 2 * math.pi); cr.restore()
        cr.set_source_rgb(1.0, 0.98, 0.90); cr.fill_preserve(); cr.set_source_rgb(0.55, 0.50, 0.40); cr.set_line_width(3); cr.stroke()
    cr.move_to(lx - 100, ly + 100); cr.line_to(lx - 190, ly + 190)
    cr.set_source_rgb(*E.INK); cr.set_line_width(22); cr.stroke()
    # farfalline che escono
    for i in range(int(6 * moths)):
        ph = (t * 0.25 + i / 6) % 1.0
        x = bx - 120 + rnd.uniform(0, 240) + 60 * math.sin(t * 1.5 + i)
        y = by - 450 - 520 * ph
        moth(cr, x, y, t=t, s=0.9, alpha=min(1.0, 1.6 * (1 - ph)))


def wrinkled_fingers(cr, cx, base_y, t=0.0, wrinkle=1.0, nerve=1.0):
    """Mano a metà in una vasca; pieghe sui polpastrelli e un nervo che 'accende' il comando."""
    # vasca
    E.rounded_rect(cr, 100, base_y - 300, 880, 300, 60); cr.set_source_rgb(0.96, 0.97, 1.0); cr.fill_preserve()
    cr.set_source_rgb(*E.INK); cr.set_line_width(8); cr.stroke()
    E.rounded_rect(cr, 130, base_y - 250, 820, 220, 40); cr.set_source_rgba(0.55, 0.78, 0.98, 0.85); cr.fill()
    for k in range(4):
        y = base_y - 240 + 6 * math.sin(t * 2 + k)
        cr.move_to(150 + k * 200, y); cr.curve_to(190 + k * 200, y - 12, 230 + k * 200, y + 12, 270 + k * 200, y)
        cr.set_source_rgba(1, 1, 1, 0.8); cr.set_line_width(4); cr.stroke()
    # mano che emerge
    hx, hy = cx, base_y - 470
    open_hand(cr, hx, hy, scale=1.45)
    # pieghe sui polpastrelli
    for (dx, h) in ((-70, 120), (-25, 150), (20, 145), (62, 115)):
        tipy = hy + (-40 - h) * 1.45 + 30
        for k in range(4):
            yy = tipy + k * 14
            cr.move_to(hx + (dx - 14) * 1.45, yy); cr.curve_to(hx + (dx - 4) * 1.45, yy - 6 * wrinkle, hx + (dx + 4) * 1.45, yy + 6 * wrinkle, hx + (dx + 14) * 1.45, yy)
            cr.set_source_rgba(0.55, 0.35, 0.28, wrinkle); cr.set_line_width(3.5); cr.stroke()
    # nervo che corre lungo il braccio
    cr.move_to(hx, hy + 260); cr.curve_to(hx + 40, hy + 200, hx - 30, hy + 120, hx, hy + 40)
    cr.set_source_rgba(1.0, 0.65, 0.20, 0.9 * nerve); cr.set_line_width(8); cr.stroke()
    ph = (t * 1.3) % 1.0
    E.circle(cr, hx + 10 * math.sin(ph * 6), hy + 260 - 220 * ph, 14, (1.0, 0.80, 0.30), lw=0, alpha=nerve)


def fridge_door_milk(cr, cx, base_y, t=0.0, temp=8.0, moved=0.0):
    """Frigo con porta aperta: bottiglia di latte nello sportello (caldo, aria che entra) che si sposta sul ripiano."""
    top = base_y - 700
    fridge_box(cr, cx - 90, top, w=440, h=620, t=t)
    # porta aperta a destra
    dx0 = cx + 150
    cr.move_to(dx0, top - 24); cr.line_to(dx0 + 230, top + 20); cr.line_to(dx0 + 230, top + 620); cr.line_to(dx0, top + 644); cr.close_path()
    cr.set_source_rgb(0.86, 0.89, 0.93); cr.fill_preserve(); cr.set_source_rgb(*E.INK); cr.set_line_width(6); cr.stroke()
    for k in (0.35, 0.70):
        y = top + 640 * k
        cr.move_to(dx0 + 10, y); cr.line_to(dx0 + 220, y + 10); cr.set_source_rgb(0.55, 0.65, 0.78); cr.set_line_width(8); cr.stroke()
    # aria calda che entra dalla porta
    for i in range(4):
        ph = (t * 0.8 + i / 4) % 1.0
        x = dx0 + 280 - 160 * ph; y = top + 120 + i * 120
        cr.move_to(x, y); cr.curve_to(x - 20, y - 15, x - 40, y + 15, x - 60, y)
        cr.set_source_rgba(1.0, 0.45, 0.25, 0.8 * (1 - ph)); cr.set_line_width(7); cr.stroke()
    # bottiglia di latte: dallo sportello al ripiano centrale
    m = moved
    x = E.lerp(dx0 + 115, cx - 90, m); y = E.lerp(top + 640 * 0.35 - 10, top + 620 * 0.72 - 10, m)
    E.rounded_rect(cr, x - 40, y - 170, 80, 170, 18); cr.set_source_rgb(1, 1, 1); cr.fill_preserve()
    cr.set_source_rgb(*E.INK); cr.set_line_width(6); cr.stroke()
    E.rounded_rect(cr, x - 26, y - 200, 52, 34, 8); cr.set_source_rgb(0.30, 0.55, 0.95); cr.fill_preserve(); cr.stroke()
    E.outlined_text(cr, "LATTE", x - 34, y - 70, 24, fill=(0.30, 0.55, 0.95), lw=0)
    # termometro
    E.outlined_text(cr, f"{temp:.0f} °C", dx0 + 40, top - 60, 70, fill=(1.0, 0.45, 0.30) if temp > 5 else (0.40, 0.75, 1.0), lw=8)


def phone_vs_toilet(cr, cx, base_y, t=0.0, germs=1.0):
    """Telefono pieno di germi accanto a una tavoletta del water quasi pulita."""
    # water piccolo a sinistra
    tx = cx - 230
    E.rounded_rect(cr, tx - 150, base_y - 220, 300, 90, 40); cr.set_source_rgb(0.97, 0.97, 0.99); cr.fill_preserve()
    cr.set_source_rgb(*E.INK); cr.set_line_width(7); cr.stroke()
    cr.move_to(tx - 80, base_y - 130); cr.line_to(tx - 60, base_y); cr.line_to(tx + 60, base_y); cr.line_to(tx + 80, base_y - 130); cr.close_path()
    cr.set_source_rgb(0.97, 0.97, 0.99); cr.fill_preserve(); cr.set_source_rgb(*E.INK); cr.stroke()
    E.rounded_rect(cr, tx + 110, base_y - 520, 110, 300, 20); cr.set_source_rgb(0.97, 0.97, 0.99); cr.fill_preserve(); cr.stroke()
    rnd = random.Random(2)
    for i in range(2):
        virus(cr, tx - 60 + i * 120, base_y - 280 + 10 * math.sin(t * 2 + i), r=22, t=t, alpha=0.9)
    E.outlined_text(cr, "x1", tx - 30, base_y - 330, 60, fill=E.WHITE, lw=7)
    # telefono grande a destra
    px, py = cx + 220, base_y - 380
    phone(cr, px, py, w=230, h=440, angle=0.08 * math.sin(t))
    for i in range(int(20 * germs)):
        x = px + rnd.uniform(-150, 150); y = py + rnd.uniform(-260, 260) + 8 * math.sin(t * 2 + i)
        virus(cr, x, y, r=rnd.uniform(18, 30), t=t, alpha=0.95)
    E.outlined_text(cr, "x10", px - 55, py - 270, 70, fill=(1.0, 0.45, 0.30), lw=8, alpha=min(1.0, germs * 1.3))


def washer_night(cr, cx, base_y, t=0.0, smoke=1.0):
    """Lavatrice che gira di notte (luna, stanza buia), fumo che esce dal retro e letto con zzz."""
    # finestra con luna
    E.rounded_rect(cr, 120, base_y - 1000, 260, 220, 20); cr.set_source_rgb(0.08, 0.10, 0.22); cr.fill_preserve()
    cr.set_source_rgb(*E.INK); cr.set_line_width(7); cr.stroke()
    E.circle(cr, 250, base_y - 890, 55, (0.98, 0.94, 0.70), lw=0)
    E.circle(cr, 275, base_y - 905, 50, (0.08, 0.10, 0.22), lw=0)
    washing_machine(cr, cx + 60, base_y - 560, t=t, w=480, h=540, spin=1.0, display="23:30")
    # fumo dal retro
    rnd = random.Random(3)
    for i in range(int(10 * smoke)):
        ph = (t * 0.45 + i / 10) % 1.0
        x = cx + 280 + 40 * math.sin(t + i) + 60 * ph; y = base_y - 520 - 420 * ph
        E.circle(cr, x, y, 22 + 40 * ph, (0.45, 0.45, 0.50), lw=0, alpha=0.65 * (1 - ph) * smoke)
    # zzz
    for k in range(3):
        ph = (t * 0.5 + k / 3) % 1.0
        E.outlined_text(cr, "z", 230 + 40 * k, base_y - 650 - 90 * ph - 40 * k, 50 + 14 * k, fill=E.WHITE, lw=6, alpha=1 - ph)


def boiler_legionella(cr, cx, base_y, t=0.0, temp=40.0, bugs=1.0):
    """Scaldabagno a muro con termostato: a 40 °C batteri che si moltiplicano, a 60 °C spariscono."""
    bx, top = cx - 80, base_y - 980
    E.rounded_rect(cr, bx - 170, top, 340, 620, 160); cr.set_source_rgb(0.95, 0.96, 0.98); cr.fill_preserve()
    cr.set_source_rgb(*E.INK); cr.set_line_width(8); cr.stroke()
    # finestra interna con acqua
    E.rounded_rect(cr, bx - 110, top + 120, 220, 380, 90); cr.set_source_rgba(0.55, 0.78, 0.98, 0.9); cr.fill()
    rnd = random.Random(8)
    n = int(14 * bugs * max(0.0, min(1.0, (60 - temp) / 20)))
    for i in range(n):
        x = bx + rnd.uniform(-80, 80); y = top + 180 + rnd.uniform(0, 280) + 8 * math.sin(t * 2 + i)
        cr.save(); cr.translate(x, y); cr.rotate(rnd.uniform(0, 3))
        E.rounded_rect(cr, -22, -9, 44, 18, 9); cr.set_source_rgb(0.95, 0.45, 0.35); cr.fill_preserve()
        cr.set_source_rgb(*E.INK); cr.set_line_width(3); cr.stroke(); cr.restore()
    # tubi e doccia con vapore
    cr.move_to(bx, top + 620); cr.line_to(bx, base_y - 200); cr.line_to(cx + 260, base_y - 200); cr.line_to(cx + 260, base_y - 620)
    cr.set_source_rgb(0.60, 0.62, 0.68); cr.set_line_width(16); cr.stroke()
    E.circle(cr, cx + 260, base_y - 640, 40, (0.75, 0.77, 0.82), lw=6)
    for i in range(5):
        ph = (t * 0.6 + i / 5) % 1.0
        E.circle(cr, cx + 230 + 60 * math.sin(i + t), base_y - 600 + 200 * ph, 18 + 20 * ph, (0.85, 0.90, 0.98), lw=0, alpha=0.6 * (1 - ph))
    # display temperatura
    col = (0.40, 0.75, 1.0) if temp < 55 else (1.0, 0.55, 0.30)
    E.rounded_rect(cr, bx - 90, top + 30, 180, 80, 18); cr.set_source_rgb(0.12, 0.13, 0.16); cr.fill()
    E.outlined_text(cr, f"{temp:.0f} °C", bx, top + 92, 58, fill=col, lw=0)


def pasta_expired(cr, cx, base_y, t=0.0, saved=0.0):
    """Pacco di pasta con data passata: sta per finire nel cestino, poi torna indietro (salvato)."""
    bin_x = cx + 260
    # cestino
    cr.move_to(bin_x - 120, base_y - 300); cr.line_to(bin_x - 95, base_y); cr.line_to(bin_x + 95, base_y); cr.line_to(bin_x + 120, base_y - 300); cr.close_path()
    cr.set_source_rgb(0.55, 0.58, 0.64); cr.fill_preserve(); cr.set_source_rgb(*E.INK); cr.set_line_width(7); cr.stroke()
    E.rounded_rect(cr, bin_x - 140, base_y - 330, 280, 40, 12); cr.set_source_rgb(0.45, 0.48, 0.54); cr.fill_preserve(); cr.stroke()
    # pacco: va verso il cestino, poi torna a sinistra
    k = 0.5 + 0.5 * math.sin(t * 1.6) if saved < 0.5 else 0.0
    px = E.lerp(cx - 230, bin_x - 160, k * (1 - saved)); py = base_y - 520 - 60 * math.sin(math.pi * k)
    cr.save(); cr.translate(px, py); cr.rotate(0.25 * k)
    E.rounded_rect(cr, -150, -230, 300, 400, 26); cr.set_source_rgb(0.20, 0.42, 0.82); cr.fill_preserve()
    cr.set_source_rgb(*E.INK); cr.set_line_width(7); cr.stroke()
    E.rounded_rect(cr, -110, -170, 220, 150, 70); cr.set_source_rgb(1.0, 0.96, 0.80); cr.fill()
    for j in range(5):
        cr.move_to(-80 + j * 40, -150); cr.line_to(-70 + j * 40, -40)
        cr.set_source_rgb(0.92, 0.78, 0.40); cr.set_line_width(10); cr.stroke()
    E.outlined_text(cr, "PASTA", 0, 40, 56, fill=E.WHITE, lw=0)
    E.rounded_rect(cr, -130, 80, 260, 70, 10); cr.set_source_rgb(1, 1, 1); cr.fill()
    E.outlined_text(cr, "pref. entro 10/2026", 0, 128, 24, fill=E.INK, lw=0)
    cr.restore()
    if saved > 0.05:
        E.outlined_text(cr, "OK!", cx - 230, base_y - 820, 90, fill=(0.40, 0.85, 0.45), lw=9, alpha=saved)


def freezer_race(cr, cx, base_y, t=0.0, prog=1.0):
    """Due bicchieri nel freezer: caldo (vapore) e freddo; il caldo si ghiaccia per primo."""
    fx, top = cx, base_y - 900
    E.rounded_rect(cr, fx - 380, top, 760, 760, 40); cr.set_source_rgb(0.85, 0.93, 1.0); cr.fill_preserve()
    cr.set_source_rgb(*E.INK); cr.set_line_width(8); cr.stroke()
    for i in range(8):
        ph = (t * 0.3 + i / 8) % 1.0
        E.circle(cr, fx - 340 + i * 95, top + 40 + 40 * ph, 6, (1, 1, 1), lw=0, alpha=0.8 * (1 - ph))
    for side, hot in ((-1, True), (1, False)):
        gx = fx + side * 180; gy = top + 640
        frozen = E.clamp((prog - (0.0 if hot else 0.35)) / 0.6)
        liquid = (E.lerp(0.98, 0.80, frozen), E.lerp(0.60, 0.92, frozen), E.lerp(0.45, 1.0, frozen)) if hot else (0.55, E.lerp(0.78, 0.92, frozen), 1.0)
        glass_of(cr, gx, gy, liquid=liquid, fill=0.7, t=t, scale=1.2)
        if hot and frozen < 0.6:
            for i in range(4):
                ph = (t * 0.7 + i / 4) % 1.0
                cr.move_to(gx - 40 + i * 25, gy - 330 - 120 * ph); cr.curve_to(gx - 55 + i * 25, gy - 360 - 120 * ph, gx - 25 + i * 25, gy - 390 - 120 * ph, gx - 40 + i * 25, gy - 420 - 120 * ph)
                cr.set_source_rgba(1, 1, 1, 0.8 * (1 - ph) * (1 - frozen)); cr.set_line_width(6); cr.stroke()
        E.outlined_text(cr, "CALDA" if hot else "FREDDA", gx, gy + 70, 46, fill=(1.0, 0.55, 0.30) if hot else (0.40, 0.75, 1.0), lw=7)
        if frozen > 0.95:
            E.outlined_text(cr, "❄", gx, gy - 380, 80, fill=E.WHITE, lw=0)


def ebike_charge(cr, cx, base_y, t=0.0, fire=0.0):
    """Monopattino in carica di notte accanto alla porta: batteria che sale, poi fumo e fiamme che bloccano l'uscita."""
    # finestra con luna
    E.rounded_rect(cr, 90, base_y - 1000, 230, 200, 20); cr.set_source_rgb(0.08, 0.10, 0.22); cr.fill_preserve()
    cr.set_source_rgb(*E.INK); cr.set_line_width(7); cr.stroke()
    E.circle(cr, 205, base_y - 900, 50, (0.98, 0.94, 0.70), lw=0)
    E.circle(cr, 228, base_y - 914, 45, (0.08, 0.10, 0.22), lw=0)
    # porta d'uscita
    dx = cx + 250
    E.rounded_rect(cr, dx - 130, base_y - 820, 260, 820, 14); cr.set_source_rgb(0.62, 0.42, 0.26); cr.fill_preserve()
    cr.set_source_rgb(*E.INK); cr.set_line_width(8); cr.stroke()
    E.circle(cr, dx - 90, base_y - 400, 16, E.YELLOW, lw=4)
    E.outlined_text(cr, "USCITA", dx, base_y - 860, 44, fill=(0.40, 0.85, 0.45), lw=7)
    # presa e cavo
    sx, sy = cx - 420, base_y - 300
    E.rounded_rect(cr, sx - 35, sy - 45, 70, 90, 12); cr.set_source_rgb(0.95, 0.95, 0.95); cr.fill_preserve()
    cr.set_source_rgb(*E.INK); cr.set_line_width(5); cr.stroke()
    # monopattino
    mx = cx - 120
    for wx in (mx - 220, mx + 200):
        E.circle(cr, wx, base_y - 70, 68, (0.18, 0.18, 0.20), lw=7)
        E.circle(cr, wx, base_y - 70, 26, E.STEEL, lw=4)
    E.rounded_rect(cr, mx - 230, base_y - 140, 420, 50, 22); cr.set_source_rgb(0.25, 0.27, 0.32); cr.fill_preserve()
    cr.set_source_rgb(*E.INK); cr.set_line_width(6); cr.stroke()
    cr.move_to(mx + 190, base_y - 120); cr.line_to(mx + 120, base_y - 720); cr.set_source_rgb(0.25, 0.27, 0.32); cr.set_line_width(26); cr.stroke()
    cr.move_to(mx + 40, base_y - 720); cr.line_to(mx + 200, base_y - 720); cr.set_line_width(22); cr.stroke()
    # batteria con livello
    bx, by = mx - 40, base_y - 330
    E.rounded_rect(cr, bx - 110, by - 70, 220, 140, 18); cr.set_source_rgb(0.15, 0.16, 0.19); cr.fill_preserve()
    cr.set_source_rgb(*E.INK); cr.set_line_width(6); cr.stroke()
    lvl = 0.35 + 0.65 * ((t * 0.25) % 1.0) if fire < 0.1 else 1.0
    E.rounded_rect(cr, bx - 90, by - 45, 180 * lvl, 90, 10)
    cr.set_source_rgb(*((0.40, 0.85, 0.45) if fire < 0.3 else (0.95, 0.35, 0.25))); cr.fill()
    cr.move_to(sx, sy + 45); cr.curve_to(sx + 40, base_y - 60, bx - 200, base_y - 60, bx - 110, by)
    cr.set_source_rgb(0.12, 0.12, 0.14); cr.set_line_width(9); cr.stroke()
    # fumo e fiamme verso la porta
    if fire > 0.02:
        for i in range(12):
            ph = (t * 0.5 + i / 12) % 1.0
            x = bx + 40 * math.sin(t * 1.3 + i) + 330 * ph * (i % 2); y = by - 60 - 600 * ph
            E.circle(cr, x, y, 30 + 60 * ph, (0.30, 0.30, 0.34), lw=0, alpha=0.7 * (1 - ph) * fire)
        for i in range(6):
            fl = 0.6 + 0.4 * math.sin(t * 9 + i * 1.7)
            fx = bx - 90 + i * 36; h = (90 + 60 * fl) * fire
            cr.move_to(fx - 26, by - 60); cr.curve_to(fx - 30, by - 60 - h * 0.6, fx, by - 60 - h, fx, by - 60 - h)
            cr.curve_to(fx, by - 60 - h, fx + 30, by - 60 - h * 0.6, fx + 26, by - 60); cr.close_path()
            cr.set_source_rgba(1.0, 0.55 + 0.2 * (i % 2), 0.15, 0.9 * fire); cr.fill()
    # zzz
    for k in range(3):
        ph = (t * 0.5 + k / 3) % 1.0
        E.outlined_text(cr, "z", 420 + 40 * k, base_y - 900 - 90 * ph - 40 * k, 50 + 14 * k, fill=E.WHITE, lw=6, alpha=1 - ph)


def chocolate_bloom(cr, cx, base_y, t=0.0, bloom=1.0, ok=0.0):
    """Tavoletta di cioccolato che si copre di patina bianca (burro di cacao), poi OK: si mangia."""
    w, h = 640, 420
    x0, y0 = cx - w / 2, base_y - 700
    # incarto aperto
    E.rounded_rect(cr, x0 - 40, y0 + 120, w + 80, h, 20); cr.set_source_rgb(0.85, 0.20, 0.25); cr.fill_preserve()
    cr.set_source_rgb(*E.INK); cr.set_line_width(7); cr.stroke()
    E.rounded_rect(cr, x0 - 20, y0 + 100, w + 40, h, 16); cr.set_source_rgb(0.86, 0.86, 0.88); cr.fill()
    cr.save(); cr.translate(0, 8 * math.sin(t * 1.5))
    E.rounded_rect(cr, x0, y0, w, h, 22); cr.set_source_rgb(0.36, 0.20, 0.12); cr.fill_preserve()
    cr.set_source_rgb(*E.INK); cr.set_line_width(8); cr.stroke()
    cols, rows = 4, 3
    for i in range(cols):
        for j in range(rows):
            qx = x0 + 20 + i * (w - 40) / cols; qy = y0 + 20 + j * (h - 40) / rows
            E.rounded_rect(cr, qx + 6, qy + 6, (w - 40) / cols - 12, (h - 40) / rows - 12, 12)
            cr.set_source_rgb(0.45, 0.27, 0.16); cr.fill()
    rnd = random.Random(5)
    for k in range(40):
        px = x0 + rnd.uniform(30, w - 30); py = y0 + rnd.uniform(30, h - 30)
        E.circle(cr, px, py, rnd.uniform(12, 34), (0.93, 0.90, 0.86), lw=0, alpha=0.75 * E.clamp(bloom * 1.4 - rnd.random() * 0.4))
    cr.restore()
    if bloom > 0.5:
        E.outlined_text(cr, "BURRO DI CACAO", cx, y0 - 50, 54, fill=E.YELLOW, lw=8, alpha=E.clamp((bloom - 0.5) * 2))
    if ok > 0.05:
        E.outlined_text(cr, "SI MANGIA", cx, y0 + h + 230, 84, fill=(0.40, 0.85, 0.45), lw=9, alpha=ok)


def meat_refreeze(cr, cx, base_y, t=0.0, prog=1.0):
    """Vaschetta di carne che dal frigo torna nel freezer (scongelata in frigo -> si può ricongelare)."""
    top = base_y - 1000
    # frigo a sinistra, freezer a destra
    for fx, label, col in ((cx - 230, "FRIGO", (0.85, 0.93, 1.0)), (cx + 230, "FREEZER", (0.70, 0.86, 1.0))):
        E.rounded_rect(cr, fx - 190, top + 120, 380, 760, 34); cr.set_source_rgb(0.95, 0.96, 0.98); cr.fill_preserve()
        cr.set_source_rgb(*E.INK); cr.set_line_width(8); cr.stroke()
        E.rounded_rect(cr, fx - 150, top + 200, 300, 560, 20); cr.set_source_rgb(*col); cr.fill()
        E.outlined_text(cr, label, fx, top + 80, 56, fill=E.WHITE, lw=8)
    for i in range(6):
        ph = (t * 0.4 + i / 6) % 1.0
        E.outlined_text(cr, "*", cx + 140 + i * 30, top + 260 + 400 * ph, 44, fill=E.WHITE, lw=0, alpha=0.8 * (1 - ph))
    k = E.ease(E.clamp(prog))
    mx = E.lerp(cx - 230, cx + 230, k); my = top + 560 - 260 * math.sin(math.pi * k)
    cr.save(); cr.translate(mx, my)
    E.rounded_rect(cr, -120, -60, 240, 120, 18); cr.set_source_rgb(0.98, 0.98, 0.98); cr.fill_preserve()
    cr.set_source_rgb(*E.INK); cr.set_line_width(6); cr.stroke()
    cr.save(); cr.scale(1.0, 0.6); E.circle(cr, -30, 0, 70, (0.86, 0.36, 0.38), lw=5); E.circle(cr, 45, 10, 60, (0.90, 0.42, 0.44), lw=5); cr.restore()
    if k > 0.9:
        cr.set_source_rgba(0.85, 0.95, 1.0, 0.55); E.rounded_rect(cr, -120, -60, 240, 120, 18); cr.fill()
    cr.restore()
    if k > 0.95:
        E.outlined_text(cr, "OK", cx + 230, top + 400, 100, fill=(0.40, 0.85, 0.45), lw=10)


def thermostat_race(cr, cx, base_y, t=0.0, setp=20.0, prog=1.0):
    """Termostato impostato a 20 o 25: il termometro della stanza sale alla stessa velocità."""
    top = base_y - 980
    # termostato rotondo
    tx, ty = cx - 230, top + 220
    E.circle(cr, tx, ty, 170, (0.95, 0.96, 0.98), lw=8)
    E.circle(cr, tx, ty, 132, (0.12, 0.13, 0.16), lw=0)
    ang = math.radians(E.lerp(-220, 40, (setp - 15) / 15))
    cr.arc(tx, ty, 152, math.radians(-220), ang); cr.set_source_rgb(1.0, 0.55, 0.30); cr.set_line_width(16); cr.stroke()
    E.outlined_text(cr, f"{setp:.0f}°", tx, ty + 32, 92, fill=(1.0, 0.55, 0.30) if setp > 21 else (0.40, 0.75, 1.0), lw=0)
    # termometro stanza che sale lento a velocità fissa
    th_x, th_top, th_bot = cx + 280, top + 80, top + 760
    E.rounded_rect(cr, th_x - 50, th_top, 100, th_bot - th_top, 50); cr.set_source_rgb(0.95, 0.96, 0.98); cr.fill_preserve()
    cr.set_source_rgb(*E.INK); cr.set_line_width(7); cr.stroke()
    E.circle(cr, th_x, th_bot + 30, 80, (0.95, 0.35, 0.25), lw=7)
    room = E.lerp(15, 20, E.clamp(prog))
    hgt = (th_bot - th_top - 60) * (room - 10) / 20
    E.rounded_rect(cr, th_x - 26, th_bot - hgt, 52, hgt + 20, 26); cr.set_source_rgb(0.95, 0.35, 0.25); cr.fill()
    E.outlined_text(cr, f"{room:.0f}°", th_x, th_top - 30, 64, fill=E.WHITE, lw=8)
    # termosifone con calore costante
    radiator(cr, cx - 160, top + 560, t=t, w=440, h=300, heat=1.0)


def candle_curtain(cr, cx, base_y, t=0.0, fire=0.0, gap=0.0):
    """Candele accese su un mobile vicino a una tenda: la tenda prende fuoco; con gap>0 compare la distanza 30 cm."""
    # tenda a destra
    tx = cx + 120 + 120 * gap
    for i in range(5):
        x = tx + i * 60
        cr.move_to(x, base_y - 1000); cr.curve_to(x + 30, base_y - 700, x - 20, base_y - 400, x + 10, base_y - 120)
        cr.line_to(x + 60, base_y - 120); cr.curve_to(x + 30, base_y - 400, x + 80, base_y - 700, x + 60, base_y - 1000); cr.close_path()
        cr.set_source_rgb(0.78, 0.30, 0.34) if i % 2 == 0 else cr.set_source_rgb(0.70, 0.25, 0.30)
        cr.fill_preserve(); cr.set_source_rgb(*E.INK); cr.set_line_width(5); cr.stroke()
    # mobile
    E.rounded_rect(cr, cx - 420, base_y - 360, 560, 360, 18); cr.set_source_rgb(0.55, 0.38, 0.24); cr.fill_preserve()
    cr.set_source_rgb(*E.INK); cr.set_line_width(7); cr.stroke()
    # candele
    for k, (x, h) in enumerate(((cx - 300, 220), (cx - 150, 300), (cx + 20, 180))):
        E.rounded_rect(cr, x - 40, base_y - 360 - h, 80, h, 12); cr.set_source_rgb(0.98, 0.95, 0.88); cr.fill_preserve()
        cr.set_source_rgb(*E.INK); cr.set_line_width(5); cr.stroke()
        fl = 1 + 0.12 * math.sin(t * 8 + k)
        fy = base_y - 360 - h
        cr.move_to(x, fy - 90 * fl); cr.curve_to(x + 30, fy - 40, x + 22, fy, x, fy); cr.curve_to(x - 22, fy, x - 30, fy - 40, x, fy - 90 * fl)
        cr.set_source_rgb(1.0, 0.75, 0.20); cr.fill()
    # fuoco sulla tenda
    if fire > 0.02:
        for i in range(7):
            fl = 0.6 + 0.4 * math.sin(t * 9 + i * 1.3)
            fx = tx + 20 + i * 40; h = (200 + 160 * fl) * fire
            cr.move_to(fx - 30, base_y - 420); cr.curve_to(fx - 35, base_y - 420 - h * 0.6, fx, base_y - 420 - h, fx, base_y - 420 - h)
            cr.curve_to(fx, base_y - 420 - h, fx + 35, base_y - 420 - h * 0.6, fx + 30, base_y - 420); cr.close_path()
            cr.set_source_rgba(1.0, 0.50 + 0.25 * (i % 2), 0.12, 0.92 * fire); cr.fill()
    if gap > 0.05:
        y = base_y - 760
        cr.move_to(cx + 30, y); cr.line_to(tx, y); cr.set_source_rgba(*E.YELLOW, gap); cr.set_line_width(8); cr.stroke()
        E.outlined_text(cr, "30 cm", (cx + 30 + tx) / 2, y - 30, 60, fill=E.YELLOW, lw=8, alpha=gap)


def co_room(cr, cx, base_y, t=0.0, gas=1.0, detector=0.0):
    """Stanza con finestra chiusa e braciere/stufa: nuvola di CO invisibile (resa tratteggiata) che sale; rilevatore che suona."""
    # finestra chiusa
    E.rounded_rect(cr, cx + 160, base_y - 860, 280, 300, 16); cr.set_source_rgb(0.08, 0.10, 0.22); cr.fill_preserve()
    cr.set_source_rgb(*E.INK); cr.set_line_width(8); cr.stroke()
    cr.move_to(cx + 300, base_y - 860); cr.line_to(cx + 300, base_y - 560); cr.stroke()
    E.outlined_text(cr, "CHIUSA", cx + 300, base_y - 500, 44, fill=E.RED, lw=7)
    # braciere
    bx = cx - 160
    cr.move_to(bx - 200, base_y - 260); cr.line_to(bx + 200, base_y - 260); cr.line_to(bx + 140, base_y - 120); cr.line_to(bx - 140, base_y - 120); cr.close_path()
    cr.set_source_rgb(0.35, 0.33, 0.32); cr.fill_preserve(); cr.set_source_rgb(*E.INK); cr.set_line_width(7); cr.stroke()
    for lx in (bx - 110, bx + 110):
        cr.move_to(lx, base_y - 120); cr.line_to(lx + (-30 if lx < bx else 30), base_y); cr.set_line_width(14); cr.stroke()
    for i in range(9):
        E.circle(cr, bx - 150 + i * 38, base_y - 270, 24, (0.95, 0.35 + 0.1 * math.sin(t * 5 + i), 0.15), lw=3)
    # nuvola CO
    rnd = random.Random(11)
    for i in range(int(18 * gas)):
        ph = (t * 0.18 + i / 18) % 1.0
        x = bx + rnd.uniform(-200, 500) + 40 * math.sin(t + i); y = base_y - 320 - 650 * ph
        cr.save(); cr.set_dash([10, 10]); E.circle(cr, x, y, 40 + 30 * rnd.random(), (0.75, 0.78, 0.85), lw=0, alpha=0.0)
        cr.arc(x, y, 40 + 30 * rnd.random(), 0, 2 * math.pi); cr.set_source_rgba(0.80, 0.84, 0.92, 0.55 * gas * (1 - ph)); cr.set_line_width(4); cr.stroke(); cr.restore()
    E.outlined_text(cr, "CO", bx + 120, base_y - 700, 90, fill=(0.80, 0.84, 0.92), lw=8, alpha=0.5 + 0.5 * gas)
    # rilevatore
    if detector > 0.02:
        dx, dy = cx + 300, base_y - 330
        E.rounded_rect(cr, dx - 90, dy - 60, 180, 120, 20); cr.set_source_rgba(0.97, 0.97, 0.97, detector); cr.fill_preserve()
        cr.set_source_rgba(*E.INK, detector); cr.set_line_width(6); cr.stroke()
        blink = 1.0 if int(t * 3) % 2 == 0 else 0.3
        E.circle(cr, dx, dy, 26, (0.95, 0.25, 0.25), lw=4, alpha=detector * blink)
        for r in (110, 150):
            cr.arc(dx, dy, r, -0.6, 0.6); cr.set_source_rgba(0.95, 0.25, 0.25, 0.7 * detector * blink); cr.set_line_width(7); cr.stroke()


def cable_reel(cr, cx, base_y, t=0.0, heat=1.0, unwound=0.0):
    """Avvolgicavo ancora arrotolato con stufetta attaccata: il cavo diventa rosso; poi srotolato e freddo."""
    rx, ry = cx - 200, base_y - 380
    hot = heat * (1 - unwound)
    # tamburo
    E.circle(cr, rx, ry, 230, (0.95, 0.75, 0.15), lw=8)
    for r in range(200, 80, -18):
        cr.arc(rx, ry, r, 0, 2 * math.pi)
        cr.set_source_rgb(E.lerp(0.15, 0.95, hot), E.lerp(0.15, 0.25, hot), E.lerp(0.17, 0.15, hot)); cr.set_line_width(14 if unwound < 0.5 else 4); cr.stroke()
    E.circle(cr, rx, ry, 70, (0.35, 0.37, 0.42), lw=6)
    # prese sul tamburo
    E.outlined_text(cr, f"{1500 if unwound < 0.5 else 3200} W max", rx, ry - 260, 52, fill=E.WHITE, lw=8)
    # stufetta
    sx = cx + 260
    E.rounded_rect(cr, sx - 150, base_y - 520, 300, 420, 30); cr.set_source_rgb(0.92, 0.93, 0.95); cr.fill_preserve()
    cr.set_source_rgb(*E.INK); cr.set_line_width(7); cr.stroke()
    for j in range(5):
        cr.move_to(sx - 100, base_y - 460 + j * 60); cr.line_to(sx + 100, base_y - 460 + j * 60)
        cr.set_source_rgb(0.95, 0.40 + 0.1 * math.sin(t * 4 + j), 0.20); cr.set_line_width(14); cr.stroke()
    E.outlined_text(cr, "2000 W", sx, base_y - 550, 56, fill=(1.0, 0.55, 0.30), lw=8)
    # cavo verso la stufa
    cr.move_to(rx + 220, ry + 40); cr.curve_to(rx + 350, ry + 200, sx - 250, base_y - 60, sx - 150, base_y - 200)
    cr.set_source_rgb(0.15, 0.15, 0.17); cr.set_line_width(10); cr.stroke()
    # fumo/calore
    if hot > 0.3:
        for i in range(6):
            ph = (t * 0.6 + i / 6) % 1.0
            E.circle(cr, rx - 120 + i * 50, ry - 240 - 200 * ph, 20 + 30 * ph, (0.45, 0.45, 0.50), lw=0, alpha=0.6 * (1 - ph) * hot)


def parmesan_rind(cr, cx, base_y, t=0.0, saved=0.0):
    """Spicchio di parmigiano con crosta: la crosta va verso il cestino, poi finisce nella pentola del minestrone."""
    # spicchio
    px, py = cx - 220, base_y - 560
    cr.move_to(px - 230, py + 160); cr.line_to(px + 230, py + 160); cr.line_to(px + 120, py - 160); cr.close_path()
    cr.set_source_rgb(0.99, 0.88, 0.55); cr.fill_preserve(); cr.set_source_rgb(*E.INK); cr.set_line_width(7); cr.stroke()
    rnd = random.Random(2)
    for i in range(14):
        E.circle(cr, px + rnd.uniform(-120, 140), py + rnd.uniform(-40, 130), rnd.uniform(5, 10), (0.96, 0.82, 0.45), lw=0)
    E.outlined_text(cr, "PARMIGIANO", px + 20, py + 240, 44, fill=E.WHITE, lw=7)
    # pentola minestrone a destra
    kx = cx + 250
    E.rounded_rect(cr, kx - 190, base_y - 400, 380, 300, 30); cr.set_source_rgb(*E.STEEL); cr.fill_preserve()
    cr.set_source_rgb(*E.INK); cr.set_line_width(8); cr.stroke()
    cr.save(); cr.scale(1.0, 0.25); E.circle(cr, kx, (base_y - 400) * 4, 180, (0.85, 0.55, 0.25), lw=6); cr.restore()
    for i in range(4):
        ph = (t * 0.6 + i / 4) % 1.0
        E.circle(cr, kx - 90 + i * 60, base_y - 440 - 160 * ph, 16 + 16 * ph, (0.95, 0.95, 0.98), lw=0, alpha=0.6 * (1 - ph))
    # crosta: oscilla verso il basso (cestino) poi vola nella pentola
    k = E.ease(E.clamp(saved))
    sx0, sy0 = px + 0, py + 175
    x = E.lerp(sx0, kx, k); y = E.lerp(sy0 + 40 * math.sin(t * 2) * (1 - k), base_y - 430, k) - 300 * math.sin(math.pi * k)
    cr.save(); cr.translate(x, y); cr.rotate(0.3 * k)
    E.rounded_rect(cr, -240, -22, 480, 44, 18); cr.set_source_rgb(0.85, 0.62, 0.25); cr.fill_preserve()
    cr.set_source_rgb(*E.INK); cr.set_line_width(6); cr.stroke()
    E.outlined_text(cr, "· · PARMIGIANO REGGIANO · ·", 0, 10, 24, fill=(0.55, 0.36, 0.12), lw=0)
    cr.restore()


def hot_plug(cr, cx, base_y, t=0.0, heat=1.0, fixed=0.0):
    """Presa a muro con spina inserita: alone di calore e onde; termometro che sale. fixed>0: spina nuova fredda."""
    px, py = cx, base_y - 620
    E.rounded_rect(cr, px - 230, py - 230, 460, 460, 50); cr.set_source_rgb(0.95, 0.95, 0.96); cr.fill_preserve()
    cr.set_source_rgb(*E.INK); cr.set_line_width(8); cr.stroke()
    h = heat * (1 - fixed)
    # alone
    for r, a in ((260, 0.12), (200, 0.2), (150, 0.3)):
        E.circle(cr, px, py, r + 10 * math.sin(t * 3), (1.0, 0.35, 0.15), lw=0, alpha=a * h)
    # spina
    E.rounded_rect(cr, px - 120, py - 120, 240, 240, 60)
    cr.set_source_rgb(E.lerp(0.20, 0.85, h), E.lerp(0.21, 0.30, h), E.lerp(0.24, 0.18, h)); cr.fill_preserve()
    cr.set_source_rgb(*E.INK); cr.set_line_width(7); cr.stroke()
    cr.move_to(px, py + 120); cr.curve_to(px, py + 300, px - 200, py + 380, px - 260, base_y - 40)
    cr.set_source_rgb(0.15, 0.15, 0.17); cr.set_line_width(22); cr.stroke()
    # onde di calore
    for i in range(3):
        ph = (t * 0.8 + i / 3) % 1.0
        x = px - 60 + i * 60
        cr.move_to(x, py - 140 - 120 * ph); cr.curve_to(x + 20, py - 170 - 120 * ph, x - 20, py - 200 - 120 * ph, x, py - 230 - 120 * ph)
        cr.set_source_rgba(1.0, 0.55, 0.25, 0.9 * (1 - ph) * h); cr.set_line_width(8); cr.stroke()
    # termometro
    tx = cx + 360
    E.rounded_rect(cr, tx - 40, py - 250, 80, 440, 40); cr.set_source_rgb(0.95, 0.96, 0.98); cr.fill_preserve()
    cr.set_source_rgb(*E.INK); cr.set_line_width(6); cr.stroke()
    E.circle(cr, tx, py + 210, 62, (0.95, 0.35, 0.25), lw=6)
    lvl = 0.25 + 0.7 * h
    E.rounded_rect(cr, tx - 20, py + 170 - 380 * lvl, 40, 380 * lvl + 20, 20); cr.set_source_rgb(0.95, 0.35, 0.25); cr.fill()
    if fixed > 0.05:
        E.outlined_text(cr, "OK", px, py - 300, 100, fill=(0.40, 0.85, 0.45), lw=10, alpha=fixed)


def window_condensation(cr, cx, base_y, t=0.0, drops=1.0, opened=0.0):
    """Finestra con condensa che cola, persone che dormono (nuvolette di respiro); poi finestra spalancata."""
    wx, wy, ww, wh = cx - 300, base_y - 1000, 600, 620
    E.rounded_rect(cr, wx - 20, wy - 20, ww + 40, wh + 40, 20); cr.set_source_rgb(0.95, 0.96, 0.98); cr.fill_preserve()
    cr.set_source_rgb(*E.INK); cr.set_line_width(8); cr.stroke()
    ang = 1.2 * E.ease(opened)
    for side in (-1, 1):
        cr.save()
        hx = cx + side * (-ww / 2)
        cr.translate(hx, 0); cr.scale(max(0.15, math.cos(ang)), 1); cr.translate(-hx, 0)
        x0 = cx - ww / 2 if side == -1 else cx
        E.rounded_rect(cr, x0 + 10, wy + 10, ww / 2 - 20, wh - 20, 10)
        cr.set_source_rgb(0.62, 0.78, 0.92); cr.fill_preserve(); cr.set_source_rgb(*E.INK); cr.set_line_width(6); cr.stroke()
        rnd = random.Random(4 + side)
        for i in range(int(26 * drops * (1 - opened))):
            dx = x0 + 30 + rnd.uniform(0, ww / 2 - 60); dy0 = wy + 40 + rnd.uniform(0, wh - 120)
            fall = ((t * 0.15 + rnd.random()) % 1.0) * 80 if i % 4 == 0 else 0
            E.circle(cr, dx, dy0 + fall, rnd.uniform(6, 13), (0.90, 0.96, 1.0), lw=2)
        cr.restore()
    # davanzale con acqua
    E.rounded_rect(cr, wx - 50, wy + wh + 20, ww + 100, 40, 12); cr.set_source_rgb(0.85, 0.86, 0.88); cr.fill_preserve()
    cr.set_source_rgb(*E.INK); cr.set_line_width(6); cr.stroke()
    if drops * (1 - opened) > 0.3:
        cr.save(); cr.scale(1, 0.3); E.circle(cr, cx + 120, (wy + wh + 18) / 0.3, 90, (0.55, 0.78, 0.98), lw=0, alpha=0.8 * (1 - opened)); cr.restore()
    # bottiglioni d'acqua = litri
    for i in range(4):
        bx = cx - 330 + i * 220; by = base_y - 40
        E.rounded_rect(cr, bx - 45, by - 220, 90, 220, 22); cr.set_source_rgba(0.55, 0.78, 0.98, 0.9); cr.fill_preserve()
        cr.set_source_rgb(*E.INK); cr.set_line_width(5); cr.stroke()
        E.rounded_rect(cr, bx - 18, by - 250, 36, 34, 8); cr.set_source_rgb(0.25, 0.45, 0.80); cr.fill()
        E.outlined_text(cr, "3 L", bx, by - 90, 40, fill=E.WHITE, lw=6)


def dishwasher_plastic(cr, cx, base_y, t=0.0, reveal=1.0):
    """Cestello della lavastoviglie aperto: piatti e bicchieri asciutti (fumanti), contenitore di plastica pieno di gocce."""
    top = base_y - 900
    # vano
    E.rounded_rect(cr, cx - 420, top, 840, 620, 30); cr.set_source_rgb(0.78, 0.80, 0.84); cr.fill_preserve()
    cr.set_source_rgb(*E.INK); cr.set_line_width(8); cr.stroke()
    # griglia cestello
    for i in range(9):
        cr.move_to(cx - 380 + i * 95, top + 560); cr.line_to(cx - 380 + i * 95, top + 380)
        cr.set_source_rgb(0.55, 0.58, 0.64); cr.set_line_width(6); cr.stroke()
    # piatti di ceramica
    for i in range(3):
        x = cx - 320 + i * 70
        cr.save(); cr.translate(x, top + 360); cr.scale(0.35, 1)
        E.circle(cr, 0, 0, 170, (0.97, 0.97, 0.97), lw=7); cr.restore()
    # vapore sui piatti (sono caldi)
    for i in range(3):
        ph = (t * 0.6 + i / 3) % 1.0
        E.circle(cr, cx - 320 + i * 70, top + 150 - 120 * ph, 18 + 14 * ph, (1, 1, 1), lw=0, alpha=0.6 * (1 - ph))
    E.outlined_text(cr, "CALDI", cx - 250, top - 30, 48, fill=(1.0, 0.55, 0.30), lw=7)
    # contenitore di plastica
    ccx = cx + 200
    E.rounded_rect(cr, ccx - 170, top + 300, 340, 240, 30); cr.set_source_rgba(0.80, 0.90, 1.0, 0.85); cr.fill_preserve()
    cr.set_source_rgb(*E.INK); cr.set_line_width(7); cr.stroke()
    rnd = random.Random(9)
    for i in range(int(22 * reveal)):
        E.circle(cr, ccx + rnd.uniform(-140, 140), top + 330 + rnd.uniform(0, 190), rnd.uniform(9, 18), (0.55, 0.78, 0.98), lw=3)
    E.outlined_text(cr, "FREDDA", ccx, top + 270, 48, fill=(0.40, 0.75, 1.0), lw=7, alpha=reveal)


def pen_cap(cr, cx, base_y, t=0.0, zoom=0.0, air=0.0):
    """Penna con tappo; leggero zoom sul buco in cima; frecce d'aria che escono dal buco."""
    s = 1.0 + 0.3 * E.ease(zoom)
    top_y = base_y - 930
    cr.save(); cr.translate(cx, top_y + 300 * s); cr.scale(s, s)
    E.rounded_rect(cr, -40, -60, 80, 330, 30); cr.set_source_rgba(0.90, 0.94, 0.98, 0.9); cr.fill_preserve()
    cr.set_source_rgb(*E.INK); cr.set_line_width(5); cr.stroke()
    cr.move_to(0, -40); cr.line_to(0, 250); cr.set_source_rgb(0.20, 0.35, 0.80); cr.set_line_width(10); cr.stroke()
    E.rounded_rect(cr, -48, -300, 96, 260, 40); cr.set_source_rgb(0.20, 0.35, 0.80); cr.fill_preserve()
    cr.set_source_rgb(*E.INK); cr.set_line_width(6); cr.stroke()
    cr.move_to(40, -270); cr.line_to(75, -270); cr.line_to(75, -90); cr.set_line_width(12); cr.set_source_rgb(0.20, 0.35, 0.80); cr.stroke()
    E.circle(cr, 0, -285, 14, (0.06, 0.07, 0.10), lw=0)
    cr.restore()
    hole_y = top_y + 15 * s
    E.circle(cr, cx, hole_y, 70 + 8 * math.sin(t * 4), E.YELLOW, lw=0, alpha=0.25 * E.ease(zoom))
    if air > 0.02:
        for i in range(3):
            ph = (t * 1.2 + i / 3) % 1.0
            for side in (-1, 1):
                x0 = cx + side * 40; x1 = cx + side * (120 + 120 * ph); y1 = hole_y - 20 - 40 * ph
                cr.move_to(x0, hole_y); cr.line_to(x1, y1)
                cr.set_source_rgba(0.55, 0.85, 1.0, air * (1 - ph)); cr.set_line_width(9); cr.stroke()
        E.outlined_text(cr, "8 L/min", cx + 260, hole_y + 140, 60, fill=(0.55, 0.85, 1.0), lw=8, alpha=air)


def _rad_body(cr, cx, top, w, h, color_fn):
    n = 8
    ew = w / n
    for i in range(n):
        x = cx - w / 2 + i * ew
        steps = 24
        for k in range(steps):
            y0 = top + k * h / steps
            cr.rectangle(x + 6, y0, ew - 12, h / steps + 1)
            cr.set_source_rgb(*color_fn(k / (steps - 1)))
            cr.fill()
        E.rounded_rect(cr, x + 4, top, ew - 8, h, 22)
        cr.set_source_rgb(*E.INK); cr.set_line_width(5); cr.stroke()
    for y in (top + 40, top + h - 40):
        cr.move_to(cx - w / 2 - 20, y); cr.line_to(cx + w / 2 + 20, y)
    cr.set_source_rgb(*E.INK); cr.set_line_width(4); cr.stroke()


def radiator_sludge(cr, cx, base_y, t=0.0, mode=0.0, bleed=0.0):
    """Termosifone caldo sopra e freddo sotto: fanghi sul fondo. mode 0→1 mostra il confronto con l'aria (freddo sopra)."""
    top = base_y - 900; w, h = 640, 520
    HOT = (0.95, 0.40, 0.25); COLD = (0.35, 0.60, 0.95)
    def col(f):
        k = E.clamp((f - 0.45) / 0.35)
        return tuple(E.lerp(a, b, k) for a, b in zip(HOT, COLD))
    _rad_body(cr, cx, top, w, h, col)
    # fanghi sul fondo
    rnd = random.Random(3)
    for i in range(70):
        x = cx - w / 2 + 20 + rnd.uniform(0, w - 40); y = top + h - 30 - rnd.uniform(0, 110) * (rnd.random() ** 2)
        E.circle(cr, x, y + 3 * math.sin(t * 2 + i), rnd.uniform(6, 13), (0.22, 0.18, 0.16), lw=0)
    E.outlined_text(cr, "FANGHI", cx, top + h + 70, 64, fill=(0.55, 0.40, 0.30), lw=8)
    # valvola di sfiato in alto a destra: bollicine d'aria che escono, ma il fondo resta freddo
    vx, vy = cx + w / 2 + 30, top + 30
    E.circle(cr, vx, vy, 22, E.STEEL, lw=5)
    if bleed > 0.02:
        for i in range(4):
            ph = (t * 1.0 + i / 4) % 1.0
            E.circle(cr, vx + 30 + 40 * ph, vy - 60 * ph, 10 + 8 * ph, (0.85, 0.92, 1.0), lw=3, alpha=bleed * (1 - ph))
        E.outlined_text(cr, "SFIATI: INUTILE", cx, top - 60, 54, fill=E.RED, lw=8, alpha=bleed)
    # onde di calore solo dalla parte alta
    for i in range(3):
        ph = (t * 0.7 + i / 3) % 1.0
        x = cx - 160 + i * 160
        cr.move_to(x, top - 20 - 80 * ph); cr.curve_to(x + 20, top - 50 - 80 * ph, x - 20, top - 80 - 80 * ph, x, top - 110 - 80 * ph)
        cr.set_source_rgba(1.0, 0.55, 0.25, 0.7 * (1 - ph) * (1 - bleed)); cr.set_line_width(8); cr.stroke()


def sink_trap(cr, cx, base_y, t=0.0, dry=0.0, refill=0.0):
    """Lavandino con sifone a U: l'acqua nella curva blocca la puzza; se evapora, il gas di fogna sale."""
    top = base_y - 1000
    # lavabo
    cr.move_to(cx - 330, top + 120); cr.line_to(cx + 330, top + 120); cr.curve_to(cx + 300, top + 330, cx - 300, top + 330, cx - 330, top + 120)
    cr.set_source_rgb(0.97, 0.97, 0.98); cr.fill_preserve(); cr.set_source_rgb(*E.INK); cr.set_line_width(8); cr.stroke()
    # tubo verticale
    px = cx
    cr.move_to(px, top + 300); cr.line_to(px, top + 500)
    cr.set_source_rgb(0.80, 0.82, 0.86); cr.set_line_width(70); cr.stroke()
    # curva a U
    uy = top + 560
    cr.arc_negative(px + 110, top + 500, 110, math.pi, 0)
    cr.new_path()
    cr.move_to(px, top + 500); cr.arc_negative(px + 110, top + 500, 110, math.pi, 0)
    cr.set_line_width(70); cr.stroke()
    cr.move_to(px + 220, top + 500); cr.line_to(px + 220, top + 420); cr.line_to(px + 420, top + 420)
    cr.set_line_width(70); cr.stroke()
    # contorno
    cr.move_to(px, top + 300); cr.line_to(px, top + 500); cr.arc_negative(px + 110, top + 500, 110, math.pi, 0)
    cr.line_to(px + 220, top + 420); cr.line_to(px + 420, top + 420)
    cr.set_source_rgba(*E.INK, 0.25); cr.set_line_width(6); cr.stroke()
    # acqua nella curva
    lvl = E.clamp(1 - dry + refill)
    if lvl > 0.02:
        cr.save()
        cr.move_to(px, top + 500); cr.arc_negative(px + 110, top + 500, 110, math.pi, 0)
        cr.set_line_width(62); cr.set_source_rgba(0.35, 0.65, 0.98, 0.9)
        cr.set_dash([]); cr.stroke(); cr.restore()
        # pelo dell'acqua (ridotto con lvl)
    E.outlined_text(cr, "5 cm d'acqua", px + 110, uy + 150, 50, fill=(0.35, 0.65, 0.98), lw=7, alpha=lvl)
    # gas di fogna dal tubo di uscita
    open_ = 1 - lvl
    for i in range(6):
        ph = (t * 0.5 + i / 6) % 1.0
        if open_ < 0.3:
            # bloccato contro l'acqua
            x = px + 420 - 180 * ph; y = top + 420
            if x < px + 230: continue
            E.circle(cr, x, y + 10 * math.sin(i + t), 18, (0.55, 0.65, 0.30), lw=0, alpha=0.7 * (1 - ph))
        else:
            # passa e sale nel lavandino
            if ph < 0.5:
                x = px + 420 - 400 * (ph / 0.5); y = top + 420 + 120 * math.sin(math.pi * ph / 0.5)
            else:
                x = px + 40 * math.sin(t + i); y = top + 500 - 500 * ((ph - 0.5) / 0.5)
            E.circle(cr, x, y, 22 + 10 * ph, (0.55, 0.65, 0.30), lw=0, alpha=0.75 * open_)
    if open_ > 0.3:
        E.outlined_text(cr, "PUZZA", cx - 200, top + 60, 64, fill=(0.65, 0.75, 0.30), lw=8, alpha=open_)


def heater_cost(cr, cx, base_y, t=0.0, run=0.0, gas=0.0):
    """Stufetta elettrica accesa con contatore in euro che sale; confronto con fiamma del gas."""
    top = base_y - 900
    sx = cx - 180
    E.rounded_rect(cr, sx - 160, top + 120, 320, 460, 34); cr.set_source_rgb(0.92, 0.93, 0.95); cr.fill_preserve()
    cr.set_source_rgb(*E.INK); cr.set_line_width(7); cr.stroke()
    for j in range(6):
        cr.move_to(sx - 110, top + 190 + j * 65); cr.line_to(sx + 110, top + 190 + j * 65)
        cr.set_source_rgb(0.95, 0.40 + 0.1 * math.sin(t * 4 + j), 0.20); cr.set_line_width(14); cr.stroke()
    E.outlined_text(cr, "2.000 W", sx, top + 650, 54, fill=(1.0, 0.55, 0.30), lw=8)
    # contatore euro
    euro = 5.0 * E.clamp(run)
    E.rounded_rect(cr, cx + 70, top + 160, 300, 150, 24); cr.set_source_rgb(0.10, 0.11, 0.14); cr.fill_preserve()
    cr.set_source_rgb(*E.INK); cr.set_line_width(6); cr.stroke()
    E.outlined_text(cr, f"€ {euro:.2f}".replace(".", ","), cx + 220, top + 260, 78, fill=E.YELLOW, lw=0)
    hrs = 8 * E.clamp(run)
    E.outlined_text(cr, f"{hrs:.0f} ore", cx + 220, top + 360, 50, fill=E.WHITE, lw=7)
    # monete
    for k in range(int(10 * E.clamp(run))):
        E.circle(cr, cx + 140 + (k % 5) * 50, top + 560 - (k // 5) * 30, 26, (0.95, 0.78, 0.25), lw=4)
    # confronto gas
    if gas > 0.02:
        gx = cx + 220; gy = top + 760
        for i in range(5):
            fl = 1 + 0.15 * math.sin(t * 8 + i)
            x = gx - 80 + i * 40
            cr.move_to(x - 16, gy); cr.curve_to(x - 18, gy - 40 * fl, x, gy - 70 * fl, x, gy - 70 * fl)
            cr.curve_to(x, gy - 70 * fl, x + 18, gy - 40 * fl, x + 16, gy); cr.close_path()
            cr.set_source_rgba(0.35, 0.60, 1.0, gas); cr.fill()
        E.outlined_text(cr, "GAS: MENO DELLA METÀ", gx - 40, gy + 70, 46, fill=(0.55, 0.80, 1.0), lw=7, alpha=gas)


def radiator_dust(cr, cx, base_y, t=0.0, smell=0.0, clean=0.0):
    """Termosifone con polvere sulle lamelle che si abbrustolisce (fumo grigio, odore); poi phon e panno: pulito."""
    top = base_y - 880; w, h = 640, 480
    _rad_body(cr, cx, top, w, h, lambda f: (0.95, 0.95, 0.93))
    dust = 1 - clean
    rnd = random.Random(8)
    for i in range(int(90 * dust)):
        x = cx - w / 2 + 20 + rnd.uniform(0, w - 40); y = top + rnd.uniform(10, h - 10)
        E.circle(cr, x, y, rnd.uniform(5, 12), (0.55, 0.52, 0.48), lw=0, alpha=0.85)
    # coperta di polvere sopra
    if dust > 0.05:
        cr.rectangle(cx - w / 2, top - 18, w, 22); cr.set_source_rgba(0.55, 0.52, 0.48, 0.9 * dust); cr.fill()
    # fumo/odore
    for i in range(5):
        ph = (t * 0.5 + i / 5) % 1.0
        x = cx - 200 + i * 100 + 30 * math.sin(t + i)
        E.circle(cr, x, top - 40 - 260 * ph, 24 + 30 * ph, (0.55, 0.55, 0.58), lw=0, alpha=0.6 * smell * dust * (1 - ph))
    if smell * dust > 0.2:
        E.outlined_text(cr, "ODORE DI BRUCIATO", cx, top + h + 80, 54, fill=(0.85, 0.85, 0.88), lw=8, alpha=smell * dust)
    if clean > 0.05:
        # phon
        hx, hy = cx + 200, top - 160
        cr.save(); cr.translate(hx, hy); cr.rotate(0.6)
        E.rounded_rect(cr, -110, -45, 220, 90, 40); cr.set_source_rgb(0.30, 0.55, 0.95); cr.fill_preserve()
        cr.set_source_rgb(*E.INK); cr.set_line_width(6); cr.stroke()
        E.rounded_rect(cr, -40, 30, 60, 130, 20); cr.set_source_rgb(0.30, 0.55, 0.95); cr.fill()
        cr.restore()
        E.outlined_text(cr, "PULITO", cx, top + h + 80, 70, fill=(0.40, 0.85, 0.45), lw=9, alpha=clean)


def boiler_pressure(cr, cx, base_y, t=0.0, low=1.0, refill=0.0):
    """Caldaia murale in blocco con manometro: ago sotto 1 bar, termosifone freddo; con refill l'ago sale a 1,3 e il termosifone si scalda."""
    top = base_y - 1000
    bx = cx - 150
    # caldaia
    E.rounded_rect(cr, bx - 200, top, 400, 560, 40); cr.set_source_rgb(0.96, 0.96, 0.97); cr.fill_preserve()
    cr.set_source_rgb(*E.INK); cr.set_line_width(8); cr.stroke()
    # display: blocco rosso lampeggiante, poi OK verde
    E.rounded_rect(cr, bx - 120, top + 50, 240, 100, 18); cr.set_source_rgb(0.10, 0.11, 0.14); cr.fill()
    if refill < 0.5:
        if (t * 2.0) % 1.0 < 0.65:
            E.outlined_text(cr, "BLOCCO", bx, top + 120, 50, fill=E.RED, lw=0)
    else:
        E.outlined_text(cr, "OK", bx, top + 122, 60, fill=GREEN_OK, lw=0)
    # manometro grande
    gx, gy, r = bx, top + 330, 140
    E.circle(cr, gx, gy, r, (1, 1, 1), lw=8)
    # zona verde 1-1,5 bar su scala 0-4 (arco da 225° a -45°)
    def ang(bar):
        return math.radians(135 + 270 * bar / 4.0)
    cr.arc(gx, gy, r - 26, ang(1.0), ang(1.5)); cr.set_source_rgb(*GREEN_OK); cr.set_line_width(22); cr.stroke()
    cr.arc(gx, gy, r - 26, ang(0.0), ang(0.8)); cr.set_source_rgba(*E.RED, 0.85); cr.set_line_width(22); cr.stroke()
    for b in range(5):
        a = ang(b)
        cr.move_to(gx + (r - 50) * math.cos(a), gy + (r - 50) * math.sin(a)); cr.line_to(gx + (r - 8) * math.cos(a), gy + (r - 8) * math.sin(a))
        cr.set_source_rgb(*E.INK); cr.set_line_width(6); cr.stroke()
        E.outlined_text(cr, str(b), gx + (r - 72) * math.cos(a), gy + (r - 72) * math.sin(a) + 14, 36, fill=E.INK, lw=0)
    bar = E.lerp(1.6, 0.6, low) + E.lerp(0.0, 0.7, refill) + 0.03 * math.sin(t * 9)
    a = ang(bar)
    cr.move_to(gx, gy); cr.line_to(gx + (r - 30) * math.cos(a), gy + (r - 30) * math.sin(a))
    cr.set_source_rgb(*E.RED); cr.set_line_width(10); cr.stroke()
    E.circle(cr, gx, gy, 16, E.INK, lw=0)
    E.outlined_text(cr, "bar", gx, gy + 80, 34, fill=E.INK, lw=0)
    # tubi e rubinetto di carico sotto
    for dx in (-110, 0, 110):
        cr.move_to(bx + dx, top + 560); cr.line_to(bx + dx, top + 700)
        cr.set_source_rgb(*E.STEEL); cr.set_line_width(26); cr.stroke()
    kx, ky = bx, top + 660
    cr.save(); cr.translate(kx, ky); cr.rotate(-1.2 * refill)
    E.rounded_rect(cr, -70, -16, 140, 32, 14); cr.set_source_rgb(0.20, 0.45, 0.90); cr.fill_preserve()
    cr.set_source_rgb(*E.INK); cr.set_line_width(5); cr.stroke(); cr.restore()
    if refill > 0.05:
        for i in range(4):
            ph = (t * 1.5 + i / 4) % 1.0
            E.circle(cr, bx + 20 * math.sin(i), top + 560 - 200 * ph, 12, (0.40, 0.70, 1.0), lw=0, alpha=refill * (1 - ph))
    # termosifone a destra: freddo, poi caldo
    HOT = (0.95, 0.40, 0.25); COLD = (0.35, 0.60, 0.95)
    _rad_body(cr, cx + 290, top + 350, 300, 380, lambda f: tuple(E.lerp(c, h, refill) for c, h in zip(COLD, HOT)))
    if refill < 0.5:
        E.outlined_text(cr, "FREDDO", cx + 290, top + 800, 54, fill=(0.40, 0.70, 1.0), lw=7, alpha=1 - 2 * refill)
    else:
        for i in range(3):
            ph = (t * 0.7 + i / 3) % 1.0
            x = cx + 200 + i * 90
            cr.move_to(x, top + 330 - 70 * ph); cr.curve_to(x + 18, top + 300 - 70 * ph, x - 18, top + 270 - 70 * ph, x, top + 240 - 70 * ph)
            cr.set_source_rgba(1.0, 0.55, 0.25, 0.8 * (1 - ph)); cr.set_line_width(8); cr.stroke()


def overflow_plunger(cr, cx, base_y, t=0.0, push=1.0, cloth=0.0):
    """Lavandino intasato in sezione: ventosa che spinge, l'aria scappa dal troppopieno; con il panno bagnato la spinta arriva allo scarico."""
    top = base_y - 1000
    # vasca in sezione
    cr.move_to(cx - 360, top + 150); cr.line_to(cx - 330, top + 520); cr.curve_to(cx - 300, top + 600, cx + 300, top + 600, cx + 330, top + 520)
    cr.line_to(cx + 360, top + 150)
    cr.set_source_rgb(0.97, 0.97, 0.98); cr.set_line_width(40); cr.stroke_preserve()
    cr.set_source_rgb(*E.INK); cr.set_line_width(6); cr.stroke()
    # acqua stagnante (scende quando il panno chiude il buco e la spinta funziona)
    drain = E.clamp((cloth - 0.5) / 0.5) * (0.5 + 0.5 * math.sin(t * 2.0) ** 2)
    wl = top + 330 + 180 * drain
    cr.move_to(cx - 330, wl); cr.line_to(cx + 330, wl); cr.line_to(cx + 315, top + 540); cr.curve_to(cx + 280, top + 585, cx - 280, top + 585, cx - 315, top + 540); cr.close_path()
    cr.set_source_rgba(0.45, 0.60, 0.55, 0.85); cr.fill()
    # canale del troppopieno: dal buco in alto a destra giù fino al tubo di scarico
    hx, hy = cx + 340, top + 220
    cr.move_to(hx + 30, hy); cr.line_to(hx + 80, hy); cr.line_to(hx + 80, top + 700); cr.line_to(cx + 40, top + 700)
    cr.set_source_rgb(*E.STEEL); cr.set_line_width(36); cr.stroke()
    # scarico centrale con tappo di sporco
    cr.move_to(cx, top + 590); cr.line_to(cx, top + 860)
    cr.set_source_rgb(*E.STEEL); cr.set_line_width(70); cr.stroke()
    E.rounded_rect(cr, cx - 34, top + 760, 68, 70, 16); cr.set_source_rgb(0.35, 0.28, 0.22); cr.fill()
    E.outlined_text(cr, "INTASATO", cx - 230, top + 820, 46, fill=(0.65, 0.50, 0.38), lw=6)
    # buco del troppopieno, coperto dal panno
    E.circle(cr, hx, hy, 26, (0.15, 0.15, 0.18), lw=5)
    if cloth > 0.02:
        cr.save(); cr.translate(hx - 10, hy); cr.scale(cloth, cloth)
        E.rounded_rect(cr, -60, -55, 100, 110, 22); cr.set_source_rgb(0.95, 0.80, 0.30); cr.fill_preserve()
        cr.set_source_rgb(*E.INK); cr.set_line_width(5); cr.stroke(); cr.restore()
        E.outlined_text(cr, "PANNO BAGNATO", hx - 150, hy - 80, 40, fill=E.YELLOW, lw=6, alpha=cloth)
    # ventosa che spinge su e giù
    bob = 30 * math.sin(t * 7.0) * push
    py = top + 470 + bob
    cr.move_to(cx, py - 520); cr.line_to(cx, py - 60)
    cr.set_source_rgb(0.75, 0.55, 0.32); cr.set_line_width(30); cr.stroke()
    cr.move_to(cx - 130, py + 20); cr.curve_to(cx - 120, py - 90, cx + 120, py - 90, cx + 130, py + 20); cr.close_path()
    cr.set_source_rgb(*E.RED); cr.fill_preserve(); cr.set_source_rgb(*E.INK); cr.set_line_width(6); cr.stroke()
    # spinta: frecce d'aria verso il troppopieno (prima) o verso lo scarico (dopo)
    leak = 1 - cloth
    for i in range(5):
        ph = (t * 1.3 + i / 5) % 1.0
        if leak > 0.05:
            # dentro il tubo, su per il canale e fuori dal buco
            if ph < 0.5:
                x = cx + (hx + 80 - cx) * (ph / 0.5); y = top + 700
            else:
                x = hx + 80 - 80 * max(0.0, (ph - 0.9) / 0.1); y = top + 700 - (top + 700 - hy) * min(1.0, (ph - 0.5) / 0.4)
            E.circle(cr, x, y, 14, (0.85, 0.92, 1.0), lw=3, alpha=leak * 0.9)
        if cloth > 0.5:
            E.circle(cr, cx, top + 620 + 140 * ph, 14, (0.85, 0.92, 1.0), lw=3, alpha=(cloth - 0.5) * 2 * (1 - ph))
    if leak > 0.3:
        for i in range(3):
            ph = (t * 1.5 + i / 3) % 1.0
            E.outlined_text(cr, "ARIA", hx - 40 - 120 * ph, hy - 40 - 40 * ph, 40, fill=(0.70, 0.85, 1.0), lw=6, alpha=leak * (1 - ph))


def valve_knob(cr, cx, base_y, t=0.0, setting=5.0, room=0.0):
    """Termosifone con valvola termostatica grande: manopola 0-5 con lancetta; termometro della stanza a fianco.
    setting = numero indicato; room 0→1 = la stanza sale da 15 °C alla temperatura del numero."""
    top = base_y - 1000
    HOT = (0.95, 0.40, 0.25)
    _rad_body(cr, cx - 120, top + 380, 460, 420, lambda f: HOT)
    for i in range(3):
        ph = (t * 0.7 + i / 3) % 1.0
        x = cx - 260 + i * 140
        cr.move_to(x, top + 360 - 80 * ph); cr.curve_to(x + 20, top + 330 - 80 * ph, x - 20, top + 300 - 80 * ph, x, top + 270 - 80 * ph)
        cr.set_source_rgba(1.0, 0.55, 0.25, 0.8 * (1 - ph)); cr.set_line_width(8); cr.stroke()
    # tubo e valvola a destra
    vx, vy, r = cx + 250, top + 520, 120
    cr.move_to(cx + 110, top + 760); cr.line_to(vx, top + 760); cr.line_to(vx, vy + r)
    cr.set_source_rgb(*E.STEEL); cr.set_line_width(30); cr.stroke()
    E.circle(cr, vx, vy, r, (0.97, 0.97, 0.98), lw=8)
    for n in range(6):
        a = math.radians(-210 + 48 * n)
        E.outlined_text(cr, str(n), vx + (r - 38) * math.cos(a), vy + (r - 38) * math.sin(a) + 14, 40 if n != 5 else 48,
                        fill=E.RED if n == 5 else E.INK, lw=0)
    a = math.radians(-210 + 48 * setting)
    cr.move_to(vx, vy); cr.line_to(vx + (r - 70) * math.cos(a), vy + (r - 70) * math.sin(a))
    cr.set_source_rgb(*E.RED); cr.set_line_width(12); cr.stroke()
    E.circle(cr, vx, vy, 14, E.INK, lw=0)
    # termometro della stanza in alto a destra
    target = 8.0 + 4.0 * setting
    temp = 15.0 + (target - 15.0) * room
    tx, ty = cx + 320, top + 40
    E.rounded_rect(cr, tx - 110, ty, 220, 120, 24); cr.set_source_rgb(0.12, 0.13, 0.16); cr.fill()
    col = (0.40, 0.75, 1.0) if temp < 18 else ((0.40, 0.85, 0.45) if temp <= 21 else (1.0, 0.55, 0.30))
    E.outlined_text(cr, f"{temp:.0f} °C", tx, ty + 84, 60, fill=col, lw=0)
    E.outlined_text(cr, "STANZA", tx, ty + 160, 36, fill=E.WHITE, lw=6)


def fridge_paper(cr, cx, base_y, t=0.0, pull=0.0, worn=1.0):
    """Frigorifero visto di lato con lo sportello socchiuso su un foglio di carta: con guarnizione usurata il foglio scivola via e il freddo esce."""
    top = base_y - 1050
    fx = cx - 60
    # corpo
    E.rounded_rect(cr, fx - 260, top, 400, 900, 40); cr.set_source_rgb(0.92, 0.94, 0.97); cr.fill_preserve()
    cr.set_source_rgb(*E.INK); cr.set_line_width(8); cr.stroke()
    # sportello (di profilo, a destra) con guarnizione
    E.rounded_rect(cr, fx + 150, top - 10, 70, 920, 20); cr.set_source_rgb(0.98, 0.98, 1.0); cr.fill_preserve()
    cr.set_source_rgb(*E.INK); cr.set_line_width(7); cr.stroke()
    gap = 6 + 18 * worn
    for y0 in (top + 30, top + 860):
        E.rounded_rect(cr, fx + 140 - gap * 0.3, y0, 16, 30, 6); cr.set_source_rgb(0.30, 0.32, 0.36); cr.fill()
    cr.move_to(fx + 146, top + 30); cr.line_to(fx + 146, top + 890)
    cr.set_source_rgb(0.30, 0.32, 0.36); cr.set_line_width(10); cr.set_dash([28, 10] if worn > 0.5 else []); cr.stroke(); cr.set_dash([])
    # foglio che esce e viene tirato a destra
    py = top + 420
    px = fx + 120 + 380 * pull
    cr.save(); cr.translate(px, py); cr.rotate(-0.08 * pull)
    E.rounded_rect(cr, 0, -90, 260, 180, 8); cr.set_source_rgb(1, 1, 1); cr.fill_preserve()
    cr.set_source_rgb(*E.INK); cr.set_line_width(5); cr.stroke()
    for k in range(4):
        cr.move_to(30, -50 + k * 32); cr.line_to(220, -50 + k * 32)
        cr.set_source_rgba(0.55, 0.65, 0.85, 0.7); cr.set_line_width(4); cr.stroke()
    cr.restore()
    # mano stilizzata che tira
    hx = px + 280
    E.rounded_rect(cr, hx - 20, py - 70, 140, 140, 60); cr.set_source_rgb(0.98, 0.80, 0.65); cr.fill_preserve()
    cr.set_source_rgb(*E.INK); cr.set_line_width(6); cr.stroke()
    # freddo che esce dalla fessura
    if worn > 0.3:
        for i in range(6):
            ph = (t * 0.9 + i / 6) % 1.0
            y = top + 120 + i * 130
            E.circle(cr, fx + 230 + 160 * ph, y + 20 * math.sin(t * 2 + i), 16 + 10 * ph, (0.75, 0.88, 1.0), lw=0, alpha=0.8 * (1 - ph) * worn)
    # motore/compressore in basso che vibra
    shake = 4 * math.sin(t * 40) * worn
    E.rounded_rect(cr, fx - 200 + shake, top + 760, 140, 100, 16); cr.set_source_rgb(0.40, 0.42, 0.48); cr.fill()


# ------------------------------------------------------------------ microscopio (linea "un millimetro sotto")
def onion_cells(cr, cx, cy, r, t=0.0, cut=0.0, cold=0.0):
    """Cellule di cipolla viste al microscopio: vacuoli con enzimi (verdi) separati dalle molecole di zolfo (gialle).
    cut 0→1: la lama rompe le pareti, enzimi e zolfo si incontrano e nasce il gas (nuvolette viola che salgono).
    cold 0→1: tutto rallenta e il gas è meno."""
    rnd = random.Random(21)
    cw, ch = 230, 170
    speed = E.lerp(1.0, 0.25, cold)
    # pareti cellulari
    for row in range(-3, 4):
        for col in range(-3, 4):
            x0 = cx + col * cw + (cw / 2 if row % 2 else 0) - cw / 2
            y0 = cy + row * ch - ch / 2
            broken = cut > 0.05 and abs((x0 + cw / 2) - cx) < cw * (0.6 + 1.6 * cut)
            E.rounded_rect(cr, x0 + 6, y0 + 6, cw - 12, ch - 12, 26)
            cr.set_source_rgb(0.96, 0.92, 0.98); cr.fill_preserve()
            cr.set_source_rgba(0.55, 0.35, 0.65, 0.35 if broken else 1.0)
            cr.set_line_width(8); cr.set_dash([22, 18] if broken else []); cr.stroke(); cr.set_dash([])
            mx, my = x0 + cw / 2, y0 + ch / 2
            k = E.clamp(cut * 1.6) if broken else 0.0
            # vacuolo con enzimi
            vx = mx - 45 + 35 * k; vy = my
            if k < 0.9:
                E.circle(cr, vx, vy, 34, (0.85, 0.95, 0.85), stroke=(0.25, 0.55, 0.30), lw=4, alpha=1 - k)
            for j in range(3):
                a = t * 2 * speed + j * 2.1
                E.circle(cr, vx + 14 * math.cos(a) * (1 + k), vy + 14 * math.sin(a), 9, (0.30, 0.75, 0.40), lw=3)
            # molecole di zolfo
            for j in range(3):
                a = -t * 1.6 * speed + j * 2.1 + mx
                sx = mx + 50 - 40 * k + 18 * math.cos(a); sy = my + 18 * math.sin(a)
                E.circle(cr, sx, sy, 10, E.YELLOW, lw=3)
    # lama
    if 0.0 < cut < 1.0 or cut >= 1.0:
        bx = cx + 30 * math.sin(t * 3)
        by = cy - r - 120 + (r * 2 + 240) * E.clamp(cut * 1.3)
        cr.move_to(bx - 26, by - 300); cr.line_to(bx + 26, by - 300); cr.line_to(bx + 4, by); cr.close_path()
        cr.set_source_rgb(*E.STEEL); cr.fill_preserve(); cr.set_source_rgb(*E.INK); cr.set_line_width(5); cr.stroke()
    # gas lacrimogeno che sale
    gas = E.clamp((cut - 0.3) / 0.5) * E.lerp(1.0, 0.3, cold)
    if gas > 0.02:
        n = int(22 * gas)
        for i in range(n):
            ph = (t * 0.35 * speed + i / max(n, 1)) % 1.0
            x = cx + rnd.uniform(-r * 0.7, r * 0.7) + 25 * math.sin(t + i)
            y = cy + r * 0.5 - (r * 1.6) * ph
            E.circle(cr, x, y, 16 + 14 * ph, (0.70, 0.45, 0.95), lw=0, alpha=0.75 * gas * (1 - ph))
    if cold > 0.05:
        for i in range(10):
            ph = (t * 0.2 + i / 10) % 1.0
            E.outlined_text(cr, "❄", cx - r + 60 + (i * 97) % int(2 * r - 120), cy - r + 80 + (2 * r - 160) * ph, 38,
                            fill=(0.80, 0.92, 1.0), lw=0, alpha=0.8 * cold)


def starch_chains(cr, cx, cy, r, t=0.0, swell=1.0, cold=0.0):
    """Amido nel pane: catene (perline) aperte e gonfie d'acqua (gocce blu) quando è fresco;
    col freddo le catene si richiudono in fasci paralleli (cristallo) e l'acqua esce."""
    rnd = random.Random(33)
    n = 9
    water = []
    for i in range(n):
        base_y = cy - r + 120 + i * (2 * r - 240) / (n - 1)
        for j in range(11):
            u = j / 10.0
            # forma aperta: onde ampie e sfasate; forma chiusa: righe dritte e strette al centro
            open_x = cx - r + 80 + u * (2 * r - 160)
            open_y = base_y + 55 * math.sin(u * 6.0 + i * 1.7 + 0.6 * math.sin(t * 1.5 + i)) * swell
            tight_y = cy - 150 + i * 38 + 3 * math.sin(t * 4 + j)
            x = open_x
            y = E.lerp(open_y, tight_y, cold)
            if j:
                cr.move_to(px, py); cr.line_to(x, y)
                cr.set_source_rgb(0.85, 0.68, 0.35); cr.set_line_width(8); cr.stroke()
            px, py = x, y
            E.circle(cr, x, y, 14, (0.98, 0.88, 0.60), stroke=(0.55, 0.40, 0.18), lw=4)
            if j % 3 == 1:
                water.append((x + rnd.uniform(-30, 30), y + rnd.uniform(25, 45)))
    # acqua: dentro tra le catene quando fresco, espulsa verso il bordo col freddo
    for k, (wx, wy) in enumerate(water):
        ang = math.atan2(wy - cy, wx - cx)
        ox = cx + (r - 60) * math.cos(ang); oy = cy + (r - 60) * math.sin(ang)
        x = E.lerp(wx, ox, cold) + 4 * math.sin(t * 3 + k); y = E.lerp(wy, oy, cold)
        cr.move_to(x, y - 16); cr.curve_to(x + 12, y, x + 10, y + 12, x, y + 12); cr.curve_to(x - 10, y + 12, x - 12, y, x, y - 16)
        cr.set_source_rgb(0.40, 0.70, 1.0); cr.fill()
    if cold > 0.05:
        E.outlined_text(cr, "CRISTALLO", cx, cy + 260, 70, fill=(0.80, 0.92, 1.0), lw=9, alpha=cold)


def snowflake_grow(cr, cx, cy, r, t=0.0, order=0.0, grow=0.0):
    """Molecole d'acqua: da sparse e in movimento (order=0) a reticolo esagonale (order=1);
    grow 0→1 fa crescere sei bracci di fiocco dal centro."""
    rnd = random.Random(7)
    # reticolo a nido d'ape
    d = 80
    pts = []
    for i in range(-7, 8):
        for j in range(-7, 8):
            x = cx + d * (i + 0.5 * j)
            y = cy + d * (math.sqrt(3) / 2) * j
            if math.hypot(x - cx, y - cy) < r - 40:
                pts.append((x, y))
    # legami del reticolo
    if order > 0.3:
        for (x1, y1) in pts:
            for (x2, y2) in pts:
                if x1 < x2 or (x1 == x2 and y1 < y2):
                    if abs(math.hypot(x2 - x1, y2 - y1) - d) < 2:
                        cr.move_to(x1, y1); cr.line_to(x2, y2)
        cr.set_source_rgba(0.75, 0.88, 1.0, 0.6 * E.clamp((order - 0.3) / 0.7)); cr.set_line_width(4); cr.set_dash([8, 8]); cr.stroke(); cr.set_dash([])
    for k, (x, y) in enumerate(pts):
        jx, jy = rnd.uniform(-60, 60), rnd.uniform(-60, 60)
        x0 = x + jx * (1 - order) + 18 * (1 - order) * math.sin(t * 5 + k)
        y0 = y + jy * (1 - order) + 18 * (1 - order) * math.cos(t * 4 + k)
        ang = (1 - order) * (rnd.uniform(-3, 3) + t) + order * (k % 6) * math.pi / 3
        water_molecule(cr, x0, y0, 0.75, ang)
    # sei bracci che crescono
    if grow > 0.02:
        L = (r - 70) * grow
        for a in range(6):
            ang = a * math.pi / 3 - math.pi / 2
            ex, ey = cx + L * math.cos(ang), cy + L * math.sin(ang)
            cr.move_to(cx, cy); cr.line_to(ex, ey)
            cr.set_source_rgba(1, 1, 1, 0.95); cr.set_line_width(18); cr.stroke()
            for s in (0.45, 0.7):
                if grow > s:
                    bx, by = cx + L * s * math.cos(ang), cy + L * s * math.sin(ang)
                    for side in (-1, 1):
                        b2 = ang + side * math.pi / 3
                        ll = 70 * (grow - s) / (1 - s) + 20
                        cr.move_to(bx, by); cr.line_to(bx + ll * math.cos(b2), by + ll * math.sin(b2))
                        cr.set_line_width(12); cr.stroke()
        E.outlined_text(cr, "6", cx, cy + 30, 90, fill=E.YELLOW, lw=10, alpha=E.clamp((grow - 0.5) * 2))


def salt_ice(cr, cx, cy, r, t=0.0, salt=0.0):
    """Ghiaccio (molecole in fila) che si forma; con il sale gli ioni (Na+ viola, Cl- verdi) si infilano e la fila si rompe: resta liquido."""
    rnd = random.Random(12)
    d = 86
    rows = []
    for j in range(-5, 6):
        for i in range(-5, 6):
            x = cx + i * d + (d / 2 if j % 2 else 0); y = cy + j * d * 0.87
            if math.hypot(x - cx, y - cy) < r - 40:
                rows.append((x, y, rnd.uniform(-3, 3), rnd.uniform(0, 6.28)))
    freeze = 1.0 - salt
    for k, (x, y, a0, ph) in enumerate(rows):
        dx = (1 - freeze) * (40 * math.sin(t * 4 + ph))
        dy = (1 - freeze) * (40 * math.cos(t * 3.4 + ph))
        ang = freeze * 0.0 + (1 - freeze) * (a0 + t * 2)
        water_molecule(cr, x + dx, y + dy, 0.8, ang)
    if freeze > 0.5:
        cr.rectangle(cx - r, cy - r, 2 * r, 2 * r); cr.set_source_rgba(0.80, 0.92, 1.0, 0.18 * (freeze - 0.5) * 2); cr.fill()
    # ioni del sale
    n = int(16 * salt)
    for i in range(n):
        ang = i * 2.4 + t * 0.6
        rr = (r - 90) * ((i * 37) % 100) / 100.0
        x = cx + rr * math.cos(ang) + 20 * math.sin(t * 3 + i); y = cy + rr * math.sin(ang)
        na = i % 2 == 0
        E.circle(cr, x, y, 24 if na else 30, (0.62, 0.40, 0.92) if na else (0.30, 0.78, 0.45), lw=4)
        E.outlined_text(cr, "+" if na else "−", x, y + 12, 34, fill=E.WHITE, lw=0)


def tree_trunk(cr, cx, cy, r, t=0.0, seal=0.0, heat=0.0):
    """Sezione del tronco: canali verticali con acqua che sale (gocce blu); seal 0→1 la base si chiude (strato ambra)
    e l'acqua si ferma; heat fa uscire vapore dagli aghi in alto."""
    n = 7
    w = (2 * r - 120) / n
    base = cy + r - 60
    for i in range(n):
        x = cx - r + 60 + i * w + w / 2
        E.rounded_rect(cr, x - w * 0.32, cy - r + 40, w * 0.64, 2 * r - 100, w * 0.3)
        cr.set_source_rgb(0.80, 0.62, 0.40); cr.fill_preserve()
        cr.set_source_rgb(0.45, 0.30, 0.16); cr.set_line_width(5); cr.stroke()
        flow = 1 - seal
        for k in range(4):
            ph = (t * 0.5 * (0.3 + flow) + k / 5 + i * 0.13) % 1.0
            y = base - (2 * r - 160) * ph * (0.25 + 0.75 * flow)
            cr.move_to(x, y - 30); cr.curve_to(x + 22, y, x + 18, y + 22, x, y + 22); cr.curve_to(x - 18, y + 22, x - 22, y, x, y - 30)
            cr.set_source_rgba(0.40, 0.70, 1.0, 0.95 * (0.35 + 0.65 * flow)); cr.fill()
    # acqua del supporto in basso e sigillo
    cr.rectangle(cx - r, base + 10, 2 * r, 60); cr.set_source_rgba(0.40, 0.70, 1.0, 0.7 * (1 - seal)); cr.fill()
    if seal > 0.02:
        cr.rectangle(cx - r, base - 10, 2 * r, 30 * seal); cr.set_source_rgb(0.85, 0.60, 0.15); cr.fill()
        E.outlined_text(cr, "SIGILLATO", cx, base - 40, 56, fill=(0.95, 0.70, 0.25), lw=8, alpha=seal)
    if heat > 0.02:
        for i in range(8):
            ph = (t * 0.6 + i / 8) % 1.0
            x = cx - r + 100 + i * (2 * r - 200) / 7
            E.circle(cr, x + 15 * math.sin(t + i), cy - r + 80 - 90 * ph, 14 + 10 * ph, (0.90, 0.95, 1.0), lw=0, alpha=0.7 * heat * (1 - ph))


def tongue_pole(cr, cx, cy, r, t=0.0, contact=0.0, freeze=0.0, warm=0.0):
    """Sezione lingua (rosa, in basso) e metallo (grigio, in alto); saliva in mezzo (gocce blu);
    freccette di calore verso il metallo; freeze trasforma la saliva in cristalli che agganciano entrambe le superfici."""
    gap = E.lerp(160, 50, contact)
    mtop = cy - r; my = cy - gap / 2
    cr.rectangle(cx - r, mtop, 2 * r, my - mtop); cr.set_source_rgb(0.62, 0.67, 0.74); cr.fill()
    for i in range(12):
        x = cx - r + i * 70
        cr.move_to(x, my); cr.line_to(x + 35, my + 10); cr.line_to(x + 70, my)
    cr.set_source_rgb(0.45, 0.50, 0.58); cr.set_line_width(5); cr.stroke()
    E.outlined_text(cr, "METALLO −10 °C", cx, mtop + 120, 50, fill=E.WHITE, lw=8)
    ty = cy + gap / 2
    cr.rectangle(cx - r, ty, 2 * r, cy + r - ty); cr.set_source_rgb(0.95, 0.55, 0.60); cr.fill()
    for i in range(10):
        x = cx - r + 40 + i * 80
        E.circle(cr, x, ty + 24 + 6 * math.sin(i), 26, (0.98, 0.65, 0.70), stroke=(0.80, 0.35, 0.42), lw=4)
    E.outlined_text(cr, "LINGUA 37 °C", cx, cy + r - 80, 50, fill=E.WHITE, lw=8)
    # saliva / ghiaccio
    for i in range(12):
        x = cx - r + 60 + i * 66
        y = cy + 6 * math.sin(t * 3 + i) * (1 - freeze)
        if freeze < 0.5:
            cr.move_to(x, y - 18); cr.curve_to(x + 14, y, x + 12, y + 14, x, y + 14); cr.curve_to(x - 12, y + 14, x - 14, y, x, y - 18)
            cr.set_source_rgba(0.40, 0.70, 1.0, 1 - freeze); cr.fill()
        if freeze > 0.3:
            k = E.clamp((freeze - 0.3) / 0.7)
            for a in range(3):
                ang = a * math.pi / 3
                L = gap / 2 * k + 6
                cr.move_to(x - L * math.cos(ang + math.pi / 2), y - L * math.sin(ang + math.pi / 2))
                cr.line_to(x + L * math.cos(ang + math.pi / 2), y + L * math.sin(ang + math.pi / 2))
            cr.set_source_rgba(0.85, 0.95, 1.0, k); cr.set_line_width(7); cr.stroke()
    # calore che sale verso il metallo
    if contact > 0.3 and warm < 0.5:
        for i in range(6):
            ph = (t * 1.4 + i / 6) % 1.0
            x = cx - r + 120 + i * 120
            y = ty + 60 - (gap + 120) * ph
            cr.move_to(x, y + 30); cr.line_to(x, y); cr.line_to(x - 14, y + 16); cr.move_to(x, y); cr.line_to(x + 14, y + 16)
            cr.set_source_rgba(1.0, 0.45, 0.25, 0.9 * (1 - ph)); cr.set_line_width(7); cr.stroke()
    if warm > 0.02:
        for i in range(10):
            ph = (t * 0.8 + i / 10) % 1.0
            E.circle(cr, cx - r + 60 + i * 76, cy - 40 + 80 * ph, 12, (0.55, 0.80, 1.0), lw=0, alpha=warm * (1 - ph))


def windshield_frost(cr, cx, cy, r, t=0.0, rad=0.0, frost=0.0, crack=0.0):
    """Sezione del parabrezza di notte: cielo stellato sopra, vetro (fascia azzurra) in basso.
    rad: il vetro irraggia calore verso il cielo (frecce rosse che salgono) e diventa blu;
    frost: le molecole d'acqua dell'aria scendono, si posano e formano cristalli; crack: crepa da shock termico."""
    gy = cy + 120
    rnd = random.Random(4)
    for i in range(30):
        E.circle(cr, cx + rnd.uniform(-r, r), cy - r + rnd.uniform(20, 300), rnd.uniform(2, 5), (1, 1, 0.9), lw=0,
                 alpha=0.5 + 0.5 * math.sin(t * 3 + i))
    E.outlined_text(cr, "ARIA +2 °C", cx, cy - r + 150, 44, fill=E.WHITE, lw=7)
    # vetro: da grigio-azzurro a blu freddo
    col = (E.lerp(0.70, 0.45, rad), E.lerp(0.82, 0.65, rad), E.lerp(0.90, 1.0, rad))
    cr.rectangle(cx - r, gy, 2 * r, cy + r - gy); cr.set_source_rgb(*col); cr.fill()
    cr.move_to(cx - r, gy); cr.line_to(cx + r, gy); cr.set_source_rgb(1, 1, 1); cr.set_line_width(4); cr.stroke()
    temp = E.lerp(2.0, -2.0, rad)
    E.outlined_text(cr, f"VETRO {temp:+.0f} °C", cx, gy + 140, 52, fill=E.WHITE if rad < 0.5 else (0.75, 0.90, 1.0), lw=8)
    # calore che scappa verso il cielo
    if rad > 0.02:
        for i in range(6):
            ph = (t * 0.9 + i / 6) % 1.0
            x = cx - r + 110 + i * (2 * r - 220) / 5
            y = gy - 20 - 330 * ph
            cr.move_to(x, y + 34); cr.line_to(x, y); cr.move_to(x - 14, y + 16); cr.line_to(x, y); cr.line_to(x + 14, y + 16)
            cr.set_source_rgba(1.0, 0.45, 0.25, rad * (1 - ph)); cr.set_line_width(7); cr.stroke()
    # molecole d'acqua nell'aria che scendono e si attaccano al vetro
    n = 14
    for i in range(n):
        x = cx - r + 80 + i * (2 * r - 160) / (n - 1)
        start = cy - 180 + 60 * math.sin(i * 1.7)
        land = E.clamp(frost * 1.4 - (i % 4) * 0.1)
        y = E.lerp(start + 25 * math.sin(t * 2 + i), gy - 26, land)
        water_molecule(cr, x, y, 0.7, (1 - land) * (t + i) + land * 0.0)
        if land > 0.95:
            for a in range(3):
                ang = a * math.pi / 3
                L = 26 + 18 * frost
                cr.move_to(x - L * math.cos(ang), gy - 60 - L * math.sin(ang)); cr.line_to(x + L * math.cos(ang), gy - 60 + L * math.sin(ang))
            cr.set_source_rgba(0.92, 0.97, 1.0, 0.9); cr.set_line_width(6); cr.stroke()
    if frost > 0.6:
        E.outlined_text(cr, "BRINA", cx + 200, gy - 140, 56, fill=(0.85, 0.95, 1.0), lw=8, alpha=(frost - 0.6) / 0.4)
    if crack > 0.02:
        pts = [(cx - 40, gy), (cx + 10, gy + 70), (cx - 30, gy + 130), (cx + 40, gy + 200), (cx + 5, gy + 260)]
        k = int(1 + crack * (len(pts) - 1))
        cr.move_to(*pts[0])
        for p in pts[1:k + 1]:
            cr.line_to(*p)
        cr.set_source_rgb(*E.INK); cr.set_line_width(7); cr.stroke()
        E.outlined_text(cr, "SHOCK TERMICO", cx + 150, gy + 70, 46, fill=E.RED, lw=8, alpha=crack)


def _crystal(cr, x, y, s, ang, col=(0.92, 0.97, 1.0), lw=6, alpha=1.0):
    cr.save(); cr.translate(x, y); cr.rotate(ang)
    for a in range(3):
        t = a * math.pi / 3
        cr.move_to(-s * math.cos(t), -s * math.sin(t)); cr.line_to(s * math.cos(t), s * math.sin(t))
    cr.set_source_rgba(*col, alpha); cr.set_line_width(lw); cr.stroke(); cr.restore()


def snow_pores(cr, cx, cy, r, t=0.0, press=0.0):
    """Neve fresca: cristalli sparsi con tanta aria; onde sonore (archi gialli) entrano e si spengono.
    press 0→1: la neve si compatta, i cristalli si stringono e le onde rimbalzano indietro."""
    rnd = random.Random(5)
    pts = [(rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(0, 3)) for _ in range(46)]
    pts = [(x, y, a) for x, y, a in pts if x * x + y * y < 0.8]
    for x, y, a in pts:
        sc = E.lerp(1.0, 0.55, press)
        px = cx + x * (r - 60) * sc; py = cy + 60 + y * (r - 80) * sc * E.lerp(1.0, 0.6, press) + press * 120
        _crystal(cr, px, py, E.lerp(46, 40, press), a + 0.2 * math.sin(t + a))
    # onde sonore dall'alto a sinistra
    for i in range(4):
        ph = (t * 0.6 + i / 4) % 1.0
        d = ph * r * 1.2
        alpha_in = (1 - ph) * (1 - press)
        cr.arc(cx - r + 40, cy - r + 40, 60 + d, 0.1, 1.4)
        cr.set_source_rgba(1.0, 0.85, 0.30, max(0.0, 0.9 * alpha_in)); cr.set_line_width(9); cr.stroke()
        if press > 0.3:
            # onda che torna indietro
            cr.arc(cx - r + 40, cy - r + 40, 60 + r * 1.2 - d, 0.1, 1.4)
            cr.set_source_rgba(1.0, 0.55, 0.25, 0.9 * (press - 0.3) / 0.7 * (1 - ph)); cr.set_line_width(9); cr.stroke()
    E.outlined_text(cr, "ARIA" if press < 0.5 else "GHIACCIO", cx + 160, cy - r + 130, 50, fill=E.WHITE, lw=7)


def breath_condense(cr, cx, cy, r, t=0.0, cold=0.0):
    """Aria espirata: molecole d'acqua sparse e veloci (vapore invisibile, a sinistra caldo arancio);
    cold 0→1: sul lato freddo si raggruppano in goccioline bianche (la nuvoletta)."""
    cr.rectangle(cx - r, cy - r, r, 2 * r); cr.set_source_rgba(1.0, 0.55, 0.25, 0.18); cr.fill()
    cr.rectangle(cx, cy - r, r, 2 * r); cr.set_source_rgba(0.45, 0.70, 1.0, 0.25 * cold + 0.08); cr.fill()
    E.outlined_text(cr, "37 °C", cx - r / 2, cy - r + 120, 52, fill=(1.0, 0.75, 0.50), lw=7)
    E.outlined_text(cr, "−2 °C", cx + r / 2, cy - r + 120, 52, fill=(0.75, 0.88, 1.0), lw=7)
    rnd = random.Random(9)
    for i in range(26):
        ph = (t * 0.25 + i / 26) % 1.0
        y0 = cy + rnd.uniform(-r * 0.55, r * 0.55)
        x = cx - r + 40 + ph * (2 * r - 80)
        y = y0 + 30 * math.sin(t * 5 + i)
        on_cold = x > cx
        k = cold if on_cold else 0.0
        # verso il gruppo più vicino
        gx = cx + r * 0.45; gy = cy + (-0.3 + 0.3 * (i % 3)) * r
        x2 = E.lerp(x, gx + 50 * math.cos(i), k * 0.8); y2 = E.lerp(y, gy + 50 * math.sin(i), k * 0.8)
        water_molecule(cr, x2, y2, 0.55, t * 3 + i if k < 0.5 else 0.3)
    if cold > 0.3:
        for j in range(3):
            gy = cy + (-0.3 + 0.3 * j) * r
            E.circle(cr, cx + r * 0.45, gy, 70 * cold, (1, 1, 1), lw=0, alpha=0.35 * cold)
        E.outlined_text(cr, "GOCCIOLINE", cx + r * 0.45, cy + r - 90, 46, fill=E.WHITE, lw=7, alpha=cold)


def snow_light(cr, cx, cy, r, t=0.0, pile=0.0):
    """pile 0: un blocco di ghiaccio trasparente, il raggio colorato lo attraversa dritto.
    pile 1: tanti cristalli e aria, i raggi rimbalzano e tornano indietro bianchi."""
    cols = [(1, 0.25, 0.25), (1, 0.75, 0.2), (0.3, 0.85, 0.35), (0.3, 0.6, 1.0), (0.7, 0.4, 1.0)]
    if pile < 0.5:
        a = 1 - pile * 2
        E.rounded_rect(cr, cx - 170, cy - 130, 340, 300, 30); cr.set_source_rgba(0.80, 0.92, 1.0, 0.35 * a); cr.fill_preserve()
        cr.set_source_rgba(1, 1, 1, 0.8 * a); cr.set_line_width(5); cr.stroke()
        for k, c in enumerate(cols):
            y = cy - 60 + k * 26
            cr.move_to(cx - r, y - 120); cr.line_to(cx + r, y + 120)
            cr.set_source_rgba(*c, a); cr.set_line_width(7); cr.stroke()
        E.outlined_text(cr, "GHIACCIO: PASSA", cx, cy + r - 90, 50, fill=E.WHITE, lw=7, alpha=a)
    else:
        a = (pile - 0.5) * 2
        rnd = random.Random(14)
        for i in range(40):
            x = cx + rnd.uniform(-r + 70, r - 70); y = cy + rnd.uniform(-r + 140, r - 120)
            if math.hypot(x - cx, y - cy) < r - 60:
                _crystal(cr, x, y, 30, rnd.uniform(0, 3), alpha=a)
        # percorso a zig-zag
        path = [(cx - r, cy - r + 60), (cx - 120, cy - 60), (cx + 60, cy + 40), (cx - 40, cy + 160), (cx + 140, cy - 40), (cx + 40, cy - 180), (cx + r, cy - r + 40)]
        prog = (t * 0.5) % 1.0
        n = len(path) - 1
        upto = prog * n
        for k, c in enumerate(cols):
            off = (k - 2) * 8
            cr.move_to(path[0][0], path[0][1] + off)
            for j in range(1, n + 1):
                if j <= upto + 1:
                    cr.line_to(path[j][0] + off, path[j][1] + off)
            cr.set_source_rgba(*c, a * 0.9); cr.set_line_width(6); cr.stroke()
        if prog > 0.8:
            E.circle(cr, cx + r - 80, cy - r + 70, 50, (1, 1, 1), lw=0, alpha=a)
        E.outlined_text(cr, "NEVE: RIMBALZA", cx, cy + r - 90, 50, fill=E.WHITE, lw=7, alpha=a)


def dough_bubbles(cr, cx, cy, r, t=0.0, grow=0.0, bake=0.0):
    """Impasto: rete di glutine (linee beige), lieviti (ovali verdi) che mangiano zuccheri (puntini) e liberano CO2;
    grow 0→1 le bolle crescono intrappolate; bake 0→1 tutto si fissa (dorato)."""
    rnd = random.Random(31)
    base = (E.lerp(0.95, 0.90, bake), E.lerp(0.88, 0.70, bake), E.lerp(0.70, 0.40, bake))
    cr.rectangle(cx - r, cy - r, 2 * r, 2 * r); cr.set_source_rgb(*base); cr.fill()
    bubbles = [(cx + rnd.uniform(-r + 90, r - 90), cy + rnd.uniform(-r + 140, r - 110), rnd.uniform(0.5, 1.2)) for _ in range(16)]
    for (bx, by, s) in bubbles:
        rr = 10 + 70 * s * grow
        E.circle(cr, bx, by, rr, (1.0, 0.98, 0.92), stroke=(0.75, 0.62, 0.40), lw=5)
        if grow > 0.2 and bake < 0.5:
            E.outlined_text(cr, "CO₂", bx, by + 12, 30 * min(1.0, rr / 50), fill=(0.55, 0.45, 0.30), lw=0)
    for i in range(14):
        y = cy - r + 60 + i * (2 * r - 120) / 13
        cr.move_to(cx - r, y)
        for k in range(1, 9):
            cr.line_to(cx - r + k * 2 * r / 8, y + 25 * math.sin(k * 1.3 + i + t * 0.6 * (1 - bake)))
        cr.set_source_rgba(0.80, 0.60, 0.30, 0.5); cr.set_line_width(4); cr.stroke()
    if bake < 0.8:
        for i in range(8):
            ang = t * 0.4 + i * 0.8
            x = cx + (r - 140) * math.cos(ang + i) * 0.7; y = cy + 80 + (r - 200) * math.sin(ang * 1.3 + i) * 0.6
            cr.save(); cr.translate(x, y); cr.scale(1.4, 1.0); cr.arc(0, 0, 20, 0, 2 * math.pi); cr.restore()
            cr.set_source_rgb(0.35, 0.70, 0.35); cr.fill()
            for j in range(3):
                E.circle(cr, x + 40 + 14 * math.cos(t * 3 + j * 2), y + 14 * math.sin(t * 3 + j * 2), 6, (1, 1, 1), lw=0)
    if bake > 0.3:
        E.outlined_text(cr, "ALVEOLI", cx, cy + r - 90, 56, fill=(0.95, 0.75, 0.30), lw=8, alpha=bake)


def champagne_fiber(cr, cx, cy, r, t=0.0, show=1.0):
    """Parete del bicchiere (a sinistra, azzurra) con una fibra di cellulosa attaccata; dalla fibra parte una fila di bollicine che salgono."""
    cr.rectangle(cx - r, cy - r, 2 * r, 2 * r); cr.set_source_rgb(0.98, 0.88, 0.55); cr.fill()
    cr.rectangle(cx - r, cy - r, 140, 2 * r); cr.set_source_rgba(0.80, 0.92, 1.0, 0.9); cr.fill()
    E.outlined_text(cr, "VETRO", cx - r + 70, cy - r + 160, 34, fill=(0.30, 0.45, 0.60), lw=0)
    # fibra: tubicino
    fx, fy = cx - r + 150, cy + 120
    cr.save(); cr.translate(fx, fy); cr.rotate(-0.25)
    E.rounded_rect(cr, -10, -18, 210, 36, 18); cr.set_source_rgb(0.85, 0.72, 0.50); cr.fill_preserve()
    cr.set_source_rgb(0.55, 0.42, 0.25); cr.set_line_width(5); cr.stroke()
    E.circle(cr, 190, 0, 14, (1, 1, 1), stroke=(0.55, 0.42, 0.25), lw=4)
    cr.restore()
    ox, oy = fx + 190 * math.cos(-0.25), fy + 190 * math.sin(-0.25)
    for i in range(9):
        ph = (t * 0.7 + i / 9) % 1.0
        y = oy - ph * (oy - (cy - r + 40))
        rad = 8 + 30 * ph
        E.circle(cr, ox + 10 * math.sin(ph * 6), y, rad, (1, 1, 1), stroke=(0.85, 0.70, 0.30), lw=4, alpha=show)
    E.outlined_text(cr, "FIBRA", fx + 40, fy + 90, 44, fill=(0.55, 0.40, 0.20), lw=0, alpha=show)
    # CO2 sciolta: puntini
    rnd = random.Random(2)
    for i in range(40):
        x = cx + rnd.uniform(-r + 180, r - 40); y = cy + rnd.uniform(-r + 60, r - 60)
        E.circle(cr, x + 6 * math.sin(t * 2 + i), y, 5, (1, 1, 1), lw=0, alpha=0.6)


def chestnut_steam(cr, cx, cy, r, t=0.0, heat=0.0, cut=0.0):
    """Castagna in sezione: buccia marrone spessa, polpa con molecole d'acqua; heat le fa muovere veloci e la pressione sale;
    senza taglio la buccia si crepa; con cut il vapore esce dall'incisione."""
    shake = 6 * heat * (1 - cut) * math.sin(t * 40)
    cr.save(); cr.translate(cx + shake, cy + 40)
    cr.move_to(-260, 60); cr.curve_to(-280, -160, -80, -300, 0, -300); cr.curve_to(80, -300, 280, -160, 260, 60)
    cr.curve_to(220, 220, -220, 220, -260, 60); cr.close_path()
    cr.set_source_rgb(0.45, 0.25, 0.12); cr.fill_preserve(); cr.set_source_rgb(0.25, 0.13, 0.05); cr.set_line_width(8); cr.stroke()
    cr.move_to(-220, 50); cr.curve_to(-235, -130, -70, -255, 0, -255); cr.curve_to(70, -255, 235, -130, 220, 50)
    cr.curve_to(185, 185, -185, 185, -220, 50); cr.close_path()
    cr.set_source_rgb(0.96, 0.86, 0.62); cr.fill()
    rnd = random.Random(8)
    for i in range(16):
        x0, y0 = rnd.uniform(-170, 170), rnd.uniform(-190, 120)
        sp = E.lerp(4, 40, heat)
        water_molecule(cr, x0 + sp * math.sin(t * 9 + i), y0 + sp * math.cos(t * 8 + i), 0.6, t * (2 + 8 * heat) + i)
    if cut > 0.02:
        cr.move_to(-60, -290); cr.line_to(60, -290); cr.set_source_rgb(0.15, 0.08, 0.03); cr.set_line_width(14); cr.stroke()
        for i in range(6):
            ph = (t * 0.9 + i / 6) % 1.0
            E.circle(cr, 20 * math.sin(i + t), -300 - 200 * ph, 18 + 16 * ph, (1, 1, 1), lw=0, alpha=0.7 * cut * (1 - ph))
    elif heat > 0.7:
        k = (heat - 0.7) / 0.3
        cr.move_to(-30, -300); cr.line_to(10, -240); cr.line_to(-20, -190); cr.line_to(20, -140)
        cr.set_source_rgba(0.1, 0.05, 0.0, k); cr.set_line_width(7); cr.stroke()
    cr.restore()
    if heat > 0.3:
        E.outlined_text(cr, "100 °C = VAPORE", cx, cy - r + 110, 48, fill=(1.0, 0.70, 0.40), lw=7, alpha=min(1.0, heat * 1.5))
