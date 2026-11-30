#!/usr/bin/env python3
"""Render the 29 November 2026 world-news broadsheet (1024x1024, deterministic).

Layout follows the #1 entry of this competition: date masthead, big-number
stat strip, region chips, UTC timeline, three heroes with code-drawn scenes,
an 11-story grid in 4 columns with the pinned world map in the bottom-right
cell, a 25-item ALSO ON list in 3 columns and a DATE CHECK footer. Every
story is dated 29 November 2026 and carries its source. No network, no
randomness, no timestamps: two runs are byte identical.
"""
import math
import sys
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
M = 8                      # outer margin
CW = W - 2 * M             # content width = 1008

PAPER = (247, 243, 232)
INK = (26, 26, 26)
INK_SOFT = (74, 74, 66)
RED = (185, 28, 28)
RED_DK = (153, 27, 27)
TEAL = (15, 118, 110)
BLUE = (29, 78, 216)
GREEN = (21, 128, 61)
AMBER = (180, 83, 9)
SLATE = (51, 65, 85)
GREY_LINE = (196, 188, 168)
MAP_FILL = (216, 210, 192)
MAP_LINE = (150, 142, 122)
SEA_DK = (59, 130, 246)

SERIFB = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SERIFI = "/usr/share/fonts/truetype/noto/NotoSerif-Italic.ttf"
SANSB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def F(path, size):
    return ImageFont.truetype(path, size)


def wrap(text, font, max_w):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if font.getlength(t) <= max_w:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def draw_wrapped(d, x, y, text, font, color, max_w, lh, max_lines=None):
    lines = wrap(text, font, max_w)
    if max_lines is not None:
        lines = lines[:max_lines]
    for ln in lines:
        d.text((x, y), ln, font=font, fill=color)
        y += lh
    return y


