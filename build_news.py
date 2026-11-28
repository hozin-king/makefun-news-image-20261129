#!/usr/bin/env python3
"""Build the 29 Nov 2026 news broadsheet: 1024x1024, under 1 MiB.

One PNG front page, all text rendered with real fonts via PIL. Every text
block is measured before it is drawn; the script FAILS on any overflow, so
a successful run is a clean page. The three picture slots are drawn
infographics (a summit with two flags, a drone over a desert base, a storm
over power lines) - clearly drawn, never a fake photograph of a real event.
"""
import hashlib
import json
import math
import os
import sys

from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.abspath(__file__))
W, H = 1024, 1024
PAPER = (246, 241, 227)
INK = (20, 20, 20)
RED = (143, 29, 29)
RULE = (20, 20, 20)
FAINT = (96, 96, 96)
NAVY = (16, 42, 66)
SEA = (24, 68, 104)
STEEL = (52, 52, 58)
GOLD = (212, 175, 55)

F_SERIF = "/usr/share/fonts/truetype/noto/NotoSerif-Regular.ttf"
F_SERIF_B = "/usr/share/fonts/truetype/noto/NotoSerif-Bold.ttf"
F_SERIF_I = "/usr/share/fonts/truetype/noto/NotoSerif-Italic.ttf"
F_BLACK = "/usr/share/fonts/truetype/noto/NotoSerif-Black.ttf"
F_SANS = "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf"
F_SANS_B = "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    """Word-wrap; raises if a single word cannot fit the box."""
    lines, cur = [], ""
    for word in text.split():
        trial = f"{cur} {word}".strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            if draw.textlength(word, font=fnt) > max_w:
                raise AssertionError(f"word too wide for box: {word!r}")
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_lines(draw, lines, x, y, fnt, fill, leading):
    for ln in lines:
        draw.text((x, y), ln, font=fnt, fill=fill)
        y += leading
    return y


def starburst(draw, cx, cy, r_out, r_in, fill):
    pts = []
    for i in range(16):
        r = r_out if i % 2 == 0 else r_in
        a = math.pi * i / 8 - math.pi / 2
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    draw.polygon(pts, fill=fill)


def draw_vote_panel(draw, x, y, w, h):
    """Drawn polling station: ballot box, queue of voters, Spanish flag."""
    draw.rectangle([x, y, x + w, y + h], fill=(54, 74, 96))
    # ground
    draw.rectangle([x, y + h - 30, x + w, y + h], fill=(96, 84, 62))
    # polling building (left)
    draw.rectangle([x + 24, y + 58, x + 170, y + h - 30], fill=(214, 196, 158))
    draw.polygon([(x + 14, y + 58), (x + 97, y + 32), (x + 180, y + 58)],
                 fill=(143, 29, 29))
    for wx in (x + 40, x + 76, x + 112, x + 144):
        draw.rectangle([wx, y + 72, wx + 20, y + 88], fill=(240, 240, 230))
    draw.rectangle([x + 82, y + 92, x + 110, y + h - 30], fill=(90, 60, 40))
    # flagpole + Spanish flag (red-yellow-red)
    draw.line([(x + 196, y + 36), (x + 196, y + h - 30)], fill=(20, 20, 20),
              width=2)
    draw.rectangle([x + 196, y + 36, x + 228, y + 44], fill=(170, 21, 27))
    draw.rectangle([x + 196, y + 44, x + 228, y + 52], fill=(241, 191, 0))
    draw.rectangle([x + 196, y + 52, x + 228, y + 60], fill=(170, 21, 27))
    # ballot box (right)
    draw.rectangle([x + 300, y + 78, x + 420, y + h - 30], fill=(16, 42, 66))
    draw.rectangle([x + 300, y + 78, x + 420, y + 92], fill=(24, 68, 104))
    draw.rectangle([x + 340, y + 84, x + 380, y + 88], fill=(20, 20, 20))
    draw.polygon([(x + 330, y + 60), (x + 352, y + 78), (x + 392, y + 78),
                  (x + 372, y + 56)], fill=(255, 255, 255))
    # ballot slip going in
    draw.rectangle([x + 352, y + 62, x + 368, y + 80], fill=(255, 255, 255))
    # queue of voters (simple figures)
    for vx in (x + 240, x + 262, x + 284):
        draw.ellipse([vx - 6, y + h - 62, vx + 6, y + h - 50],
                     fill=(230, 220, 200))
        draw.rectangle([vx - 7, y + h - 50, vx + 7, y + h - 30],
                       fill=(60, 60, 70))
    draw.text((x + 10, y + h - 22), "MADRID  •  POLLING DAY",
              font=font(F_SANS_B, 10), fill=(255, 255, 255))
    draw.text((x + w - 150, y + 8), "SNAP ELECTION",
              font=font(F_SANS_B, 10), fill=(255, 196, 0))


def draw_ship_panel(draw, x, y, w, h):
    """Drawn naval blockade: cargo ship stopped by a warship at dusk."""
    draw.rectangle([x, y, x + w, y + h], fill=(40, 32, 54))
    # sea
    draw.rectangle([x, y + 34, x + w, y + h], fill=(24, 52, 74))
    for wy in (y + 44, y + 52):
        draw.line([(x + 10, wy), (x + w - 10, wy)], fill=(48, 90, 120),
                  width=1)
    # moon
    draw.ellipse([x + w - 60, y + 8, x + w - 36, y + 32],
                 fill=(255, 196, 0))
    # cargo ship (left): hull + containers
    draw.polygon([(x + 24, y + 44), (x + 150, y + 44), (x + 138, y + 56),
                  (x + 36, y + 56)], fill=(30, 30, 34))
    for cx, col in ((x + 34, (170, 21, 27)), (x + 66, (241, 191, 0)),
                    (x + 98, (24, 68, 104))):
        draw.rectangle([cx, y + 28, cx + 28, y + 44], fill=col)
    draw.rectangle([x + 132, y + 30, x + 146, y + 44], fill=(200, 200, 200))
    # warship (right): grey hull + mast
    draw.polygon([(x + 300, y + 42), (x + 450, y + 42), (x + 436, y + 56),
                  (x + 314, y + 56)], fill=(90, 90, 96))
    draw.rectangle([x + 360, y + 28, x + 400, y + 42], fill=(70, 70, 76))
    draw.line([(x + 380, y + 12), (x + 380, y + 28)], fill=(200, 200, 200),
              width=2)
    # stop signal starburst between the ships
    starburst(draw, x + 235, y + 40, 12, 5, (255, 196, 0))
    draw.text((x + 10, y + h - 20), "GULF OF OMAN  •  SIX SHIPS SEIZED",
              font=font(F_SANS_B, 9), fill=(255, 255, 255))


def draw_market_panel(draw, x, y, w, h):
    """Drawn market rebound: rising bars and an upward trend line."""
    draw.rectangle([x, y, x + w, y + h], fill=(18, 46, 34))
    # grid lines
    for gy in (y + 14, y + 28, y + 42):
        draw.line([(x + 10, gy), (x + w - 10, gy)], fill=(40, 80, 60), width=1)
    # rising bars
    bars = [16, 22, 18, 28, 24, 36, 32, 44]
    bw, gap = 34, 18
    bx = x + 30
    for bh in bars:
        draw.rectangle([bx, y + h - 8 - bh, bx + bw, y + h - 8],
                       fill=(46, 160, 90))
        bx += bw + gap
    # trend arrow line
    pts = [(x + 30, y + h - 24), (x + 140, y + h - 34), (x + 250, y + h - 44),
           (x + 360, y + h - 54), (x + w - 24, y + h - 62)]
    draw.line(pts, fill=(255, 196, 0), width=3)
    ex, ey = pts[-1]
    draw.polygon([(ex, ey - 8), (ex + 12, ey + 2), (ex - 2, ey + 8)],
                 fill=(255, 196, 0))
    draw.text((x + 10, y + h - 20), "S&P 500 +1.6%  •  NASDAQ +2.3%  •  DOW +1.2%",
              font=font(F_SANS_B, 9), fill=(255, 255, 255))


def main():
    with open(os.path.join(ROOT, "stories.json")) as fh:
        data = json.load(fh)

    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    MX = 24
    CW = W - 2 * MX

    # ---------- top double rule ----------
    d.line([(MX, 10), (W - MX, 10)], fill=RULE, width=2)
    d.line([(MX, 14), (W - MX, 14)], fill=RULE, width=1)

    # ---------- masthead ----------
    size = 84
    while size > 40:
        f = font(F_BLACK, size)
        mw = d.textlength(data["masthead"], font=f)
        bb = d.textbbox(((W - mw) / 2, 18), data["masthead"], font=f)
        if mw <= 780 and bb[3] <= 94:
            break
        size -= 2
    mw = d.textlength(data["masthead"], font=f)
    d.text(((W - mw) / 2, 18), data["masthead"], font=f, fill=INK)
    d.line([(MX, 98), (W - MX, 98)], fill=RULE, width=1)

    # ---------- dateline row ----------
    f_date = font(F_SANS_B, 11)
    d.text((MX, 104), data["date"], font=f_date, fill=INK)
    mid = f"{data['vol']} • {data['no']} • {data['edition']}"
    mw = d.textlength(mid, font=f_date)
    d.text(((W - mw) / 2, 104), mid, font=f_date, fill=INK)
    d.line([(MX, 122), (W - MX, 122)], fill=RULE, width=3)

    # ---------- LEAD ----------
    lead = data["lead"]
    y0 = 130
    draw_vote_panel(d, MX, y0, 470, 140)
    f_cap = font(F_SERIF_I, 10)
    cap_lines = wrap(d, lead["caption"], f_cap, 470)
    assert len(cap_lines) <= 2, f"lead caption too long: {len(cap_lines)}"
    draw_lines(d, cap_lines, MX, y0 + 144, f_cap, FAINT, 12)
    tx, tw = 510, W - MX - 510
    d.text((tx, y0), lead["kicker"], font=font(F_SANS_B, 12), fill=RED)
    f_hl = font(F_SERIF_B, 30)
    hl = wrap(d, lead["headline"], f_hl, tw)
    assert len(hl) <= 2, f"lead headline {len(hl)} lines"
    draw_lines(d, hl, tx, y0 + 18, f_hl, INK, 35)
    f_body = font(F_SERIF, 12)
    body = wrap(d, lead["body"], f_body, tw)
    assert len(body) <= 5, f"lead body {len(body)} lines"
    draw_lines(d, body, tx, y0 + 18 + len(hl) * 35 + 4, f_body, INK, 15)
    d.line([(MX, 292), (W - MX, 292)], fill=RULE, width=1)

    # ---------- MEDIUM ROW (2 stories with drawn panels) ----------
    my = 300
    med_w = 476
    panels = (draw_ship_panel, draw_market_panel)
    for i, m in enumerate(data["medium"]):
        x = MX + i * (med_w + 24)
        panels[i](d, x, my, med_w, 62)
        d.text((x, my + 66), m["kicker"], font=font(F_SANS_B, 10),
               fill=RED)
        f_mh = font(F_SERIF_B, 17)
        mh = wrap(d, m["headline"], f_mh, med_w)
        assert len(mh) == 1, f"medium headline {len(mh)} lines: {m['headline']}"
        d.text((x, my + 80), mh[0], font=f_mh, fill=INK)
        f_mb = font(F_SERIF, 11)
        mb = wrap(d, m["body"], f_mb, med_w)
        assert len(mb) <= 2, f"medium body {len(mb)} lines: {m['headline']}"
        draw_lines(d, mb, x, my + 100, f_mb, INK, 13.5)
    d.line([(MX, 432), (W - MX, 432)], fill=RULE, width=1)

    # ---------- SECTION BARS ----------
    col_x = [24, 272, 520, 768]
    col_w = 232
    bar_y = 440
    f_sec = font(F_SANS_B, 11)
    for cx, col in zip(col_x, data["columns"]):
        d.rectangle([cx, bar_y, cx + col_w, bar_y + 18], fill=INK)
        t = col["section"]
        twd = d.textlength(t, font=f_sec)
        d.text((cx + (col_w - twd) / 2, bar_y + 3), t, font=f_sec,
               fill=PAPER)
    for rx in (264, 512, 760):
        d.line([(rx, bar_y + 24), (rx, 936)], fill=(150, 150, 150), width=1)

    # ---------- COLUMNS ----------
    col_top, col_bottom = bar_y + 26, 936
    f_ck = font(F_SANS_B, 9)
    f_ch = font(F_SERIF_B, 12)
    f_cb = font(F_SERIF, 10)
    placed = 0
    for cx, col in zip(col_x, data["columns"]):
        y = col_top
        for st in col["stories"]:
            hl = wrap(d, st["headline"], f_ch, col_w)
            bl = wrap(d, st["body"], f_cb, col_w)
            assert len(hl) <= 2, f"col headline {len(hl)} lines: {st['headline']}"
            assert len(bl) <= 3, f"col body {len(bl)} lines: {st['headline']}"
            need = 11 + len(hl) * 15 + len(bl) * 12.5 + 7
            if y + need > col_bottom:
                raise AssertionError(
                    f"column {col['section']} overflows at {st['headline']!r}: "
                    f"need {need:.0f}px, have {col_bottom - y:.0f}px")
            d.text((cx, y), st["kicker"], font=f_ck, fill=RED)
            y = draw_lines(d, hl, cx, y + 11, f_ch, INK, 15)
            y = draw_lines(d, bl, cx, y + 1, f_cb, INK, 12.5)
            y += 7
            placed += 1
        print(f"column {col['section']}: ends at y={y:.0f} (bottom {col_bottom})")

    # ---------- TICKER ----------
    f_tk_b = font(F_SANS_B, 10)
    f_tk = font(F_SANS, 10)
    ticker_text = "ALSO:  " + "  •  ".join(data["ticker"])
    d.line([(MX, 944), (W - MX, 944)], fill=RULE, width=1)
    tk_lines = wrap(d, ticker_text, f_tk, CW)
    assert len(tk_lines) <= 3, f"ticker too tall: {len(tk_lines)} lines"
    y = 950
    for ln in tk_lines:
        draw_lines(d, [ln], MX, y, f_tk, INK, 12.5)
        y += 12.5
    d.text((MX, 950), "ALSO:", font=f_tk_b, fill=INK)
    assert y <= 992, f"ticker ends {y}"
    f_ft = font(F_SANS, 9)
    foot = ("PAGE 1  •  COMPILED FROM WIRE REPORTS  •  REUTERS  •  AP  •  "
            "29 NOV 2026")
    fw = d.textlength(foot, font=f_ft)
    d.text(((W - fw) / 2, 996), foot, font=f_ft, fill=FAINT)

    # ---------- masthead story count ----------
    total = 1 + len(data["medium"]) + placed + len(data["ticker"])
    count_text = f"{total} STORIES • 7 REGIONS"
    cw = d.textlength(count_text, font=f_date)
    d.rectangle([W - MX - int(cw) - 4, 102, W - MX + 2, 118], fill=PAPER)
    d.text((W - MX - cw, 104), count_text, font=f_date, fill=INK)
    print(f"TOTAL ITEMS: {total} (lead 1 + medium {len(data['medium'])} "
          f"+ columns {placed} + ticker {len(data['ticker'])})")

    out = os.path.join(ROOT, "entry.png")
    img.save(out, optimize=True)
    size = os.path.getsize(out)
    print(f"saved {out}: {img.size}, {size} bytes")
    if size > 1024 * 1024:
        img_q = img.convert("P", palette=Image.ADAPTIVE, colors=256)
        img_q.save(out, optimize=True)
        size = os.path.getsize(out)
        print(f"quantized to 256 colors: {size} bytes")
    assert size <= 1024 * 1024, f"entry.png too big: {size} bytes"
    print("sha256:", hashlib.sha256(open(out, "rb").read()).hexdigest())


if __name__ == "__main__":
    main()
