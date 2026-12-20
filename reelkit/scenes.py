"""
Tipi di scena parametrici. Ogni scena riceve lo `spec` dallo storyboard e un contesto
con i tempi delle parole: gli eventi si agganciano alle parole pronunciate ("at").

Tipi disponibili: hook, lens, pot, number, checklist, end.
"""
import math
import random

import engine as E
import props as P

LENS = (540, 860, 380)
SURF = LENS[1] - 170


# ---------------------------------------------------------------- contesto
class Ctx:
    def __init__(self, words, dur):
        self.words = words  # (parola, t0, t1, par)
        self.dur = dur
        self.par_start = {}
        for w, a, b, p in words:
            self.par_start.setdefault(p, a)

    def at(self, par, spec, default=None):
        """Risolve un'ancora: "parola", "parola#2" (n-esima), o numero (secondi da inizio paragrafo)."""
        if spec is None:
            return default
        if isinstance(spec, (int, float)):
            return self.par_start[par] + spec
        word, _, nth = str(spec).partition("#")
        nth = int(nth) if nth else 0
        k = 0
        for w, a, b, p in self.words:
            if p == par and word.lower() in w.lower():
                if k == nth:
                    return a
                k += 1
        raise KeyError(f"ancora '{spec}' non trovata nel paragrafo {par}")


def scene_start(ctx, par):
    return 0.0 if par == 0 else ctx.par_start[par] - 0.15


# ---------------------------------------------------------------- utilità comuni
def labels(cr, t, ctx, par, items):
    for it in items or []:
        x, y = it.get("pos", [540, 1250])
        col = getattr(E, it.get("color", "RED"), None) or E.RED
        if isinstance(it.get("color"), str) and it["color"].startswith("#"):
            h = it["color"].lstrip("#")
            col = tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
        E.label(cr, it["text"], x, y, t, ctx.at(par, it.get("at", 0.3)), size=it.get("size", 56), bg=col)
    for ar in [i for i in (items or []) if i.get("arrow_to")]:
        x, y = ar.get("pos", [540, 1250])
        tx, ty = ar["arrow_to"]
        sy = y - 50 if ty < y else y + 45
        P.pointer(cr, x, sy, tx, ty, t, ctx.at(par, ar.get("at", 0.3)) + 0.2)


def molecule_field(seed, spacing=100, surface=None, exclude=()):
    cx, cy, r = LENS
    rnd = random.Random(seed)
    pts = []
    y = cy - r - spacing
    row = 0
    while y < cy + r + spacing:
        x = cx - r - spacing + (spacing / 2 if row % 2 else 0)
        while x < cx + r + spacing:
            px, py = x + rnd.uniform(-14, 14), y + rnd.uniform(-14, 14)
            ok = surface is None or py > surface + 45
            for (ex0, ey0, ex1, ey1) in exclude:
                if ex0 <= px <= ex1 and ey0 <= py <= ey1:
                    ok = False
            if ok:
                pts.append({"x": px, "y": py, "ph": rnd.uniform(0, 6.28),
                            "ang": rnd.uniform(-0.6, 0.6), "sp": rnd.uniform(0.8, 1.3)})
            x += spacing
        y += spacing * 0.87
        row += 1
    return pts


def jiggle(m, t, amp):
    return (m["x"] + amp * math.sin(t * 7 * m["sp"] + m["ph"]),
            m["y"] + amp * math.cos(t * 6 * m["sp"] + m["ph"] * 1.3),
            m["ang"] + amp * 0.02 * math.sin(t * 5 + m["ph"]))


def water_bg(cr, surface=None, t=0.0):
    import cairo
    cx, cy, r = LENS
    g = cairo.LinearGradient(0, cy - r, 0, cy + r)
    g.add_color_stop_rgb(0, 0.55, 0.80, 0.96)
    g.add_color_stop_rgb(1, 0.33, 0.62, 0.88)
    if surface is None:
        cr.set_source(g)
        cr.paint()
        return
    cr.set_source_rgb(0.86, 0.91, 0.96)
    cr.paint()
    cr.move_to(cx - r - 20, cy + r + 20)
    for i in range(41):
        xx = E.lerp(cx - r - 20, cx + r + 20, i / 40)
        cr.line_to(xx, surface + 8 * math.sin(xx * 0.025 + t * 3))
    cr.line_to(cx + r + 20, cy + r + 20)
    cr.close_path()
    cr.set_source(g)
    cr.fill()


