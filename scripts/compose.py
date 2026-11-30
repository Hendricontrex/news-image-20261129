#!/usr/bin/env python3
"""Draw the 29 November 2026 world-news broadsheet: entry.png, 1024x1024.

A single-page newspaper front page. Cream paper, black and red ink, thick
serif headlines. Three hero stories, a 13-story grid, a 21-item also-on
list, a big-number stat strip, a marked world map, a UTC timeline strip,
and a date-check / how-sure footer. Every story is from 29 Nov 2026 only.

Run:  python3 scripts/compose.py            (writes entry.png next to the repo root)
Deterministic: same input -> same bytes, no timestamps, no randomness.
"""

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
M = 28                      # side margin
X0, X1 = M, W - M           # content span
CW = X1 - X0                # 968

PAPER = (250, 244, 230)
PANEL = (255, 252, 244)
INK = (17, 17, 17)
RED = (176, 30, 30)
GRAY = (96, 90, 76)
FAINT = (150, 142, 124)
RULE = (74, 68, 54)
LAND = (216, 205, 178)
LAND_EDGE = (122, 112, 90)
SEA = (233, 226, 205)

FDIR = "/usr/share/fonts/truetype"
SERIF = FDIR + "/noto/NotoSerif-Regular.ttf"
SERIF_B = FDIR + "/noto/NotoSerif-Bold.ttf"
SERIF_I = FDIR + "/noto/NotoSerif-Italic.ttf"
SANS = FDIR + "/noto/NotoSans-Regular.ttf"
SANS_B = FDIR + "/noto/NotoSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


# ---------------------------------------------------------------- text tools

def wrap(d, text, f, width, max_lines=None):
    """Greedy word wrap; optionally cap lines, truncating the last with ..."""
    words = text.split()
    lines, cur = [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f) <= width:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    if max_lines is not None and len(lines) > max_lines:
        lines = lines[:max_lines]
        while lines and d.textlength(lines[-1] + " ...", font=f) > width:
            parts = lines[-1].split()
            if len(parts) <= 1:
                lines[-1] = ""
                break
            lines[-1] = " ".join(parts[:-1])
        if lines:
            lines[-1] = (lines[-1] + " ...").strip()
    return lines


def fit_mixed(d, lead, rest, lead_f, rest_f, width):
    """Fit 'lead: rest' (bold lead, regular rest) to one line, trimming rest."""
    bullet_w = d.textlength("\u2022 ", font=rest_f)
    avail = width - bullet_w
    full = lead + ": " + rest
    if d.textlength(lead + ": ", font=lead_f) + d.textlength(rest, font=rest_f) <= avail:
        return full
    words = rest.split()
    while words:
        cand = " ".join(words) + " ..."
        if d.textlength(lead + ": ", font=lead_f) + d.textlength(cand, font=rest_f) <= avail:
            return lead + ": " + cand
        words.pop()
    return lead + ": ..."


def draw_lines(d, lines, x, y, f, fill, leading):
    for ln in lines:
        d.text((x, y), ln, font=f, fill=fill)
        y += leading
    return y


def tracked(d, text, f, cx, y, fill, track=2):
    """Centre text with extra tracking between characters."""
    widths = [d.textlength(ch, font=f) for ch in text]
    total = sum(widths) + track * (len(text) - 1)
    x = cx - total / 2
    for ch, w in zip(text, widths):
        d.text((x, y), ch, font=f, fill=fill)
        x += w + track
    return y


def hrule(d, x0, x1, y, fill=RULE, w=1):
    d.line([(x0, y), (x1, y)], fill=fill, width=w)


# ------------------------------------------------------------------- content

HERO1 = {
    "kicker": "ELECTION  ·  SPAIN",
    "head": "SPAIN VOTES \u2014 FAR RIGHT NEARS POWER AS SNAP ELECTION REDRAWS PARLIAMENT",
    "body": "PP wins 134 seats, PSOE 115, Vox 53 \u2014 up from 33 in 2023. PP+Vox hold an "
            "absolute majority in the 350-seat house; S\u00e1nchez concedes defeat.",
    "src": "REUTERS  ·  EFE",
}