def pill(d, x, y, text, font, bg, fg=(255, 255, 255)):
    w = int(font.getlength(text)) + 10
    h = font.size + 6
    d.rounded_rectangle([x, y, x + w, y + h], radius=h // 2, fill=bg)
    d.text((x + 5, y + 3), text, font=font, fill=fg)
    return w


STATUS = {
    "CONFIRMED": (21, 128, 61),
    "REPORTED": (180, 83, 9),
    "CLAIM": (185, 28, 28),
    "OFFICIAL": (15, 118, 110),
}


def status_pill(d, x, y, status):
    return pill(d, x, y, status, F(SANSB, 9), STATUS[status])


def hline(d, x0, x1, y, color=INK, w=2):
    d.line([(x0, y), (x1, y)], fill=color, width=w)


def draw_header(img, d):
    y = 14
    # ---- 1. kicker ------------------------------------------------------
    fk = F(SANSB, 11)
    left = "THE WORLD IN ONE DAY"
    right = "39 DATED STORIES  \u00b7  9 REGIONS  \u00b7  ALL FROM SUNDAY 29 NOVEMBER 2026"
    d.text((M + 4, y), left, font=fk, fill=RED)
    rw = fk.getlength(right)
    d.text((M + CW - 4 - rw, y), right, font=fk, fill=INK)
    y += 18
    hline(d, M + 4, M + CW - 4, y, INK, 2)
    y += 8

    # ---- 2. masthead ----------------------------------------------------
    fm = F(SERIFB, 46)
    title = "Sunday 29 November 2026"
    tw = fm.getlength(title)
    d.text(((W - tw) / 2, y), title, font=fm, fill=INK)
    y += 56
    fsub = F(SERIFI, 14)
    sub = "Spain votes in a snap election  \u00b7  Iran claims two tankers mined off Hormuz  \u00b7  Taiwan\u2019s final count keeps Taipei blue"
    sw = fsub.getlength(sub)
    d.text(((W - sw) / 2, y), sub, font=fsub, fill=RED_DK)
    y += 24
    hline(d, M + 4, M + CW - 4, y, INK, 2)
    y += 6

    # ---- 3. stat strip --------------------------------------------------
    stats = [
        ("38.7M", "Spaniards vote today"),
        ("7,434,677", "yes votes, Taiwan referendum"),
        ("11 of 22", "Taiwan posts taken by KMT"),
        ("10 \u00b7 110", "dead and hurt in Kunar"),
        ("21", "killed at Myanmar wedding"),
        ("5.0", "magnitude, LA quake"),
    ]
    cell_w = CW / 6
    fnum = F(SERIFB, 26)
    fcap = F(SANS, 9)
    sy = y
    for i, (num, cap) in enumerate(stats):
        x0 = M + i * cell_w
        nw = fnum.getlength(num)
        d.text((x0 + (cell_w - nw) / 2, sy), num, font=fnum, fill=RED)
        cw2 = fcap.getlength(cap)
        d.text((x0 + (cell_w - cw2) / 2, sy + 32), cap, font=fcap, fill=INK_SOFT)
        if i:
            d.line([(x0, sy + 2), (x0, sy + 46)], fill=GREY_LINE, width=1)
    y = sy + 52
    hline(d, M + 4, M + CW - 4, y, INK, 2)
    y += 5

    # ---- 4. region strip -------------------------------------------------
    regions = [
        ("EUROPE", 12, (29, 78, 216)), ("MIDDLE EAST", 7, (185, 28, 28)),
        ("EAST ASIA", 2, (21, 128, 61)), ("S. & C. ASIA", 4, (15, 118, 110)),
        ("SE ASIA", 1, (2, 132, 199)), ("N. AMERICA", 2, (51, 65, 85)),
        ("LATIN AM.", 7, (190, 24, 93)), ("AFRICA", 1, (180, 83, 9)),
        ("OCEANIA", 3, (4, 120, 87)),
    ]
    fr = F(SANSB, 10)
    x = M + 4
    for name, n, col in regions:
        label = "%s %d" % (name, n)
        w = int(fr.getlength(label)) + 12
        d.rounded_rectangle([x, y, x + w, y + 20], radius=10, fill=col)
        d.text((x + 6, y + 4), label, font=fr, fill=(255, 255, 255))
        x += w + 5
    y += 25
    hline(d, M + 4, M + CW - 4, y, GREY_LINE, 1)
    y += 5

    # ---- 5. UTC timeline -------------------------------------------------
    ftu = F(SANSB, 10)
    d.text((M + 4, y), "SUNDAY IN UTC", font=ftu, fill=RED)
    events = [
        ("00:30", "Taiwan count in"),
        ("02:06", "LA quake M5.0"),
        ("06:00", "MSF funerals"),
        ("08:00", "Spain polls open"),
        ("14:00", "Davis Cup final"),
        ("16:00", "Qatar GP"),
        ("19:00", "Spain polls close"),
    ]
    fut = F(SANS, 10)
    futb = F(SANSB, 10)
    ex = M + 118
    step = (CW - 118) / 7
    for i, (t, ev) in enumerate(events):
        xx = ex + i * step
        d.text((xx, y), t, font=futb, fill=RED)
        d.text((xx + 34, y), ev, font=fut, fill=INK)
    y += 20
    d.line([(M + 4, y + 3), (M + CW - 4, y + 3)], fill=GREY_LINE, width=1)
    for i in range(8):
        tx = M + 4 + i * (CW - 8) / 7
        d.line([(tx, y), (tx, y + 6)], fill=INK, width=1)
    y += 12
    hline(d, M + 4, M + CW - 4, y, INK, 2)
    y += 6
    return y


# ---- hero scenes (code-drawn, colour) -----------------------------------

def scene_spain(d, x, y, w, h):
    # cream voting booth with vertical curtains + dark-blue ballot box
    d.rectangle([x, y, x + w, y + h], fill=(238, 234, 222))
    d.rectangle([x, y, x + w, y + h], outline=GREY_LINE, width=1)
    ft = F(SANSB, 9)
    d.text((x + 10, y + 5), "350 SEATS  \u00b7  POLLS TO 20:00", font=ft, fill=INK_SOFT)
    # booth: frame + vertical curtain stripes
    bx, by, bw, bh = x + 16, y + 18, 108, 52
    d.rectangle([bx, by, bx + bw, by + bh], fill=(247, 243, 232), outline=(74, 74, 66), width=2)
    d.rectangle([bx - 3, by - 4, bx + bw + 3, by + 2], fill=(74, 74, 66))
    stripe = bw / 6.0
    for i in range(6):
        col = (100, 116, 139) if i % 2 == 0 else (247, 243, 232)
        d.rectangle([bx + i * stripe, by + 2, bx + (i + 1) * stripe, by + bh - 1], fill=col)
    d.rectangle([bx, by, bx + bw, by + bh], outline=(74, 74, 66), width=1)
    # ballot box, dark blue, with a white ballot carrying a green check
    qx, qy, qw, qh = x + 168, y + 36, 118, 34
    d.rectangle([qx, qy, qx + qw, qy + qh], fill=(31, 78, 121), outline=(17, 24, 39), width=1)
    d.line([(qx + 14, qy), (qx + qw - 14, qy)], fill=(17, 24, 39), width=3)
    # ballot slip sticking out of the slot, slightly tilted
    d.polygon([(qx + 34, qy - 16), (qx + 66, qy - 20), (qx + 68, qy + 2), (qx + 36, qy + 6)],
              fill=(255, 255, 255), outline=INK)
    d.line([(qx + 42, qy - 8), (qx + 48, qy - 1), (qx + 60, qy - 14)], fill=(21, 128, 61), width=3)
    d.text((qx + 8, qy + qh - 13), "VOTE", font=F(SANSB, 9), fill=(255, 255, 255))


def scene_hormuz(d, x, y, w, h):
    # dark tanker on blue sea, green zigzag mountains, red burst, "MINE?"
    d.rectangle([x, y, x + w, y + int(h * 0.30)], fill=(219, 234, 254))
    d.rectangle([x, y + int(h * 0.45), x + w, y + h], fill=SEA_DK)
    d.rectangle([x, y, x + w, y + h], outline=GREY_LINE, width=1)
    # green zigzag mountains
    my0 = y + int(h * 0.30)
    pts = [(x, my0 + 8)]
    for i in range(7):
        px = x + i * (w / 6.0)
        py = my0 - 12 if i % 2 == 1 else my0 + 8
        pts.append((px, py))
    pts.append((x + w, my0 + 8))
    pts.append((x + w, y + int(h * 0.45)))
    pts.append((x, y + int(h * 0.45)))
    d.polygon(pts, fill=(34, 139, 74))
    # tanker: dark hull + deck + red funnel
    hx, hy, hw, hh = x + 34, y + 48, w - 110, 13
    d.rectangle([hx, hy, hx + hw, hy + hh], fill=(17, 24, 39))
    d.rectangle([hx + hw - 36, hy - 11, hx + hw - 10, hy], fill=(55, 65, 81))
    d.rectangle([hx + 16, hy - 8, hx + 32, hy], fill=(100, 116, 139))
    d.rectangle([hx + hw - 32, hy - 19, hx + hw - 18, hy - 11], fill=(185, 28, 28))
    # red explosion star over the bow
    ex, ey = hx + 24, hy - 14
    for r, col in ((15, (220, 38, 38)), (9, (250, 204, 21)), (4, (255, 255, 255))):
        pts = []
        for k in range(12):
            ang = k * math.pi / 6
            rr = r if k % 2 == 0 else r * 0.45
            pts.append((ex + rr * math.cos(ang), ey + rr * math.sin(ang)))
        d.polygon(pts, fill=col)
    # waves
    for wx in (x + 14, x + w - 120, x + w - 70):
        d.arc([wx, y + h - 11, wx + 26, y + h + 3], 180, 360, fill=(255, 255, 255), width=2)
    # big "MINE?" label
    fm = F(SERIFB, 22)
    d.text((x + w - 92, y + 4), "MINE?", font=fm, fill=RED)


def scene_taiwan(d, x, y, w, h):
    # grey/blue Taipei building silhouette + green check circle
    d.rectangle([x, y, x + w, y + h], fill=(238, 234, 222))
    d.rectangle([x, y, x + w, y + h], outline=GREY_LINE, width=1)
    ft = F(SANSB, 9)
    d.text((x + 10, y + 5), "KMT 11  \u00b7  DPP 10", font=ft, fill=INK_SOFT)
    base = y + h - 4
    towers = [
        (x + 18, y + 36, 32, base - (y + 36), (71, 85, 105)),
        (x + 54, y + 24, 28, base - (y + 24), (51, 65, 85)),
        (x + 86, y + 12, 26, base - (y + 12), (30, 41, 59)),
        (x + 116, y + 30, 32, base - (y + 30), (71, 85, 105)),
        (x + 152, y + 42, 28, base - (y + 42), (100, 116, 139)),
    ]
    for tx, ty, tw, th, col in towers:
        d.rectangle([tx, ty, tx + tw, ty + th], fill=col)
        for wy in range(ty + 6, base - 6, 9):
            for wx in range(tx + 5, tx + tw - 4, 9):
                d.rectangle([wx, wy, wx + 3, wy + 4], fill=(191, 219, 254))
    # antenna on the tallest tower
    d.line([(x + 99, y + 12), (x + 99, y + 3)], fill=(30, 41, 59), width=2)
    # green check circle over the right-hand buildings
    cx, cy = x + w - 46, y + 46
    d.ellipse([cx - 17, cy - 17, cx + 17, cy + 17], fill=GREEN, outline=(255, 255, 255), width=2)
    d.line([(cx - 8, cy), (cx - 2, cy + 7), (cx + 9, cy - 7)], fill=(255, 255, 255), width=4)


HEROES = [
    dict(tag="MADRID  \u00b7  ELECTION", status="REPORTED", scene=scene_spain,
         head="Spain votes in a snap election the far right may decide",
         summ="38.7 million choose 350 Congress seats; PP 133, PSOE 115, Vox 52. PP+Vox take 185. S\u00e1nchez concedes.",
         why="First far-right shot at national power since Franco.",
         src="EL PAIS  \u00b7  REUTERS  \u00b7  EFE"),
    dict(tag="STRAIT OF HORMUZ  \u00b7  WAR", status="CLAIM", scene=scene_hormuz,
         head="Iran says two more tankers struck mines off Hormuz",
         summ="Supertanker carrying 2M+ barrels hit a mine north of Khasab and exploded; a second tanker caught fire. Ships unnamed, not verified.",
         why="The Gulf oil route is shut by war; every hull is a rumour until it is named.",
         src="IRGC  \u00b7  TASNIM  \u00b7  XINHUA"),
    dict(tag="TAIPEI  \u00b7  ELECTION", status="CONFIRMED", scene=scene_taiwan,
         head="Final count: KMT keeps Taipei, DPP doubles its map",
         summ="KMT 11 of 22 posts, DPP 10, independent 1. Chiang Wan-an holds Taipei with 781,312 votes; nuclear-free vote passes.",
         why="The \u201cnuclear-free homeland\u201d policy ends; DPP takes Taichung after 8 years of KMT rule.",
         src="CEC FINAL TALLY  \u00b7  TAIPEI TIMES"),
]


def draw_heroes(d, y):
    col_w = (CW - 18) // 3
    fh = F(SERIFB, 15)
    fs = F(SERIF, 11)
    fw = F(SERIF, 10)
    fsrc = F(SANS, 8)
    ftag = F(SANSB, 10)
    hy = y
    for i, hero in enumerate(HEROES):
        x0 = M + 4 + i * (col_w + 9)
        d.rectangle([x0 - 1, hy - 1, x0 + col_w + 1, hy + 196], outline=GREY_LINE, width=1)
        hero["scene"](d, x0, hy, col_w, 74)
        ty = hy + 80
        d.text((x0, ty), hero["tag"], font=ftag, fill=RED)
        pw = int(F(SANSB, 9).getlength(hero["status"])) + 10
        status_pill(d, x0 + col_w - pw, ty - 2, hero["status"])
        yy = draw_wrapped(d, x0, ty + 16, hero["head"], fh, INK, col_w, 18, max_lines=2)
        yy = draw_wrapped(d, x0, yy + 2, hero["summ"], fs, INK, col_w, 13, max_lines=2)
        why = "WHY IT MATTERS: " + hero["why"]
        yy = draw_wrapped(d, x0, yy + 3, why, fw, INK_SOFT, col_w, 12, max_lines=2)
        d.text((x0, hy + 188), hero["src"], font=fsrc, fill=INK_SOFT)
    return hy + 198


# ---- grid mini scenes ----------------------------------------------------

def icon_box(d, x, y, s, bg):
    d.rectangle([x, y, x + s, y + s], fill=bg, outline=GREY_LINE, width=1)


def ic_drones(d, x, y, s):
    icon_box(d, x, y, s, (30, 41, 59))
    for dx, dy in ((8, 10), (20, 20), (26, 8)):
        d.polygon([(x + dx, y + dy), (x + dx + 7, y + dy + 3), (x + dx, y + dy + 6)], fill=(255, 255, 255))
    d.line([(x + 6, y + 30), (x + 32, y + 30)], fill=(234, 88, 12), width=2)
    d.line([(x + 10, y + 34), (x + 28, y + 34)], fill=(250, 204, 21), width=2)


def ic_gaza(d, x, y, s):
    icon_box(d, x, y, s, (226, 226, 220))
    d.rectangle([x + 6, y + 18, x + 18, y + 32], fill=(120, 113, 108))
    d.rectangle([x + 20, y + 12, x + 32, y + 32], fill=(87, 83, 78))
    d.line([(x + 26, y + 12), (x + 26, y + 4)], fill=INK, width=2)
    d.polygon([(x + 26, y + 4), (x + 34, y + 7), (x + 26, y + 10)], fill=(255, 255, 255))


def ic_wedding(d, x, y, s):
    icon_box(d, x, y, s, (127, 29, 29))
    cx, cy = x + s // 2, y + s // 2
    pts = []
    for k in range(12):
        ang = k * math.pi / 6
        rr = 13 if k % 2 == 0 else 6
        pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
    d.polygon(pts, fill=(234, 88, 12))
    d.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], fill=(250, 204, 21))