# ---------------------------------------------------------------- HOOK
def hook(cr, t, ctx, par, spec):
    s = scene_start(ctx, par)
    E.background(cr)
    pr = spec.get("prop", {})
    payoff = spec.get("mode") == "payoff"
    if payoff:
        # gancio v2: movimento dal fotogramma 0 (lieve zoom continuo), titolo subito visibile
        z = 1.0 + 0.05 * E.clamp((t - s) / 6.0)
        cr.save()
        cr.translate(540, 1000)
        cr.scale(z, z)
        cr.translate(-540, -1000)
        s_title = s - 1.0 + spec.get("title_delay", 0.0)
    else:
        s_title = s
    stamp_col = None
    if spec.get("stamp", {}).get("color") == "green":
        stamp_col = P.GREEN_OK
    if pr.get("appliance") in ("pot_lid", "wine_glass", "water_glass_ice", "bottle_spoon", "oil_pot", "pasta_pot", "microwave2",
                               "thaw_bowl", "pressure_pot", "steak_pan", "rice_bowl", "boiled_egg", "veg_pot",
                               "soup_pot", "foam_pot", "fridge_tomato", "salad", "washer", "dishwasher", "air_fryer", "radiator", "tv_standby", "shower", "fridge_cold", "fridge_bread", "rice_phone", "vinegar_soda", "potato_pot", "beach", "faucet", "moka", "amaro", "chicken", "window", "moka_new", "eggs", "tv_kid", "fruit", "carrot", "gum", "knuckles", "shower_storm", "burn", "oven_wait", "washer_foam", "dog_cake", "bleach", "heater_bed", "phone_pillow", "honey_baby", "rice_left", "storm_tree_car", "comment_shower", "strips", "sponge", "toast", "book_dark", "tap_bottle", "teeth_rinse", "car_idle", "toilet", "shoes", "rack", "tilt", "charger", "jeans", "bed", "towel", "shower_week", "flour", "fingers", "milk_door", "phone_wc", "washer_night", "boiler", "pasta_tmc", "freezer_race", "ebike", "choco", "meat_refreeze", "thermo", "candles", "co_room", "reel", "parmesan", "hot_plug", "window_wet", "dw_plastic", "pen_cap", "rad_sludge", "sink_trap", "heater_cost", "rad_dust", "boiler_bar", "overflow", "valve", "fridge_paper"):
        if pr["appliance"] == "bleach":
            mx = E.ease(E.clamp((t - s) / 2.5))
            P.bleach_mix(cr, 540, 1340, t=t, mix=0.25 + 0.75 * mx)
        elif pr["appliance"] == "heater_bed":
            P.gas_heater_bed(cr, 540, 1330, t=t, co=0.3 + 0.7 * E.ease(E.clamp((t - s) / 4.0)))
        elif pr["appliance"] == "phone_pillow":
            P.phone_pillow(cr, 520, 1300, t=t, heat=0.4 + 0.6 * E.ease(E.clamp((t - s) / 3.0)))
        elif pr["appliance"] == "comment_shower":
            P.storm_cloud(cr, 300, 820, t=t)
            P.shower(cr, 680, 1000, t=t)
            P.comment_bubble(cr, 540, 660, pr.get("comment", ""), t=t)
        elif pr["appliance"] == "strips":
            P.power_strips(cr, 540, 1380, t=t, heat=0.2 + 0.8 * E.ease(E.clamp((t - s) / 3.0)))
        elif pr["appliance"] == "sponge":
            P.sponge_germs(cr, 540, 1380, t=t, germs=0.2 + 0.8 * E.ease(E.clamp((t - s) / 3.0)))
        elif pr["appliance"] == "toast":
            P.toast_slices(cr, 540, 1380, t=t, burnt=E.ease(E.clamp((t - s) / 2.0)))
        elif pr["appliance"] == "book_dark":
            P.book_dark(cr, 540, 1380, t=t)
        elif pr["appliance"] == "tap_bottle":
            P.tap_vs_bottle(cr, 540, 1380, t=t)
        elif pr["appliance"] == "washer_night":
            P.washer_night(cr, 540, 1420, t=t, smoke=E.ease(E.clamp((t - ctx.at(par, pr.get("smoke_at", 0.5))) / 1.0)))
        elif pr["appliance"] == "boiler":
            P.boiler_legionella(cr, 540, 1440, t=t, temp=40.0)
        elif pr["appliance"] == "pasta_tmc":
            P.pasta_expired(cr, 540, 1420, t=t, saved=E.ease(E.clamp((t - ctx.at(par, pr.get("save_at", 0.6))) / 0.6)))
        elif pr["appliance"] == "freezer_race":
            P.freezer_race(cr, 540, 1420, t=t, prog=E.clamp((t - s) / 4.0))
        elif pr["appliance"] == "ebike":
            P.ebike_charge(cr, 540, 1440, t=t, fire=E.ease(E.clamp((t - ctx.at(par, pr.get("fire_at", 0.5))) / 1.0)))
        elif pr["appliance"] == "choco":
            P.chocolate_bloom(cr, 540, 1440, t=t, bloom=E.ease(E.clamp((t - s + 1.0) / 2.0)), ok=E.ease(E.clamp((t - ctx.at(par, pr.get("ok_at", 0.7))) / 0.6)))
        elif pr["appliance"] == "meat_refreeze":
            P.meat_refreeze(cr, 540, 1440, t=t, prog=E.clamp((t - ctx.at(par, pr.get("move_at", 0.5))) / 1.5))
        elif pr["appliance"] == "thermo":
            sp = 20.0 + 5.0 * E.ease(E.clamp((t - s + 1.0) / 1.0))
            P.thermostat_race(cr, 540, 1440, t=t, setp=sp, prog=E.clamp(t / 12.0))
        elif pr["appliance"] == "candles":
            P.candle_curtain(cr, 540, 1440, t=t, fire=E.ease(E.clamp((t - ctx.at(par, pr.get("fire_at", 0.5))) / 1.0)))
        elif pr["appliance"] == "co_room":
            P.co_room(cr, 540, 1440, t=t, gas=0.3 + 0.7 * E.ease(E.clamp((t - s + 1.0) / 3.0)), detector=E.ease(E.clamp((t - ctx.at(par, pr.get("det_at", 0.7))) / 0.6)))
        elif pr["appliance"] == "reel":
            P.cable_reel(cr, 540, 1440, t=t, heat=E.ease(E.clamp((t - ctx.at(par, pr.get("heat_at", 0.4))) / 1.2)))
        elif pr["appliance"] == "parmesan":
            P.parmesan_rind(cr, 540, 1440, t=t, saved=E.clamp((t - ctx.at(par, pr.get("save_at", 0.5))) / 1.2))
        elif pr["appliance"] == "hot_plug":
            P.hot_plug(cr, 540, 1440, t=t, heat=0.4 + 0.6 * E.ease(E.clamp((t - ctx.at(par, pr.get("heat_at", 0.4))) / 1.0)))
        elif pr["appliance"] == "window_wet":
            P.window_condensation(cr, 540, 1440, t=t, drops=0.5 + 0.5 * E.ease(E.clamp(t / 2.0)))
        elif pr["appliance"] == "dw_plastic":
            P.dishwasher_plastic(cr, 540, 1440, t=t, reveal=0.4 + 0.6 * E.ease(E.clamp(t / 1.5)))
        elif pr["appliance"] == "pen_cap":
            P.pen_cap(cr, 540, 1440, t=t, zoom=E.clamp((t - ctx.at(par, pr.get("zoom_at", 0.3))) / 0.8), air=E.ease(E.clamp((t - ctx.at(par, pr.get("air_at", 0.7))) / 0.6)))
        elif pr["appliance"] == "rad_sludge":
            P.radiator_sludge(cr, 540, 1440, t=t, bleed=E.ease(E.clamp((t - ctx.at(par, pr.get("bleed_at", 0.6))) / 0.8)))
        elif pr["appliance"] == "sink_trap":
            P.sink_trap(cr, 540, 1440, t=t, dry=E.ease(E.clamp((t - ctx.at(par, pr.get("dry_at", 0.6))) / 1.5)))
        elif pr["appliance"] == "heater_cost":
            P.heater_cost(cr, 540, 1440, t=t, run=E.clamp((t - ctx.at(par, pr.get("run_at", 0.3))) / 2.5))
        elif pr["appliance"] == "boiler_bar":
            P.boiler_pressure(cr, 540, 1440, t=t, low=1.0, refill=E.ease(E.clamp((t - ctx.at(par, pr.get("refill_at", 0.8))) / 1.2)))
        elif pr["appliance"] == "overflow":
            P.overflow_plunger(cr, 540, 1440, t=t, cloth=E.ease(E.clamp((t - ctx.at(par, pr.get("cloth_at", 0.8))) / 0.8)))
        elif pr["appliance"] == "valve":
            P.valve_knob(cr, 540, 1440, t=t, setting=E.lerp(3.0, 5.0, E.ease(E.clamp((t - s + 1.0) / 0.8))), room=E.clamp((t - s) / 8.0))
        elif pr["appliance"] == "fridge_paper":
            P.fridge_paper(cr, 540, 1440, t=t, pull=E.ease(E.clamp((t - ctx.at(par, pr.get("pull_at", 0.5))) / 0.8)), worn=1.0)
        elif pr["appliance"] == "rad_dust":
            P.radiator_dust(cr, 540, 1440, t=t, smell=E.ease(E.clamp((t - ctx.at(par, pr.get("smell_at", 0.3))) / 1.0)))
        elif pr["appliance"] == "flour":
            P.flour_moths(cr, 540, 1420, t=t, moths=0.5 + 0.5 * E.ease(E.clamp((t - s) / 1.5)), eggs=E.ease(E.clamp((t - ctx.at(par, pr.get("eggs_at", 0.6))) / 0.8)))
        elif pr["appliance"] == "fingers":
            P.wrinkled_fingers(cr, 540, 1440, t=t, wrinkle=0.3 + 0.7 * E.ease(E.clamp((t - s) / 2.0)), nerve=E.ease(E.clamp((t - ctx.at(par, pr.get("nerve_at", 0.6))) / 0.8)))
        elif pr["appliance"] == "milk_door":
            P.fridge_door_milk(cr, 540, 1420, t=t, temp=E.lerp(4, 8, E.ease(E.clamp((t - s) / 2.0))))
        elif pr["appliance"] == "phone_wc":
            P.phone_vs_toilet(cr, 540, 1420, t=t, germs=0.3 + 0.7 * E.ease(E.clamp((t - s) / 2.0)))
        elif pr["appliance"] == "bed":
            mk = 1.0 - E.ease(E.clamp((t - ctx.at(par, pr.get("unmake_at", 0.6))) / 1.2))
            P.bed_mites(cr, 540, 1380, t=t, made=mk, mites=0.35 + 0.65 * mk)
        elif pr["appliance"] == "towel":
            P.towel_germs(cr, 540, 1420, t=t, germs=0.3 + 0.7 * E.ease(E.clamp((t - s) / 3.0)), uses=1 + min(6, int((t - s) * 1.6)))
        elif pr["appliance"] == "shower_week":
            dd = 7 if t < ctx.at(par, pr.get("cut_at", 0.6)) else 3
            P.shower_calendar(cr, 540, 1420, t=t, days=dd)
        elif pr["appliance"] == "charger":
            P.charger_socket(cr, 540, 1420, t=t, meter=E.ease(E.clamp((t - s - 2.5) / 0.6)))
        elif pr["appliance"] == "jeans":
            P.jeans_bacteria(cr, 540, 1420, t=t, germs=0.5 + 0.5 * E.ease(E.clamp((t - s) / 2.0)))
        elif pr["appliance"] == "rack":
            P.drying_rack(cr, 540, 1420, t=t, vapor=0.5 + 0.5 * E.ease(E.clamp((t - s) / 1.5)), mold=E.ease(E.clamp((t - s - 2.0) / 2.0)))
        elif pr["appliance"] == "tilt":
            P.window_tilt(cr, 470, 880, t=t, heat=0.6 + 0.4 * E.ease(E.clamp((t - s) / 1.5)))
        elif pr["appliance"] == "toilet":
            P.toilet_plume(cr, 540, 1400, t=t, plume=0.45 + 0.55 * E.ease(E.clamp((t - s) / 1.5)))
        elif pr["appliance"] == "shoes":
            P.shoes_floor(cr, 540, 1400, t=t, germs=0.4 + 0.6 * E.ease(E.clamp((t - s) / 1.5)))
        elif pr["appliance"] == "teeth_rinse":
            P.toothbrush_rinse(cr, 540, 1380, t=t, rinse=E.ease(E.clamp((t - s - 1.0) / 3.0)))
        elif pr["appliance"] == "car_idle":
            P.car_idle_frost(cr, 540, 1380, t=t)
        elif pr["appliance"] == "storm_tree_car":
            P.storm_tree_car(cr, 540, 1380, t=t, bolt=E.ease(E.clamp((t - s) / 1.5)))
        elif pr["appliance"] == "rice_left":
            P.rice_left_out(cr, 540, 1330, t=t, hours=0.2 + 0.8 * E.ease(E.clamp((t - s) / 4.0)))
        elif pr["appliance"] == "honey_baby":
            c0 = ctx.at(par, pr.get("cross_at", 0.0))
            P.honey_baby(cr, 540, 1330, t=t, cross=E.ease(E.prog(t, c0, c0 + 0.5)) if pr.get("cross_at") else 0.0)
        elif pr["appliance"] == "dog_cake":
            P.dog(cr, 400, 930, scale=0.95, t=t)
            P.birthday_cake(cr, 790, 1250, label=pr.get("cake", "1"), t=t)
        elif pr["appliance"] == "oven_wait":
            P.oven(cr, 540, 760, t=t, temp_text="180°", waiting=1.0)
        elif pr["appliance"] == "washer_foam":
            P.washing_machine(cr, 540, 820, t=t, h=450, w=600, display="40°")
            fa = E.ease(E.clamp((t - s) / 3.0))
            P.foam_over(cr, 540, 1040, t=t, amount=0.4 + 0.6 * fa)
        elif pr["appliance"] == "knuckles":
            P.knuckle_pops(cr, 540, 1050, t=t)
        elif pr["appliance"] == "shower_storm":
            P.storm_cloud(cr, 300, 620, t=t)
            P.shower(cr, 680, 820, t=t)
        elif pr["appliance"] == "burn":
            cr_t0 = ctx.at(par, pr.get("cross_at", 0.0))
            cr.save(); cr.translate(540, 1050); cr.scale(1.12, 1.12); cr.translate(-540, -1050)
            P.burn_remedies(cr, 540, 1100, t=t, cross=E.ease(E.prog(t, cr_t0, cr_t0 + 0.5)))
            cr.restore()
        elif pr["appliance"] == "carrot":
            P.carrot(cr, 470, 1030, scale=1.4, angle=-0.45, t=t)
            # occhio luminoso nel buio
            gl = 0.5 + 0.5 * math.sin(t * 3)
            E.circle(cr, 790, 820, 70, (1.0, 0.95, 0.70), lw=6, alpha=0.6 + 0.4 * gl)
            E.circle(cr, 790, 820, 30, (0.10, 0.10, 0.12), lw=0)
        elif pr["appliance"] == "gum":
            P.gum(cr, 540, 1030, scale=1.5, t=t)
        elif pr["appliance"] == "tv_kid":
            ap = E.ease(E.clamp((t - s) / 3.0))
            P.tv_on_kid(cr, 540, 640, t=t, approach=ap)
        elif pr["appliance"] == "fruit":
            cr.save(); cr.translate(540, 1150); cr.scale(1.6, 1.6); cr.translate(-540, -1150)
            P.fruit_plate(cr, 540, 1150, t=t)
            cr.restore()
        elif pr["appliance"] == "eggs":
            E.rounded_rect(cr, 120, 1250, 840, 40, 12)
            cr.set_source_rgb(0.75, 0.62, 0.48); cr.fill()
            P.egg_carton(cr, 540, 1250, t=t, scale=1.2)
        elif pr["appliance"] == "window":
            P.window_draft(cr, 520, 1000, t=t, wind=1.0)
        elif pr["appliance"] == "moka_new":
            P.stove(cr, 540, 1250, 560)
            P.flames(cr, 540, 1250, 300, t, intensity=0.8)
            P.moka(cr, 540, 1240, scale=1.05, t=t, crust=0.0)
            k = E.ease(E.prog(t, ctx.at(par, pr.get("tag_at", 0.0)), ctx.at(par, pr.get("tag_at", 0.0)) + 0.4))
            if k > 0:
                E.label(cr, "NUOVA", 800, 860, t, ctx.at(par, pr.get("tag_at", 0.0)), size=58, bg=P.GREEN_OK)
        elif pr["appliance"] == "chicken":
            sp = E.ease(E.prog(t, ctx.at(par, pr.get("splash_at", 0.0)), ctx.at(par, pr.get("splash_at", 0.0)) + 0.8))
            P.faucet_chicken(cr, 540, 1110, t=t, splash=sp)
        elif pr["appliance"] == "amaro":
            P.wine_bottle(cr, 400, 1260, scale=1.35, label="AMARO")
            P.glass_of(cr, 690, 1260, liquid=(0.36, 0.17, 0.08), fill=0.6, t=t, scale=0.55)
        elif pr["appliance"] == "moka":
            P.stove(cr, 540, 1250, 560)
            P.flames(cr, 540, 1250, 300, t, intensity=0.8)
            P.moka(cr, 540, 1240, scale=1.05, t=t, crust=pr.get("crust", 1.0))
        elif pr["appliance"] == "rice_phone":
            P.rice_bowl_phone(cr, 540, 1150, t=t)
        elif pr["appliance"] == "vinegar_soda":
            P.vinegar_soda(cr, 540, 1280, t=t, foam=E.ease(E.clamp((t - s) / 1.5)))
        elif pr["appliance"] == "potato_pot":
            P.potato_pot(cr, t=t)
        elif pr["appliance"] == "beach":
            P.beach_clock(cr, 540, 1080, t=t)
        elif pr["appliance"] == "faucet":
            P.faucet_plate(cr, 540, 1250, t=t)
        elif pr["appliance"] == "fridge_bread":
            P.fridge_box(cr, 540, 790, t=t, w=460, h=500)
            P.bread_loaf(cr, 540, 1100, w=300, h=150, stale=E.ease(E.clamp((t - s) / 4.0)))
        elif pr["appliance"] == "radiator":
            P.radiator(cr, 540, 980, t=t, w=560, h=380)
            P.flying_money(cr, 540, 940, t)
        elif pr["appliance"] == "tv_standby":
            P.tv_standby(cr, 540, 860, t=t, w=620, h=360)
            P.flying_money(cr, 540, 860, t, n=4, seed=7)
        elif pr["appliance"] == "shower":
            P.shower(cr, 600, 780, t=t, saver=pr.get("saver", False))
            P.flying_money(cr, 540, 1180, t, n=4, seed=3)
        elif pr["appliance"] == "fridge_cold":
            P.fridge_box(cr, 540, 790, t=t, w=460, h=500)
            P.flying_money(cr, 540, 1200, t, n=4, seed=5)
        elif pr["appliance"] == "air_fryer":
            P.air_fryer(cr, 540, 860, t=t, w=520, h=500, display=pr.get("display", "200°"))
        elif pr["appliance"] == "washer":
            P.washing_machine(cr, 540, 820, t=t, h=450, w=600, display=pr.get("display", "30°"))
        elif pr["appliance"] == "dishwasher":
            P.dishwasher(cr, 540, 820, t=t, h=450, w=600, display=pr.get("display", "3:30"), sub=pr.get("sub", "ECO 50°"))
        elif pr["appliance"] == "soup_pot":
            ix0, ix1, surf, bot = P.kitchen_pot(cr, t, top=860, w=560, h=380, liquid=((0.93, 0.62, 0.25), (0.75, 0.45, 0.15)), fire=0.0)
            P.pot_rim(cr, 540, 860, 560)
            P.steam(cr, 540 - 200, 820, t, n=4, alpha=0.6, spread=300)
        elif pr["appliance"] == "foam_pot":
            ix0, ix1, surf, bot = P.kitchen_pot(cr, t, top=900, w=560, h=360)
            P.pot_rim(cr, 540, 900, 560)
            rise = E.ease(E.clamp((t - s) / 2.5))
            rnd = random.Random(37)
            for j in range(40):
                bx = rnd.uniform(ix0 - 10, ix1 + 10)
                by = 900 - 10 - rnd.uniform(0, 70) * rise + 4 * math.sin(t * 5 + j)
                if pr.get("spoon") and by < 860:
                    continue
                E.circle(cr, bx, by, rnd.uniform(14, 30), (1, 0.99, 0.94), lw=3, alpha=0.95)
            if pr.get("spoon"):
                cr.save()
                cr.translate(540, 862)
                cr.rotate(math.pi / 2)
                P.spoon(cr, 0, 0, 0)
                cr.restore()
        elif pr["appliance"] == "fridge_tomato":
            P.fridge_box(cr, 540, 760, t=t)
            for i, (tx, ty) in enumerate([(400, 1205), (540, 1195), (680, 1205)]):
                P.tomato(cr, tx, ty, r=62, dull=E.ease(E.clamp((t - s) / 4.0)) * 0.8)
        elif pr["appliance"] == "salad":
            P.salad_bowl(cr, 540, 1250, t=t, wet=1.0)
            rnd = random.Random(41)
            for j in range(8):
                ph = ((t - s) * 0.5 + j / 8) % 1.0
                E.circle(cr, 540 + rnd.uniform(-180, 180), 1000 + ph * 260, 12, (0.95, 0.80, 0.20), lw=3, alpha=1 - ph)
        elif pr["appliance"] == "boiled_egg":
            P.egg_section(cr, 540, 1060, air=0.06, rx=200, ry=262, green=E.ease(E.prog(t, s + 0.2, s + 2.0)), cooked=True)
        elif pr["appliance"] == "veg_pot":
            ix0, ix1, surf, bot = P.kitchen_pot(cr, t, top=860, w=560, h=380)
            rnd = random.Random(23)
            fade = E.ease(E.prog(t, s + 0.5, s + 4.0)) * pr.get("olive", 0.0)
            for j in range(14):
                bx = rnd.uniform(ix0 + 50, ix1 - 50)
                by = rnd.uniform(surf + 40, bot - 40) + 8 * math.sin(t * 2 + j)
                cr.save()
                cr.translate(bx, by)
                cr.rotate(rnd.uniform(-0.8, 0.8))
                E.rounded_rect(cr, -55, -11, 110, 22, 11)
                cr.restore()
                col = tuple(E.lerp(a, b, fade) for a, b in zip(P.CHLORO, P.OLIVE))
                cr.set_source_rgb(*col)
                cr.fill_preserve()
                cr.set_source_rgb(*E.INK)
                cr.set_line_width(4)
                cr.stroke()
            P.pot_rim(cr, 540, 860, 560)
        elif pr["appliance"] == "thaw_bowl":
            P.glass_of(cr, 540, 1360, liquid=(0.55, 0.78, 0.97), fill=0.78, t=t, scale=1.45)
            P.frozen_bag(cr, 540 + 6 * math.sin(t * 1.3), 1360 - 290 + 8 * math.sin(t * 1.7), w=300, h=190,
                         frost=1 - 0.7 * E.ease(E.clamp((t - s) / 5.0)), angle=0.05 * math.sin(t))
            P.glass_of(cr, 540, 1360, liquid=(0.55, 0.78, 0.97), fill=0.0, t=t, scale=1.45)
        elif pr["appliance"] == "pressure_pot":
            P.kitchen_pot(cr, t, top=860, w=560, h=380)
            P.pressure_lid(cr, 540, 860, 560, t=t)
        elif pr["appliance"] == "steak_pan":
            P.stove(cr, 540, 1275, 620)
            P.flames(cr, 540, 1275, 420, t)
            P.frying_pan(cr, 540, 1220)
            P.steak(cr, 540, 1225, brown=E.ease(E.prog(t, s + 0.5, s + 4.0)), wet=1 - E.ease(E.prog(t, s, s + 2.0)), t=t)
            P.steam(cr, 470, 1080, t, n=3, alpha=0.4 * (1 - E.ease(E.prog(t, s, s + 2.5))), spread=160)
        elif pr["appliance"] == "rice_bowl":
            P.glass_of(cr, 540, 1360, liquid=(0.93, 0.94, 0.96), fill=0.62, t=t, scale=1.45)
            rnd = random.Random(17)
            for j in range(70):
                gx = 540 + rnd.uniform(-150, 150)
                gy = 1360 - 14 - rnd.uniform(0, 70)
                cr.save()
                cr.translate(gx, gy)
                cr.rotate(rnd.uniform(0, math.pi))
                cr.scale(1, 0.45)
                cr.arc(0, 0, 16, 0, 2 * math.pi)
                cr.restore()
                cr.set_source_rgb(1, 1, 0.97)
                cr.fill_preserve()
                cr.set_source_rgba(*E.INK, 0.6)
                cr.set_line_width(2)
                cr.stroke()
            for j in range(18):
                ph = (t * 0.25 + j / 18) % 1.0
                E.circle(cr, 540 + rnd.uniform(-160, 160) + 10 * math.sin(t + j), 1360 - 60 - ph * 220, 10 + 10 * ph, (1, 1, 1), lw=0, alpha=0.45 * (1 - ph))
        elif pr["appliance"] == "water_glass_ice":
            P.glass_of(cr, 540, 1320, fill=0.62, t=t, ice=4, scale=1.1)
        elif pr["appliance"] == "bottle_spoon":
            P.glass_of(cr, 330, 1330, liquid=(0.97, 0.90, 0.55), fill=0.55, t=t, scale=0.7, bubbles=True)
            # bottiglia aperta, cucchiaino col manico nel collo e la conca fuori
            P.teaspoon(cr, 640, 1330 - 600, scale=0.9)
            P.wine_bottle(cr, 640, 1330, scale=1.0, angle=0.0, label="SPUMANTE", cork=False)
            cr.save()
            cr.rectangle(560, 1330 - 610, 160, 52)
            cr.clip()
            P.teaspoon(cr, 640, 1330 - 600, scale=0.9)
            cr.restore()
            P.steam(cr, 640, 1330 - 700, t, n=3, alpha=0.35, spread=30)
        elif pr["appliance"] in ("oil_pot", "pasta_pot"):
            liq = (P.OIL, P.OIL_DARK) if pr["appliance"] == "oil_pot" else None
            fire = 1.0
            if pr.get("fire_off_at") is not None:
                fire = 1 - E.ease(E.prog(t, ctx.at(par, pr["fire_off_at"]), ctx.at(par, pr["fire_off_at"]) + 0.6))
            ix0, ix1, surf, bot = P.kitchen_pot(cr, t, top=860, w=560, h=380, liquid=liq, fire=fire)
            if pr["appliance"] == "pasta_pot":
                cr.save()
                E.rounded_rect(cr, ix0, surf - 200, ix1 - ix0, bot - surf + 200, 18)
                cr.clip()
                P.spaghetti(cr, ix0, ix1, bot, t, height=bot - surf - 45)
                cr.restore()
                if pr.get("lid_at") is not None:
                    tl = ctx.at(par, pr["lid_at"])
                    kl = E.ease(E.prog(t, tl, tl + 0.5))
                    if kl > 0:
                        P.pot_rim(cr, 540, 860, 560)
                        P.lid(cr, 540, 852, 560, lift=E.lerp(260, 4, kl))
            else:
                rnd = random.Random(2)
                for j in range(14):
                    ph = (t * 0.9 + j * 0.07) % 1.0
                    P.bubble(cr, rnd.uniform(ix0 + 30, ix1 - 30), E.lerp(bot - 20, surf + 8, ph), 5 + 6 * ph, 1 - ph * 0.4)
            P.pot_rim(cr, 540, 860, 560)
        elif pr["appliance"] == "microwave2":
            on = E.ease(E.prog(t, s - 1, s - 0.5))
            P.microwave(cr, 540, 1000, 860, 560, t, on=on, heat=0.3)
        elif pr["appliance"] == "pot_lid":
            ix0, ix1, surf, bot = P.kitchen_pot(cr, t, top=860, w=560, h=380)
            P.pot_rim(cr, 540, 860, 560)
            P.steam(cr, 540 - 300, 820, t, n=3, alpha=0.5, spread=60)
            P.lid(cr, 540, 852, 560, lift=6 + 4 * math.sin(t * 9))
        else:
            P.wine_glass(cr, 540, 1330, scale=1.05, fill=0.4, t=t)
        th = pr.get("thermo")
        if payoff:
            cr.restore()
        if th:
            a0, a1 = ctx.at(par, th.get("start", 0)), ctx.at(par, th.get("end", 3))
            k = E.ease(E.prog(t, a0, a1))
            v = E.lerp(th.get("from", 20), th.get("to", 100), k)
            E.thermo_pill(cr, th.get("x", 300), th.get("y", 770), f"{v:.0f} °C", t, s - 1, hot=th.get("hot", 0.6))
        E.title(cr, spec["title"], t, s_title, y=250, size=spec.get("title_size", 92))
        st = spec.get("stamp")
        if st:
            E.stamp(cr, st.get("text", "FALSO MITO"), 540, 610, t, ctx.at(par, st.get("at")), size=104, color=stamp_col)
        return
    if pr.get("appliance") == "ice_bucket":
        frost = E.ease(E.prog(t, ctx.at(par, pr.get("frost_at", 0.5)), ctx.at(par, pr.get("frost_at", 0.5)) + 2.0))
        l0, r0, surf, bot = P.ice_bucket(cr, 540, 860, 640, 470, t, frost=frost)
        # spargisale gia' inclinato e che versa dal primo fotogramma (tappo verso la pentola: angolo negativo)
        ang = -2.3
        mx, my = P.mouth_point(800, 620, ang, 120)
        P.falling_grains(cr, t, s - 1.5, (mx, my), surf, n=60, gap=0.07)
        P.shaker(cr, 800, 620, ang)
        th = pr.get("thermo")
        if payoff:
            cr.restore()
        if th:
            a0, a1 = ctx.at(par, th.get("start", 0)), ctx.at(par, th.get("end", 3))
            k = E.ease(E.prog(t, a0, a1))
            v = E.lerp(th.get("from", 0), th.get("to", -10), k)
            E.thermo_pill(cr, 300, 770, f"{v:.0f} °C".replace("-", "−"), t, s - 1, hot=0.1)
        E.title(cr, spec["title"], t, s_title, y=250, size=spec.get("title_size", 92))
        st = spec.get("stamp")
        if st:
            E.stamp(cr, st.get("text", "FALSO MITO"), 540, 610, t, ctx.at(par, st.get("at")), size=104, color=stamp_col)
        return
    if pr.get("appliance") == "microwave":
        on = E.ease(E.prog(t, s + 0.3, s + 0.8))
        P.microwave(cr, 540, 1000, 860, 560, t, on=on, heat=0.55 * E.ease(E.prog(t, s + 0.5, s + 4)))
        E.title(cr, spec["title"], t, s, y=250, size=spec.get("title_size", 92))
        st = spec.get("stamp")
        if st:
            E.stamp(cr, st.get("text", "FALSO MITO"), 540, 610, t, ctx.at(par, st.get("at")), size=104)
        return
    liq = None
    if pr.get("liquid") == "sugo":
        liq = ((0.82, 0.20, 0.13), (0.62, 0.12, 0.08))
    ix0, ix1, surf, bot = P.kitchen_pot(cr, t, top=840, liquid=liq)
    if pr.get("pasta"):
        cr.save()
        E.rounded_rect(cr, ix0, surf - 200, ix1 - ix0, bot - surf + 200, 18)
        cr.clip()
        P.spaghetti(cr, ix0, ix1, bot, t, height=330)
        cr.restore()
    oil_amount = 0.0
    pour = pr.get("pour")
    if pour:
        ang = E.lerp(0.0, -2.3, E.ease(E.prog(t, s + 0.3, s + 0.9)))
        if pour == "oil":
            mx, my = P.mouth_point(770, 640, ang, 158)
            P.oil_stream(cr, t, s + 0.85, s + 3.0, (mx, my), surf)
            oil_amount = E.ease(E.prog(t, s + 1.0, s + 3.2))
            P.oil_slick(cr, ix0, ix1, surf, t, oil_amount)
            P.pot_rim(cr, 540, 840, 560)
            P.oil_bottle(cr, 770, 640, ang)
        else:
            mx, my = P.mouth_point(760, 660, ang, 120)
            P.falling_grains(cr, t, s + 0.8, (mx, my), surf)
            P.pot_rim(cr, 540, 840, 560)
            P.shaker(cr, 760, 660, ang, label=pr.get("label", "SALE"))
    else:
        P.pot_rim(cr, 540, 840, 560)
    E.title(cr, spec["title"], t, s, y=250, size=spec.get("title_size", 92))
    st = spec.get("stamp")
    if st:
        E.stamp(cr, st.get("text", "FALSO MITO"), 540, 620, t, ctx.at(par, st.get("at")), size=104, color=stamp_col)