HERO2 = {
    "kicker": "DISASTER  ·  ECUADOR",
    "head": "EL NI\u00d1O FLOODS KILL 34 IN ECUADOR",
    "body": "Heavy rains flood coastal Ecuador and northern Peru; 34 dead.",
    "src": "AL JAZEERA  ·  AFP  ·  AP",
}

HERO3 = {
    "kicker": "HEALTH  ·  UGANDA",
    "head": "UGANDA STARTS AFRICA\u2019S FIRST mRNA EBOLA VACCINE TRIAL",
    "body": "Bundibugyo strain, Phase I, about 224 volunteers aged 1 to 65.",
    "src": "UGANDA VIRUS RESEARCH INSTITUTE",
}

# 13 grid stories: (kicker, headline, summary, source, disputed?)
GRID = [
    ("SECURITY  ·  UK", "US FORCES DOWN 6 DRONES OVER UK AIRBASE",
     "Six drones shot down over a UK airbase; a possible Iran link is probed.", "FT", False),
    ("WAR  ·  UKRAINE", "UKRAINE DOWNS 101 OF 140 RUSSIAN DRONES",
     "Russia launches 162 drones overnight, 74 of them jet-powered.", "", False),
    ("WAR  ·  GAZA", "ISRAELI STRIKES KILL IN GAZA DESPITE CEASEFIRE",
     "MSF says 2 clinic watchmen killed; Israel disputes it, calls them militants.", "MSF  ·  REUTERS", True),
    ("WAR  ·  MYANMAR", "AIRSTRIKES HIT WEDDING VENUE IN MYANMAR",
     "About 50 killed and more than 90 injured in the strike.", "", False),
    ("POLITICS  ·  TAIWAN", "TAIWAN VOTES AS CHINA RENEWS UNITY CALL",
     "Taiwan votes to scrap its nuclear-free homeland policy.", "", False),
    ("SECURITY  ·  GULF", "PAKISTAN SENDS TROOPS TO SAUDI ARABIA",
     "Deployment against Houthi attacks, under a pact with Riyadh and Ankara.", "", False),
    ("LAW  ·  FALKLANDS", "TRIBUNAL REJECTS BID TO HALT FALKLANDS OIL",
     "World tribunal turns down Argentina\u2019s bid to stop Sea Lion drilling.", "ITLOS", False),
    ("POLITICS  ·  ISRAEL", "NETANYAHU OFFERS ROTATION DEAL",
     "Rival Eisenkot ends unity talks without a deal.", "", False),
    ("JUSTICE  ·  THE HAGUE", "DUTERTE ICC TRIAL BEGINS",
     "The former president\u2019s trial opens in The Hague.", "", False),
    ("DISASTER  ·  USA", "M5.0 QUAKE SHAKES LOS ANGELES",
     "A magnitude 5.0 earthquake rattles the Los Angeles area; dozens of aftershocks.", "", False),
    ("PROTEST  ·  ALBANIA", "TIRANA STUDENT PROTESTS TURN VIOLENT",
     "Crowds demand Prime Minister Rama resign.", "", False),
    ("DIPLOMACY", "EIGHT COUNTRIES URGE PALESTINE VOTE IN 2027",
     "Eight states call for Palestinian elections in early 2027.", "", False),
    ("DIPLOMACY  ·  AMERICAS", "UN RAPPORTEUR ALBANESE IN MEXICO AFTER COSTA RICA BARS HER",
     "Francesca Albanese travels to Mexico after Costa Rica bars her entry.", "", False),
]