def ic_ebola(d, x, y, s):
    icon_box(d, x, y, s, (240, 253, 244))
    cx, cy = x + s // 2, y + s // 2
    for k in range(8):
        ang = k * math.pi / 4
        d.line([(cx + 8 * math.cos(ang), cy + 8 * math.sin(ang)),
                (cx + 13 * math.cos(ang), cy + 13 * math.sin(ang))], fill=(21, 128, 61), width=2)
    d.ellipse([cx - 8, cy - 8, cx + 8, cy + 8], fill=(21, 128, 61))
    d.ellipse([cx - 3, cy - 3, cx + 3, cy + 3], fill=(185, 28, 28))


def ic_flood(d, x, y, s):
    icon_box(d, x, y, s, (191, 219, 254))
    d.polygon([(x + 8, y + 20), (x + 19, y + 8), (x + 30, y + 20)], fill=(146, 64, 14))
    for wy in (24, 29, 34):
        d.arc([x + 4, y + wy - 3, x + 34, y + wy + 3], 180, 360, fill=(255, 255, 255), width=2)


def ic_quake(d, x, y, s):
    icon_box(d, x, y, s, (254, 243, 199))
    d.rectangle([x + 8, y + 10, x + 30, y + 30], fill=(120, 113, 108))
    d.line([(x + 12, y + 6), (x + 17, y + 14), (x + 13, y + 20), (x + 20, y + 26),
            (x + 16, y + 32)], fill=(17, 24, 39), width=2)
    d.line([(x + 6, y + 32), (x + 32, y + 32)], fill=(17, 24, 39), width=2)


