# Orbitals PC Recomp, a work based on SwitchRecomp by MZ Labs. GNU AGPL v3.0 with the additional terms of NOTICE.txt (LICENSE.txt).
"""The screen shown while the launcher works for a long time, in the title screen's look (neo.py): the night over the planet's rim,
the task's name on Orbitals' red stripes, and the real progress drawn three ways:

- a constellation that lights star by star until it is whole at 100 %;
- an orbit round the planet that a satellite travels;
- the setup's steps as the title menu's diamonds.

A short line about the task changes every few seconds. One look for every task; the task (style) picks its lines and its accent:
"code" (recompiling the game), "shader" (preparing the shaders), "stars" (downloads, data). Plain Tk canvas items, moved about
20 times a second: next to nothing beside the compilers and translators running at the same time."""
import math
import random
import re
import tkinter as tk
from tkinter import font

from . import look, neo, paint
from .look import px
from .words import tr

BG = look.BG
STYLES = ("code", "shader", "stars")
FRAME_MS = 50
LINE_EVERY = 110     # frames between two lines (about 5.5 s)
STARS = 34           # in the constellation
LINES = {   # true to what the task does; SHARED is for every task
    "code": ("Each of the game's functions becomes C, then your compiler's machine code",
             "ARM64 to C to x86-64, on your own PC, from your own copy",
             "The longest files are compiled first, so the last minutes go faster"),
    "shader": ("The game's shaders become SPIR-V for your graphics card",
               "Prepared once: the first playthrough does not stop to translate them"),
    "stars": ("Fetching what the next step needs",),
}
SHARED = ("Built on SwitchRecomp by MZ Labs", "Saves, settings and shader caches stay as they are",
          "Two players? Plug in a second controller before you start")
ACCENT = {"code": neo.ORANGE, "shader": neo.SKY, "stars": neo.ICE}


def wave(t, speed, levels=8):
    """0..1 along a sine, in a few steps: each step is one cached picture (paint.shape keeps every one it makes)."""
    return round((0.5 + 0.5 * math.sin(t * speed)) * levels) / levels


def style_for(title):
    """The task of a title (ui.py: RECOMPILING ORBITALS, PREPARING SHADERS, DOWNLOADING UPDATE…)."""
    title = (title or "").upper()
    return "code" if "RECOMPIL" in title else "shader" if "SHADER" in title else "stars"


def steps_of(step):
    """(this step, of how many) from a text such as "Step 4/5", or None."""
    m = re.search(r"(\d+)\s*/\s*(\d+)", step or "")
    return (int(m.group(1)), int(m.group(2))) if m and 0 < int(m.group(1)) <= int(m.group(2)) <= 12 else None


