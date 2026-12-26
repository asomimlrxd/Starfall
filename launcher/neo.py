# Orbitals PC Recomp, a work based on SwitchRecomp by MZ Labs. GNU AGPL v3.0 with the additional terms of NOTICE.txt (LICENSE.txt).
"""The launcher's title screen, drawn by hand on one Tk canvas (no stock widget look): Starfall's own, in Orbitals' colours. Orbitals is
played by two, so the screen is two seats, player 1 and player 2, on one orbit, with who sits where as the game will see it; PLAY under
them, and the other places in a row on a planet's horizon. Above, the STARFALL wordmark on the red stripes of the game's title inside its
own orbit, the state's chips and a card for what needs the player. Mouse, keyboard (arrows, Enter) and controller drive it. Draws only;
what the places do comes from the caller (ui.py), which keeps the launcher's logic."""
import ctypes
import math
import os
import random
import re
import tkinter as tk
from tkinter import font

from . import look, paint
from .look import px
from .words import tr

INK = look.INK
NIGHT = look.BG
SPACE = "#0c2733"       # the haze over the planet's rim
PLANET = "#061820"
RIM = ("#0f3039", "#2b6a72", "#afeafb")   # the planet's atmosphere, outside in
TEAL = look.BLUE
CREAM = look.CREAM
RED = look.RED
ORANGE = look.PEACH
SKY = look.CYAN
ICE = "#afeafb"
MUTED = look.MUTED
PIECE = re.compile(r"\s*(?:[\u2e80-\u9fff\uff00-\uffef]|[^\s\u2e80-\u9fff\uff00-\uffef]+)")   # where a line can break: Chinese has no spaces
DIM = look.DISABLED     # an entry that cannot be chosen now
LINE_C = look.LINE
ON_CREAM = "#5b3b34"    # a hint on the selected entry's plate
TWINKLE = ("#4d6f7a", "#a9c6cc", "#ffffff")
FRAME_MS = 80       # one cell of stars per frame: Tk repaints that cell, not the whole window
CELLS = (8, 6)
STILL_MS = 500      # how often a still screen looks whether it may move again
FALL_EVERY = 60     # frames between two falling stars
TILT = math.radians(-9)   # of the wordmark's orbit


def pick(families, *wanted):
    return next((f for f in wanted if f in families), wanted[-1])


def motion_allowed():
    """Whether the system's animations are on (Windows: Accessibility > Visual effects); on where it cannot be told."""
    if os.name == "nt":
        try:
            on = ctypes.c_int(1)
            if ctypes.windll.user32.SystemParametersInfoW(0x1042, 0, ctypes.byref(on), 0):   # SPI_GETCLIENTAREAANIMATION
                return bool(on.value)
        except (OSError, AttributeError):
            pass
    return True


def fitting(family, size, least, texts, width, slant="roman"):
    """The largest bold font of a family, from size down to least, that shows every text in width pixels."""
    for points in range(size, least, -1):
        f = font.Font(family=family, size=points, weight="bold", slant=slant)
        if all(f.measure(text) <= width for text in texts):
            return f
    return font.Font(family=family, size=least, weight="bold", slant=slant)


def shortened(text, f, width):
    """text, or its beginning with an ellipsis when it is wider than width pixels."""
    if f.measure(text) <= width:
        return text
    while text and f.measure(text + "…") > width:
        text = text[:-1]
    return text.rstrip() + "…"


def hand(canvas, on):
    """The pointer over something to click. Only when it changes: a canvas repaints itself whole for any configure, at each mouse move."""
    cursor = "hand2" if on else ""
    if str(canvas.cget("cursor")) != cursor:
        canvas.configure(cursor=cursor)


class Spot:
    """A place of the title screen that can be chosen: an entry of the menu, or something of the left panel."""

    def __init__(self, kind, run, enabled=True, label="", hint=""):
        self.kind, self.run, self.enabled, self.label, self.hint = kind, run, enabled, label, hint
        self.box = (0, 0, 0, 0)

    def middle(self):
        return (self.box[0] + self.box[2]) / 2, (self.box[1] + self.box[3]) / 2


class Card:
    """What the title screen has to say: a title, a text and what can be done about it [(label, run)], the first the main one."""

    def __init__(self, title, text, buttons, alarm=False):
        self.title, self.text, self.buttons, self.alarm = title, text, buttons, alarm


