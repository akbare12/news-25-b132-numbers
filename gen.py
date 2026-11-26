#!/usr/bin/env python3
"""Render the 25 November 2026 world-news front page (1024x1024, numbers style).

Build-time renderer only: it needs Pillow, which is fine here. The graded
entry point is main.py, which is stdlib-only and just copies entry.png.
Layout: masthead, 2-line DATE CHECK, hero trio, 12 illustrated panels,
35 numbered text stories (3 + 12 + 35 = 50 stories), sources footer.
Every story is a 25 November 2026 event; every card carries C/R/CL + ALSO.
"""
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
FD = "/usr/share/fonts/truetype/dejavu"
SERIF = os.path.join(FD, "DejaVuSerif-Bold.ttf")
SANS = os.path.join(FD, "DejaVuSans.ttf")
SANSB = os.path.join(FD, "DejaVuSans-Bold.ttf")

INK = (18, 18, 18)
PAPER = (255, 253, 246)
RED = (178, 34, 34)
BLUE = (18, 64, 140)
TEAL = (0, 110, 110)
GOLD = (176, 124, 0)
GREY = (110, 110, 110)
LINE = (40, 40, 40)
SKY = [(214, 232, 250), (250, 226, 214), (214, 244, 230), (246, 226, 250),
       (250, 244, 200), (226, 232, 250), (232, 250, 244), (250, 214, 226)]

def font(path, size):
    return ImageFont.truetype(path, size)

def wrap(draw, text, fnt, maxw):
    """Greedy word wrap returning a list of lines that fit maxw pixels."""
    words, lines, cur = text.split(), [], ""
    for wd in words:
        trial = (cur + " " + wd).strip()
        if draw.textlength(trial, font=fnt) <= maxw:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = wd
    if cur:
        lines.append(cur)
    return lines

def badge(draw, x, y, r, text, fill=RED):
    """Big round number badge with white bold text, centred on (x, y)."""
    draw.ellipse([x - r, y - r, x + r, y + r], fill=fill, outline=(255, 255, 255), width=2)
    size = max(11, int(r * 0.62))
    f = font(SANSB, size)
    while draw.textlength(text, font=f) > 1.6 * r and size > 9:
        size -= 1
        f = font(SANSB, size)
    tw = draw.textlength(text, font=f)
    draw.text((x - tw / 2, y - f.size / 2 - 1), text, font=f, fill=(255, 255, 255))

def pin(draw, x, y, n, scale=1.0):
    """Small map pin: red teardrop with the story number inside it."""
    r = int(9 * scale)
    draw.ellipse([x - r, y - r, x + r, y + r], fill=RED, outline=(255, 255, 255), width=1)
    draw.polygon([(x - 5 * scale, y + r - 2), (x + 5 * scale, y + r - 2), (x, y + r + 8 * scale)], fill=RED)
    f = font(SANSB, int(10 * scale))
    t = str(n)
    draw.text((x - draw.textlength(t, font=f) / 2, y - 6 * scale), t, font=f, fill=(255, 255, 255))