class DemoScreen(tk.Canvas):
    """A canvas that animates itself while it is mapped; set_progress(fraction, step, detail) updates the progress and the texts."""

    def __init__(self, parent, title="", style=None, height=420, **options):
        super().__init__(parent, bg=BG, highlightthickness=0, height=height, **options)
        fam = set(font.families())
        self.disp = neo.pick(fam, "Barlow Condensed", "Bahnschrift", "DejaVu Sans Condensed", "Liberation Sans Narrow", "TkDefaultFont")
        body = neo.pick(fam, "Segoe UI", "Barlow", "Noto Sans", "DejaVu Sans", "TkDefaultFont")
        self.f_pct = font.Font(family=self.disp, size=40, weight="bold"); self.f_step = font.Font(family=self.disp, size=13, weight="bold")
        self.f_line = font.Font(family=body, size=11); self.f_small = font.Font(family=body, size=9)
        self.title = tr(title)
        self.style = style if style in STYLES else style_for(title)
        self.lines = LINES[self.style] + SHARED
        self.fraction = 0.0; self.step = ""; self.detail = ""
        self.t = 0; self.running = False; self.items_ready = False; self.lit = -1; self.lit_at = 0; self.falling = None
        self.moves = neo.motion_allowed()
        self.bind("<Configure>", lambda _e: self._layout())
        self.bind("<Map>", lambda _e: self.start())
        self.bind("<Unmap>", lambda _e: self.stop())
        self.bind("<Destroy>", lambda _e: self.stop())

    # ---- public ----
    def set_progress(self, fraction=None, step=None, detail=None):
        if fraction is not None: self.fraction = max(0.0, min(1.0, fraction))
        if step is not None: self.step = step
        if detail is not None: self.detail = detail

    def start(self):
        if not self.running:
            self.running = True
            self.after(FRAME_MS, self._tick)

    def stop(self):
        self.running = False

    # ---- layout ----
    def _layout(self):
        self.delete("all")
        w, h = max(self.winfo_width(), 300), max(self.winfo_height(), 240)
        self.w, self.h = w, h
        self.lit = -1; self.falling = None
        bands = 40   # the night, lighter towards the rim
        for i in range(bands):
            glow = max(0.0, 1 - abs(i / (bands - 1) - 0.85) / 0.45) ** 1.6
            self.create_rectangle(0, h * i / bands, w, h * (i + 1) / bands + 1, fill=paint.mix(BG, neo.SPACE, glow), outline="")
        rnd = random.Random(11)   # still stars, as on the title screen
        self.twinkle = [self.create_image(rnd.uniform(0, w), rnd.uniform(0, h * 0.70), image=paint.shape("dot", px(2), neo.TWINKLE[1]))
                        for _ in range(int(w * h / 9000))]
        # the planet, and the orbit that is the progress bar
        cx, cy, r = w * 0.50, h * 1.80, h * 1.08
        self.planet = (cx, cy, r)
        for grow, colour, width in ((px(12), neo.RIM[0], px(16)), (px(4), neo.RIM[1], px(5))):
            self.create_oval(cx - r - grow, cy - r - grow, cx + r + grow, cy + r + grow, outline=colour, width=width)
        self.create_oval(cx - r, cy - r, cx + r, cy + r, fill=neo.PLANET, outline=neo.RIM[2], width=px(2))
        self.orbit_r = r + px(40)
        self.span = math.acos(max(-1.0, min(1.0, (cy - h + px(34)) / self.orbit_r)))   # the orbit's visible half-angle
        self.create_line(*self._arc(-self.span, self.span), fill=neo.LINE_C, width=px(5), smooth=True, capstyle="round")
        self.done_arc = self.create_line(0, 0, 0, 0, fill=neo.SKY, width=px(5), smooth=True, capstyle="round", state="hidden")
        self.halo = self.create_image(0, 0, image=paint.shape("ring", px(22), neo.ICE))
        self.sat = self.create_image(0, 0, image=paint.shape("dot", px(11), neo.CREAM))
        # the title on the stripes, left as the wordmark on the title screen
        left = px(40)
        f = neo.fitting(self.disp, 34, 16, (self.title or " ",), w * 0.55)
        y = h * 0.15
        tw = f.measure(self.title)
        base = y + f.metrics("ascent") * 0.55   # the stripes under the letters: a strike through them at this size
        self.create_rectangle(0, base, left + tw + px(30), base + px(5), fill=neo.RED, outline="")
        self.create_rectangle(0, base + px(8), left + tw + px(14), base + px(10), fill=neo.ORANGE, outline="")
        self.create_text(left + px(2), y + px(2), text=self.title, font=f, fill=BG, anchor="w")
        self.create_text(left, y, text=self.title, font=f, fill=neo.CREAM, anchor="w")
        self.line_item = self.create_text(left, base + px(30), text="", font=self.f_line, fill=neo.MUTED, anchor="w", width=w * 0.50)
        # the numbers, left
        self.pct_item = self.create_text(left - px(2), h * 0.46, text="", font=self.f_pct, fill=neo.INK, anchor="w")
        self.step_y = h * 0.46 + px(40)
        self.step_items = []
        self.step_text = self.create_text(left, self.step_y, text="", font=self.f_step, fill=neo.INK, anchor="w")
        self.detail_item = self.create_text(left, self.step_y + px(24), text="", font=self.f_small, fill=neo.MUTED, anchor="w", width=w * 0.45)
        self.create_text(w * 0.5, h - px(14), text=tr("SwitchRecomp by MZ Labs  ·  your own copy, recompiled on your machine"),
                         font=self.f_small, fill=neo.MUTED, anchor="center")   # on the planet, clear of the orbit
        # the constellation, right: stars along a loose spiral, joined in the order they light
        rnd = random.Random(3)
        sx, sy, sr = w * 0.76, h * 0.34, min(w * 0.20, h * 0.27)
        spread = []
        for i in range(STARS):
            a = i * 2.399963 + rnd.uniform(-0.25, 0.25)   # the golden angle: spread evenly, no two close
            d = sr * math.sqrt((i + 0.6) / STARS) * rnd.uniform(0.85, 1.1)
            spread.append((sx + d * math.cos(a), sy + d * math.sin(a) * 0.82))
        self.stars = [spread.pop(0)]   # lit in the order of a walk to the nearest star not yet seen: a winding line, few crossings
        while spread:
            x, y = self.stars[-1]
            self.stars.append(spread.pop(min(range(len(spread)), key=lambda k: (spread[k][0] - x) ** 2 + (spread[k][1] - y) ** 2)))
        crossed = True   # untie the walk's crossings: reverse any stretch whose ends make a shorter line (2-opt)
        while crossed:
            crossed = False
            for i in range(len(self.stars) - 2):
                for j in range(i + 2, len(self.stars) - 1):
                    (a, b), (c, d) = self.stars[i:i + 2], self.stars[j:j + 2]
                    if math.dist(a, c) + math.dist(b, d) < math.dist(a, b) + math.dist(c, d) - 0.01:
                        self.stars[i + 1:j + 1] = self.stars[j:i:-1]
                        crossed = True
        self.star_links = [self.create_line(*a, *b, fill=neo.TEAL, width=1, state="hidden") for a, b in zip(self.stars, self.stars[1:])]
        self.star_items = [self.create_image(x, y, image=paint.shape("dot", px(4), neo.DIM)) for x, y in self.stars]
        self.items_ready = True

    def _arc(self, a0, a1, steps=40):
        cx, cy, _r = self.planet
        pts = []
        for i in range(steps + 1):
            a = a0 + (a1 - a0) * i / steps
            pts += [cx + self.orbit_r * math.sin(a), cy - self.orbit_r * math.cos(a)]
        return pts

    # ---- frames ----
    def _tick(self):
        if not self.running:
            return
        if not self.items_ready:
            self._layout()
        try:
            getattr(self, "_frame_" + self.style)()
            self._frame_common()
            if self.moves and self.winfo_viewable():
                self.t += 1
        except tk.TclError:
            self.running = False
            return
        self.after(FRAME_MS, self._tick)

    def _frame_code(self):
        """Now and then a star falls across the sky, down to the left, as on the title screen."""
        if self.falling is None:
            if self.t % 70 == 69:
                rnd = random.Random(self.t)
                x, y = rnd.uniform(0.35, 0.95) * self.w, rnd.uniform(0.03, 0.12) * self.h
                self.falling = [x, y, 0, self.create_line(x, y, x, y, fill=neo.ICE, width=px(2), capstyle="round")]
            return
        x, y, age, item = self.falling
        if age > 9:
            self.delete(item); self.falling = None
            return
        dx, dy, tail = px(24), px(9), min(age, 4)
        self.coords(item, x - dx * age + dx * tail, y + dy * age - dy * tail, x - dx * age, y + dy * age)
        self.itemconfigure(item, fill=paint.mix(neo.ICE, BG, max(0.0, (age - 4) / 6)))
        self.falling[2] = age + 1

    _frame_shader = _frame_stars = _frame_code

    def _frame_common(self):
        t, f = self.t, self.fraction
        # the constellation: as many stars lit as the progress, the newest brighter for a moment
        lit = int(round(f * STARS))
        if lit != self.lit:
            for i, item in enumerate(self.star_items):
                on = i < lit
                self.itemconfigure(item, image=paint.shape("sparkle" if on else "dot", px(13) if on else px(4), neo.CREAM if on else neo.DIM))
            for i, link in enumerate(self.star_links):
                self.itemconfigure(link, state="normal" if i + 1 < lit else "hidden")
            self.lit, self.lit_at = lit, t
        if lit and t - self.lit_at < 12:
            pulse = 1 - (t - self.lit_at) / 12
            self.itemconfigure(self.star_items[lit - 1], image=paint.shape("sparkle", px(13 + 10 * pulse), paint.mix(neo.CREAM, neo.ICE, pulse)))
        if lit < STARS:   # the next star to light glimmers
            glow = wave(t, 0.15)
            self.itemconfigure(self.star_items[lit], image=paint.shape("dot", px(5), paint.mix(neo.DIM, ACCENT[self.style], glow)))
        # the orbit and its satellite
        pts = self._arc(-self.span, -self.span + 2 * self.span * f, max(2, int(40 * f)))
        if f > 0.002:
            self.coords(self.done_arc, *pts)
        self.itemconfigure(self.done_arc, state="normal" if f > 0.002 else "hidden")
        self.coords(self.sat, pts[-2], pts[-1]); self.coords(self.halo, pts[-2], pts[-1])
        self.itemconfigure(self.halo, image=paint.shape("ring", px(18 + 6 * wave(t, 0.2, 3)), neo.ICE))
        # the numbers and the steps
        self.itemconfigure(self.pct_item, text=f"{f * 100:.0f} %")
        steps = steps_of(self.step)
        if (len(self.step_items) != steps[1]) if steps else self.step_items:
            for item in self.step_items: self.delete(item)
            self.step_items = [self.create_image(px(48) + i * px(22), self.step_y, image=paint.shape("dot", 1, BG))
                               for i in range(steps[1] if steps else 0)]
        for i, item in enumerate(self.step_items):
            now = i + 1 == steps[0]
            colour = neo.SKY if i + 1 < steps[0] else paint.mix(neo.ORANGE, neo.CREAM, wave(t, 0.2)) if now else neo.DIM
            self.itemconfigure(item, image=paint.shape("sparkle" if now else "dot", px(16) if now else px(9), colour))
        label = tr(self.step).upper()
        if steps:
            label = tr(f"STEP {steps[0]} OF {steps[1]}") + (f"  ·  {tr(self.detail).rstrip('.…').upper()}" if self.detail else "")
        x = px(40) + (len(self.step_items) * px(22) + px(10) if self.step_items else 0)
        self.coords(self.step_text, x, self.step_y)
        self.itemconfigure(self.step_text, text=neo.shortened(label, self.f_step, max(px(60), self.w * 0.50 - x)))
        self.itemconfigure(self.detail_item, text="" if steps else tr(self.detail))
        # the line about the task, changing slowly with a fade
        k, age = divmod(t, LINE_EVERY)
        fade = min(1.0, age / 10, (LINE_EVERY - age) / 10) if self.moves else 1.0
        self.itemconfigure(self.line_item, text=tr(self.lines[k % len(self.lines)]), fill=paint.mix(BG, neo.MUTED, fade))
        if t % 4 == 0 and self.twinkle:   # the still stars twinkle, a few at a time
            item = self.twinkle[(t // 4) % len(self.twinkle)]
            self.itemconfigure(item, image=paint.shape("dot", px(2), neo.TWINKLE[(t // 4) % 3]))