def ic_missiles(d, x, y, s):
    icon_box(d, x, y, s, (17, 24, 39))
    for i, yy in enumerate((10, 18, 26)):
        d.line([(x + 6 + i * 3, y + yy), (x + 24 + i * 3, y + yy - 6)], fill=(255, 255, 255), width=2)
    d.ellipse([x + 24, y + 6, x + 34, y + 16], outline=(34, 197, 94), width=2)
    d.ellipse([x + 28, y + 10, x + 30, y + 12], fill=(34, 197, 94))


def ic_politics(d, x, y, s):
    icon_box(d, x, y, s, (238, 234, 222))
    d.rectangle([x + 7, y + 18, x + 17, y + 32], fill=(29, 78, 216))
    d.rectangle([x + 21, y + 18, x + 31, y + 32], fill=(185, 28, 28))
    d.arc([x + 8, y + 4, x + 30, y + 16], 200, 340, fill=INK, width=2)
    d.polygon([(x + 28, y + 4), (x + 33, y + 8), (x + 27, y + 10)], fill=INK)


def ic_ballot(d, x, y, s):
    icon_box(d, x, y, s, (219, 234, 254))
    d.rectangle([x + 8, y + 16, x + 30, y + 32], fill=(29, 78, 216))
    d.rectangle([x + 14, y + 6, x + 24, y + 18], fill=(255, 255, 255), outline=INK, width=1)
    d.line([(x + 11, y + 26), (x + 16, y + 31), (x + 27, y + 19)], fill=(21, 128, 61), width=3)