# 21 also-on one-liners: (lead, rest) -- kept short to fit one line each.
ALSO = [
    ("Libya", "Russian flotilla turns back after corvette hit"),
    ("Ukraine", "hits refinery, 2 sites deep inside Russia"),
    ("Zelenskyy", "Ukraine ready for ceasefire at front line"),
    ("Crete", "1,000 migrants rescued"),
    ("Balochistan", "11 coal miners abducted and killed"),
    ("Sudan", "drone attacks kill 14 in West Kordofan"),
    ("Iraq", "7 French ISIS members jailed for life"),
    ("Kunar", "school blast: 7\u201310 killed [DISPUTED]"),
    ("Nigeria", "mourns Senator Idiat Adebule, 56"),
    ("Measles", "deaths hit historic low, says WHO"),
    ("France", "slips into recession"),
    ("Markets", "S&P 500 +1.6% to 7,297; Brent $90.84"),
    ("Amazon", "workers strike in 20 countries"),
    ("Copa Libertadores", "final: Palmeiras v Estudiantes"),
    ("Space", "EU ministers vote on human spaceflight plan"),
    ("Iran", "used Starlink in attacks on US forces: report"),
    ("Cyber", "hackers breach US Air Force Cloud One"),
    ("Canada", "top court upholds Quebec law"),
    ("OpenAI", "countersues Apple over trade secrets"),
    ("Yemen", "Saudi coalition downs 2 Houthi missiles"),
    ("EU", "91,615 residence permits to US citizens in 2025"),
]

# Stat strip: (big number, one-line label, red?)
STATS = [
    ("134", "PP SEATS", False),
    ("115", "PSOE SEATS", False),
    ("53", "VOX SEATS", False),
    ("34", "ECUADOR DEAD", True),
    ("~50", "MYANMAR DEAD", True),
    ("M5.0", "LA QUAKE", False),
    ("7,297", "S&P 500  +1.6%", False),
    ("1,000", "RESCUED CRETE", False),
]

# Timeline: (daypart, text) -- dayparts only, no invented clock times.
TIMELINE = [
    ("OVERNIGHT", "Ukraine downs 101 of 140 Russian drones"),
    ("MORNING", "M5.0 quake shakes Los Angeles"),
    ("AFTERNOON", "Spain votes: PP leads, Vox 53"),
    ("EVENING", "Ecuador flood toll reaches 34"),
]

# World-map dots: (lon, lat) of story places.
DOTS = [
    (-3.7, 40.4), (-79.5, -1.5), (32.6, 0.3), (-0.1, 51.5), (30.5, 50.4),
    (34.5, 31.5), (96.0, 21.0), (121.5, 25.0), (46.7, 24.6), (-59.0, -51.7),
    (4.3, 52.0), (-118.2, 34.0), (19.8, 41.3), (-99.1, 19.4), (20.1, 32.1),
    (25.0, 35.3), (66.0, 29.0), (32.5, 15.6), (44.4, 33.3), (70.9, 34.9),
    (3.4, 6.5),
]

CONTINENTS = [
    # North America
    [(-168, 66), (-140, 70), (-125, 71), (-110, 68), (-95, 69), (-85, 66),
     (-80, 73), (-70, 62), (-55, 52), (-60, 47), (-65, 44), (-70, 42),
     (-75, 35), (-80, 32), (-81, 26), (-84, 30), (-90, 21), (-97, 26),
     (-105, 20), (-110, 23), (-117, 33), (-125, 40), (-124, 48),
     (-140, 60), (-155, 58), (-165, 60)],
    # South America
    [(-80, 10), (-75, 5), (-60, 8), (-52, 5), (-50, 0), (-40, -5),
     (-35, -8), (-40, -20), (-48, -28), (-57, -38), (-65, -45), (-70, -52),
     (-73, -40), (-70, -20), (-77, -12), (-80, -5)],
    # Europe
    [(-10, 36), (-9, 43), (-2, 48), (0, 51), (5, 53), (8, 57), (10, 59),
     (18, 56), (21, 55), (24, 58), (30, 60), (30, 70), (25, 71), (18, 69),
     (12, 65), (5, 60), (-5, 58), (-10, 54), (-10, 43)],
    # Africa
    [(-17, 15), (-10, 30), (0, 36), (10, 37), (20, 32), (30, 31), (32, 31),
     (35, 28), (40, 15), (43, 12), (48, 11), (51, 10), (40, 0), (35, -10),
     (30, -20), (25, -30), (20, -35), (15, -30), (12, -18), (13, -10),
     (9, 4), (4, 6), (-8, 5), (-13, 8)],
    # Asia
    [(30, 70), (40, 68), (55, 68), (70, 72), (90, 75), (110, 76), (130, 72),
     (160, 70), (178, 66), (170, 60), (162, 56), (158, 52), (142, 50),
     (140, 40), (135, 35), (127, 33), (120, 30), (110, 20), (105, 10),
     (100, 8), (95, 15), (90, 22), (80, 15), (75, 8), (70, 20), (60, 25),
     (55, 26), (50, 30), (45, 28), (40, 35), (35, 36), (30, 36)],
    # Australia
    [(113, -22), (114, -30), (115, -35), (120, -34), (130, -32), (135, -35),
     (140, -38), (145, -38), (150, -37), (153, -27), (150, -22), (146, -19),
     (142, -11), (137, -12), (132, -12), (126, -14), (122, -17), (118, -20)],
]