class TitleScreen(tk.Canvas):
    """menu: [(label, hint, run, enabled)], the first the main action (PLAY) under the seats, the others a row on the planet's horizon;
    tags: [(title, value, colour, run)] shown as the 'PLAYER 1'-style chips; card: a Card or None; seats: [(device, kind, detail) or
    None] * 2 for players 1 and 2 (kind "pad" or "keys"), or None until the controllers are known; on_seat: what a seat leads to.
    still(): True while the stars should not move (a game is running); they also stop while nobody can see them."""

    def __init__(self, parent, menu, tags, card=None, seats=None, on_seat=None, footer="", still=lambda: False, animate=True, **options):
        super().__init__(parent, bg=NIGHT, highlightthickness=0, takefocus=1, **options)
        fam = set(font.families())
        self.disp = pick(fam, "Barlow Condensed", "Bahnschrift", "DejaVu Sans Condensed", "Liberation Sans Narrow", "TkDefaultFont")
        body = pick(fam, "Segoe UI", "Barlow", "Noto Sans", "DejaVu Sans", "TkDefaultFont")
        self.f_hint = font.Font(family=body, size=10); self.f_small = font.Font(family=body, size=9)
        self.f_bold = font.Font(family=self.disp, size=13, weight="bold")
        self.f_tag = font.Font(family=self.disp, size=13, weight="bold")
        self.f_device = font.Font(family=self.disp, size=17, weight="bold")
        card = card and Card(tr(card.title), tr(card.text), [(tr(label), run) for label, run in card.buttons], card.alarm)
        tags = [(tr(title), tr(value), *rest) for title, value, *rest in tags]
        self.menu, self.tags, self.card, self.seats, self.footer, self.still = menu, tags, card, seats, tr(footer), still
        self.entries = [Spot("main" if i == 0 else "row", run, enabled, tr(label), tr(hint)) for i, (label, hint, run, enabled) in enumerate(menu)]
        self.main, self.row = self.entries[0], self.entries[1:]
        self.buttons = [Spot("button", run, label=label) for label, run in (card.buttons if card else ())]
        self.seat_spots = [Spot("seat", on_seat, label=f"PLAYER {n}") for n in (1, 2)] if seats is not None else []
        self.chips = [Spot("chip", tag[3]) for tag in tags]
        self.spots = self.entries + self.seat_spots + self.buttons + self.chips
        self.selected = next((spot for spot in self.entries if spot.enabled), self.entries[0])
        self.t = 0; self.running = False; self.cells = []; self.w = self.h = 0; self.resize = None; self.falling = None
        self.moves = animate and motion_allowed()
        self.bind("<Configure>", self._resized)
        self.bind("<Map>", lambda e: self._start()); self.bind("<Destroy>", lambda e: self._stop())
        for key, x, y in (("<Up>", 0, -1), ("<Down>", 0, 1), ("<Left>", -1, 0), ("<Right>", 1, 0)):
            self.bind(key, lambda e, x=x, y=y: self.go(x, y))
        self.bind("<Return>", lambda e: self.take(self.selected)); self.bind("<space>", lambda e: self.take(self.selected))
        self.bind("<Motion>", self._hover); self.bind("<Button-1>", self._click)

    # ---- input ----
    def go(self, x, y):
        """Choose the next place in a direction: down from PLAY is the row, up from the row or down from a seat is PLAY; elsewhere the
        nearest one that way."""
        kind, row = self.selected.kind, [spot for spot in self.row if spot.enabled]
        if kind == "main" and y > 0 and row:
            return self._chosen(row[0])
        if (kind == "row" and y < 0 or kind == "seat" and y > 0) and self.main.enabled:
            return self._chosen(self.main)
        if kind == "row" and y:
            return "break"
        cx, cy = self.selected.middle()
        best = None
        for spot in self.spots:
            if spot is self.selected or not spot.enabled or (kind != "row" and spot.kind == "row"):
                continue
            dx, dy = spot.middle()[0] - cx, spot.middle()[1] - cy
            ahead, aside = (dx * x, abs(dy)) if x else (dy * y, abs(dx))
            if ahead > 2 and (best is None or ahead + 2 * aside < best[0]):
                best = (ahead + 2 * aside, spot)
        if best:
            self._select(best[1])
        return "break"

    def _chosen(self, spot):
        self._select(spot)
        return "break"

    def take(self, spot):
        if spot.enabled and spot.run:
            spot.run()
        return "break"

    def _select(self, spot):
        if spot is not self.selected:
            self.selected = spot
            self._draw_spots()

    def _spot_at(self, x, y):
        return next((s for s in self.spots if s.enabled and s.box[0] <= x <= s.box[2] and s.box[1] <= y <= s.box[3]), None)

    def _hover(self, e):
        spot = self._spot_at(e.x, e.y)
        if spot:
            self._select(spot)
        hand(self, spot is not None)

    def _click(self, e):
        self.focus_set()
        spot = self._spot_at(e.x, e.y)
        if spot:
            self.take(spot)

    # ---- drawing ----
    def _start(self):
        if self.grab_current() is None:   # (not from under a dialog)
            self.focus_set()
        if not self.running:
            self.running = True; self.timer = self.after(FRAME_MS, self._tick)

    def _stop(self):
        if self.running:
            self.running = False; self.after_cancel(self.timer)
        if self.resize:
            self.after_cancel(self.resize); self.resize = None

    def _split(self, _y=0):
        """where what is drawn ends on the right"""
        return self.w - px(24)

    def _room(self, x, _y=0):
        """the width left for something from x"""
        return self._split() - x

    def _resized(self, _event):
        """The first size at once; while the window is being resized, when it has settled."""
        if not self.w:
            self._draw()
            return
        if self.resize:
            self.after_cancel(self.resize)
        self.resize = self.after(60, self._draw)

    def _sky(self, w, h):
        """The night, lighter towards the planet's rim, and the planet with its atmosphere: a horizon under the seats."""
        bands = 48
        for i in range(bands):
            glow = max(0.0, 1 - abs(i / (bands - 1) - 0.86) / 0.45) ** 1.6
            self.create_rectangle(0, h * i / bands, w, h * (i + 1) / bands + 1, fill=paint.mix(NIGHT, SPACE, glow), outline="")
        r = w * 2.6   # nearly flat: the row of places stays on the planet to its ends
        cx, cy = w * 0.5, self.horizon + r
        self.planet = (cx, cy, r)
        for grow, colour, width in ((px(12), RIM[0], px(16)), (px(4), RIM[1], px(5))):
            self.create_oval(cx - r - grow, cy - r - grow, cx + r + grow, cy + r + grow, outline=colour, width=width)
        self.create_oval(cx - r, cy - r, cx + r, cy + r, fill=PLANET, outline=RIM[2], width=px(2))

    def _orbit(self, start, end, steps=48):
        """Points of the wordmark's orbit from angle start to end (0 to pi is the near half)."""
        cx, cy, rx, ry = self.orbit
        c, s = math.cos(TILT), math.sin(TILT)
        points = []
        for i in range(steps + 1):
            a = start + (end - start) * i / steps
            x, y = rx * math.cos(a), ry * math.sin(a)
            points += [cx + x * c - y * s, cy + x * s + y * c]
        return points

    def _wordmark(self, left, y, room):
        """STARFALL on the red stripes of Orbitals' title, inside its orbit; where its line ends below."""
        f = fitting(self.disp, 52, 24, ("STARFALL",), room)
        tw, th = f.measure("STARFALL"), f.metrics("ascent")
        self.orbit = (left + tw / 2, y, tw * 0.60, th * 0.78)
        self.create_line(*self._orbit(math.pi, 2 * math.pi), fill=TEAL, width=px(2), smooth=True)
        stripe = y + th * 0.06
        self.create_rectangle(0, stripe - px(5), left + tw + px(34), stripe + px(2), fill=RED, outline="")
        self.create_rectangle(0, stripe + px(5), left + tw + px(16), stripe + px(7), fill=ORANGE, outline="")
        self.create_text(left + px(3), y + px(3), text="STARFALL", font=f, fill=NIGHT, anchor="w", tags="word")
        self.create_text(left, y, text="STARFALL", font=f, fill=CREAM, anchor="w", tags="word")
        self.create_line(*self._orbit(0, math.pi), fill=CREAM, width=px(2), smooth=True)
        self.satellite = self.create_oval(0, 0, 0, 0, fill=CREAM, outline="")
        self._satellite()
        return y + th * 0.78

    def _draw(self):
        self.resize = None
        self.delete("all")
        w, h = max(self.winfo_width(), 400), max(self.winfo_height(), 300)
        self.w, self.h = w, h
        self.falling = None
        self.top = max(px(150), h * 0.27)          # the band of the wordmark, the card and the chips
        self.horizon = h - px(110)                 # the planet's rim, under the row of places
        self._place_menu()
        if self.card:   # the band grows down to the card's foot
            self._place_card(w * 0.52, px(22), h, 2 if h < px(700) else 3)
            self.top = max(self.top, self.card_box[3] + px(76))
        self._sky(w, h)
        self._place_chips(self.top - px(64))
        self._place_seats()
        self._draw_sky(w, h)
        self._draw_link()
        left = px(40)
        self._wordmark(left + px(14), self.top * 0.42, w * 0.46 - left)
        credit, more = "SwitchRecomp by MZ Labs", tr("  ·  your own copy, recompiled on your machine")
        self.create_text(px(42), h - px(20), text=credit + more if self.f_small.measure(credit + more) <= w * 0.5 else credit,
                         font=self.f_small, fill=MUTED, anchor="w")
        if self.footer:
            self.create_text(w - px(24), h - px(20), text=shortened(self.footer, self.f_small, w * 0.45), font=self.f_small,
                             fill=MUTED, anchor="e")
        self._draw_spots()

    def _draw_sky(self, w, h):
        """A few stars, and sparkles placed by hand; none under a text, a seat or on the planet. The stars are kept per cell of the
        screen, for _tick."""
        rnd = random.Random(3)
        self.cells = [[] for _ in range(CELLS[0] * CELLS[1])]
        boxes = [spot.box for spot in self.spots] + ([self.card_box] if self.card else []) + self.seat_boxes
        boxes.append((0, 0, w * 0.5, self.top))   # the wordmark and its line
        boxes.append((self.main.box[0] - px(40), self.main.box[1], self.main.box[2] + px(40), self.main.box[3] + px(34)))   # PLAY's hint
        boxes.append((0, h - px(38), w, h))
        px_, py_, pr = self.planet

        def over_text(x, y, margin):
            return (any(left - margin < x < right + margin and top - margin < y < bottom + margin for left, top, right, bottom in boxes)
                    or math.hypot(x - px_, y - py_) < pr + px(20) + margin)

        for _ in range(80):
            x, y, s = rnd.uniform(0, w), rnd.uniform(0, h), px(rnd.choice((2, 2, 3)))
            if over_text(x, y, px(6)):
                continue
            item = self.create_image(x, y, image=paint.shape("dot", s, TWINKLE[2]))
            column, row = min(int(x / w * CELLS[0]), CELLS[0] - 1), min(int(y / h * CELLS[1]), CELLS[1] - 1)
            self.cells[row * CELLS[0] + column].append((item, s, rnd.uniform(0, 6.28)))
        for fx, fy, size in ((0.955, 0.085, 40), (0.918, 0.135, 16), (0.475, 0.07, 20), (0.965, 0.62, 26), (0.04, 0.55, 30)):
            x, y = fx * w, fy * h
            if not over_text(x, y, px(size / 2 + 4)):
                self.create_image(x, y, image=paint.shape("sparkle", px(size), "#fff1e6"))

    def _place_chips(self, y):
        """State chips, top right ("PLAYER 1"-style tags): smaller, then shortened, when they do not fit in the right half."""
        room = self.w * 0.46
        for size, pad, gap in ((19, 34, 12), (17, 28, 10), (14, 24, 8)):
            pad, gap = px(pad), px(gap)
            self.f_value = font.Font(family=self.disp, size=size, weight="bold")
            widths = [max(self.f_tag.measure(tag[0]), self.f_value.measure(tag[1])) + pad for tag in self.tags]
            if sum(widths) + gap * (len(widths) - 1) <= room:
                break
        else:   # the last chip gives way
            widths[-1] = max(self.f_tag.measure(self.tags[-1][0]) + pad, room - sum(widths[:-1]) - gap * (len(widths) - 1))
        x = self._split() - px(2) - sum(widths) - gap * (len(widths) - 1)
        for spot, width in zip(self.chips, widths):
            spot.box = (x, y, x + width, y + px(56))
            x += width + gap

    def _place_card(self, x, top, bottom, most):
        """The card above the chips, at most `most` lines of text."""
        if not self.card:
            return
        room = min(self._room(x), px(520)) - px(32)
        x = self._split() - px(2) - room - px(32)
        line = self.f_hint.metrics("linespace")
        self.card_title = fitting(self.disp, 17, 12, (self.card.title,), room)
        widths = [self.f_bold.measure(spot.label.upper()) + px(34) for spot in self.buttons]
        stacked = sum(widths) + px(8) * max(0, len(widths) - 1) > room
        button_h = px(36)
        rows = len(widths) if stacked else min(1, len(widths))
        fixed = px(14) + self.card_title.metrics("linespace") + px(4) + (px(12) + rows * button_h + px(6) * max(0, rows - 1) if rows else 0) + px(14)
        lines = max(1, min(most, int((bottom - top - fixed) / line)))
        self.card_lines = self._wrapped(self.card.text, room, lines)
        height = fixed + line * len(self.card_lines)
        self.card_box = (x, top, x + room + px(32), top + height)
        bx, by = x + px(18), top + height - px(14) - rows * button_h - px(6) * max(0, rows - 1)
        for spot, width in zip(self.buttons, widths):
            spot.box = (bx, by, bx + width, by + button_h)
            if stacked:
                by += button_h + px(6)
            else:
                bx += width + px(8)

    def _wrapped(self, text, width, lines, f=None):
        f = f or self.f_hint
        out = []
        for paragraph in text.split("\n"):
            current = ""
            for word in PIECE.findall(" ".join(paragraph.split())):
                longer = (current + word).strip()
                if f.measure(longer) <= width or not current:
                    current = longer
                else:
                    out.append(current); current = word.strip()
            out.append(current)
        out = [shortened(line, f, width) for line in out if line]
        if len(out) > lines:
            out = out[:lines]
            out[-1] = shortened(out[-1] + " …", f, width)
        return out

    def _place_menu(self):
        """PLAY over the horizon, its hint under it; the other places in a row on the planet, centred, in the largest type that fits."""
        w = self.w
        f = fitting(self.disp, 30, 20, (self.main.label,), px(260))
        self.f_main = f
        pw, ph = max(px(260), f.measure(self.main.label) + px(80)), px(58)
        top = self.horizon - px(40) - ph
        self.main.box = (w / 2 - pw / 2, top, w / 2 + pw / 2, top + ph)
        n = max(1, len(self.row))
        self.f_row = fitting(self.disp, 20, 12, [spot.label for spot in self.row], (w - px(80)) / n - px(36))
        widths = [self.f_row.measure(spot.label) + px(36) for spot in self.row]
        x, y = w / 2 - (sum(widths) + px(10) * (n - 1)) / 2, self.horizon + px(28)
        for spot, width in zip(self.row, widths):
            spot.box = (x, y, x + width, y + px(36))
            x += width + px(10)

    def _place_seats(self):
        """The two seats side by side between the top band and PLAY, an orbit's gap between them."""
        w, gap = self.w, px(110)
        top = self.top + px(8)
        bottom = max(self.main.box[1] - px(22), top + px(80))   # (never less, also in a window smaller than the launcher's least)
        width = max(px(80), min((w - px(80) - gap) / 2, px(400)))
        boxes = [(w / 2 - gap / 2 - width, top, w / 2 - gap / 2, bottom), (w / 2 + gap / 2, top, w / 2 + gap / 2 + width, bottom)]
        self.seat_boxes = boxes
        for spot, box in zip(self.seat_spots, boxes):
            spot.box = box

    def _draw_link(self):
        """The orbit both seats are on: seen in the gap between them."""
        (l1, t, r1, b), (l2, *_rest) = self.seat_boxes
        cx, cy, rx, ry = (r1 + l2) / 2, (t + b) / 2, (l2 + px(40) - r1) / 2 + (r1 - l1) / 2, (b - t) * 0.16
        self.create_oval(cx - rx, cy - ry, cx + rx, cy + ry, outline=TEAL, width=px(2), dash=(px(6), px(5)))
        self.create_image(cx, cy + ry, image=paint.shape("dot", px(8), CREAM))

    def _draw_seat(self, number, box, seat, on):
        left, top, right, bottom = box
        text = lambda *place, **style: self.create_text(*place, tags="spots", **style)
        tone = SKY if number == 1 else ORANGE
        if seat:
            self.create_image(left, top, image=paint.plate(right - left, bottom - top, px(18), look.PANEL), anchor="nw", tags="spots")
            self.create_rectangle(left + px(18), top, right, top + px(4), fill=tone, outline="", tags="spots")
        else:
            self.create_rectangle(left, top, right, bottom, fill=NIGHT, outline=DIM, width=px(2), dash=(px(8), px(6)), tags="spots")
        room = right - left - px(44)
        line, device_line = self.f_hint.metrics("linespace"), self.f_device.metrics("linespace")
        foot = bottom - px(22) - 2 * line - device_line   # where the device's lines begin
        for points in range(46, 15, -2):   # the seat's number as large as its height allows
            big = font.Font(family=self.disp, size=points, weight="bold")
            if top + px(14) + big.metrics("ascent") <= foot - px(8):
                break
        head = top + px(14) + big.metrics("ascent")
        text(left + px(22), top + px(14), text=f"P{number}", font=big, fill=tone if seat else DIM, anchor="nw")
        text(left + px(22) + big.measure(f"P{number}") + px(14), top + px(14) + big.metrics("ascent") * 0.55, text=tr(f"PLAYER {number}"),
             font=self.f_tag, fill=MUTED, anchor="w")
        size = int(min(right - left, foot - head - px(16)) * 0.8 / look.SCALE)
        if size >= 40:   # what sits there, large, between the number and the device
            picture = paint.icon(seat[1] if seat else "pad", paint.mix(look.PANEL if seat else NIGHT, tone if seat else DIM, 0.35),
                                 min(size, 72), 1.4)
            self.create_image((left + right) / 2, (head + foot) / 2, image=picture, tags="spots")
        y = bottom - px(22)
        if seat:
            device, kind, detail = seat
            text(left + px(22), y, text=shortened(tr(detail), self.f_hint, room), font=self.f_hint, fill=MUTED, anchor="sw")
            y -= self.f_hint.metrics("linespace") + px(2)
            text(left + px(56), y - px(2), text=shortened(tr(device), self.f_device, room - px(34)), font=self.f_device, fill=INK, anchor="sw")
            self.create_image(left + px(22), y, image=paint.icon(kind, tone, 26), anchor="sw", tags="spots")
        else:
            for words in reversed(self._wrapped(tr("Plug in a controller; Controls says who plays with what"), room, 2)):
                text(left + px(22), y, text=words, font=self.f_hint, fill=MUTED, anchor="sw")
                y -= self.f_hint.metrics("linespace")
            text(left + px(22), y - px(2), text=tr("FREE SEAT"), font=self.f_device, fill=INK, anchor="sw")
        if on:
            self.create_rectangle(left - px(5), top - px(5), right + px(5), bottom + px(5), outline=ICE, width=px(2), tags="spots")

    def _draw_spots(self):
        self.delete("spots")
        text = lambda *place, **style: self.create_text(*place, tags="spots", **style)
        image = lambda x, y, picture, anchor="nw": self.create_image(x, y, image=picture, anchor=anchor, tags="spots")
        if self.seats is None:
            for box in self.seat_boxes:
                text((box[0] + box[2]) / 2, (box[1] + box[3]) / 2, text=tr("Looking for controllers…"), font=self.f_hint, fill=MUTED)
        for number, spot in enumerate(self.seat_spots, 1):
            self._draw_seat(number, spot.box, self.seats[number - 1], spot is self.selected)
        left, top, right, bottom = self.main.box
        on = self.main is self.selected and self.main.enabled
        image(left, top, paint.plate(right - left, bottom - top, px(16), CREAM if on else (RED if self.main.enabled else look.SELECTED)))
        text((left + right) / 2, (top + bottom) / 2, text=self.main.label, font=self.f_main,
             fill=NIGHT if on else (CREAM if self.main.enabled else DIM))
        text((left + right) / 2, bottom + px(10), text=shortened(self.main.hint, self.f_hint, self.w - px(80)), font=self.f_hint,
             fill=INK if self.main.enabled else DIM, anchor="n")
        for spot in self.row:
            left, top, right, bottom = spot.box
            on = spot is self.selected and spot.enabled
            if on:
                image(left, top, paint.plate(right - left, bottom - top, px(10), CREAM))
            text((left + right) / 2, (top + bottom) / 2, text=spot.label, font=self.f_row, fill=NIGHT if on else (INK if spot.enabled else DIM))
        if self.card:
            left, top, right, bottom = self.card_box
            tone = RED if self.card.alarm else SKY
            image(left, top, paint.plate(right - left, bottom - top, px(16), look.PANEL))
            self.create_rectangle(left + px(18), top, right, top + px(3), fill=tone, outline="", tags="spots")
            y = top + px(12)
            text(left + px(20), y, text=shortened(self.card.title, self.card_title, right - left - px(32)), font=self.card_title, fill=INK, anchor="nw")
            y += self.card_title.metrics("linespace") + px(4)
            for words in self.card_lines:
                text(left + px(20), y, text=words, font=self.f_hint, fill="#c3d3d8", anchor="nw")
                y += self.f_hint.metrics("linespace")
            for number, spot in enumerate(self.buttons):
                main, on = number == 0, spot is self.selected
                x0, y0, x1, y1 = spot.box
                image(x0, y0, paint.plate(x1 - x0, y1 - y0, px(9), INK if on else (tone if main else look.SELECTED)))
                text(*spot.middle(), text=spot.label.upper(), font=self.f_bold, fill=NIGHT if on or main else INK)
        for spot, (title, value, colour, _run) in zip(self.chips, self.tags):
            left, top, right, _bottom = spot.box
            on = spot is self.selected
            image(left, top, paint.plate(right - left, px(22), px(7), INK if on else colour))
            text(left + px(12), top + px(11), text=title, font=self.f_tag, fill=NIGHT, anchor="w")
            text(left + px(4), top + px(41), text=shortened(value, self.f_value, right - left - px(6)), font=self.f_value, fill=INK, anchor="w")
            if on:
                self.create_rectangle(left - px(5), top - px(5), right + px(5), top + px(61), outline=ICE, width=px(2), tags="spots")

    def set_seats(self, seats, hint, footer):
        """The controllers changed: the seats, what PLAY says about them, and what the footer says about the keys."""
        hint, footer = tr(hint), tr(footer)
        if (seats, hint, footer) != (self.seats, self.main.hint, self.footer):
            self.seats, self.main.hint, self.footer = seats, hint, footer
            self._draw()

    def _moving(self):
        """Nothing moves on a hidden or minimized window, behind another one, while a game runs, or with the system's animations off."""
        return self.moves and self.winfo_viewable() and self.focus_displayof() is not None and not self.still()

    def _satellite(self):
        """The satellite on the wordmark's orbit, under the letters on the far side."""
        a = self.t * 0.035
        x, y = self._orbit(a, a, 1)[:2]
        r, near = px(4), math.sin(a) > 0
        self.coords(self.satellite, x - r, y - r, x + r, y + r)
        self.itemconfigure(self.satellite, fill=CREAM if near else TEAL)
        (self.tag_raise if near else self.tag_lower)(self.satellite, "word")

    def _fall(self):
        """Now and then a star falls across the sky above the seats, down to the left."""
        if self.falling is None:
            if self.t % FALL_EVERY == FALL_EVERY - 1:
                rnd = random.Random(self.t)
                x, y = rnd.uniform(0.55, 0.95) * self.w, rnd.uniform(0.02, 0.06) * self.h
                self.falling = [x, y, 0, self.create_line(x, y, x, y, fill=ICE, width=px(2), capstyle="round")]
            return
        x, y, age, item = self.falling
        if age > 8:
            self.delete(item)
            self.falling = None
            return
        dx, dy = px(26), px(10)
        tail = min(age, 4)
        self.coords(item, x - dx * age + dx * tail, y + dy * age - dy * tail, x - dx * age, y + dy * age)
        self.itemconfigure(item, fill=paint.mix(ICE, NIGHT, max(0.0, (age - 4) / 5)))
        self.falling[2] = age + 1

    def _tick(self):
        if not self.running: return
        try:
            moving = self._moving()
            if moving:
                for item, size, ph in self.cells[self.t % len(self.cells)] if self.cells else ():   # twinkle
                    step = int(1.5 + 1.5 * math.sin(self.t * 0.12 + ph) * 0.99)
                    self.itemconfigure(item, image=paint.shape("dot", size, TWINKLE[step]))
                self._fall()
                self.t += 1
                self._satellite()
        except KeyError:   # the focus is in a native dialog, which Tkinter has no widget for
            moving = False
        except tk.TclError:
            self.running = False; return
        self.timer = self.after(FRAME_MS if moving else STILL_MS, self._tick)