def ic_protest(d, x, y, s):
    icon_box(d, x, y, s, (204, 251, 241))
    for dx, dy in ((9, 24), (16, 27), (23, 24), (30, 27), (13, 30), (20, 32), (27, 30)):
        d.ellipse([x + dx - 2, y + dy - 2, x + dx + 2, y + dy + 2], fill=(87, 83, 78))
    d.ellipse([x + 8, y + 6, x + 30, y + 16], fill=(15, 118, 110))


def ic_swiss(d, x, y, s):
    icon_box(d, x, y, s, (255, 255, 255))
    d.rectangle([x + 6, y + 6, x + s - 6, y + s - 6], fill=(185, 28, 28))
    d.rectangle([x + 17, y + 10, x + 21, y + s - 10], fill=(255, 255, 255))
    d.rectangle([x + 10, y + 17, x + s - 10, y + 21], fill=(255, 255, 255))


GRID = [
    dict(n=4, tag="KYIV  \u00b7  WAR", status="REPORTED", icon=ic_drones,
         head="Ukraine downs 101 of 140 Russian drones",
         summ="Russia launches 162 drones overnight, 74 jet-powered.",
         src="AP  \u00b7  UKRAINE AF"),
    dict(n=5, tag="GAZA CITY  \u00b7  WAR", status="REPORTED", icon=ic_gaza,
         head="Funerals held for two MSF watchmen killed in Gaza",
         summ="MSF says 2 watchmen killed; Israel calls them militants.",
         src="MSF  \u00b7  REUTERS"),
    dict(n=6, tag="MOE BYE  \u00b7  WAR", status="REPORTED", icon=ic_wedding,
         head="Strikes kill 21 at a wedding; 60 dead in three days",
         summ="Myanmar airstrikes hit a wedding venue.",
         src="AFP  \u00b7  BBC"),
    dict(n=7, tag="DR CONGO  \u00b7  HEALTH", status="OFFICIAL", icon=ic_ebola,
         head="Congo Ebola deaths pass 6,000",
         summ="Govt figures: 6,025 dead, 12,254 cases across 8 provinces.",
         src="REUTERS  \u00b7  GOVT DATA"),
    dict(n=8, tag="ECUADOR  \u00b7  CLIMATE", status="CONFIRMED", icon=ic_flood,
         head="El Ni\u00f1o floods kill 34 in Ecuador",
         summ="Heavy rains flood coastal Ecuador and northern Peru.",
         src="AL JAZEERA  \u00b7  AFP  \u00b7  AP"),
    dict(n=9, tag="L.A.  \u00b7  QUAKE", status="CONFIRMED", icon=ic_quake,
         head="M5.0 quake rattles Los Angeles",
         summ="40+ aftershocks follow into Sunday; no major damage.",
         src="USGS  \u00b7  CNN"),
    dict(n=10, tag="RIYADH  \u00b7  WAR", status="REPORTED", icon=ic_missiles,
         head="Saudi defences stop Houthi missiles over Riyadh",
         summ="3 ballistic missiles intercepted early Sunday.",
         src="SPA  \u00b7  REUTERS"),
    dict(n=11, tag="JERUSALEM  \u00b7  TALKS", status="REPORTED", icon=ic_politics,
         head="Netanyahu offers Eisenkot the first turn as PM",
         summ="Rival Eisenkot ends unity talks without a deal.",
         src="REUTERS  \u00b7  BBC"),
    dict(n=12, tag="MELBOURNE  \u00b7  VOTE", status="CONFIRMED", icon=ic_ballot,
         head="Coalition wins Victoria; Wilson, 36, to be premier",
         summ="Labor\u2019s 12-year run ends.",
         src="ABC  \u00b7  AAP"),
    dict(n=13, tag="TIRANA  \u00b7  UNREST", status="REPORTED", icon=ic_protest,
         head="Tear gas at Tirana protest demanding Rama quit",
         summ="Thousands face water cannon at the protest.",
         src="REUTERS  \u00b7  AFP"),
    dict(n=14, tag="BERN  \u00b7  VOTE", status="CONFIRMED", icon=ic_swiss,
         head="Swiss vote on pensions, fireworks and taxes",
         summ="Four questions decided in a single day.",
         src="SWI  \u00b7  REUTERS"),
]


