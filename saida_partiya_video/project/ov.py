# Overlays & motion graphics. Every function: f(layer, t, dur, **p) where t is seconds since scene start.
from lib import *
import json

# ---------- persistent elements ----------
def bug(layer, T, alpha=1.0):
    """Top-left programme bug (own branding, no broadcaster marks)."""
    if alpha <= 0: return
    f1 = font(FXB, 26); f2 = font(FSB, 24)
    rect(layer, (60, 52, 60 + 132, 96), RED, alpha)
    draw_text(layer, (126, 74), "TAHLIL", f1, alpha=alpha, anchor="mm", shadow=False)
    rect(layer, (192, 52, 192 + 330, 96), (10, 20, 40), alpha * 0.85)
    draw_text(layer, (208, 74), "4-DEKABR, 2026 · TOSHKENT", f2, alpha=alpha, anchor="lm", shadow=False)

TICKER = ("  •  O‘zLiDeP «Yangi O‘zbekiston» partiyasi deb qayta nomlandi  •  Saida Mirziyoyeva partiya raisi etib bir ovozdan saylandi"
          "  •  Kongressda qariyb 1 500 delegat ishtirok etdi  •  Partiya Qonunchilik palatasidagi 150 o‘rindan 64 tasiga ega"
          "  •  Partiyaning yangi dasturi va logotipi tasdiqlandi  •  Navbatdagi parlament saylovlari — 2029-yil")
_tick = {}
def ticker(layer, T, alpha=1.0):
    if alpha <= 0: return
    f = font(FSB, 30)
    if "img" not in _tick:
        tmp = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
        tw = text_size(tmp, TICKER, f)[0]
        im = Image.new("RGBA", (tw + 40, 56), (0, 0, 0, 0))
        ImageDraw.Draw(im).text((0, 28), TICKER, font=f, fill=WHITE + (255,), anchor="lm")
        _tick["img"] = im; _tick["w"] = tw
    y0 = H - 66
    rect(layer, (0, y0, W, H), (245, 245, 248), alpha * 0.0)
    rect(layer, (0, y0, W, y0 + 56), (10, 20, 40), alpha * 0.9)
    rect(layer, (0, y0, 260, y0 + 56), RED, alpha)
    off = int(T * 130) % _tick["w"]
    strip = Image.new("RGBA", (W - 260, 56), (0, 0, 0, 0))
    strip.alpha_composite(_tick["img"], (-off, 0))
    if _tick["w"] - off < W: strip.alpha_composite(_tick["img"], (_tick["w"] - off, 0))
    if alpha < 1:
        a = strip.getchannel("A").point(lambda v: int(v * alpha)); strip.putalpha(a)
    layer.alpha_composite(strip, (260, y0))
    draw_text(layer, (130, y0 + 28), "YANGILIK", font(FXB, 28), alpha=alpha, anchor="mm", shadow=False)

def credit(layer, txt, alpha=1.0, ticker_on=True):
    if not txt or alpha <= 0: return
    f = font(FSB, 21)
    d = ImageDraw.Draw(layer); tw, th, _ = text_size(d, txt, f)
    y = H - (100 if ticker_on else 46)
    rect(layer, (W - 60 - tw - 24, y - 6, W - 60, y + 26), (0, 0, 0), alpha * 0.55)
    draw_text(layer, (W - 60 - tw - 12, y + 10), txt, f, fill=(235, 235, 235), alpha=alpha, anchor="lm", shadow=False)

# ---------- scene overlays ----------
def lower_third(layer, t, dur, title, sub="", t_in=0.3, t_out=None):
    t_out = t_out if t_out is not None else dur - 0.3
    a = appear(t, t_in, t_out, 0.35)
    if a <= 0: return
    slide = (1 - ease_out((t - t_in) / 0.45)) * -500
    ft = font(FXB, 46); fs = font(FSB, 30); d = ImageDraw.Draw(layer)
    tw = text_size(d, title, ft)[0]; sw = text_size(d, sub, fs)[0] if sub else 0
    w = max(tw, sw) + 70; x = 110 + slide; y = H - 300
    rect(layer, (x, y, x + 12, y + (128 if sub else 76)), RED, a)
    rect(layer, (x + 12, y, x + w, y + 72), (255, 255, 255), a * 0.96)
    draw_text(layer, (x + 40, y + 37), title, ft, fill=NAVY, alpha=a, anchor="lm", shadow=False)
    if sub:
        rect(layer, (x + 12, y + 72, x + 12 + sw + 56, y + 128), (10, 20, 40), a * 0.92)
        draw_text(layer, (x + 40, y + 100), sub, fs, alpha=a, anchor="lm", shadow=False)