class HeaderStrip(tk.Canvas):
    """A sub-screen's header in the title screen's style: ◀ BACK, a cream plate with the screen's title, its tabs (page, label), the
    current tab underlined, and the red stripes of the wordmark along its foot. Left and right go through BACK and the tabs, Enter takes
    one; down goes to the page (on_down)."""

    def __init__(self, parent, title, tabs, current, on_tab, on_back, on_down=lambda: None, height=86):
        super().__init__(parent, bg=look.BG, highlightthickness=0, height=px(height), takefocus=1)
        self.f_title = font.Font(family=look.HEADING, size=25, weight="bold")
        self.f_tab = font.Font(family=look.HEADING, size=17, weight="bold")
        self.f_back = font.Font(family=look.HEADING, size=14, weight="bold")
        self.title, self.tabs, self.current, self.tall = tr(title), [(page, tr(said)) for page, said in tabs], current, px(height)
        self.places = [on_back] + [lambda p=page: on_tab(p) for page, _ in tabs]
        self.cursor = next((i + 1 for i, (page, _) in enumerate(tabs) if page == current), 0)
        self.focused = False; self.boxes = []
        self.bind("<Configure>", lambda e: self.draw())
        self.bind("<FocusIn>", lambda e: self._focus(True)); self.bind("<FocusOut>", lambda e: self._focus(False))
        self.bind("<Left>", lambda e: self._move(-1)); self.bind("<Right>", lambda e: self._move(1))
        self.bind("<Down>", lambda e: on_down())
        self.bind("<Return>", lambda e: self.places[self.cursor]()); self.bind("<space>", lambda e: self.places[self.cursor]())
        self.bind("<Motion>", lambda e: hand(self, self._at(e) is not None))
        self.bind("<Button-1>", self._click)

    def _at(self, event):
        return next((i for i, (left, right) in enumerate(self.boxes) if left <= event.x <= right), None)

    def _click(self, event):
        at = self._at(event)
        if at is not None:
            self.places[at]()

    def _focus(self, on):
        self.focused = on
        self.draw()

    def _move(self, direction):
        self.cursor = max(0, min(len(self.places) - 1, self.cursor + direction))
        self.draw()

    def draw(self):
        self.delete("all")
        w, h = max(self.winfo_width(), 400), self.tall
        back_w = self.f_back.measure(tr("BACK")) + px(22)
        tw = self.f_title.measure(self.title) + px(48)
        x0 = px(136)
        self.create_rectangle(0, h - px(8), w, h - px(4), fill=RED, outline="")
        self.create_rectangle(0, h - px(2), w, h, fill=ORANGE, outline="")
        self.create_image(px(24), h / 2, image=paint.shape("before", px(15), SKY), anchor="w")
        self.create_text(px(46), h / 2, text=tr("BACK"), font=self.f_back, fill=INK, anchor="w")
        self.boxes = [(px(14), px(34) + back_w)]
        edge = px(20)
        self.create_image(x0, edge - px(2), image=paint.plate(tw, h - 2 * edge, px(12), CREAM), anchor="nw")
        self.create_text(x0 + tw / 2, h / 2 - px(2), text=self.title, font=self.f_title, fill=NIGHT)
        x = x0 + tw + px(48)
        for page, lab in self.tabs:
            on = page == self.current
            lw = self.f_tab.measure(lab)
            self.create_text(x, h / 2 - px(2), text=lab, font=self.f_tab, fill=INK if on else MUTED, anchor="w")
            if on:
                self.create_image(x - px(4), h / 2 + px(13), image=paint.plate(lw + px(6), px(5), px(2), SKY), anchor="nw")
            self.boxes.append((x - px(12), x + lw + px(12)))
            x += lw + px(34)
        if self.focused:
            left, right = self.boxes[self.cursor]
            self.create_rectangle(left, h / 2 - px(24), right, h / 2 + px(20), outline=ICE, width=px(2))