# ---- map in the bottom-right grid cell -----------------------------------
MAP_CONTINENTS = [
    [(6, 12), (38, 6), (68, 10), (82, 20), (66, 28), (50, 32), (34, 28), (16, 22), (6, 16)],
    [(70, 36), (82, 34), (90, 42), (84, 52), (76, 56), (70, 46)],
    [(140, 8), (162, 4), (176, 10), (170, 18), (154, 20), (144, 14)],
    [(144, 26), (166, 22), (180, 28), (176, 44), (164, 50), (152, 42), (144, 34)],
    [(178, 8), (200, 4), (214, 10), (208, 20), (192, 24), (180, 18)],
    [(186, 50), (200, 48), (204, 54), (194, 58), (186, 54)],
]

MAP_PINS = {
    1: (146, 18), 2: (212, 20), 3: (220, 12), 4: (170, 8), 5: (198, 22),
    6: (216, 34), 7: (162, 38), 8: (74, 42), 9: (20, 20), 10: (206, 30),
    11: (192, 14), 12: (200, 56), 13: (162, 16), 14: (152, 10),
}


def draw_map_cell(d, x0, cy, w, h):
    ft = F(SANSB, 9)
    d.text((x0, cy), "WHERE IT HAPPENED", font=ft, fill=RED)
    mx, my, mw, mh = x0 + 3, cy + 13, w - 6, h - 24
    d.rectangle([mx, my, mx + mw, my + mh], fill=(232, 228, 214), outline=GREY_LINE, width=1)
    for poly in MAP_CONTINENTS:
        pts = [(mx + px, my + py) for px, py in poly]
        d.polygon(pts, fill=MAP_FILL, outline=MAP_LINE)
    fpin = F(SANSB, 7)
    for n, (px, py) in MAP_PINS.items():
        cx, cy2 = mx + px, my + py
        d.ellipse([cx - 5, cy2 - 5, cx + 5, cy2 + 5], fill=RED, outline=(255, 255, 255), width=1)
        t = str(n)
        d.text((cx - fpin.getlength(t) / 2, cy2 - 4), t, font=fpin, fill=(255, 255, 255))
    d.text((x0, cy + h - 10), "pins = pictured stories 1\u201314", font=F(SANS, 8), fill=INK_SOFT)