def tag(layer, t, dur, text, t_in=0.2, t_out=None, pos="tr", color=RED, size=40):
    t_out = t_out if t_out is not None else dur - 0.2
    a = appear(t, t_in, t_out, 0.25)
    if a <= 0: return
    f = font(FB, size); d = ImageDraw.Draw(layer); tw, th, _ = text_size(d, text, f)
    s = back_out((t - t_in) / 0.4)
    x = W - 90 - tw if pos == "tr" else 90 if pos == "tl" else (W - tw) // 2
    y = 140 if pos in ("tr", "tl") else 140
    x += (1 - s) * 60
    rect(layer, (x - 24, y - 14, x + tw + 24, y + th + 30), color, a)
    draw_text(layer, (x, y - 4), text, f, alpha=a, shadow=False)

def kinetic(layer, t, dur, lines, t_in=0.2, t_out=None, y=None, size=96, stagger=0.18, align="center",
            colors=None, box=False, x=None):
    """Big headline lines sliding up."""
    t_out = t_out if t_out is not None else dur - 0.25
    f = font(FB, size); d = ImageDraw.Draw(layer)
    lh = int(size * 1.18); total = lh * len(lines)
    y0 = (H - total) // 2 if y is None else y
    for i, ln in enumerate(lines):
        ti = t_in + i * stagger; a = appear(t, ti, t_out, 0.3)
        if a <= 0: continue
        dy = (1 - ease_out((t - ti) / 0.45)) * 50
        col = (colors[i] if colors else WHITE)
        tw = text_size(d, ln, f)[0]
        xx = (W - tw) // 2 if align == "center" else (x or 110)
        if box:
            rect(layer, (xx - 26, y0 + i * lh + dy - 8, xx + tw + 26, y0 + i * lh + dy + lh - 4), (10, 20, 40), a * 0.82)
        draw_text(layer, (xx, y0 + i * lh + dy), ln, f, fill=col, alpha=a)

def vignette(layer, t, dur, strength=170):
    if "v" not in _tick:
        y = np.linspace(-1, 1, H)[:, None]; x = np.linspace(-1, 1, W)[None, :]
        r = np.clip(np.sqrt(x ** 2 * 0.6 + y ** 2 * 0.9) - 0.35, 0, 1)
        a = (r / r.max()) ** 1.5
        _tick["v"] = a
    a = (_tick["v"] * strength).astype(np.uint8)
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); im.putalpha(Image.fromarray(a))
    layer.alpha_composite(im)

def darken(layer, t, dur, amount=0.45, bottom=False):
    if bottom:
        if "g" not in _tick:
            y = np.linspace(0, 1, H)[:, None] * np.ones((1, W))
            _tick["g"] = (np.clip((y - 0.45) / 0.55, 0, 1) ** 1.4 * 235).astype(np.uint8)
        im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); im.putalpha(Image.fromarray(_tick["g"])); layer.alpha_composite(im)
    else:
        layer.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, int(255 * amount))))

def quote(layer, t, dur, text, author="", t_in=0.4, t_out=None, size=58, y=None, maxw=1500, panel=True):
    t_out = t_out if t_out is not None else dur - 0.3
    a = appear(t, t_in, t_out, 0.35)
    if a <= 0: return
    f = font(FXB, size); fa = font(FSB, 32); d = ImageDraw.Draw(layer)
    lines = wrap(d, text, f, maxw); lh = int(size * 1.25)
    hgt = lh * len(lines) + (70 if author else 0)
    yy = (H - hgt) // 2 if y is None else y
    if panel:
        rect(layer, (130, yy - 50, 130 + maxw + 120, yy + hgt + 40), (8, 16, 34), a * 0.78)
        rect(layer, (130, yy - 50, 142, yy + hgt + 40), RED, a)
    draw_text(layer, (170, yy - 70), "“", font(FB, 150), fill=RED, alpha=a, shadow=False)
    # typewriter-ish reveal by line
    for i, ln in enumerate(lines):
        ai = a * appear(t, t_in + 0.15 + i * 0.25, None, 0.3)
        draw_text(layer, (190, yy + i * lh), ln, f, alpha=ai)
    if author:
        draw_text(layer, (190, yy + lh * len(lines) + 20), "— " + author, fa, fill=GOLD, alpha=a * appear(t, t_in + 0.6), shadow=False)