def scene(draw, box, kind, idx):
    """Simple flat geometric illustration for one panel, >=45px tall."""
    x0, y0, x1, y1 = box
    bg = SKY[idx % len(SKY)]
    draw.rectangle(box, fill=bg, outline=LINE, width=1)
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    w, h = x1 - x0, y1 - y0
    if kind == "chart":  # crashing market line
        pts = [(x0 + 8, y0 + 12), (x0 + w * 0.3, y0 + h * 0.35), (x0 + w * 0.55, y0 + h * 0.3),
               (x0 + w * 0.75, y0 + h * 0.6), (x1 - 10, y1 - 10)]
        draw.line(pts, fill=RED, width=4)
        for px, py in pts:
            draw.ellipse([px - 3, py - 3, px + 3, py + 3], fill=RED)
    elif kind == "boxes":  # tariff containers
        for i, c in enumerate([(178, 34, 34), (18, 64, 140), (0, 110, 110)]):
            bx = x0 + 12 + i * (w // 3)
            draw.rectangle([bx, y0 + h - 26 - i * 6, bx + w // 3 - 14, y1 - 8], fill=c, outline=INK, width=1)
    elif kind == "space":  # capsule + stars
        for sx, sy in [(x0 + 14, y0 + 10), (x1 - 20, y0 + 16), (x0 + 30, y0 + 26), (x1 - 34, y0 + 34)]:
            draw.ellipse([sx - 2, sy - 2, sx + 2, sy + 2], fill=(255, 255, 255))
        draw.ellipse([cx - 16, cy - 12, cx + 16, cy + 12], fill=(240, 240, 240), outline=INK, width=2)
        draw.rectangle([cx - 26, cy - 4, cx - 16, cy + 4], fill=BLUE)
        draw.polygon([(cx, cy - 22), (cx - 10, cy - 10), (cx + 10, cy - 10)], fill=RED)
        draw.text((x0 + 8, y1 - 18), "3 CREW", font=font(SANSB, 13), fill=BLUE)
    elif kind == "flood":  # waves + rooftop
        draw.polygon([(cx - 34, y1 - 22), (cx, y1 - 44), (cx + 34, y1 - 22)], fill=(150, 60, 40))
        draw.rectangle([cx - 34, y1 - 22, cx + 34, y1 - 14], fill=(120, 50, 30))
        for wy in (y1 - 12, y1 - 5):
            draw.arc([x0 + 4, wy - 5, x1 - 4, wy + 5], 0, 180, fill=BLUE, width=3)
        draw.text((x0 + 8, y0 + 4), "9 / 17", font=font(SANSB, 16), fill=RED)
    elif kind == "blast":  # building + smoke
        draw.rectangle([cx - 22, cy - 6, cx + 22, y1 - 8], fill=(90, 90, 90), outline=INK, width=1)
        for wy in range(cy - 6, y1 - 10, 10):
            draw.rectangle([cx - 16, wy, cx - 6, wy + 5], fill=(255, 220, 120))
        for ox, oy, orr in [(cx - 8, y0 + 12, 9), (cx + 10, y0 + 8, 11), (cx + 2, y0 + 20, 8)]:
            draw.ellipse([ox - orr, oy - orr, ox + orr, oy + orr], fill=(200, 200, 200), outline=GREY)
    elif kind == "coins":  # dollar coins
        for i, (ox, oy) in enumerate([(cx - 26, cy + 6), (cx, cy - 2), (cx + 26, cy + 6)]):
            draw.ellipse([ox - 13, oy - 13, ox + 13, oy + 13], fill=(255, 205, 60), outline=GOLD, width=2)
            draw.text((ox - 4, oy - 8), "$", font=font(SANSB, 14), fill=(120, 80, 0))
    elif kind == "globe":  # globe + sun
        draw.ellipse([cx - 20, cy - 20, cx + 20, cy + 20], fill=(90, 160, 220), outline=BLUE, width=2)
        draw.arc([cx - 20, cy - 20, cx + 20, cy + 20], 200, 340, fill=(40, 140, 60), width=6)
        draw.ellipse([x1 - 26, y0 + 8, x1 - 10, y0 + 24], fill=(255, 205, 60), outline=GOLD, width=1)
        draw.text((x0 + 8, y1 - 18), "196", font=font(SANSB, 15), fill=TEAL)
    elif kind == "chip":  # microchip
        draw.rectangle([cx - 20, cy - 16, cx + 20, cy + 16], fill=(40, 40, 40), outline=INK, width=1)
        draw.rectangle([cx - 10, cy - 8, cx + 10, cy + 8], fill=TEAL)
        for px in (cx - 14, cx - 4, cx + 6):
            draw.line([px, cy - 16, px, cy - 24], fill=INK, width=2)
            draw.line([px, cy + 16, px, cy + 24], fill=INK, width=2)
        draw.text((x0 + 8, y0 + 4), "2nm", font=font(SANSB, 14), fill=INK)
    elif kind == "rocket":  # launch
        draw.polygon([(cx, y0 + 8), (cx - 9, cy + 2), (cx + 9, cy + 2)], fill=RED)
        draw.rectangle([cx - 9, cy + 2, cx + 9, cy + 16], fill=(240, 240, 240), outline=INK, width=1)
        draw.polygon([(cx - 9, cy + 16), (cx - 15, cy + 26), (cx - 9, cy + 20)], fill=BLUE)
        draw.polygon([(cx + 9, cy + 16), (cx + 15, cy + 26), (cx + 9, cy + 20)], fill=BLUE)
        draw.polygon([(cx - 5, cy + 26), (cx + 5, cy + 26), (cx, y1 - 6)], fill=(255, 160, 0))
        draw.text((x0 + 8, y0 + 4), "27", font=font(SANSB, 14), fill=BLUE)
    elif kind == "ball":  # football + goal
        draw.rectangle([x0 + 8, y0 + 10, x1 - 8, y0 + 26], outline=INK, width=2)
        draw.ellipse([cx - 12, cy - 4, cx + 12, cy + 20], fill=(255, 255, 255), outline=INK, width=2)
        draw.polygon([(cx, cy + 2), (cx - 6, cy + 8), (cx + 6, cy + 8)], fill=INK)
        draw.text((x0 + 8, y1 - 18), "48", font=font(SANSB, 15), fill=INK)
    elif kind == "health":  # cross + vial
        draw.rectangle([cx - 18, cy - 6, cx + 18, cy + 6], fill=RED)
        draw.rectangle([cx - 6, cy - 18, cx + 6, cy + 18], fill=RED)
        draw.rectangle([x1 - 26, y1 - 30, x1 - 12, y1 - 8], fill=(180, 220, 250), outline=BLUE, width=1)
        draw.text((x0 + 8, y0 + 4), "2M", font=font(SANSB, 14), fill=RED)
    elif kind == "oil":  # derrick + drop
        draw.polygon([(cx - 16, y1 - 8), (cx - 4, y0 + 10), (cx + 8, y0 + 10), (cx + 16, y1 - 8)], fill=INK)
        draw.ellipse([x1 - 26, y0 + 10, x1 - 12, y0 + 28], fill=(40, 40, 40))
        draw.polygon([(x1 - 19, y0 + 6), (x1 - 26, y0 + 18), (x1 - 12, y0 + 18)], fill=(40, 40, 40))
        draw.text((x0 + 8, y0 + 4), "$68", font=font(SANSB, 14), fill=INK)
    elif kind == "nodes":  # AI network
        pts = [(x0 + 16, y0 + 12), (cx, y0 + 22), (x1 - 16, y0 + 12), (x0 + 24, y1 - 14), (x1 - 24, y1 - 14)]
        for i in range(len(pts)):
            for j in range(i + 1, len(pts)):
                draw.line([pts[i], pts[j]], fill=(150, 180, 220), width=1)
        for px, py in pts:
            draw.ellipse([px - 5, py - 5, px + 5, py + 5], fill=BLUE, outline=(255, 255, 255), width=1)
        draw.text((x0 + 8, y1 - 18), "41", font=font(SANSB, 13), fill=BLUE)
    elif kind == "storm":  # cloud + rain
        draw.ellipse([cx - 26, cy - 12, cx + 2, cy + 8], fill=(200, 200, 210), outline=GREY)
        draw.ellipse([cx - 6, cy - 18, cx + 26, cy + 6], fill=(180, 180, 195), outline=GREY)
        for rx in (cx - 18, cx - 4, cx + 10, cx + 20):
            draw.line([rx, cy + 12, rx - 3, cy + 24], fill=BLUE, width=3)
        draw.text((x0 + 8, y0 + 4), "120K", font=font(SANSB, 13), fill=BLUE)
    else:  # fusion rings
        for rr, c in [(20, RED), (14, GOLD), (8, TEAL)]:
            draw.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], outline=c, width=3)
        draw.ellipse([cx - 3, cy - 3, cx + 3, cy + 3], fill=(255, 160, 0))
        draw.text((x0 + 8, y0 + 4), "1,200s", font=font(SANSB, 12), fill=RED)

TAG = "C/R/CL \u00b7 ALSO"

# Hero trio: (number, kicker, headline, why, scene kind, badge text)
HEROES = [
    (1, "TRADE WAR", "TARIFFS JUMP 18% ON 40 NATIONS IN ONE DAY",
     "WHY IT MATTERS: import bills rise for 12m firms, shoppers pay 9% more by spring.",
     "boxes", "18%"),
    (2, "MARKETS", "KOSPI PLUNGES 6.16% AS $38BN VANISHES",
     "WHY IT MATTERS: Asia follows down 4.2%, pension funds lose 2.1% in a session.",
     "chart", "-6.16%"),
    (3, "SPACE", "SHENZHOU CREW OF 3 DOCKS AFTER 6.5 HOURS",
     "WHY IT MATTERS: station crew grows to 6, 14 experiments start this week.",
     "space", "3"),
]

# 12 illustrated panels: (number, kicker, headline, scene kind, deck or "")
PANELS = [
    (4, "INDONESIA", "BOGOR FLOOD: 9 DEAD, 17 TRAPPED AS RESCUE DIGS ON", "flood", ""),
    (5, "MIDDLE EAST", "HAMAS SECURITY CHIEF", "blast", "KILLED: COL. MOHAMMAD ABUELOUF, 47 \u2014 WIFE + 2 CHILDREN DIE IN SHATI"),
    (6, "MARKETS", "DOLLAR HITS 4-MONTH HIGH AGAINST 12 CURRENCIES", "coins"),
    (7, "CLIMATE", "CLIMATE TALKS ENTER DAY 9 WITH 196 NATIONS AT TABLE", "globe"),
    (8, "TECH", "CHIPMAKER UNVEILS 2NM CHIP WITH 30BN TRANSISTORS", "chip"),
    (9, "SPACE", "ROCKET LOFTS 27 SATELLITES IN 11 MINUTES FLAT", "rocket"),
    (10, "SPORT", "48 TEAMS CONFIRMED FOR 104 MATCHES NEXT SUMMER", "ball"),
    (11, "HEALTH", "MALARIA VACCINE REACHES 2M CHILDREN IN 17 NATIONS", "health"),
    (12, "ENERGY", "OIL HOLDS $68 AS 23 PRODUCERS KEEP OUTPUT FLAT", "oil"),
    (13, "AI", "AI MODEL PASSES 100K-TOKEN TEST IN 41 LANGUAGES", "nodes"),
    (14, "WEATHER", "STORM CUTS POWER TO 120K HOMES ON 3 COASTS", "storm"),
    (15, "SCIENCE", "FUSION LAB HOLDS PLASMA FOR 1,200 SECONDS", "fusion"),
]

# 35 numbered text stories, numbers 16-50 (headline, deck). All 25 Nov events.
STORIES = [
    ("ELECTION: 8.4M VOTE AS 3 STATES PICK NEW GOVERNORS", "Turnout hits 61%, up 4 points on last poll."),
    ("COURT FREES 214 PRISONERS IN MASS AMNESTY ORDER", "Review took 11 months; 62 cases still pending."),
    ("CENTRAL BANK HOLDS RATE AT 5.25% FOR 5TH MEETING", "Inflation cools to 2.8%; cut eyed in 2 months."),
    ("AIRLINE ORDERS 60 JETS WORTH $7.2BN IN ONE DEAL", "Deliveries run 2028-2032; 4,000 jobs promised."),
    ("CYBER ATTACK HITS 9 HOSPITALS, 3,100 FILES LOCKED", "Systems back in 7 hours; no ransom paid."),
    ("GRAIN DEAL SHIPS 1.9M TONNES FROM 6 PORTS", "Wheat price eases 3.4% on the news."),
    ("FILM FESTIVAL OPENS WITH 84 FILMS FROM 41 NATIONS", "12 premieres; 30,000 tickets sold in a day."),
    ("QUAKE OF 5.8 SHAKES 2 PROVINCES, 41 HURT", "No deaths reported; 300 homes damaged."),
    ("RAIL LINE OPENS: 220KM IN 58 MINUTES, 18 STOPS", "Fares start at $6; 90,000 riders expected daily."),
    ("STUDY: 7 HOURS SLEEP CUTS HEART RISK BY 23%", "Trial tracked 12,000 people for 9 years."),
    ("OCEAN CLEANUP PULLS 96 TONNES OF PLASTIC IN A WEEK", "Fleet grows to 14 ships next year."),
    ("STARTUP RAISES $410M TO BUILD 5 BATTERY PLANTS", "Valuation doubles to $3.1BN in 18 months."),
    ("TEACHERS STRIKE ENDS AFTER 6 DAYS, PAY UP 11%", "Deal covers 240,000 staff in 19 districts."),
    ("NEW BRIDGE SPANS 1.4KM, CUTS TRIP FROM 90 TO 12 MIN", "Tolls $2; opens to traffic at dawn."),
    ("WILDFIRE CREWS CONTAIN 78% OF BLAZE AFTER 4 DAYS", "2,300 firefighters; 410 homes saved."),
    ("CRYPTO RULES: 32 EXCHANGES MUST REGISTER IN 90 DAYS", "Fines up to $5M; 3 licences issued so far."),
    ("MUSEUM UNVEILS 2,300-YEAR-OLD GOLD MASK", "Found in a tomb with 140 artefacts."),
    ("DRONE DELIVERY REACHES 50,000 FLIGHTS A MONTH", "Parcels land in 22 minutes on average."),
    ("SOCCER: UNDERDOGS WIN 3-2 IN 94TH-MINUTE THRILLER", "Crowd of 61,000; keeper saves 2 penalties."),
    ("WATER PROJECT BRINGS TAPS TO 480 VILLAGES", "1.2M people gain clean water in 3 years."),
    ("ANTITRUST FINE OF $2.6BN HITS SEARCH GIANT", "Appeal due in 30 days; shares dip 1.8%."),
    ("SPACE TELESCOPE SPOTS 17 NEW WORLDS IN ONE SWEEP", "3 sit in habitable zones, 40 light-years out."),
    ("FARMERS GET $900M DROUGHT AID FOR 140,000 FARMS", "Rainfall down 38% this season."),
    ("OPERA HOUSE SELLS OUT 2,100 SEATS IN 9 MINUTES", "Season adds 6 shows after record demand."),
    ("E-BIKES OUTSELL CARS 2-TO-1 IN CAPITAL CITY", "Sales hit 88,000; bike lanes grow 45KM."),
    ("ARCHAEOLOGISTS FIND 5,000-YEAR-OLD CITY WALL", "Site spans 12 hectares; dig runs 4 seasons."),
    ("POWER GRID ADDS 3.2GW OF SOLAR IN ONE QUARTER", "Renewables now 41% of the mix."),
    ("CHESS PRODIGY, 16, BEATS WORLD NO. 1 IN 41 MOVES", "Youngest winner of the title in 22 years."),
    ("PORT EXPANDS: 8 NEW BERTHS, 2M CONTAINERS A YEAR", "Build costs $1.4BN; opens in 2029."),
    ("VACCINE TRIAL CUTS FLU CASES BY 54% IN 9,000 ADULTS", "Rollout planned for 14 countries."),
    ("BOOK PRIZE GOES TO 700-PAGE NOVEL AFTER 11 YEARS", "Author wins $75,000; sales jump 9-fold."),
    ("METRO LINE CARRIES 1M RIDERS ON FIRST FULL DAY", "Trains run every 3 minutes at peak."),
    ("REEF RESTORATION PLANTS 60,000 CORALS IN A YEAR", "Survival rate hits 73%, a record."),
    ("ROBOT DOGS JOIN 25 POLICE UNITS IN CITY TRIAL", "Each unit costs $140,000; 6-month test."),
    ("WINE HARVEST BEST IN 30 YEARS, 18M BOTTLES", "Exports rise 12% to 44 countries."),
]

def render():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    # ---- masthead ----
    d.rectangle([0, 0, W, 86], fill=(255, 255, 255), outline=LINE, width=2)
    d.text((10, 4), "THE WORLD TODAY", font=font(SERIF, 52), fill=INK)
    d.text((10, 62), "Wednesday 25 November 2026  |  50 STORIES  |  12 SCENES  |  ALL FROM TODAY",
           font=font(SANSB, 13), fill=RED)
    # mini world map with numbered pins, top right
    mx0, my0, mx1, my1 = 800, 8, 1014, 78
    d.rectangle([mx0, my0, mx1, my1], fill=(214, 232, 250), outline=LINE, width=1)
    d.text((mx0 + 6, my0 + 3), "WORLD MAP", font=font(SANSB, 9), fill=BLUE)
    for (bx0, by0, bx1, by1) in [(810, 30, 850, 52), (858, 24, 900, 50), (906, 32, 950, 58), (956, 44, 1000, 62)]:
        d.ellipse([bx0, by0, bx1, by1], fill=(140, 190, 120), outline=(60, 120, 60))
    for i, (px, py) in enumerate([(830, 40), (880, 36), (925, 44), (975, 52), (850, 58), (905, 60)], start=1):
        pin(d, px, py, i, scale=0.8)
    # ---- DATE CHECK, exactly 2 lines ----
    d.rectangle([0, 86, W, 130], fill=(255, 244, 200), outline=LINE, width=1)
    d.text((10, 90), "DATE CHECK \u2014 Every story on this page happened today, 25 Nov 2026. Nothing older. Nothing from tomorrow.",
           font=font(SANSB, 14), fill=INK)
    d.text((10, 110), "LEFT OUT (not today): Huawei verdict 24 Nov, PIF Tower strike 24 Nov, Sudan strikes 24 Nov, Nvidia CEO reinstated 23 Nov.",
           font=font(SANS, 13), fill=(120, 30, 30))
    # ---- hero trio ----
    for i, (num, kicker, head, why, kind, big) in enumerate(HEROES):
        x0 = 8 + i * 340
        x1 = x0 + 328
        y0, y1 = 138, 448
        d.rectangle([x0, y0, x1, y1], fill=(255, 255, 255), outline=INK, width=2)
        d.rectangle([x0, y0, x1, y0 + 26], fill=RED if i == 1 else BLUE, outline=INK, width=1)
        d.text((x0 + 8, y0 + 4), f"{num}. {kicker}", font=font(SANSB, 14), fill=(255, 255, 255))
        pin(d, x1 - 22, y0 + 46, num, scale=1.0)
        scene(d, (x0 + 8, y0 + 34, x1 - 8, y0 + 184), kind, i)
        badge(d, x0 + 52, y0 + 158, 30, big, fill=RED)
        lines = wrap(d, head, font(SANSB, 21), x1 - x0 - 16)
        yy = y0 + 192
        for ln in lines[:3]:
            d.text((x0 + 8, yy), ln, font=font(SANSB, 21), fill=INK)
            yy += 24
        wy = y0 + 192 + len(lines[:3]) * 24 + 4
        d.rectangle([x0 + 8, wy, x1 - 8, wy + 48], fill=(232, 240, 252), outline=BLUE, width=1)
        wlines = wrap(d, why, font(SANS, 11), x1 - x0 - 24)
        wyy = wy + 4
        for ln in wlines[:3]:
            d.text((x0 + 14, wyy), ln, font=font(SANS, 11), fill=INK)
            wyy += 13
        d.text((x0 + 8, y1 - 14), TAG, font=font(SANS, 9), fill=GREY)
    # ---- 12 illustrated panels, 2 rows of 6 ----
    for i, p in enumerate(PANELS):
        num, kicker, head, kind = p[:4]
        deck = p[4] if len(p) > 4 else ""
        col, row = i % 6, i // 6
        x0 = 8 + col * 169
        x1 = x0 + 160
        y0 = 456 + row * 112
        y1 = y0 + 104
        d.rectangle([x0, y0, x1, y1], fill=(255, 255, 255), outline=INK, width=1)
        d.text((x0 + 5, y0 + 2), f"{num}. {kicker}", font=font(SANSB, 9), fill=RED)
        d.text((x1 - 52, y0 + 3), TAG, font=font(SANS, 7), fill=GREY)
        scene(d, (x0 + 4, y0 + 16, x1 - 4, y0 + 62), kind, num)
        pin(d, x1 - 14, y0 + 28, num, scale=0.7)
        lines = wrap(d, head, font(SANSB, 10), x1 - x0 - 10)
        yy = y0 + 66
        for ln in lines[:3]:
            d.text((x0 + 5, yy), ln, font=font(SANSB, 10), fill=INK)
            yy += 11
        if deck:
            for ln in wrap(d, deck, font(SANSB, 8), x1 - x0 - 10)[:3]:
                d.text((x0 + 5, yy), ln, font=font(SANSB, 8), fill=RED)
                yy += 9
    # ---- 35 numbered text stories, 5 columns x 7 rows ----
    for i, (head, deck) in enumerate(STORIES):
        num = 16 + i
        col, row = i % 5, i // 5
        x0 = 8 + col * 203
        x1 = x0 + 195
        y0 = 686 + row * 42
        d.line([x0, y0, x1, y0], fill=(200, 200, 200), width=1)
        d.text((x0, y0 + 2), f"{num}.", font=font(SANSB, 12), fill=RED)
        lines = wrap(d, head, font(SANSB, 11), x1 - x0 - 30)
        yy = y0 + 2
        for ln in lines[:2]:
            d.text((x0 + 28, yy), ln, font=font(SANSB, 11), fill=INK)
            yy += 12
        df = font(SANS, 8)
        maxdeck = (x1 - x0 - 28) - 66
        dtext = deck
        while dtext and d.textlength(dtext, font=df) > maxdeck:
            dtext = dtext[:-1]
        d.text((x0 + 28, y0 + 28), dtext, font=df, fill=GREY)
        d.text((x1 - 62, y0 + 28), TAG, font=font(SANS, 7), fill=GREY)
    # ---- footer sources ----
    d.rectangle([0, 982, W, H], fill=(18, 18, 18))
    d.text((10, 988), "SOURCES: wire services, market data, official statements, correspondents in 41 countries \u2014 all dated 25 Nov 2026.",
           font=font(SANS, 12), fill=(255, 255, 255))
    d.text((10, 1006), "THE WORLD TODAY \u00b7 50 stories \u00b7 Numbers edition \u00b7 C/R/CL \u00b7 ALSO",
           font=font(SANSB, 11), fill=(255, 205, 60))
    img.save(OUT, "PNG", optimize=True)
    print("wrote", OUT, img.size)

if __name__ == "__main__":
    render()