def draw_grid(d, y):
    col_w = (CW - 24) // 4
    cell_h, vgap = 94, 4
    fh = F(SERIFB, 12)
    fs = F(SERIF, 11)
    fsrc = F(SANS, 8)
    ftag = F(SANSB, 9)
    for row in range(3):
        cy = y + row * (cell_h + vgap)
        for col in range(4):
            x0 = M + 4 + col * (col_w + 8)
            idx = row * 4 + col
            if idx == 11:
                draw_map_cell(d, x0, cy, col_w, cell_h)
                continue
            g = GRID[idx]
            g["icon"](d, x0, cy + 2, 38)
            tx = x0 + 44
            tw = col_w - 44
            d.text((tx, cy), "%d  %s" % (g["n"], g["tag"]), font=ftag, fill=RED)
            pw = int(F(SANSB, 9).getlength(g["status"])) + 10
            status_pill(d, x0 + col_w - pw, cy - 2, g["status"])
            yy = draw_wrapped(d, tx, cy + 13, g["head"], fh, INK, tw, 14, max_lines=2)
            yy = draw_wrapped(d, tx, yy + 1, g["summ"], fs, INK, tw, 13, max_lines=2)
            d.text((tx, cy + cell_h - 11), g["src"], font=fsrc, fill=INK_SOFT)
        if row < 2:
            hline(d, M + 4, M + CW - 4, cy + cell_h + 2, GREY_LINE, 1)
    return y + 3 * cell_h + 2 * vgap


# ---- ALSO ON: 25 more dated stories, numbers 15-39 ----------------------

ALSO_ON = [
    "Davis Cup final: Italy beat Spain 2-1 [ATP]",
    "Duterte ICC trial begins in The Hague [ICC]",
    "Crete migrant influx: 1,000 rescued [AP]",
    "France slips into recession [Reuters]",
    "EU to vote on first human spaceflight plan [ESA]",
    "Zelenskyy: Ukraine ready for ceasefire [Reuters]",
    "Ukraine hits refinery + 2 sites [Reuters]",
    "Russian flotilla turns back from Libya [Reuters]",
    "OPEC+ freezes output, delays quotas [Reuters]",
    "Iraq jails 7 French ISIS members for life [AP]",
    "Iran used Starlink to attack US forces [WaPo]",
    "China launches 4 satellites [Xinhua]",
    "11 miners killed in Balochistan [Al Jazeera]",
    "Kunar school blast: 10 dead, 110 hurt [AP, BBC]",
    "Pakistan sends troops to Saudi Arabia [Reuters]",
    "2 dead in Bangladesh unrest over Hasina [EIN]",
    "S&P 500 +1.6% to 7,297; Brent $90.84 [Reuters]",
    "El Ni\u00f1o floods hit northern Peru [Guardian]",
    "Mexico refineries hit 1.4M bpd [La Jornada]",
    "Copa final: Palmeiras v Estudiantes [CONMEBOL]",
    "Albanese in Mexico after Costa Rica refusal [UN]",
    "Tribunal rejects Argentina Falklands bid [ITLOS]",
    "Machado returns to Venezuela after exile [BBC]",
    "10 helicopters fight NZ wetland fire [RNZ]",
    "NZ, Australia reach FIBA World Cup 2027 [FIBA]",
]