def counter(layer, t, dur, v0, v1, label, t_in=0.2, t_run=1.2, fmt="{:,}", size=170, y=None, suffix=""):
    a = appear(t, t_in, dur - 0.2, 0.3)
    if a <= 0: return
    p = ease_out((t - t_in) / t_run); v = v0 + (v1 - v0) * p
    txt = fmt.format(int(round(v))).replace(",", " ") + suffix
    f = font(FB, size); d = ImageDraw.Draw(layer); yy = (H // 2 - 140) if y is None else y
    draw_text(layer, (W // 2, yy), txt, f, alpha=a, anchor="mt")
    draw_text(layer, (W // 2, yy + size + 20), label, font(FXB, 48), fill=GOLD, alpha=a, anchor="mt")

def year_strip(layer, t, dur, years, active_times, t_in=0.2):
    """Bottom timeline strip with dots that light up."""
    a = appear(t, t_in, dur - 0.2)
    if a <= 0: return
    x0, x1, y = 360, W - 360, 200
    d = ImageDraw.Draw(layer)
    rect(layer, (x0 - 60, y - 70, x1 + 60, y + 70), (8, 16, 34), a * 0.75)
    d.line([(x0, y), (x1, y)], fill=(255, 255, 255, int(120 * a)), width=4)
    n = len(years)
    for i, yr in enumerate(years):
        x = x0 + (x1 - x0) * i / (n - 1)
        on = t >= active_times[i]
        s = back_out((t - active_times[i]) / 0.35) if on else 0
        r = 12 + 10 * s
        d.ellipse((x - r, y - r, x + r, y + r), fill=(RED if on else (90, 100, 120)) + (int(255 * a),))
        draw_text(layer, (x, y + 30), str(yr), font(FB, 44 if on else 36), fill=WHITE if on else GREY, alpha=a, anchor="mt")
    draw_text(layer, (x0 - 30, y - 58), "PREZIDENTLIK SAYLOVLARI · O‘zLiDeP NOMZODI", font(FSB, 24), fill=GOLD, alpha=a, shadow=False)

def flash(layer, t, dur, at=0.0, d=0.18):
    if at <= t < at + d:
        layer.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(255 * (1 - (t - at) / d)))))

def number_badge(layer, t, dur, num, title, t_in=0.2):
    a = appear(t, t_in, dur - 0.25)
    if a <= 0: return
    s = back_out((t - t_in) / 0.45)
    r = int(70 * s)
    d = ImageDraw.Draw(layer); cx, cy = 190, 200
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=RED + (int(255 * a),))
    draw_text(layer, (cx, cy + 4), num, font(FB, int(90 * max(s, 0.01))), alpha=a, anchor="mm", shadow=False)
    f = font(FB, 56); tw = text_size(d, title, f)[0]
    rect(layer, (290, cy - 44, 290 + tw + 50, cy + 44), (8, 16, 34), a * 0.85)
    draw_text(layer, (315, cy), title, f, alpha=a * appear(t, t_in + 0.2), anchor="lm", shadow=False)

def chips(layer, t, dur, items, times, y=None, size=44):
    """Pill labels appearing at given times, laid out in a row (wrapping)."""
    f = font(FXB, size); d = ImageDraw.Draw(layer)
    widths = [text_size(d, s, f)[0] + 70 for s in items]
    rows = [[]]; cur = 0
    for i, w_ in enumerate(widths):
        if cur + w_ > W - 260 and rows[-1]: rows.append([]); cur = 0
        rows[-1].append(i); cur += w_ + 24
    yy = (H - 300) if y is None else y
    for r_, row in enumerate(rows):
        tot = sum(widths[i] for i in row) + 24 * (len(row) - 1); x = (W - tot) // 2
        for i in row:
            a = appear(t, times[i], dur - 0.2, 0.25)
            if a > 0:
                s = back_out((t - times[i]) / 0.35); yo = (1 - s) * 30
                rect(layer, (x, yy + r_ * 100 + yo, x + widths[i], yy + r_ * 100 + 80 + yo), RED if i == len(items) - 1 and len(items) > 4 else (255, 255, 255), a, radius=40)
                col = WHITE if (i == len(items) - 1 and len(items) > 4) else NAVY
                draw_text(layer, (x + widths[i] // 2, yy + r_ * 100 + 40 + yo), items[i], f, fill=col, alpha=a, anchor="mm", shadow=False)
            x += widths[i] + 24

def caption_box(layer, t, dur, text, t_in=0.3, size=40, y=None):
    a = appear(t, t_in, dur - 0.25)
    if a <= 0: return
    f = font(FXB, size); d = ImageDraw.Draw(layer); tw, th, _ = text_size(d, text, f)
    yy = H - 250 if y is None else y; x = (W - tw) // 2
    rect(layer, (x - 30, yy - 18, x + tw + 30, yy + th + 30), (8, 16, 34), a * 0.85)
    rect(layer, (x - 30, yy - 18, x - 22, yy + th + 30), RED, a)
    draw_text(layer, (x, yy - 2), text, f, alpha=a, shadow=False)