# ---------------------------------------------------------------- LENS
_FIELDS = {}


def lens(cr, t, ctx, par, spec):
    """Lente d'ingrandimento sull'acqua. Strati opzionali: oil, pasta, starch, escape."""
    s = scene_start(ctx, par)
    E.background(cr)
    E.title(cr, spec["title"], t, s)
    cx, cy, r = LENS
    surface = SURF if spec.get("surface", True) else None
    layers = {l["kind"]: l for l in spec.get("layers", [])}
    pasta_y = cy + 170
    excl = [(cx - r - 50, pasta_y - 60, cx + r + 50, pasta_y + 60)] if "pasta" in layers else []
    if "ice" in layers:  # il liquido sta solo sotto il reticolo del ghiaccio
        excl.append((cx - r - 100, cy - r - 100, cx + r + 100, cy - r + 70 + 4 * 86 * 0.87 - 10))
    key = (par, bool(surface), len(excl))
    if key not in _FIELDS:
        _FIELDS[key] = molecule_field(11 + par * 7, surface=surface, exclude=excl)
    field = _FIELDS[key]

    p_open = 1.0 if spec.get("no_open") else E.ease(E.prog(t, s, s + 0.45))
    rr = E.lerp(40, r, p_open)
    cr.save()
    cr.arc(cx, cy, rr, 0, 2 * math.pi)
    cr.clip()
    if spec.get("bg"):
        import cairo as _c
        h = spec["bg"].lstrip("#")
        bc = tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
        g = _c.LinearGradient(0, cy - r, 0, cy + r)
        g.add_color_stop_rgb(0, *[min(1, c * 1.12) for c in bc])
        g.add_color_stop_rgb(1, *[c * 0.85 for c in bc])
        cr.set_source(g)
        cr.paint()
    else:
        water_bg(cr, surface, t)
    if spec.get("tint"):
        h = spec["tint"].lstrip("#")
        tc = tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
        cr.set_source_rgba(*tc, spec.get("tint_alpha", 0.45))
        cr.paint()

    heat = spec.get("heat", 0.3)
    amp = E.lerp(6, 22, heat)
    # molecole d'acqua
    esc = layers.get("escape")
    esc_ids = set()
    if esc and surface is not None:
        top = sorted(range(len(field)), key=lambda i: field[i]["y"])[:12]
        esc_ids = set(random.Random(5).sample(top, 5))
    tesc = ctx.at(par, esc.get("at")) if esc else None
    fld = layers.get("field")
    falign, fs = 0.0, 1.0
    if fld:
        tf = ctx.at(par, fld.get("at"))
        falign = E.ease(E.prog(t, tf, tf + 0.8))
        half = max(1.0, fld.get("period", 1.2))  # mai piu' di un'inversione al secondo
        # inversione FLUIDA (coseno): niente scatti, niente lampi
        fs = math.cos(math.pi * max(0.0, t - tf) / half)
    lidl = layers.get("lid")
    wpos = []
    hide_water = spec.get("water", True) is False
    for i, m in enumerate(field):
        x, y, a = jiggle(m, t, amp)
        if falign > 0:
            target = math.pi * (1 - fs) / 2  # 0 con + in alto, pi con + in basso
            da = (target - a + math.pi) % (2 * math.pi) - math.pi
            a = a + da * falign * 0.85
        if i in esc_ids:
            if lidl:
                # col coperchio: salgono, sbattono e ricadono (ciclo continuo)
                ph = ((t - tesc) * 0.6 + (i % 5) * 0.2) % 1.0 if t > tesc else 0.0
                # rimbalzano SOTTO il coperchio (cy - r + 70): mai attraverso
                hop = math.sin(ph * math.pi) * max(0.0, min(230, y - (cy - r + 70) - 35))
                y -= hop
            else:
                k = E.prog(t, tesc + (i % 5) * 0.25, tesc + (i % 5) * 0.25 + 1.4)
                y -= E.ease(k) * 420
        wpos.append((x, y))
        if not hide_water:
            P.water_molecule(cr, x, y, 0.95, a)

    # zuccheri: anelli che trattengono l'acqua (con "bind_at" compaiono i legami verso le molecole vicine)
    sug = layers.get("sugar")
    if sug:
        ts0 = ctx.at(par, sug.get("at", 0.0))
        tb = ctx.at(par, sug["bind_at"]) if sug.get("bind_at") else None
        rnd = random.Random(91)
        spots = []
        while len(spots) < sug.get("n", 11):
            px, py = rnd.uniform(cx - r + 60, cx + r - 60), rnd.uniform(cy - r + 60, cy + r - 60)
            if math.hypot(px - cx, py - cy) < r - 60 and all(math.hypot(px - a, py - b) > 120 for a, b in spots):
                if not (layers.get("microbe") and math.hypot(px - (cx + 20), py - (cy + 70)) < 170):
                    spots.append((px, py))
        for j, (px, py) in enumerate(spots):
            k = E.ease(E.prog(t, ts0 + j * 0.05, ts0 + 0.4 + j * 0.05))
            if k <= 0:
                continue
            x, y = px + 6 * math.sin(t * 2.2 + j), py + 6 * math.cos(t * 1.9 + j)
            if tb is not None:
                kb = E.ease(E.prog(t, tb + j * 0.04, tb + 0.6 + j * 0.04))
                if kb > 0 and wpos:
                    near = sorted(wpos, key=lambda q: (q[0] - x) ** 2 + (q[1] - y) ** 2)[:3]
                    cr.set_source_rgba(1, 1, 1, 0.85 * kb)
                    cr.set_line_width(4)
                    cr.set_dash([7, 6])
                    for qx, qy in near:
                        cr.move_to(x, y)
                        cr.line_to(E.lerp(x, qx, kb), E.lerp(y, qy, kb))
                    cr.stroke()
                    cr.set_dash([])
            P.sugar_ring(cr, x, y, 30 * k, angle=0.3 * math.sin(t + j))

    # batterio: compare con "at", con "dry_at" perde acqua e si raggrinzisce
    mic = layers.get("microbe")
    if mic:
        tm0 = ctx.at(par, mic.get("at", 0.0))  # noqa
        k = E.ease_out_back(E.prog(t, tm0, tm0 + 0.45))
        td = ctx.at(par, mic["dry_at"]) if mic.get("dry_at") else None
        shr = E.ease(E.prog(t, td, td + 2.2)) if td is not None else 0.0
        mx, my = cx + 20, cy + 70
        if k > 0:
            if td is not None and t > td:
                for j in range(7):
                    kk = E.ease(E.prog(t, td + j * 0.18, td + 1.4 + j * 0.18))
                    ang = j * 2 * math.pi / 7 + 0.4
                    P.water_molecule(cr, mx + math.cos(ang) * E.lerp(30, 230, kk), my + math.sin(ang) * E.lerp(20, 200, kk), 0.8, ang)
            P.microbe(cr, mx, my, scale=1.5 * k, shrink=shr, t=t)

    # catene di amido: disordinate e morbide; con "align_at" si riordinano e si irrigidiscono, con "melt_at" si sciolgono
    ch = layers.get("chains")
    if ch:
        ta = ctx.at(par, ch["align_at"]) if ch.get("align_at") else None
        tmc = ctx.at(par, ch["melt_at"]) if ch.get("melt_at") else None
        ka = E.ease(E.prog(t, ta, ta + 1.6)) if ta is not None else float(ch.get("start_aligned", 0))
        km = E.ease(E.prog(t, tmc, tmc + 1.6)) if tmc is not None else 0.0
        k = ka * (1 - km)
        for j in range(6):
            pts = []
            for b in range(10):
                bx = cx - 290 + b * 64
                ph = j * 1.7
                y_dis = cy - 220 + j * 85 + 60 * math.sin(bx * 0.018 + ph) + 35 * math.sin(bx * 0.043 + ph * 2 + t * 1.5)
                y_ord = cy - 120 + j * 46 + 3 * math.sin(t * 4 + b + j)
                x = E.lerp(bx + 10 * math.sin(t * 2 + b + j), cx - 260 + b * 58, k)
                pts.append((x, E.lerp(y_dis, y_ord, k)))
            cr.set_source_rgb(*E.INK)
            cr.set_line_width(7)
            for b, (x, y) in enumerate(pts):
                (cr.move_to if b == 0 else cr.line_to)(x, y)
            cr.stroke()
            for x, y in pts:
                E.circle(cr, x, y, 15, (0.97, 0.92, 0.78), lw=4)
        if k > 0.05:
            cr.set_source_rgba(1, 1, 1, 0.5 * k)
            cr.set_line_width(3)
            cr.set_dash([6, 8])
            for j in range(5):
                yy = cy - 120 + j * 46 + 23
                cr.move_to(cx - 280, yy)
                cr.line_to(cx + 280, yy)
            cr.stroke()
            cr.set_dash([])

    # ioni H+ (acidita'): con "neutralize_at" spariscono uno dopo l'altro
    ion = layers.get("ions")
    if ion:
        tn = ctx.at(par, ion["neutralize_at"]) if ion.get("neutralize_at") else None
        ti0 = ctx.at(par, ion.get("at", 0.0))
        rnd = random.Random(101)
        for j in range(ion.get("n", 9)):
            px = cx - r + 80 + rnd.uniform(0, 2 * r - 160)
            py = cy - r + 90 + rnd.uniform(0, 2 * r - 180)
            if math.hypot(px - cx, py - cy) > r - 50:
                px, py = cx + (px - cx) * 0.6, cy + (py - cy) * 0.6
            a = E.ease(E.prog(t, ti0 + j * 0.06, ti0 + 0.4 + j * 0.06))
            if tn is not None:
                a *= 1 - E.ease(E.prog(t, tn + j * 0.15, tn + 0.5 + j * 0.15))
            if a > 0.01:
                P.h_ion(cr, px + 8 * math.sin(t * 3 + j), py + 8 * math.cos(t * 2.6 + j), alpha=a, scale=E.lerp(0.6, 1.0, a))

    # etilene: gas che sale dal basso (dalla banana) e attraversa la lente
    ety = layers.get("ethylene")
    if ety:
        te0 = ctx.at(par, ety.get("at", 0.0))
        rnd = random.Random(121)
        for j in range(ety.get("n", 10)):
            bx = cx - r + 70 + rnd.uniform(0, 2 * r - 140)
            if t < te0:
                continue
            ph = ((t - te0) * 0.28 + j / 10) % 1.0
            k = min(1.0, (t - te0) * 1.5)
            yb = E.lerp(cy + r + 40, cy - r - 40, ph)
            P.ethylene(cr, bx + 18 * math.sin(t * 1.6 + j), yb, 0.95, angle=0.5 * math.sin(t * 0.9 + j), alpha=k)

    # mela: polpa in basso; l'ossigeno scende (o2_at) e la imbrunisce (brown_at); col limone (lemon_at) arrivano H+ e l'ossigeno rimbalza
    ap = layers.get("apple")
    if ap:
        band_y = cy + 150
        to = ctx.at(par, ap["o2_at"]) if ap.get("o2_at") is not None else None
        tb = ctx.at(par, ap["brown_at"]) if ap.get("brown_at") is not None else None
        tl = ctx.at(par, ap["lemon_at"]) if ap.get("lemon_at") is not None else None
        E.rounded_rect(cr, cx - r - 40, band_y, 2 * r + 80, 260, 30)
        fl = ap.get("flesh")
        cr.set_source_rgb(*((int(fl[1:3], 16) / 255, int(fl[3:5], 16) / 255, int(fl[5:7], 16) / 255) if fl else (0.98, 0.95, 0.80)))
        cr.fill_preserve()
        cr.set_source_rgb(0.80, 0.72, 0.45)
        cr.set_line_width(6)
        cr.stroke()
        rnd = random.Random(131)
        brown = E.ease(E.prog(t, tb, tb + 2.5)) if tb is not None else float(ap.get("start_brown", 0))
        if brown > 0.02:
            E.rounded_rect(cr, cx - r - 40, band_y, 2 * r + 80, 70, 30)
            cr.set_source_rgba(0.62, 0.40, 0.18, 0.55 * brown)
            cr.fill()
        for j in range(22):
            px = cx - r + 30 + j * (2 * r - 60) / 21 + rnd.uniform(-10, 10)
            py = band_y + 14 + rnd.uniform(0, 50)
            rr0 = rnd.uniform(22, 40) * (0.4 + 0.6 * brown)
            if brown > 0.02:
                E.circle(cr, px, py, rr0, (0.45, 0.25, 0.10), lw=0, alpha=0.85 * brown)
        lem = E.ease(E.prog(t, tl, tl + 0.8)) if tl is not None else 0.0
        if lem > 0:
            rnd2 = random.Random(141)
            for j in range(8):
                px = cx - r + 70 + j * (2 * r - 140) / 7
                py = band_y - 45 + 8 * math.sin(t * 3 + j)
                P.h_ion(cr, px, E.lerp(cy - r - 40, py, E.ease(E.prog(t, tl + j * 0.08, tl + 0.8 + j * 0.08))), alpha=lem, scale=0.75)
        if to is not None and t > to:
            rnd3 = random.Random(151)
            for j in range(7):
                ox = cx - r + 80 + rnd3.uniform(0, 2 * r - 160)
                ph = ((t - to) * 0.45 + j / 7) % 1.0
                if lem > 0.5:
                    # rimbalza prima di toccare la polpa
                    d = math.sin(ph * math.pi)
                    oy = E.lerp(cy - r + 40, band_y - 110, d)
                else:
                    oy = E.lerp(cy - r + 40, band_y + 10, min(1.0, ph * 1.3))
                P.o2(cr, ox + 10 * math.sin(t * 2 + j), oy, 0.9, angle=0.6 * math.sin(t + j), alpha=min(1.0, (t - to) * 2))

    # zolfo (albume) + ferro (tuorlo) che, con react_at, si uniscono in solfuro di ferro verdastro
    fes = layers.get("fes")
    if fes:
        ts0 = ctx.at(par, fes.get("at", 0.0))
        tr = ctx.at(par, fes["react_at"]) if fes.get("react_at") is not None else None
        rnd = random.Random(161)
        for j in range(7):
            x0 = cx - r + 90 + j * (2 * r - 180) / 6
            ys, yf = cy - 200 + rnd.uniform(-20, 20), cy + 200 + rnd.uniform(-20, 20)
            a = E.ease(E.prog(t, ts0 + j * 0.06, ts0 + 0.4 + j * 0.06))
            k = E.ease(E.prog(t, tr + j * 0.12, tr + 1.2 + j * 0.12)) if tr is not None else 0.0
            ym = cy + 40 * math.sin(j)
            sx, sy = x0 - 18 * k + 6 * math.sin(t * 2 + j), E.lerp(ys, ym, k)
            fx, fy = x0 + 18 * k + 6 * math.cos(t * 2 + j), E.lerp(yf, ym, k)
            if a <= 0:
                continue
            if k > 0.95:
                E.circle(cr, x0, ym, 40, (0.42, 0.50, 0.30), lw=0, alpha=0.6 * a)
            P.atom_tag(cr, sx, sy, "S", (0.98, 0.86, 0.25), alpha=a)
            P.atom_tag(cr, fx, fy, "Fe", (0.72, 0.38, 0.20), alpha=a)

    # clorofilla: verde brillante; con olive_at perde il magnesio e diventa verde oliva
    chl = layers.get("chloro")
    if chl:
        to = ctx.at(par, chl["olive_at"]) if chl.get("olive_at") is not None else None
        rnd = random.Random(171)
        for j in range(chl.get("n", 9)):
            px = cx - 210 + (j % 3) * 210 + rnd.uniform(-20, 20)
            py = cy - 200 + (j // 3) * 200 + rnd.uniform(-15, 15)
            ko = E.ease(E.prog(t, to + j * 0.12, to + 1.4 + j * 0.12)) if to is not None else 0.0
            P.chlorophyll(cr, px + 6 * math.sin(t * 2 + j), py + 6 * math.cos(t * 1.7 + j), k_olive=ko, scale=1.4)
            if to is not None and 0.2 < ko < 0.98:
                mk = E.prog(t, to + j * 0.12 + 0.4, to + j * 0.12 + 1.6)
                P.atom_tag(cr, px + mk * 120, py - mk * 160, "Mg", (0.80, 0.85, 0.90), r=18, alpha=1 - mk)

    # batteri che si moltiplicano (grow_at); con stop_at il freddo li ferma
    mic2 = layers.get("microbes")
    if mic2:
        tg = ctx.at(par, mic2.get("grow_at", 0.0))
        tsx = ctx.at(par, mic2["stop_at"]) if mic2.get("stop_at") is not None else None
        tend = tsx if (tsx is not None and t > tsx) else t
        n = 2 + int(14 * E.clamp((tend - tg) / 3.0)) if tend > tg else 2
        rnd = random.Random(181)
        for j in range(n):
            px = cx + rnd.uniform(-r + 90, r - 90)
            py = cy + rnd.uniform(-r + 90, r - 90)
            if math.hypot(px - cx, py - cy) > r - 70:
                continue
            P.microbe(cr, px, py, scale=0.55, t=t if tsx is None or t < tsx else tsx, angle=rnd.uniform(-1, 1))

    # schiuma: bolle di amido che salgono; "wood" = cucchiaio di legno in alto che le fa scoppiare finché non si scalda (hot_at)
    fo = layers.get("foam")
    if fo:
        has_wood = fo.get("wood", False)
        th_ = ctx.at(par, fo["hot_at"]) if fo.get("hot_at") is not None else None
        wood_ok = has_wood and (th_ is None or t < th_)
        wy = cy - r + 150
        rnd = random.Random(191)
        for j in range(14):
            bx = cx - r + 70 + rnd.uniform(0, 2 * r - 140)
            ph = ((t * 0.35) + j / 14) % 1.0
            by = E.lerp(cy + r - 30, cy - r - 20, ph)
            rr_b = 22 + 14 * math.sin(j)
            if wood_ok and by < wy + 50:
                if by > wy - 10:
                    for k in range(6):
                        a = k * math.pi / 3
                        cr.move_to(bx + math.cos(a) * 16, wy + 50 + math.sin(a) * 16)
                        cr.line_to(bx + math.cos(a) * 30, wy + 50 + math.sin(a) * 30)
                    cr.set_source_rgba(1, 1, 1, 0.9)
                    cr.set_line_width(4)
                    cr.stroke()
                continue
            E.circle(cr, bx, by, rr_b, (1, 0.99, 0.94), lw=3, alpha=0.85)
        if has_wood:
            E.rounded_rect(cr, cx - r - 30, wy, 2 * r + 60, 46, 22)
            cr.set_source_rgb(0.72, 0.50, 0.28)
            cr.fill_preserve()
            cr.set_source_rgb(*E.INK)
            cr.set_line_width(5)
            cr.stroke()

    # aromi: molecole colorate prodotte dal frutto; con stop_at la produzione cala (fino a keep)
    ar = layers.get("aroma")
    if ar:
        tst = ctx.at(par, ar["stop_at"]) if ar.get("stop_at") is not None else None
        keep = ar.get("keep", 0.35)
        rnd = random.Random(201)
        cols = [(0.98, 0.55, 0.20), (0.95, 0.30, 0.55), (0.55, 0.40, 0.95), (0.98, 0.80, 0.20)]
        frac = 1.0 - (1 - keep) * E.ease(E.prog(t, tst, tst + 2.0)) if tst is not None else float(ar.get("level", 1.0))
        total = 18
        for j in range(total):
            if j >= round(total * frac):
                continue
            bx = cx - r + 70 + rnd.uniform(0, 2 * r - 140)
            ph = ((t * 0.25) + j / total) % 1.0
            by = E.lerp(cy + r - 20, cy - r + 20, ph)
            E.circle(cr, bx + 12 * math.sin(t * 2 + j), by, 16, cols[j % 4], lw=3, alpha=min(1.0, 1.2 - ph))

    # olio su foglia: "leaf" in basso; se wet l'olio rimbalza sull'acqua, se asciutta si stende (at)
    lf = layers.get("leaf")
    if lf:
        band_y = cy + 150
        E.rounded_rect(cr, cx - r - 40, band_y, 2 * r + 80, 260, 30)
        cr.set_source_rgb(0.40, 0.72, 0.32)
        cr.fill_preserve()
        cr.set_source_rgb(0.20, 0.45, 0.18)
        cr.set_line_width(6)
        cr.stroke()
        wet = lf.get("wet", False)
        if wet:
            for j in range(9):
                E.circle(cr, cx - r + 70 + j * (2 * r - 140) / 8, band_y - 8, 34, (0.60, 0.82, 0.98), lw=3, alpha=0.9)
        to_ = ctx.at(par, lf.get("at", 0.0))
        for j in range(7):
            k = E.ease(E.prog(t, to_ + j * 0.15, to_ + 1.2 + j * 0.15))
            if k <= 0:
                continue
            ox = cx - r + 90 + j * (2 * r - 180) / 6
            if wet:
                d = math.sin(k * math.pi)
                oy = E.lerp(cy - r + 60, band_y - 80, d if k < 0.5 else 1 - (k - 0.5) * 0.4)
                oy = E.lerp(cy - r + 60, band_y - 70, min(1.0, k * 2)) - (max(0.0, k - 0.5) * 2) * 160
            else:
                oy = E.lerp(cy - r + 60, band_y - 14, k)
            P.oil_molecule(cr, ox, oy, 0.95, angle=0.2 * math.sin(t + j) if wet else 0.0)

    # ghiaccio: reticolo ordinato nella meta' alta della lente; con "melt_at" si smonta dal basso
    ice = layers.get("ice")
    if ice:
        tm = ctx.at(par, ice["melt_at"]) if ice.get("melt_at") else None
        ions_at = ctx.at(par, ice["ions_at"]) if ice.get("ions_at") else None
        rows_n, cols_n, sp = 4, 7, 86
        for rr_ in range(rows_n):
            for cc in range(cols_n):
                bx = cx - 3 * sp + cc * sp + (sp / 2 if rr_ % 2 else 0) - (sp / 4)
                by = cy - r + 70 + rr_ * sp * 0.87
                ang = 0.0 if (rr_ + cc) % 2 == 0 else math.pi
                x, y = bx + 2 * math.sin(t * 6 + cc + rr_), by
                if tm is not None:
                    order = (rows_n - 1 - rr_) * 0.35 + (cc % 3) * 0.12
                    k = E.ease(E.prog(t, tm + order, tm + order + 1.4))
                    x += k * 40 * math.sin(cc * 1.7 + rr_)
                    y += k * (140 + 30 * cc % 3)
                    ang += k * 2.0 * math.sin(t * 3 + cc)
                P.water_molecule(cr, x, y, 0.85, ang)
        # legami del reticolo (spariscono mentre fonde)
        if tm is None or t < tm + 0.6:
            alpha = 1.0 if tm is None else 1 - E.prog(t, tm, tm + 0.6)
            cr.set_source_rgba(1, 1, 1, 0.5 * alpha)
            cr.set_line_width(3)
            cr.set_dash([8, 8])
            for rr_ in range(rows_n):
                y = cy - r + 70 + rr_ * sp * 0.87
                cr.move_to(cx - 3.5 * sp, y)
                cr.line_to(cx + 3.5 * sp, y)
            cr.stroke()
            cr.set_dash([])
        if ions_at is not None:
            rnd = random.Random(44)
            for j in range(6):
                k = E.ease(E.prog(t, ions_at + j * 0.15, ions_at + 1.0 + j * 0.15))
                if k <= 0:
                    continue
                ix = cx - 250 + j * 100
                iy = E.lerp(cy + r + 60, cy - r + 190 + (j % 2) * 60, k)
                P.E.circle  # noqa (riferimento per chiarezza)
                import props as _P  # noqa
                ion_kind = "na" if j % 2 == 0 else "cl"
                E.circle(cr, ix, iy, 24 if ion_kind == "na" else 32, P.__dict__.get("NA_COL", (0.58, 0.40, 0.92)) if ion_kind == "na" else (0.30, 0.80, 0.45), lw=4)
                E.outlined_text(cr, "+" if ion_kind == "na" else "−", ix, iy + 12, 36, fill=E.WHITE, lw=0)

    # etanolo: molecole di alcol mescolate all'acqua; con "rise_at" salgono ed escono dalla superficie
    eth = layers.get("ethanol")
    if eth:
        tr = ctx.at(par, eth["rise_at"]) if eth.get("rise_at") else None
        rnd = random.Random(61)
        for j in range(eth.get("n", 7)):
            bx = cx - 280 + j * 95 + rnd.uniform(-20, 20)
            by = cy + rnd.uniform(-40, 230)
            x, y = bx + 8 * math.sin(t * 3 + j), by + 6 * math.cos(t * 2.5 + j)
            if tr is not None and j % 2 == 0:
                k = E.ease(E.prog(t, tr + j * 0.18, tr + j * 0.18 + 1.6))
                y = E.lerp(y, (surface or cy - r) - 140 - (j % 3) * 50, k)
            P.ethanol(cr, x, y, 0.95, angle=0.3 * math.sin(t + j))
    # anidride carbonica che sale e scappa dalla superficie (bottiglia aperta)
    gas = layers.get("co2")
    if gas:
        tg0 = ctx.at(par, gas.get("at", 0.0))
        rnd = random.Random(81)
        for j in range(12):
            bx = cx - r + 60 + rnd.uniform(0, 2 * r - 120)
            if gas.get("from_zero") and t < tg0:
                continue
            ph = ((t - tg0) * 0.35 + j / 12) % 1.0 if t > tg0 else (j / 12) * 0.3
            yb = E.lerp(cy + r - 40, (surface or cy - r) - 260, ph)
            P.co2(cr, bx + 10 * math.sin(t * 2 + j), yb, 0.85, angle=0.4 * math.sin(t + j))

    # coperchio in cima alla lente
    if lidl:
        tl = ctx.at(par, lidl.get("at", 0.0))
        k = E.ease(E.prog(t, tl, tl + 0.5))
        if k > 0:
            ly = E.lerp(cy - r - 80, cy - r + 70, k)
            E.rounded_rect(cr, cx - r - 20, ly - 40, 2 * r + 40, 40, 10)
            cr.set_source_rgb(*E.STEEL)
            cr.fill_preserve()
            cr.set_source_rgb(*E.INK)
            cr.set_line_width(6)
            cr.stroke()

    # olio: molecole grasse che salgono e si raccolgono sopra l'acqua
    oil = layers.get("oil")
    if oil and surface is not None:
        t0 = ctx.at(par, oil.get("at"))
        rnd = random.Random(21)
        for j in range(7):
            k = E.ease(E.prog(t, t0 + j * 0.12, t0 + 1.6 + j * 0.12))
            sx = cx - 300 + j * 100 + rnd.uniform(-20, 20)
            sy0 = cy + 250 - rnd.uniform(0, 120)
            ty = surface - 28 + 6 * math.sin(t * 3 + j)
            x = sx + 8 * math.sin(t * 2 + j)
            y = E.lerp(sy0, ty, k)
            if k > 0:
                P.oil_molecule(cr, x, y, 0.95, angle=0.15 * math.sin(t + j))
        if oil.get("repel_label_at"):
            pass

    # spaghetto in primo piano
    pasta = layers.get("pasta")
    if pasta:
        pp = E.ease(E.prog(t, ctx.at(par, pasta.get("at", 0.1)), ctx.at(par, pasta.get("at", 0.1)) + 0.5))
        if pp > 0:
            E.rounded_rect(cr, cx - r - 40, pasta_y - 45 + (1 - pp) * 300, 2 * r + 80, 90, 45)
            rod_col = (0.35, 0.70, 0.30) if pasta.get("veg") else P.PASTA
            rod_dark = (0.20, 0.45, 0.18) if pasta.get("veg") else P.PASTA_DARK
            if pasta.get("rice"):
                rod_col, rod_dark = (0.99, 0.98, 0.93), (0.75, 0.72, 0.60)
            cr.set_source_rgb(*rod_col)
            cr.fill_preserve()
            cr.set_source_rgb(*rod_dark)
            cr.set_line_width(5)
            cr.stroke()
    # amido che esce dalla pasta e si gonfia (colla)
    st = layers.get("starch")
    if st and pasta:
        t0 = ctx.at(par, st.get("at"))
        tg = ctx.at(par, st.get("glue_at", st.get("at")), t0 + 1.5)
        rnd = random.Random(31)
        for j in range(16):
            k = E.prog(t, t0 + j * 0.08, t0 + 1.2 + j * 0.08)
            if k <= 0:
                continue
            gx = cx - r + 40 + j * (2 * r - 80) / 15 + rnd.uniform(-10, 10)
            gy = pasta_y - 40 - E.ease(k) * rnd.uniform(30, 90)
            swell = E.ease(E.prog(t, tg, tg + 1.2))
            wash = E.ease(E.prog(t, ctx.at(par, st["wash_at"]) + j * 0.05, ctx.at(par, st["wash_at"]) + 1.2 + j * 0.05)) if st.get("wash_at") else 0.0
            if wash >= 0.99:
                continue
            P.starch_grain(cr, gx + wash * 60 * math.sin(j), gy - wash * 420, (9 + 14 * swell), alpha=1 - wash)
        swell = E.ease(E.prog(t, tg, tg + 1.2))
        if st.get("wash_at"):
            swell *= 1 - E.ease(E.prog(t, ctx.at(par, st["wash_at"]), ctx.at(par, st["wash_at"]) + 1.0))
        if swell > 0:
            E.rounded_rect(cr, cx - r - 40, pasta_y - 70, 2 * r + 80, 40, 20)
            cr.set_source_rgba(*P.STARCH, 0.55 * swell)
            cr.fill()
    # vitamine dentro la verdura che, con "leach_at", escono nell'acqua (amount = quanta parte esce)
    vit = layers.get("vitamins")
    if vit and layers.get("pasta"):
        tl = ctx.at(par, vit["leach_at"]) if vit.get("leach_at") else None
        amount = vit.get("amount", 0.5)
        rnd = random.Random(71)
        nv = 10
        for j in range(nv):
            vx = cx - r + 50 + j * (2 * r - 100) / (nv - 1)
            vy = pasta_y
            leaves = j < round(nv * amount)
            if tl is not None and leaves:
                k = E.ease(E.prog(t, tl + j * 0.1, tl + 1.4 + j * 0.1))
                vx += k * rnd.uniform(-60, 60)
                vy -= k * rnd.uniform(140, 260)
            P.vitamin(cr, vx, vy, 20)
    cr.restore()
    E.lens_frame(cr, cx, cy, rr)
    if fld and falign > 0:
        P.field_plates(cr, cx, cy, r, fs, alpha=falign)
    th = spec.get("thermo")
    if th:
        a0 = ctx.at(par, th.get("start", 0))
        a1 = ctx.at(par, th.get("end", 1.5))
        k = E.ease(E.prog(t, a0, a1))
        val = int(E.lerp(th.get("from", 20), th.get("to", 100), k))
        E.thermo_pill(cr, 540, 1270, f"{val} °C", t, a0, hot=k)
    labels(cr, t, ctx, par, spec.get("labels"))


# ---------------------------------------------------------------- POT
def pot_scene(cr, t, ctx, par, spec):
    """Pentola con pasta: strato d'olio, pasta che si incolla, mestolo che gira."""
    s = scene_start(ctx, par)
    E.background(cr)
    E.title(cr, spec["title"], t, s)
    top, w, h = 760, 600, 460
    ix0, ix1, surf, bot = P.kitchen_pot(cr, t, top=top, w=w, h=h, water_level=0.7)
    oil_at = spec.get("oil_at")
    oil_amount = 1.0 if oil_at == "always" else (E.ease(E.prog(t, ctx.at(par, oil_at), ctx.at(par, oil_at) + 1.0)) if oil_at else 0)
    clump = E.ease(E.prog(t, ctx.at(par, spec["clump_at"]), ctx.at(par, spec["clump_at"]) + 1.0)) if spec.get("clump_at") else 0
    sep = 0.0
    if spec.get("stir_at"):
        ts = ctx.at(par, spec["stir_at"])
        sep = E.ease(E.prog(t, ts, ts + 0.8))
        clump *= 1 - sep
    cr.save()
    E.rounded_rect(cr, ix0, surf - 260, ix1 - ix0, bot - surf + 260, 18)
    cr.clip()
    # pasta cotta: completamente sommersa (coerente con 'l'olio non la tocca')
    h_sub = (bot - surf) - 45 if spec.get("submerged", True) else 360
    P.spaghetti(cr, ix0, ix1, bot, t, n=16, clump=clump, separate=sep, height=h_sub)
    # bolle d'ebollizione
    rnd = random.Random(4)
    for j in range(10):
        ph = (t * 0.5 + j * 0.1) % 1.0
        bx = rnd.uniform(ix0 + 30, ix1 - 30)
        P.bubble(cr, bx, E.lerp(bot - 20, surf + 10, ph), 6 + 10 * ph, 1 - ph * 0.5)
    cr.restore()
    P.oil_slick(cr, ix0, ix1, surf, t, oil_amount)
    P.pot_rim(cr, 540, top, w)
    if sep > 0:
        ang = 0.25 * math.sin((t - ctx.at(par, spec["stir_at"])) * 5)
        P.spoon(cr, 540 + 120 * math.sin((t - ctx.at(par, spec["stir_at"])) * 3), bot - 60, ang)
    labels(cr, t, ctx, par, spec.get("labels"))


# ---------------------------------------------------------------- NUMBER
def number(cr, t, ctx, par, spec):
    s = scene_start(ctx, par)
    E.background(cr)
    E.title(cr, spec["title"], t, s, y=270, size=spec.get("title_size", 104))
    card = spec.get("card")
    if card:
        t0 = ctx.at(par, card.get("at", 0.2))
        p = E.ease_out_back(E.prog(t, t0, t0 + 0.4))
        if p > 0:
            cr.save()
            cr.translate(540, 560)
            cr.scale(p, p)
            E.rounded_rect(cr, -400, -110, 800, 220, 40)
            cr.set_source_rgb(*E.WHITE)
            cr.fill_preserve()
            cr.set_source_rgb(*E.INK)
            cr.set_line_width(7)
            cr.stroke()
            # main + sub centrati insieme, rimpiccioliti se non entrano nella scheda
            ms, ss = 92, 62
            while ms > 50:
                wm = E.text_extents(cr, card["main"], ms).x_advance
                ws = E.text_extents(cr, card.get("sub", ""), ss).x_advance
                if wm + ws + 24 <= 720:
                    break
                ms, ss = ms - 6, ss - 4
            x0 = -(wm + ws + 24) / 2
            E.outlined_text(cr, card["main"], x0, 30, ms, fill=E.INK, lw=0, anchor="left")
            E.outlined_text(cr, card.get("sub", ""), x0 + wm + 24, 30, ss, fill=E.STEEL_DARK, lw=0, anchor="left")
            cr.restore()
    big = spec.get("big")
    if big:
        t0 = ctx.at(par, big.get("at"))
        p2 = E.ease_out_back(E.prog(t, t0 - 0.3, t0 + 0.1))
        if p2 > 0:
            cr.save()
            cr.translate(540, 920)
            cr.scale(p2, p2)
            E.outlined_text(cr, big["text"], 0, 0, big.get("size", 180), fill=E.YELLOW, lw=18)
            cr.restore()
    labels(cr, t, ctx, par, spec.get("labels"))


# ---------------------------------------------------------------- CHECKLIST
def checklist(cr, t, ctx, par, spec):
    s = scene_start(ctx, par)
    E.background(cr)
    E.title(cr, spec["title"], t, s)
    if spec.get("prop") == "pasta_pot":
        ix0, ix1, surf, bot = P.kitchen_pot(cr, t, top=920, w=500, h=320)
        cr.save()
        E.rounded_rect(cr, ix0, surf - 300, ix1 - ix0, bot - surf + 300, 18)
        cr.clip()
        P.spaghetti(cr, ix0, ix1, bot, t, height=300)
        cr.restore()
        P.pot_rim(cr, 540, 920, 500)
    for i, it in enumerate(spec["items"]):
        P.check_card(cr, 540, 520 + i * 200, it["text"], it["ok"], t, ctx.at(par, it.get("at", 0.2 + i)))
    labels(cr, t, ctx, par, spec.get("labels"))


# ---------------------------------------------------------------- END
def end(cr, t, ctx, par, spec):
    s = scene_start(ctx, par)
    E.background(cr)
    p = E.ease_out_back(E.prog(t, s, s + 0.4))
    cr.save()
    cr.translate(540, 560)
    cr.scale(p, p)
    _ln = spec.get("line", "IL PROSSIMO"); E.outlined_text(cr, _ln, 0, 0, spec.get("line_size", 100 if len(_ln) <= 16 else int(1500 / len(_ln))), fill=E.WHITE, lw=14)
    cr.restore()
    st_txt = spec.get("stamp", "FALSO MITO")
    st_size = 120
    while st_size > 70 and E.text_extents(cr, st_txt, st_size).x_advance > 780:
        st_size -= 6
    E.stamp(cr, st_txt, 540, 760, t, s + 0.4, size=st_size)
    tg = ctx.at(par, spec.get("follow_at", 0.2))
    handle = spec.get("handle", "@unmillimetrosotto")
    pb = E.ease_out_back(E.prog(t, tg + 0.5, tg + 0.85))
    if pb > 0:
        press = 1 - 0.08 * math.sin(E.clamp((t - tg - 1.4) / 0.25) * math.pi)
        cr.save()
        cr.translate(540, 1060)
        cr.scale(pb * press, pb * press)
        ext = E.text_extents(cr, handle, 54)
        w = ext.x_advance + 250
        E.rounded_rect(cr, -w / 2, -75, w, 150, 75)
        cr.set_source_rgb(*E.WHITE)
        cr.fill_preserve()
        cr.set_source_rgb(*E.INK)
        cr.set_line_width(7)
        cr.stroke()
        E.outlined_text(cr, handle, -w / 2 + 42, 19, 54, fill=E.INK, lw=0, anchor="left")
        bx = w / 2 - 105
        E.rounded_rect(cr, bx - 75, -48, 150, 96, 48)
        cr.set_source_rgb(0.25, 0.4, 0.98)
        cr.fill()
        E.outlined_text(cr, "SEGUI", bx, 18, 40, fill=E.WHITE, lw=0)
        cr.restore()


def section(cr, t, ctx, par, spec):
    """Sezione di un cibo: banda esterna scaldata dalle microonde, poi il calore entra per conduzione."""
    s = scene_start(ctx, par)
    E.background(cr)
    E.title(cr, spec["title"], t, s)
    x0, y0, w, h = 140, 520, 800, 560
    t_pen = ctx.at(par, spec.get("penetrate_at", 0.2))
    t_con = ctx.at(par, spec.get("conduct_at"), t_pen + 3) if spec.get("conduct_at") else None
    pen = E.ease(E.prog(t, t_pen, t_pen + 0.8))
    con = E.ease(E.prog(t, t_con, t_con + 3.0)) if t_con else 0.0
    depth = spec.get("depth_px", 110)
    cold, hot = (0.33, 0.62, 0.95), (0.95, 0.35, 0.22)
    # griglia di celle: temperatura = funzione della distanza dal bordo
    n = 24
    cw, ch = w / n, h / (n * h / w)
    rows = int(h / cw)
    for i in range(n):
        for j in range(rows):
            cxp, cyp = x0 + (i + 0.5) * cw, y0 + (j + 0.5) * cw
            dist = min(cxp - x0, x0 + w - cxp, cyp - y0, y0 + h - cyp)
            # la conduzione avanza ma NON arriva al centro: il centro resta freddo
            reach = depth * pen + (min(w, h) / 2 - depth) * con * 0.5
            k = E.clamp(1 - (dist - depth * pen * 0.6) / max(1, reach - depth * pen * 0.6 + 60)) if reach > 0 else 0
            if dist <= depth * pen:
                k = max(k, 0.85 * pen)
            col = tuple(E.lerp(c0, c1, k) for c0, c1 in zip(cold, hot))
            cr.rectangle(x0 + i * cw, y0 + j * cw, cw + 0.5, cw + 0.5)
            cr.set_source_rgb(*col)
            cr.fill()
    E.rounded_rect(cr, x0, y0, w, rows * cw, 24)
    cr.set_source_rgb(*E.INK)
    cr.set_line_width(8)
    cr.stroke()
    # quota della profondità
    if pen > 0.9 and spec.get("depth_label"):
        a = E.prog(t, t_pen + 0.8, t_pen + 1.1)
        yy = y0 - 30
        cr.move_to(x0, yy)
        cr.line_to(x0 + depth, yy)
        cr.set_source_rgba(*E.YELLOW, a)
        cr.set_line_width(6)
        cr.stroke()
        for xx in (x0, x0 + depth):
            cr.move_to(xx, yy - 14)
            cr.line_to(xx, yy + 14)
            cr.stroke()
        E.outlined_text(cr, spec["depth_label"], x0 + depth + 20, yy + 14, 44, fill=E.YELLOW, lw=8, anchor="left", alpha=a)
    # frecce di conduzione verso il centro
    if con > 0:
        mx, my = x0 + w / 2, y0 + rows * cw / 2
        for ang in (0, math.pi / 2, math.pi, 3 * math.pi / 2):
            ph = (t * 0.8) % 1.0
            d0 = E.lerp(min(w, h) / 2 - 40, 60, ph)
            px, py = mx + d0 * math.cos(ang), my + d0 * math.sin(ang)
            cr.arc(px, py, 12, 0, 2 * math.pi)
            cr.set_source_rgba(1, 0.9, 0.6, 0.9 * con)
            cr.fill()
    labels(cr, t, ctx, par, spec.get("labels"))


# ---------------------------------------------------------------- REAL (ripresa reale in apertura)
import os as _os
import subprocess as _sp
import cairo as _cairo

_CLIP_CACHE = {}


def _clip_frames(path):
    """Estrae una volta i fotogrammi del clip (PNG, 30 fps) e li tiene in cache su disco."""
    if path in _CLIP_CACHE:
        return _CLIP_CACHE[path]
    d = path + ".frames"
    if not _os.path.isdir(d) or not _os.listdir(d):
        _os.makedirs(d, exist_ok=True)
        _sp.run(["ffmpeg", "-y", "-v", "error", "-i", path, "-vf",
                 f"fps={E.FPS},scale=720:1280:force_original_aspect_ratio=increase,crop=720:1280",
                 _os.path.join(d, "f%04d.png")], check=True)
    files = sorted(_os.path.join(d, f) for f in _os.listdir(d) if f.endswith(".png"))
    _CLIP_CACHE[path] = files
    return files


def scene_end(ctx, par):
    nxt = ctx.par_start.get(par + 1)
    return nxt - 0.15 if nxt is not None else ctx.dur + 0.8


def real(cr, t, ctx, par, spec):
    """Ripresa reale (clip) a tutto schermo con titolo e timbro; nell'ultimo tratto l'inquadratura
    si stringe in un cerchio che coincide con la lente della scena dopo: il tuffo 'un millimetro sotto'."""
    s0, s1 = scene_start(ctx, par), scene_end(ctx, par)
    here = _os.path.dirname(_os.path.abspath(__file__))
    files = _clip_frames(_os.path.join(here, spec["clip"]))
    n = len(files)
    speed = min(1.0, (n - 1) / max(1.0, (s1 - s0) * E.FPS))
    idx = int(E.clamp((t - s0) * E.FPS * speed, 0, n - 1))
    img = _cairo.ImageSurface.create_from_png(files[idx])
    dive = spec.get("dive", True)
    k = E.ease(E.prog(t, s1 - 0.7, s1)) if dive else 0.0
    cx, cy, r_end = LENS
    # coordinate della scena: il frame è traslato di +60 in y, il video copre tutto lo schermo
    r = E.lerp(1250, r_end, k)
    zoom = 1.0 + 0.6 * k
    E.background(cr)
    cr.save()
    cr.arc(cx, cy, r, 0, 2 * math.pi)
    cr.clip()
    cr.translate(cx, cy)
    cr.scale(zoom, zoom)
    cr.translate(-cx, -cy)
    cr.translate(0, -60)
    cr.scale(E.W / 720, E.H / 1280)
    cr.set_source_surface(img, 0, 0)
    cr.get_source().set_filter(_cairo.FILTER_GOOD)
    cr.paint()
    cr.restore()
    if k > 0:
        E.lens_frame(cr, cx, cy, r) if r < 900 else None
    # velo scuro in alto per leggere il titolo
    g = _cairo.LinearGradient(0, -60, 0, 560)
    g.add_color_stop_rgba(0, 0, 0, 0, 0.62 * (1 - k))
    g.add_color_stop_rgba(1, 0, 0, 0, 0)
    cr.rectangle(0, -60, E.W, 620)
    cr.set_source(g)
    cr.fill()
    E.title(cr, spec["title"], t, s0 - 1.0, y=250, size=spec.get("title_size", 92))
    st = spec.get("stamp")
    if st:
        col = P.GREEN_OK if st.get("color") == "green" else None
        E.stamp(cr, st.get("text", "FALSO MITO"), 540, 610, t, ctx.at(par, st.get("at")), size=104, color=col)


# ---------------------------------------------------------------- EGG
def egg_scene(cr, t, ctx, par, spec):
    """mode "section": uovo in sezione, camera d'aria che cresce (grow_at), acqua che esce e aria che entra (pores_at).
    mode "glasses": tre bicchieri d'acqua con uovo fresco (sdraiato), di qualche settimana (in piedi), vecchio (galleggia)."""
    s = scene_start(ctx, par)
    E.background(cr)
    E.title(cr, spec["title"], t, s)
    if spec.get("mode", "section") == "section":
        cx, cy = 540, 900
        tg = ctx.at(par, spec["grow_at"]) if spec.get("grow_at") else None
        tp = ctx.at(par, spec["pores_at"]) if spec.get("pores_at") else None
        a0, a1 = spec.get("air_from", 0.07), spec.get("air_to", 0.30)
        air = E.lerp(a0, a1, E.ease(E.prog(t, tg, tg + 2.6))) if tg is not None else a0
        pin = E.ease_out_back(E.prog(t, s, s + 0.45))
        cr.save()
        cr.translate(cx, cy)
        cr.scale(pin, pin)
        cr.translate(-cx, -cy)
        P.egg_section(cr, cx, cy, air=air)
        cr.restore()
        if tp is not None and t > tp:
            for j in range(10):
                th = 2 * math.pi * (j + 0.5) / 10 + 0.15
                x, y, nx, ny = P.egg_point(th)
                ph = ((t - tp) * 0.45 + j / 10) % 1.0
                d = E.lerp(-40, 150, ph)
                al = min(1.0, (t - tp) * 2) * (1 - ph * 0.6)
                P.water_molecule(cr, cx + x + nx * d, cy + y + ny * d, 0.8, th, alpha=al)
            for j in range(5):
                th = -0.9 + j * 0.45
                x, y, nx, ny = P.egg_point(th)
                ph = ((t - tp) * 0.4 + j / 5) % 1.0
                d = E.lerp(170, -30, ph)
                al = min(1.0, (t - tp) * 2) * (1 - abs(ph - 0.5))
                E.circle(cr, cx + x + nx * d, cy + y + ny * d, 20, P.AIR, lw=4, alpha=al)
        labels(cr, t, ctx, par, spec.get("labels"))
        return
    base_y, sc, fill = 1230, 0.95, 0.8
    lvl = base_y - 480 * sc * fill
    for j, it in enumerate(spec.get("items", [])):
        gx = 220 + j * 320
        es = 1.45
        ta = ctx.at(par, it.get("at", 0.2 + j))
        k = E.ease(E.prog(t, ta, ta + 0.5))
        P.glass_of(cr, gx, base_y, fill=fill, t=t, scale=sc)
        if k <= 0:
            continue
        st = it["state"]
        if st == "fresh":
            ex, ey, ang = gx, base_y - 8 - 50 * es, math.pi / 2
        elif st == "medium":
            ex, ey, ang = gx, base_y - 8 - 64 * es, 0.3
        else:
            ex, ey, ang = gx, lvl + 30 * es + 4 * math.sin(t * 2.4), 0.12 * math.sin(t * 1.7)
        drop = (1 - k) * (ey - (lvl - 200))
        P.egg_whole(cr, ex, ey - drop, angle=ang, scale=es)
        cr.save()
        cr.move_to(gx - 115 * sc, base_y)
        cr.line_to(gx + 115 * sc, base_y)
        cr.line_to(gx + (150 - 35 * (1 - fill)) * sc, lvl)
        cr.line_to(gx - (150 - 35 * (1 - fill)) * sc, lvl)
        cr.close_path()
        cr.set_source_rgba(0.62, 0.82, 0.97, 0.28)
        cr.fill()
        cr.restore()
        E.label(cr, it["text"], gx, base_y + 75, t, ta + 0.2, size=it.get("size", 42), bg=(0.18, 0.47, 0.75) if st != "old" else E.RED)
    labels(cr, t, ctx, par, spec.get("labels"))



# ---------------------------------------------------------------- TABELLA CHE SI SOMMA
def table_sum(cr, t, ctx, par, spec):
    """Righe 'abitudine -> euro' che entrano sulla parola indicata; in fondo il totale sale piano.
    Banconote che volano via sullo sfondo. Nessun lampeggio: tutto entra con dissolvenza/scala."""
    s = scene_start(ctx, par)
    E.background(cr)
    P.flying_money(cr, 540, 1500, t, n=4, seed=12)
    E.title(cr, spec["title"], t, s - 1.0, y=230, size=spec.get("title_size", 104))
    rows = spec["rows"]
    y0, rh = 520, 165
    shown = 0.0
    for i, r in enumerate(rows):
        t0 = ctx.at(par, r["at"])
        p = E.ease_out_back(E.prog(t, t0, t0 + 0.35))
        if p <= 0:
            continue
        shown += r["value"] * E.clamp((t - t0) / 0.6)
        y = y0 + i * rh
        cr.save()
        cr.translate(540, y)
        cr.scale(p, p)
        E.rounded_rect(cr, -450, -62, 900, 124, 30)
        cr.set_source_rgb(*E.WHITE)
        cr.fill_preserve()
        cr.set_source_rgb(*E.INK)
        cr.set_line_width(6)
        cr.stroke()
        ls = 46
        while ls > 30 and E.text_extents(cr, r["label"], ls).x_advance > 600:
            ls -= 2
        E.outlined_text(cr, r["label"], -420, 16, ls, fill=E.INK, lw=0, anchor="left")
        E.outlined_text(cr, f"{r['value']} €", 420, 20, 64, fill=E.RED, lw=0, anchor="right")
        cr.restore()
    tot_at = spec.get("total_at")
    if tot_at is not None:
        t0 = ctx.at(par, tot_at)
        p = E.ease_out_back(E.prog(t, t0, t0 + 0.4))
        if p > 0:
            total = sum(r["value"] for r in rows)
            cr.save()
            cr.translate(540, y0 + len(rows) * rh + 60)
            cr.scale(p, p)
            E.outlined_text(cr, f"= {total} € L'ANNO", 0, 40, 110, fill=E.YELLOW, lw=16)
            cr.restore()
    else:
        pass
    labels(cr, t, ctx, par, spec.get("labels"))


# ---------------------------------------------------------------- SNAP (spaghetto che si spezza)
def snap(cr, t, ctx, par, spec):
    """Uno spaghetto crudo tenuto ai capi: si piega e si spezza in N pezzi.
    spec: title, pieces (2|3|4), bend_at, snap_at, twist_at (opz., torsione prima della piega), stamp, labels."""
    s = scene_start(ctx, par)
    E.background(cr)
    E.title(cr, spec["title"], t, s, y=270, size=spec.get("title_size", 104))
    pieces = spec.get("pieces", 3)
    t_bend = ctx.at(par, spec.get("bend_at", 0.3))
    t_snap = ctx.at(par, spec.get("snap_at"), t_bend + 1.2)
    tw = spec.get("twist_at")
    t_tw = ctx.at(par, tw) if tw is not None else None
    cy = 940
    L = 760
    twist = E.ease(E.prog(t, t_tw, t_tw + 1.2)) if t_tw is not None else 0.0
    bend = E.ease(E.prog(t, t_bend, t_snap)) if t < t_snap else 1.0
    sag = 190 * bend
    # mani (pugni stilizzati)
    def fist(x, y, ang):
        cr.save(); cr.translate(x, y); cr.rotate(ang); cr.scale(1.5, 1.5)
        E.rounded_rect(cr, -55, -60, 110, 120, 34)
        cr.set_source_rgb(0.96, 0.78, 0.62); cr.fill_preserve()
        cr.set_source_rgb(*E.INK); cr.set_line_width(6); cr.stroke()
        for k in range(3):
            cr.move_to(-40, -25 + k * 28); cr.line_to(30, -25 + k * 28)
            cr.set_line_width(4); cr.stroke()
        cr.restore()
    def arc_pt(u):
        # u in [-1,1]; parabola verso l'alto (le mani spingono i capi in basso)
        x = 540 + u * L / 2 * (1 - 0.08 * bend)
        y = cy - sag * (1 - u * u)
        return x, y
    hand_y = cy + 20 * bend
    cr.set_line_cap(_cairo.LINE_CAP_ROUND)
    if t < t_snap:
        cr.move_to(*arc_pt(-1))
        for i in range(1, 41):
            cr.line_to(*arc_pt(-1 + 2 * i / 40))
        cr.set_source_rgb(*P.PASTA_DARK); cr.set_line_width(36); cr.stroke_preserve()
        cr.set_source_rgb(*P.PASTA); cr.set_line_width(24); cr.stroke()
        if twist > 0:
            # strisce di torsione lungo lo spaghetto
            for i in range(14):
                u = -0.9 + i * 0.14
                x, y = arc_pt(u)
                ph = math.sin(twist * 4.7 + i * 0.9)
                cr.move_to(x - 6 * ph, y - 10); cr.line_to(x + 6 * ph, y + 10)
                cr.set_source_rgba(*P.PASTA_DARK, 0.8); cr.set_line_width(4); cr.stroke()
    else:
        dt = t - t_snap
        # punti di rottura
        cuts = {2: [0.0], 3: [-0.12, 0.38], 4: [-0.45, 0.05, 0.42]}[pieces]
        bounds = [-1] + cuts + [1]
        rnd = random.Random(5)
        for j in range(len(bounds) - 1):
            a, b = bounds[j], bounds[j + 1]
            outer = (j == 0 or j == len(bounds) - 2)
            if outer:
                # i pezzi in mano restano, con un piccolo contraccolpo (la frusta)
                vib = 18 * math.exp(-dt * 4) * math.sin(dt * 40)
                sgn = -1 if j == 0 else 1
                k_sep = E.ease(E.clamp(dt * 4))
                ox, oy, rot = 0, vib, sgn * 0.30 * k_sep
            else:
                vx = rnd.uniform(-160, 160); vy = -520
                ox = vx * dt; oy = vy * dt + 900 * dt * dt
                rot = rnd.choice([-1, 1]) * dt * 7
            mx, my = arc_pt((a + b) / 2)
            cr.save()
            if outer:
                hx, hy = arc_pt(-1 if j == 0 else 1)
                cr.translate(hx, hy); cr.rotate(rot); cr.translate(-hx, -hy)
                cr.translate(mx + ox, my + oy)
            else:
                cr.translate(mx + ox, my + oy); cr.rotate(rot)
            n = 12
            cr.move_to(*[v - w for v, w in zip(arc_pt(a), (mx, my))])
            for i in range(1, n + 1):
                px, py = arc_pt(a + (b - a) * i / n)
                cr.line_to(px - mx, py - my)
            cr.set_source_rgb(*P.PASTA_DARK); cr.set_line_width(36); cr.stroke_preserve()
            cr.set_source_rgb(*P.PASTA); cr.set_line_width(24); cr.stroke()
            cr.restore()
        # schegge
        if dt < 1.0:
            for c in cuts:
                x, y = arc_pt(c)
                for k in range(5):
                    ang = rnd.uniform(0, 2 * math.pi); d = 260 * dt
                    E.circle(cr, x + math.cos(ang) * d, y + math.sin(ang) * d + 400 * dt * dt, 6, P.PASTA, lw=2, alpha=1 - dt)
    cr.set_line_cap(_cairo.LINE_CAP_BUTT)
    fist(540 - L / 2 * (1 - 0.08 * bend), hand_y, 0.35 * bend)
    fist(540 + L / 2 * (1 - 0.08 * bend), hand_y, -0.35 * bend)
    if t_tw is not None and twist > 0 and t < t_snap:
        # freccia di torsione
        cx2, cy2 = 540, cy - 330
        cr.arc(cx2, cy2, 80, -math.pi / 2, -math.pi / 2 + twist * 1.5 * math.pi)
        cr.set_source_rgb(*E.YELLOW); cr.set_line_width(14); cr.stroke()
        E.outlined_text(cr, "%d°" % int(270 * twist), cx2, cy2 + 22, 60, fill=E.YELLOW, lw=8)
    if t >= t_snap:
        cnt = E.ease_out_back(E.prog(t, t_snap + 0.35, t_snap + 0.75))
        if cnt > 0:
            cr.save(); cr.translate(540, 1230); cr.scale(cnt, cnt)
            E.outlined_text(cr, spec.get("count_text", "%d PEZZI" % pieces), 0, 0, 130,
                            fill=(P.GREEN_OK if pieces == 2 else E.YELLOW), lw=14)
            cr.restore()
    st = spec.get("stamp")
    if st:
        E.stamp(cr, st["text"], 540, 610, t, ctx.at(par, st.get("at")), size=104,
                color=(P.GREEN_OK if st.get("color") == "green" else None))
    labels(cr, t, ctx, par, spec.get("labels"))


# ---------------------------------------------------------------- FILTER (moka: livellato vs pressato)
def filter_scene(cr, t, ctx, par, spec):
    s = scene_start(ctx, par)
    E.background(cr)
    E.title(cr, spec["title"], t, s, y=270, size=spec.get("title_size", 104))
    t_flow = ctx.at(par, spec.get("flow_at", 0.5))
    t_press = ctx.at(par, spec.get("press_at"), t_flow + 1.0)
    t_valve = ctx.at(par, spec.get("valve_at"), t_press + 1.5)
    COFFEE = (0.33, 0.20, 0.11)
    COFFEE_L = (0.47, 0.30, 0.17)
    WATER = (0.35, 0.65, 0.95)
    for side, cx in ((0, 290), (1, 790)):
        top, depth, w = 600, 380, 420
        # imbuto (sezione)
        cr.move_to(cx - w / 2, top); cr.line_to(cx + w / 2, top)
        cr.line_to(cx + w / 2 - 40, top + depth); cr.line_to(cx + 30, top + depth)
        cr.line_to(cx + 30, top + depth + 180); cr.line_to(cx - 30, top + depth + 180)
        cr.line_to(cx - 30, top + depth); cr.line_to(cx - w / 2 + 40, top + depth); cr.close_path()
        cr.set_source_rgb(0.80, 0.82, 0.85); cr.fill_preserve()
        cr.set_source_rgb(*E.INK); cr.set_line_width(7); cr.stroke()
        # polvere
        press = E.ease(E.prog(t, t_press, t_press + 0.8)) if side == 1 else 0.0
        h = depth - 20
        ptop = top + 10 + press * 110
        rnd = random.Random(40 + side)
        sp = 30 - press * 10
        y = ptop + 8
        cr.save()
        cr.rectangle(cx - w / 2 + 10, ptop, w - 20, top + depth - ptop - 6); cr.clip()
        cr.rectangle(cx - w / 2, ptop, w, top + depth - ptop)
        cr.set_source_rgb(*COFFEE_L); cr.fill()
        while y < top + depth:
            x = cx - w / 2 + 14 + rnd.uniform(0, sp)
            while x < cx + w / 2 - 14:
                E.circle(cr, x, y, 9 - press * 1.5, COFFEE, lw=0)
                x += sp + rnd.uniform(-3, 3)
            y += sp * 0.85
        cr.restore()
        # acqua che sale dal basso
        if t >= t_flow:
            for k in range(12):
                ph = ((t - t_flow) * 0.7 + k / 12.0) % 1.0
                yy = top + depth + 170 - ph * (depth + 240)
                spread = 0 if yy > top + depth else (top + depth - yy) / depth * (w / 2 - 50)
                xx = cx + math.sin(k * 1.9) * spread
                blocked = side == 1 and press > 0.5
                if blocked and yy < top + depth - 10:
                    continue
                E.circle(cr, xx, yy, 19, WATER, lw=4)
        if side == 1 and t >= t_valve:
            # sbuffo dalla valvola + allarme
            k = E.prog(t, t_valve, t_valve + 0.6)
            P.steam(cr, cx + 235, top + depth - 20, t, n=4, alpha=0.8, spread=80)
            E.outlined_text(cr, "VALVOLA!", cx, top - 50, 66, fill=E.WHITE, lw=8, alpha=k)
        lab = spec["labels_side"][side]
        t_lab = ctx.at(par, lab.get("at", 0.3))
        a = E.prog(t, t_lab, t_lab + 0.3)
        if a > 0:
            E.label(cr, lab["text"], cx, 1250, t, t_lab, size=66, bg=(P.GREEN_OK if lab["ok"] else E.RED))
    labels(cr, t, ctx, par, spec.get("labels"))


# ---------------------------------------------------------------- SPLASH (schizzi con batteri verso i bersagli)
def splash_scene(cr, t, ctx, par, spec):
    s = scene_start(ctx, par)
    E.background(cr)
    E.title(cr, spec["title"], t, s, y=270, size=spec.get("title_size", 104))
    t_sp = ctx.at(par, spec.get("splash_at", 0.3))
    sp = E.ease(E.prog(t, t_sp, t_sp + 0.8))
    P.faucet_chicken(cr, 540, 960, t=t, splash=sp)
    targets = spec.get("targets", [])
    n = len(targets)
    for i, tg in enumerate(targets):
        x = 540 + (i - (n - 1) / 2) * 330
        y = 1230
        t0 = ctx.at(par, tg.get("at", 0.5 + i))
        # batteri che volano verso il bersaglio
        if t >= t0:
            for k in range(3):
                ph = E.clamp((t - t0 - k * 0.15) / 0.7)
                if ph <= 0:
                    continue
                bx = E.lerp(560, x + (k - 1) * 30, ph)
                by = E.lerp(900, y - 70, ph) - 160 * math.sin(math.pi * ph)
                cr.save(); cr.translate(bx, by); cr.scale(0.3, 0.3)
                P.microbe(cr, 0, 0, scale=1.0, t=t)
                cr.restore()
        E.label(cr, tg["text"], x, y, t, t0, size=56)
    labels(cr, t, ctx, par, spec.get("labels"))


# ---------------------------------------------------------------- VIRUS (senza virus niente raffreddore)
def virus_scene(cr, t, ctx, par, spec):
    s = scene_start(ctx, par)
    E.background(cr)
    E.title(cr, spec["title"], t, s, y=270, size=spec.get("title_size", 104))
    # sinistra: solo freddo (vento) -> naso ok; destra: virus -> raffreddore
    t_v = ctx.at(par, spec.get("virus_at", 0.5))
    for side, cx in ((0, 290), (1, 790)):
        E.rounded_rect(cr, cx - 220, 560, 440, 560, 30)
        cr.set_source_rgba(1, 1, 1, 0.08); cr.fill_preserve()
        cr.set_source_rgba(1, 1, 1, 0.35); cr.set_line_width(4); cr.stroke()
        if side == 0:
            for j in range(4):
                ph = (t * 0.9 + j / 4.0) % 1.0
                yy = 680 + j * 90; xs = cx + 200 - ph * 420
                cr.move_to(xs, yy); cr.curve_to(xs - 50, yy - 18, xs - 100, yy + 18, xs - 160, yy)
                cr.set_source_rgba(0.75, 0.88, 1.0, 0.9 * (1 - abs(ph - 0.5) * 2)); cr.set_line_width(9); cr.stroke()
            E.outlined_text(cr, "SOLO FREDDO", cx, 1060, 50, fill=E.WHITE, lw=8)
        else:
            k = E.ease_out_back(E.prog(t, t_v, t_v + 0.5))
            if k > 0:
                for j, (dx, dy) in enumerate(((0, 0), (-110, 120), (100, 150), (-60, 260), (90, 290))):
                    P.virus(cr, cx + dx, 700 + dy, r=38 * k, t=t + j)
            E.outlined_text(cr, "VIRUS", cx, 1060, 50, fill=E.WHITE, lw=8)
    for i, lab in enumerate(spec.get("verdicts", [])):
        t0 = ctx.at(par, lab.get("at", 0.5))
        E.label(cr, lab["text"], 290 if i == 0 else 790, 1200, t, t0, size=52, bg=(P.GREEN_OK if lab.get("ok") else E.RED))
    labels(cr, t, ctx, par, spec.get("labels"))


# ---------------------------------------------------------------- EGGS (supermercato vs casa)
def eggs_scene(cr, t, ctx, par, spec):
    s = scene_start(ctx, par)
    E.background(cr)
    E.title(cr, spec["title"], t, s, y=270, size=spec.get("title_size", 104))
    t_c = ctx.at(par, spec.get("condensa_at", 0.5))
    t_h = ctx.at(par, spec.get("home_at", 1.0))
    # sinistra: scaffale supermercato
    E.rounded_rect(cr, 70, 560, 440, 560, 30)
    cr.set_source_rgba(1, 1, 1, 0.08); cr.fill()
    E.rounded_rect(cr, 100, 930, 380, 24, 8); cr.set_source_rgb(0.75, 0.62, 0.48); cr.fill()
    dr = E.clamp((t - t_c) / 0.6) * (0.5 + 0.5 * math.sin(t * 3)) if t >= t_c else 0.0
    P.egg_carton(cr, 290, 930, t=t, scale=0.62, drops=dr)
    E.outlined_text(cr, "SUPERMERCATO", 290, 1060, 46, fill=E.WHITE, lw=8)
    # destra: frigo di casa
    k = E.ease_out_back(E.prog(t, t_h, t_h + 0.5))
    if k > 0:
        cr.save(); cr.translate(790, 840); cr.scale(k, k); cr.translate(-790, -840)
        P.fridge_box(cr, 790, 600, w=360, h=440, t=t)
        P.egg_carton(cr, 790, 860, t=t, scale=0.5)
        cr.restore()
        E.outlined_text(cr, "CASA", 790, 1110, 46, fill=E.WHITE, lw=8)
    labels(cr, t, ctx, par, spec.get("labels"))


# ---------------------------------------------------------------- CUTICLE (uovo: cuticola e pori)
def cuticle_scene(cr, t, ctx, par, spec):
    s = scene_start(ctx, par)
    E.background(cr)
    E.title(cr, spec["title"], t, s, y=270, size=spec.get("title_size", 104))
    t_wash = ctx.at(par, spec.get("wash_at", 1.0))
    t_in = ctx.at(par, spec.get("enter_at"), t_wash + 1.0)
    cx, cy, rx, ry = 540, 860, 250, 320
    P.egg_whole(cr, cx, cy, scale=1.0, rx=rx, ry=ry)
    rnd = random.Random(9)
    pores = []
    for i in range(26):
        a = rnd.uniform(0, 2 * math.pi)
        pores.append((cx + math.cos(a) * rx * 0.93, cy + math.sin(a) * ry * 0.93, a))
    for (x, y, a) in pores:
        E.circle(cr, x, y, 7, (0.55, 0.42, 0.30), lw=0)
    wash = E.clamp((t - t_wash) / 1.0)
    # acqua che scorre
    if t >= t_wash and t < t_wash + 2.5:
        for j in range(18):
            ph = (t * 1.5 + j / 18.0) % 1.0
            E.circle(cr, cx - 60 + (j % 6) * 25, cy - ry - 120 + ph * 300, 10, (0.55, 0.80, 1.0), lw=0, alpha=0.8)
    # cuticola: contorno verde che sparisce col lavaggio
    cr.save(); cr.translate(cx, cy); cr.scale(rx + 14, ry + 14)
    cr.arc(0, 0, 1, 0, 2 * math.pi); cr.restore()
    cr.set_source_rgba(0.30, 0.80, 0.45, 0.9 * (1 - wash)); cr.set_line_width(14); cr.stroke()
    # batteri che entrano dopo il lavaggio
    if t >= t_in:
        for k, (x, y, a) in enumerate(pores[:10]):
            ph = E.clamp((t - t_in - k * 0.1) / 0.8)
            bx = x + math.cos(a) * 120 * (1 - ph) - math.cos(a) * 60 * ph
            by = y + math.sin(a) * 120 * (1 - ph) - math.sin(a) * 60 * ph
            cr.save(); cr.translate(bx, by); cr.scale(0.28, 0.28)
            P.microbe(cr, 0, 0, scale=1.0, t=t, angle=a)
            cr.restore()
    labels(cr, t, ctx, par, spec.get("labels"))


# ---------------------------------------------------------------- RADAR (aereo di notte + radar segreto)
def radar_scene(cr, t, ctx, par, spec):
    s = scene_start(ctx, par)
    E.background(cr)
    E.title(cr, spec["title"], t, s, y=270, size=spec.get("title_size", 104))
    t_r = ctx.at(par, spec.get("radar_at", 0.5))
    cx, cy = 540, 860
    # cielo notturno
    E.rounded_rect(cr, 80, 520, 920, 640, 30)
    cr.set_source_rgb(0.05, 0.07, 0.15); cr.fill()
    rnd = random.Random(4)
    for i in range(40):
        E.circle(cr, rnd.uniform(100, 980), rnd.uniform(540, 1140), rnd.uniform(1.5, 4), (1, 1, 1), lw=0, alpha=0.4 + 0.4 * math.sin(t * 2 + i))
    # onde radar
    if t >= t_r:
        for k in range(4):
            ph = ((t - t_r) * 0.6 + k / 4.0) % 1.0
            cr.arc(330, 900, 40 + ph * 520, -0.9, 0.9)
            cr.set_source_rgba(0.35, 1.0, 0.55, 0.8 * (1 - ph)); cr.set_line_width(6); cr.stroke()
    # aereo (sagoma)
    px = 330
    cr.save(); cr.translate(px, 900)
    cr.move_to(-120, 0); cr.line_to(110, 0); cr.line_to(130, -10); cr.line_to(110, -22); cr.line_to(-100, -22); cr.close_path()
    cr.set_source_rgb(0.65, 0.70, 0.75); cr.fill()
    cr.move_to(-20, -10); cr.line_to(-60, -110); cr.line_to(0, -110); cr.line_to(40, -10); cr.close_path(); cr.fill()
    cr.move_to(-20, -10); cr.line_to(-60, 90); cr.line_to(0, 90); cr.line_to(40, -10); cr.close_path(); cr.fill()
    cr.restore()
    # bombardiere nemico individuato
    if t >= t_r + 0.8:
        k = E.ease(E.prog(t, t_r + 0.8, t_r + 1.3))
        bx, by = 800, 760 + 10 * math.sin(t)
        E.circle(cr, bx, by, 60 * k, (0.35, 1.0, 0.55), lw=0, alpha=0.25)
        cr.save(); cr.translate(bx, by); cr.scale(-0.6, 0.6)
        cr.move_to(-120, 0); cr.line_to(110, 0); cr.line_to(130, -10); cr.line_to(110, -22); cr.line_to(-100, -22); cr.close_path()
        cr.set_source_rgb(0.85, 0.30, 0.30); cr.fill()
        cr.restore()
    labels(cr, t, ctx, par, spec.get("labels"))


# ---------------------------------------------------------------- TWO HANDS (esperimento di Unger)
def two_hands(cr, t, ctx, par, spec):
    s = scene_start(ctx, par)
    E.background(cr)
    E.title(cr, spec["title"], t, s, y=270, size=spec.get("title_size", 104))
    t_l = ctx.at(par, spec.get("left_at", 0.3))
    t_v = ctx.at(par, spec.get("verdict_at", 1.5))
    P.open_hand(cr, 300, 860, scale=1.05)
    P.open_hand(cr, 780, 860, scale=1.05, mirror=True)
    if t >= t_l:
        ph = ((t - t_l) % 1.2) / 1.2
        for k in range(4):
            E.circle(cr, 230 + k * 45, 640 - ph * 120, 12 * (1 - ph) + 3, (0.75, 0.88, 1.0), lw=3, alpha=1 - ph)
    E.label(cr, spec.get("left_label", "SCROCCHIATA"), 300, 1120, t, t_l, size=50)
    E.label(cr, spec.get("right_label", "MAI"), 780, 1120, t, t_l + 0.3, size=50, bg=(0.35, 0.40, 0.50))
    E.label(cr, spec.get("verdict", "NESSUNA DIFFERENZA"), 540, 1250, t, t_v, size=60, bg=P.GREEN_OK)
    labels(cr, t, ctx, par, spec.get("labels"))


TYPES = {"hook": hook, "lens": lens, "pot": pot_scene, "number": number, "checklist": checklist, "end": end, "section": section, "real": real, "egg": egg_scene, "table_sum": table_sum, "snap": snap, "filter": filter_scene, "splash": splash_scene, "virus": virus_scene, "eggs": eggs_scene, "cuticle": cuticle_scene, "radar": radar_scene, "two_hands": two_hands}


def micro(cr, t, ctx, par, spec):
    """Scena "un millimetro sotto": titolo, icona dell'oggetto in alto e grande lente con il mondo microscopico."""
    s = scene_start(ctx, par)
    E.background(cr)
    E.title(cr, spec["title"], t, s - (1.0 if par == 0 else 0.0), size=spec.get("title_size", 96))
    cx, cy, r = 540, 860, 380
    p_open = 1.0 if par == 0 else E.ease(E.prog(t, s, s + 0.45))
    rr = E.lerp(40, r, p_open)
    cr.save()
    cr.arc(cx, cy, rr, 0, 2 * math.pi); cr.clip()
    cr.set_source_rgb(*[int(spec.get("bg", "#1d2b44").lstrip("#")[i:i + 2], 16) / 255 for i in (0, 2, 4)]); cr.paint()
    def anchor(key, dur=1.0, default=None):
        v = spec.get(key, default)
        if v is None:
            return 0.0
        if v == "start":
            return 1.0
        return E.ease(E.clamp((t - ctx.at(par, v)) / dur))
    kind = spec["micro"]
    if kind == "onion":
        P.onion_cells(cr, cx, cy, r, t=t, cut=anchor("cut_at", 2.0), cold=anchor("cold_at", 1.0))
    elif kind == "starch":
        P.starch_chains(cr, cx, cy, r, t=t, swell=1.0, cold=anchor("cold_at", 1.6))
    elif kind == "snowflake":
        P.snowflake_grow(cr, cx, cy, r, t=t, order=anchor("order_at", 1.5), grow=anchor("grow_at", 2.5))
    elif kind == "salt":
        P.salt_ice(cr, cx, cy, r, t=t, salt=anchor("salt_at", 1.5))
    elif kind == "trunk":
        P.tree_trunk(cr, cx, cy, r, t=t, seal=anchor("seal_at", 1.2), heat=anchor("heat_at", 1.0))
    elif kind == "frost":
        P.windshield_frost(cr, cx, cy, r, t=t, rad=anchor("rad_at", 1.5), frost=anchor("frost_at", 2.0), crack=anchor("crack_at", 0.8))
    elif kind == "snow_pores":
        P.snow_pores(cr, cx, cy, r, t=t, press=anchor("press_at", 1.2))
    elif kind == "breath":
        P.breath_condense(cr, cx, cy, r, t=t, cold=anchor("cold_at", 1.5))
    elif kind == "snow_light":
        P.snow_light(cr, cx, cy, r, t=t, pile=anchor("pile_at", 1.0))
    elif kind == "dough":
        P.dough_bubbles(cr, cx, cy, r, t=t, grow=anchor("grow_at", 3.0), bake=anchor("bake_at", 1.5))
    elif kind == "champagne":
        P.champagne_fiber(cr, cx, cy, r, t=t, show=anchor("fiber_at", 0.8, "start"))
    elif kind == "chestnut":
        P.chestnut_steam(cr, cx, cy, r, t=t, heat=anchor("heat_at", 3.0), cut=anchor("cut_at", 0.6))
    elif kind == "tongue":
        P.tongue_pole(cr, cx, cy, r, t=t, contact=anchor("contact_at", 0.8), freeze=anchor("freeze_at", 1.0), warm=anchor("warm_at", 1.0))
    cr.restore()
    E.lens_frame(cr, cx, cy, rr)
    # badge scala
    if p_open > 0.9:
        E.label(cr, spec.get("scale", "× 1000"), cx + r - 90, cy + r - 20, t, s + 0.2, size=40, bg=E.INK)
    st = spec.get("stamp")
    if st:
        E.stamp(cr, st["text"], 540, cy - 40, t, ctx.at(par, st["at"]), size=st.get("size", 96))
    labels(cr, t, ctx, par, spec.get("labels"))


TYPES["micro"] = micro