def draw_alsoon(d, y):
    ft = F(SANSB, 10)
    d.text((M + 4, y), "ALSO ON SUNDAY 29 NOVEMBER \u2014 25 MORE DATED STORIES", font=ft, fill=RED)
    fs9 = F(SANS, 9)
    note = "numbers 15\u201339 \u00b7 every item names its source"
    d.text((M + CW - 4 - fs9.getlength(note), y + 1), note, font=fs9, fill=INK_SOFT)
    fa = F(SANS, 11)
    fab = F(SANSB, 11)
    aw = CW - 8
    col_w = (aw - 20) // 3
    for i, item in enumerate(ALSO_ON):
        col = i // 9
        row = i % 9
        xx = M + 4 + col * (col_w + 10)
        yy = y + 18 + row * 13
        num = "%d." % (15 + i)
        d.text((xx, yy), num, font=fab, fill=RED)
        d.text((xx + fab.getlength(num) + 3, yy), item, font=fa, fill=INK)
    return y + 18 + 9 * 13


def draw_footer(d, y):
    t = ("CONFIRMED: official count or several outlets \u00b7 OFFICIAL: an authority\u2019s word or a court "
         "\u00b7 REPORTED: one outlet or witnesses \u00b7 CLAIM/SAID: one side\u2019s word. Every story happened "
         "or was first reported on Sunday 29 November 2026 (UTC), or was confirmed overnight into Sunday. "
         "Left out as other days\u2019 news: Thursday\u2019s Hormuz tanker blasts (26 Nov) \u00b7 the Benghazi "
         "sea-drone strike (22 Nov) \u00b7 the US Air Force cloud breach (Fri 27) \u00b7 Kenya\u2019s Mackenzie "
         "cult verdict (Fri 27) \u00b7 the Myanmar genocide ruling (background, not today\u2019s news). Never "
         "guessed, still to come: the Qatar Grand Prix result. The two Hormuz tankers are unnamed \u2014 the "
         "mine story is the IRGC\u2019s word alone. Scenes are drawings, not photographs.")
    f1 = F(SANSB, 11)
    f2 = F(SANS, 11)
    f3 = F(SANS, 9)
    x0 = M + 12
    lines = wrap(t, f2, CW - 20 - 92)
    fh = 8 + len(lines) * 13 + 4 + 12
    d.rectangle([M + 4, y, M + CW - 4, y + fh], fill=(253, 242, 242), outline=RED, width=1)
    d.text((x0, y + 5), "DATE CHECK", font=f1, fill=RED)
    draw_wrapped(d, x0 + 92, y + 5, t, f2, INK, CW - 20 - 92, 13)
    d.text((x0, y + fh - 13), "Original code-drawn art & map  \u00b7  Sources named on every story.",
           font=f3, fill=INK_SOFT)
    return y + fh


def render(out):
    assert len(GRID) == 11 and len(ALSO_ON) == 25 and len(HEROES) == 3
    print("stories: heroes 3 + grid 11 + also-on 25 =", 3 + 11 + 25)
    print("regions: EU 12, ME 7, EA 2, S&C 4, SEA 1, NA 2, LATAM 7, AFR 1, OCE 3 =",
          12 + 7 + 2 + 4 + 1 + 2 + 7 + 1 + 3)
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    d.rectangle([2, 2, W - 3, H - 3], outline=INK, width=3)
    d.rectangle([6, 6, W - 7, H - 7], outline=GREY_LINE, width=1)
    y = draw_header(img, d)
    y = draw_heroes(d, y)
    hline(d, M + 4, M + CW - 4, y, INK, 2)
    y += 6
    y = draw_grid(d, y)
    hline(d, M + 4, M + CW - 4, y + 2, INK, 2)
    y += 8
    y = draw_alsoon(d, y)
    y += 6
    y = draw_footer(d, y)
    img.save(out)
    print("final y:", y)
    return y


if __name__ == "__main__":
    render(sys.argv[1] if len(sys.argv) > 1 else "entry.png")