# ------------------------------------------------------------------- drawing

def draw_masthead(d):
    d.text((W // 2, 16), "THE DAILY GLOBE", font=font(SERIF_B, 48),
           fill=INK, anchor="ma")
    hrule(d, X0, X1, 70, fill=RULE, w=2)
    hrule(d, X0, X1, 74, fill=RULE, w=1)
    tracked(d, "SUNDAY 29 NOVEMBER 2026  ·  WORLD NEWS IN ONE IMAGE",
            font(SANS_B, 13), W // 2, 80, INK, track=2)
    return 104


def draw_hero(d, story, x, y, w, head_size, head_lead, body_size, body_lead):
    d.text((x, y), story["kicker"], font=font(SANS_B, 11), fill=RED)
    y += 16
    lines = wrap(d, story["head"], font(SERIF_B, head_size), w, max_lines=3)
    y = draw_lines(d, lines, x, y, font(SERIF_B, head_size), INK, head_lead)
    y += 2
    blines = wrap(d, story["body"], font(SERIF, body_size), w, max_lines=2)
    y = draw_lines(d, blines, x, y, font(SERIF, body_size), INK, body_lead)
    y += 3
    if story["src"]:
        d.text((x, y), story["src"], font=font(SANS_B, 9), fill=GRAY)
        y += 11
    return y


def draw_heroes(d, y0):
    y = draw_hero(d, HERO1, X0, y0, CW, 26, 30, 13, 17)
    hrule(d, X0, X1, y + 3, fill=FAINT, w=1)
    y += 9
    colw = (CW - 24) // 2
    y2 = draw_hero(d, HERO2, X0, y, colw, 18, 22, 12, 16)
    y3 = draw_hero(d, HERO3, X0 + colw + 24, y, colw, 18, 22, 12, 16)
    d.line([(X0 + colw + 12, y), (X0 + colw + 12, max(y2, y3) - 4)],
           fill=FAINT, width=1)
    return max(y2, y3)


def draw_stats(d, y0):
    h = 38
    d.rectangle([X0, y0, X1, y0 + h], fill=PANEL, outline=RULE, width=1)
    cell = CW // len(STATS)
    for i, (num, label, red) in enumerate(STATS):
        cx = X0 + cell * i + cell // 2
        if i:
            d.line([(X0 + cell * i, y0 + 7), (X0 + cell * i, y0 + h - 7)],
                   fill=FAINT, width=1)
        d.text((cx, y0 + 4), num, font=font(SERIF_B, 21),
               fill=RED if red else INK, anchor="ma")
        d.text((cx, y0 + 27), label, font=font(SANS_B, 8), fill=GRAY, anchor="ma")
    return y0 + h


def grid_item_height(d, item, colw):
    kicker, head, body, src, _ = item
    hh = len(wrap(d, head, font(SERIF_B, 14), colw, max_lines=2)) * 17
    bb = len(wrap(d, body, font(SERIF, 12), colw, max_lines=2)) * 15
    return 12 + hh + 1 + bb + (10 if src else 0)


def draw_grid_item(d, item, x, y, colw):
    kicker, head, body, src, disputed = item
    tag = kicker + ("  [DISPUTED]" if disputed else "")
    d.text((x, y), tag, font=font(SANS_B, 9), fill=RED)
    hlines = wrap(d, head, font(SERIF_B, 14), colw, max_lines=2)
    y2 = draw_lines(d, hlines, x, y + 12, font(SERIF_B, 14), INK, 17)
    blines = wrap(d, body, font(SERIF, 12), colw, max_lines=2)
    y2 = draw_lines(d, blines, x, y2 + 1, font(SERIF, 12), INK, 15)
    if src:
        d.text((x, y2 + 1), src, font=font(SANS_B, 8), fill=GRAY)


def draw_grid(d, y0):
    y = y0
    d.text((X0, y), "THE DAY IN BRIEF", font=font(SANS_B, 12), fill=INK)
    d.text((X1, y), "13 STORIES", font=font(SANS_B, 11), fill=RED, anchor="ra")
    y += 16
    hrule(d, X0, X1, y, fill=RULE, w=2)
    y += 6
    gap = 16
    colw = (CW - 2 * gap) // 3
    row_gap = 2
    for row in range(4):
        items = GRID[row * 3:(row + 1) * 3]
        rh = max(grid_item_height(d, it, colw) for it in items)
        for col, it in enumerate(items):
            x = X0 + col * (colw + gap)
            draw_grid_item(d, it, x, y, colw)
            if col < 2:
                d.line([(x + colw + 8, y + 1), (x + colw + 8, y + rh - 4)],
                       fill=FAINT, width=1)
        y += rh + row_gap
    # 13th story: full-width strip
    draw_grid_item(d, GRID[12], X0, y, CW)
    y += grid_item_height(d, GRID[12], CW)
    return y


def draw_also(d, y0):
    y = y0
    d.text((X0, y), "ALSO ON", font=font(SANS_B, 12), fill=INK)
    d.text((X1, y), "21 MORE STORIES", font=font(SANS_B, 11), fill=RED, anchor="ra")
    y += 16
    hrule(d, X0, X1, y, fill=RULE, w=2)
    y += 5
    gap = 16
    colw = (CW - 2 * gap) // 3
    rows = 7
    row_h = 13
    lead_f = font(SERIF_B, 11)
    rest_f = font(SERIF, 11)
    for idx, (lead, rest) in enumerate(ALSO):
        col, row = divmod(idx, rows)
        x = X0 + col * (colw + gap)
        yy = y + row * row_h
        text = fit_mixed(d, lead, rest, lead_f, rest_f, colw)
        d.text((x, yy), "\u2022 ", font=rest_f, fill=RED)
        lx = x + d.textlength("\u2022 ", font=rest_f)
        d.text((lx, yy), lead + ": ", font=lead_f, fill=INK)
        d.text((lx + d.textlength(lead + ": ", font=lead_f), yy),
               text[len(lead) + 2:], font=rest_f, fill=INK)
    return y + rows * row_h


def draw_map(d, x0, y0, w, h):
    d.rectangle([x0, y0, x0 + w, y0 + h], fill=SEA, outline=RULE, width=1)
    d.text((x0 + 8, y0 + 4), "WHERE IT HAPPENED", font=font(SANS_B, 10), fill=INK)
    mx0, my0, mw, mh = x0 + 6, y0 + 20, w - 12, h - 26

    def proj(lon, lat):
        px = mx0 + (lon + 170) / 360.0 * mw
        py = my0 + (75 - lat) / 130.0 * mh
        return (px, py)

    for poly in CONTINENTS:
        pts = [proj(lon, lat) for lon, lat in poly]
        d.polygon(pts, fill=LAND, outline=LAND_EDGE)
    for lon, lat in DOTS:
        px, py = proj(lon, lat)
        r = 2
        d.ellipse([px - r, py - r, px + r, py + r], fill=RED,
                  outline=(255, 255, 255), width=1)
    return y0 + h


def draw_timeline(d, x0, y0, w, h):
    d.rectangle([x0, y0, x0 + w, y0 + h], fill=PANEL, outline=RULE, width=1)
    d.text((x0 + 10, y0 + 4), "THE DAY IN UTC  \u2014  29 NOVEMBER 2026",
           font=font(SANS_B, 10), fill=INK)
    inner_x = x0 + 10
    inner_w = w - 20
    colw = inner_w // 4
    axis_y = y0 + h - 18
    for i, (part, text) in enumerate(TIMELINE):
        cx = inner_x + colw * i
        d.text((cx, y0 + 20), part, font=font(SANS_B, 9), fill=RED)
        lines = wrap(d, text, font(SERIF, 11), colw - 8, max_lines=2)
        draw_lines(d, lines, cx, y0 + 33, font(SERIF, 11), INK, 13)
        d.ellipse([cx + 2, axis_y - 3, cx + 8, axis_y + 3], fill=RED)
    d.line([(inner_x + 5, axis_y), (x0 + w - 10, axis_y)], fill=RULE, width=2)
    for j, hh in enumerate(["00", "06", "12", "18", "24"]):
        tx = inner_x + 5 + j * (inner_w - 15) // 4
        d.text((tx, axis_y + 4), hh + ":00", font=font(SANS_B, 8),
               fill=GRAY, anchor="ma")
    return y0 + h


def draw_footer(d, y0):
    y = y0
    hrule(d, X0, X1, y, fill=RULE, w=2)
    y += 5
    d.text((X0, y), "DATE CHECK \u2014 ", font=font(SANS_B, 11), fill=RED)
    x = X0 + d.textlength("DATE CHECK \u2014 ", font=font(SANS_B, 11))
    d.text((x, y), "Every story on this page happened, or was first reported, "
           "on Sunday 29 November 2026.", font=font(SERIF_B, 12), fill=INK)
    y += 16
    d.text((X0, y), "HOW SURE \u2014 ", font=font(SANS_B, 11), fill=RED)
    x = X0 + d.textlength("HOW SURE \u2014 ", font=font(SANS_B, 11))
    legend = ("\u2022 CONFIRMED: two or more outlets   \u2022 REPORTED: a single-source "
              "report   [DISPUTED]: outlets disagree (Gaza clinic deaths; Kunar blast toll).")
    d.text((x, y), legend, font=font(SERIF, 10), fill=INK)
    y += 14
    d.text((X0, y), "Sources: Reuters \u00b7 EFE \u00b7 Al Jazeera \u00b7 AFP \u00b7 AP \u00b7 "
           "Financial Times \u00b7 MSF \u00b7 ITLOS \u00b7 Uganda Virus Research Institute "
           "\u00b7 WHO \u00b7 Washington Post.",
           font=font(SERIF_I, 10), fill=GRAY)
    return y + 12


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    d.rectangle([10, 10, W - 11, H - 11], outline=RULE, width=2)
    d.rectangle([14, 14, W - 15, H - 15], outline=FAINT, width=1)

    y = draw_masthead(d)
    print("masthead end:", y)
    y = draw_heroes(d, y + 4)
    print("heroes end:", y)
    y = draw_stats(d, y + 4)
    print("stats end:", y)
    y = draw_grid(d, y + 4)
    print("grid end:", y)
    y = draw_also(d, y + 4)
    print("also end:", y)
    map_y = y + 4
    map_h = 80
    draw_map(d, X0, map_y, 300, map_h)
    draw_timeline(d, X0 + 316, map_y, CW - 316, map_h)
    print("map/timeline end:", map_y + map_h)
    y = draw_footer(d, map_y + map_h + 4)
    print("footer end:", y)
    assert y <= 1010, f"layout overran canvas: footer ends at {y}"

    img.save("entry.png", format="PNG")
    print("wrote entry.png", img.size)


if __name__ == "__main__":
    main()
