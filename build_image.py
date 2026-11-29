#!/usr/bin/env python3
"""Render image.png: Sunday 29 November 2026 world news in one image (early edition).

Deterministic Pillow drawing only: text and flat shapes, no external images,
no network, no randomness. Output: image.png (1024x1024) beside this file.
"""
from collections import Counter
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

W = H = 1024
MARGIN = 14
CW = W - 2 * MARGIN  # content width

BG = (253, 250, 240)
INK = (20, 20, 20)
RED = (176, 0, 32)
NAVY = (18, 38, 74)
GRAY = (90, 90, 90)
RULE = (60, 60, 60)
CARD = (255, 255, 255)
CARD_LINE = (170, 165, 150)
TAG_COLORS = {
    "CONFIRMED": (14, 110, 50),
    "OFFICIAL": (20, 70, 160),
    "REPORTED": (95, 95, 95),
    "CLAIM": (190, 90, 0),
}
REGION_ORDER = ["EUROPE", "MIDDLE EAST", "SOUTH ASIA", "EAST ASIA",
                "SE ASIA", "AFRICA", "AMERICAS", "OCEANIA", "WORLD"]
REGION_COLORS = {
    "EUROPE": (30, 90, 170), "MIDDLE EAST": (200, 120, 20),
    "SOUTH ASIA": (140, 60, 160), "EAST ASIA": (200, 40, 40),
    "SE ASIA": (20, 150, 120), "AFRICA": (120, 90, 30),
    "AMERICAS": (60, 140, 60), "OCEANIA": (40, 160, 200),
    "WORLD": (110, 110, 110),
}

FONT_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_R = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def font(size, bold=False):
    return ImageFont.truetype(FONT_B if bold else FONT_R, size)


# num, region, place, headline, summary (1-13) / one-line (14-36), source, tag
STORIES = [
    (1, "EUROPE", "ODESA / ZAPORIZHZHIA, UKRAINE", "140 drones overnight; homes hit",
     "UA Air Force said 101 of 140 drones were downed or suppressed by 07:30 local, with hits at 27 locations. An Odesa apartment fire killed an elderly woman; in Zaporizhzhia glide bombs killed a mother and rescuers freed her 14-year-old daughter.",
     "UA Air Force; emergency service", "CONFIRMED"),
    (2, "EUROPE", "MADRID, SPAIN", "Spain votes with far right in reach of power",
     "Spaniards voted Sunday for 350 deputies and 209 senators. Polls pointed to the People's Party first but likely needing Vox for the 176-seat majority.",
     "Reuters", "CONFIRMED"),
    (3, "MIDDLE EAST", "HORMUZ / RIYADH", "Mine claims Sunday as Pakistan sends troops to Saudi",
     "Iran's Guards Navy said two tankers struck mines early Sunday, with no independent confirmation. Pakistan announced Sunday it would send troops to strengthen Saudi defences.",
     "IRGC; Pakistan military", "REPORTED"),
    (4, "EUROPE", "KYIV", "Zelenskyy: 1,960 drones fired in a week",
     "Zelenskyy said Sunday Russia launched 1,960+ drones, 1,600+ glide bombs and 8 missiles in the past week, hitting substations in five regions.",
     "Zelenskyy", "OFFICIAL"),
    (5, "EUROPE", "MOSCOW / BELGOROD", "Russia claims 1,017 drones intercepted",
     "Russia's Defence Ministry said Sunday air defences intercepted 1,017 Ukrainian drones overnight. AP reported one killed and six wounded in Belgorod.",
     "Russian MoD; AP", "CLAIM"),
    (6, "MIDDLE EAST", "TEL AVIV", "Netanyahu and Eisenkot meet on rotation",
     "The two met Sunday morning to discuss a unity government after Netanyahu offered Saturday to let Eisenkot serve first.",
     "Israeli reports", "REPORTED"),
    (7, "SE ASIA", "THE HAGUE", "Duterte ICC trial opens Monday",
     "Former president Rodrigo Duterte, 81, faces crimes-against-humanity charges. Prosecutors say eight former officials were co-perpetrators.",
     "Court reports", "REPORTED"),
    (8, "SE ASIA", "ILOCOS NORTE", "Philippines challenges Chinese research ship",
     "The Coast Guard said Sunday its Nov 28 flight located Tan Suo Er Hao 49 nautical miles off Burgos and radio challenges went unanswered.",
     "PCG", "REPORTED"),
    (9, "SE ASIA", "MYANMAR", "Airstrike kills dozens at school gathering",
     "Opposition reports Sunday said a military airstrike killed dozens, including children, at a school gathering. Tolls conflicted.",
     "Opposition reports", "REPORTED"),
    (10, "SOUTH ASIA", "NEW DELHI", "Parties back delimitation bills",
     "Two major parties declared support Sunday for delimitation and women's reservation bills, raising the Lok Sabha maximum from 543 to 850.",
     "Party reports", "REPORTED"),
    (11, "EUROPE", "TBILISI", "Large rally for pro-European direction",
     "A large crowd rallied in Tbilisi on Sunday marking two years since pro-European rallies.",
     "Tbilisi reports", "REPORTED"),
    (12, "EUROPE", "UK AIRBASE", "US intercepts unauthorised drones over UK base",
     "Reports Sunday said US forces intercepted unauthorised drones over a British air base, with Iran suspected.",
     "Sunday reports", "REPORTED"),
    (13, "EAST ASIA", "SHANGHAI", "China-Japan researchers hold dialogue",
     "Think tanks met Sunday for strategic dialogue to improve bilateral relations after a diplomatic row.",
     "Dialogue reports", "REPORTED"),
    (14, "MIDDLE EAST", "Riyadh", "", "Houthis threatened Jeddah and all Saudi ports on Sunday", "Houthi statement", "REPORTED"),
    (15, "MIDDLE EAST", "Gaza", "", "Two Palestinians died of wounds on Sunday; toll put at 74,790", "QNA", "REPORTED"),
    (16, "MIDDLE EAST", "Tehran", "", "WaPo reported Iran used Starlink early in the war; Pentagon said unaware", "WaPo reports", "REPORTED"),
    (17, "MIDDLE EAST", "Hormuz", "", "Traffic ran about 65% below pre-conflict levels in weekly overview", "UKMTO", "REPORTED"),
    (18, "EUROPE", "Bern", "", "Swiss voters expected to approve looser arms-export rules", "Swiss reports", "REPORTED"),
    (19, "EUROPE", "London", "", "UK revoked an Iran-related TV station's broadcasting licence", "Sunday reports", "REPORTED"),
    (20, "EAST ASIA", "Beijing", "", "Beijing said Taiwan results will not change cross-strait course", "Beijing statement", "REPORTED"),
    (21, "EAST ASIA", "Beijing", "", "Prototype splits carbon dioxide for oxygen above 50% efficiency", "Science reports", "REPORTED"),
    (22, "EAST ASIA", "Seoul", "", "Intruders breached delivery data of 113,000+ postal users", "Sunday reports", "REPORTED"),
    (23, "SE ASIA", "Manila", "", "Sara Duterte to testify Dec 4, manifestation dated Nov 29", "Court filing", "REPORTED"),
    (24, "SE ASIA", "Manila", "", "Ombudsman ordered raps over mishandled drug evidence", "Ombudsman", "REPORTED"),
    (25, "SOUTH ASIA", "Dhaka", "", "Hasina hometown fire before homecoming; one killed", "Dhaka reports", "REPORTED"),
    (26, "AFRICA", "Kampala", "", "Uganda began Africa's first mRNA Ebola vaccine trial", "Sunday reports", "REPORTED"),
    (27, "AFRICA", "Abuja", "", "Nigeria targeted deeper halal-market ties with Turkiye", "Minister reports", "REPORTED"),
    (28, "AMERICAS", "San Juan", "", "Puerto Rico protesters marched over living standards", "Sunday reports", "REPORTED"),
    (29, "AMERICAS", "Washington", "", "Sanders urged an AI pause over financial-system threat", "Sunday reports", "REPORTED"),
    (30, "AMERICAS", "Washington", "", "Lawsuit challenged secret subpoenas targeting ICE critics", "Court reports", "REPORTED"),
    (31, "AMERICAS", "Peru/Ecuador", "", "El Nino rivers overflowed, Sunday reports said", "Regional reports", "REPORTED"),
    (32, "WORLD", "Tech", "", "Samsung showed its board a humanoid robot prototype", "Sunday briefing", "REPORTED"),
    (33, "EAST ASIA", "Kawasaki", "", "Gamba Osaka won 2-1 at Kawasaki Frontale", "PitchLab", "CONFIRMED"),
    (34, "EAST ASIA", "Machida", "", "Machida Zelvia beat Tokyo Verdy 4-1", "LiveScore", "CONFIRMED"),
    (35, "OCEANIA", "Wellington", "", "New Zealand women beat Philippines 3-0", "LiveScore", "CONFIRMED"),
    (36, "EAST ASIA", "Hiroshima", "", "Japan women drew Brazil 2-2", "LiveScore", "CONFIRMED"),
]

NUMBERS = [("140", "drones overnight"), ("101", "downed or suppressed"),
           ("1,960", "drones in a week"), ("350", "deputies at stake"),
           ("176", "for a majority"), ("49", "nautical miles")]

TIMELINE = [
    ("03:00", "Tanker fire reported east of Hormuz"),
    ("05:30", "Kyiv: 101 of 140 drones downed"),
    ("08:00", "Madrid: polls open"),
    ("08:01", "Kawasaki: Gamba win reported"),
    ("08:55", "Pakistan troops for Saudi announced"),
    ("09:07", "Starlink report on Iran attacks"),
]

PINS = {1: (30.7, 46.5), 2: (-3.7, 40.4), 3: (56.3, 26.6), 4: (30.5, 50.4),
        5: (37.6, 55.8), 6: (34.8, 32.1), 7: (4.3, 52.1), 8: (120.6, 18.2),
        9: (96.0, 21.0), 10: (77.2, 28.6), 11: (44.8, 41.7), 12: (-1.5, 52.3),
        13: (121.5, 31.2)}

# Coarse ASCII land mask, 72 wide x 36 tall (# = land). lon -180..180, lat 90..-90.
LAND_MASK = [
    "                                                                        ",
    "     ##########   ####                            ################      ",
    "   ################ #####            ####      ######################   ",
    "  ##################  ####          #####   ##########################  ",
    "   ################               ####################################  ",
    "    ##############               ####################################   ",
    "     ############               ##################################      ",
    "     ###########               ################################        ",
    "      ##########              ##############################         ",
    "      #########               ############################           ",
    "       ########              ##########################              ",
    "       #######              #########################                ",
    "        ######             #######################                   ",
    "        #####             ######################                     ",
    "         ####            #####################                       ",
    "          ###           ####################                         ",
    "          ###  ##       ###################                          ",
    "           #######      ##################                           ",
    "           ########     #################                            ",
    "           #########     ###############                             ",
    "            ########      #############                              ",
    "            #######       ############            #                  ",
    "            ######         ##########             ##                 ",
    "            #####          ########               ###                ",
    "            ####           #######                ######             ",
    "            ###             #####                 ########           ",
    "            ##               ###                  #########          ",
    "            ##                ##                   ########          ",
    "            #                                       ######           ",
    "            #                                        ####            ",
    "           ##                                                         ",
    "           #                                                          ",
    "                                                                        ",
    "                                                                        ",
    "                                                                        ",
    "                                                                        ",
]


def wrap(draw, text, fnt, max_w):
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_wrap(draw, x, y, text, fnt, max_w, fill, leading, max_lines=None):
    lines = wrap(draw, text, fnt, max_w)
    if max_lines:
        lines = lines[:max_lines]
    for ln in lines:
        draw.text((x, y), ln, font=fnt, fill=fill)
        y += leading
    return y


def centered(draw, cx, y, text, fnt, fill):
    w = draw.textlength(text, font=fnt)
    draw.text((cx - w / 2, y), text, font=fnt, fill=fill)


def tag_chip(draw, x, y, tag):
    f = font(9, bold=True)
    w = draw.textlength(tag, font=f) + 8
    draw.rectangle([x, y, x + w, y + 13], fill=TAG_COLORS[tag])
    draw.text((x + 4, y + 1), tag, font=f, fill=(255, 255, 255))
    return x + w


def draw_drone(draw, cx, cy, s, color):
    draw.ellipse([cx - s, cy - s // 3, cx + s, cy + s // 3], outline=color, width=2)
    for dx, dy in [(-s, -s // 2), (s, -s // 2), (-s, s // 2), (s, s // 2)]:
        draw.line([cx, cy, cx + dx, cy + dy], fill=color, width=2)
        draw.ellipse([cx + dx - 3, cy + dy - 2, cx + dx + 3, cy + dy + 2], fill=color)


def hero_illustration(draw, idx, x, y, w, h):
    draw.rectangle([x, y, x + w, y + h], fill=(235, 240, 248), outline=CARD_LINE, width=1)
    if idx == 1:  # apartment block + drone
        bx, bw, bh = x + 30, 90, h - 16
        draw.rectangle([bx, y + 8, bx + bw, y + 8 + bh], fill=(150, 130, 110), outline=INK, width=1)
        for r in range(3):
            for c in range(3):
                wx, wy = bx + 10 + c * 26, y + 16 + r * 14
                draw.rectangle([wx, wy, wx + 16, wy + 9], fill=(255, 220, 120), outline=INK, width=1)
        draw.polygon([(bx + 10, y + 10), (bx + 20, y + 2), (bx + 28, y + 10)], fill=RED)
        draw.polygon([(bx + 16, y + 10), (bx + 22, y + 5), (bx + 26, y + 10)], fill=(255, 160, 0))
        draw_drone(draw, x + w - 55, y + 18, 16, INK)
        draw_drone(draw, x + w - 105, y + 36, 11, GRAY)
    elif idx == 2:  # ballot box + queue
        bx, by = x + 60, y + 22
        draw.rectangle([bx, by, bx + 90, by + h - 30], fill=(240, 240, 240), outline=INK, width=2)
        draw.rectangle([bx + 15, by + 8, bx + 75, by + 12], fill=INK)
        draw.rectangle([bx + 32, by - 12, bx + 58, by + 6], fill=(255, 255, 255), outline=RED, width=2)
        draw.text((bx + 38, by - 11), "X", font=font(11, bold=True), fill=RED)
        for i in range(4):
            px = x + w - 110 + i * 24
            draw.ellipse([px, y + 20, px + 12, y + 32], fill=(230, 190, 150), outline=INK, width=1)
            draw.rectangle([px + 1, y + 32, px + 11, y + h - 10], fill=NAVY)
    else:  # tanker + mine
        wy = y + h - 18
        draw.rectangle([x + 6, wy, x + w - 6, y + h - 4], fill=(70, 140, 200))
        sx, sy = x + 40, wy - 22
        draw.polygon([(sx, sy + 14), (sx + 170, sy + 14), (sx + 155, sy + 24), (sx + 12, sy + 24)], fill=(60, 60, 60))
        draw.rectangle([sx + 130, sy, sx + 155, sy + 14], fill=(200, 200, 200), outline=INK, width=1)
        draw.rectangle([sx + 20, sy + 6, sx + 110, sy + 12], fill=(180, 60, 40))
        mx, my = x + w - 60, wy + 6
        draw.ellipse([mx - 8, my - 8, mx + 8, my + 8], fill=INK)
        for ang in range(0, 360, 45):
            import math
            ex, ey = mx + 13 * math.cos(math.radians(ang)), my + 13 * math.sin(math.radians(ang))
            draw.line([mx, my, ex, ey], fill=INK, width=2)


def small_icon(draw, idx, x, y, s):
    c = NAVY
    if idx in (4, 12):
        draw_drone(draw, x + s // 2, y + s // 2, s // 3, c)
    elif idx == 5:
        draw.arc([x + 2, y + 4, x + s - 2, y + s - 2], 200, 340, fill=c, width=2)
        draw.line([x + s // 2, y + s - 4, x + s - 6, y + 8], fill=RED, width=2)
    elif idx == 6:
        draw.ellipse([x + 3, y + 8, x + 15, y + 20], outline=c, width=2)
        draw.ellipse([x + s - 15, y + 8, x + s - 3, y + 20], outline=c, width=2)
        draw.line([x + 12, y + 16, x + s - 12, y + 16], fill=c, width=2)
    elif idx == 7:
        draw.line([x + s // 2, y + 3, x + s // 2, y + s - 3], fill=c, width=2)
        draw.line([x + 4, y + 8, x + s - 4, y + 8], fill=c, width=2)
        draw.polygon([(x + 4, y + 8), (x + 12, y + 8), (x + 8, y + 16)], outline=c)
        draw.polygon([(x + s - 12, y + 8), (x + s - 4, y + 8), (x + s - 8, y + 16)], outline=c)
    elif idx == 8:
        draw.polygon([(x + 3, y + s - 10), (x + s - 3, y + s - 10), (x + s - 8, y + s - 3), (x + 8, y + s - 3)], fill=c)
        draw.rectangle([x + s // 2 - 2, y + 4, x + s // 2 + 2, y + s - 10], fill=c)
    elif idx == 9:
        draw.polygon([(x + 6, y + s // 2), (x + s - 4, y + 6), (x + s - 10, y + s // 2), (x + s - 4, y + s - 6)], outline=c, width=2)
    elif idx == 10:
        draw.rectangle([x + 5, y + 6, x + s - 5, y + s - 4], outline=c, width=2)
        for i in range(3):
            draw.line([x + 9, y + 12 + i * 6, x + s - 9, y + 12 + i * 6], fill=c, width=1)
    elif idx == 11:
        for i in range(4):
            px = x + 3 + i * (s // 4)
            draw.ellipse([px, y + 6, px + 8, y + 14], fill=c)
            draw.rectangle([px + 1, y + 14, px + 7, y + s - 3], fill=c)
    else:
        draw.ellipse([x + 3, y + 8, x + 17, y + 20], outline=c, width=2)
        draw.ellipse([x + s - 17, y + 8, x + s - 3, y + 20], outline=c, width=2)
        draw.polygon([(x + 8, y + 18), (x + 16, y + 22), (x + 10, y + 24)], fill=c)


def main():
    counts = Counter(s[1] for s in STORIES)
    total = len(STORIES)
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    d.rectangle([4, 4, W - 5, H - 5], outline=INK, width=2)
    d.rectangle([8, 8, W - 9, H - 9], outline=RULE, width=1)
    y = 14

    # Masthead
    centered(d, W // 2, y, "THE WORLD IN ONE DAY", font(26, bold=True), INK)
    y += 30
    centered(d, W // 2, y, "Sunday 29 November 2026", font(30, bold=True), INK)
    y += 36
    centered(d, W // 2, y, "140 drones over Ukraine \u00b7 Spain votes \u00b7 Hormuz mine claims",
             font(15, bold=True), RED)
    y += 22
    d.line([MARGIN, y, W - MARGIN, y], fill=INK, width=2)
    y += 5

    # Day in numbers strip
    strip_h = 34
    d.rectangle([MARGIN, y, W - MARGIN, y + strip_h], fill=NAVY)
    cell_w = CW / 6
    for i, (val, lab) in enumerate(NUMBERS):
        cx = MARGIN + cell_w * i + cell_w / 2
        centered(d, cx, y + 2, val, font(15, bold=True), (255, 255, 255))
        centered(d, cx, y + 19, lab, font(9), (210, 220, 240))
    y += strip_h + 5

    # Region bar (counts computed from STORIES)
    bar_h = 13
    x = MARGIN
    for r in REGION_ORDER:
        wseg = CW * counts[r] / total
        d.rectangle([x, y, x + wseg, y + bar_h], fill=REGION_COLORS[r])
        x += wseg
    y += bar_h + 2
    lab = "  ".join(f"{r} {counts[r]}" for r in REGION_ORDER)
    centered(d, W // 2, y, lab, font(9, bold=True), INK)
    y += 13
    d.line([MARGIN, y, W - MARGIN, y], fill=RULE, width=1)
    y += 4

    # UTC timeline
    d.text((MARGIN, y), "SUNDAY IN UTC", font=font(10, bold=True), fill=NAVY)
    y += 13
    col_w = CW / 3
    for i, (t, txt) in enumerate(TIMELINE):
        cx = MARGIN + col_w * (i % 3)
        cy = y + (i // 3) * 15
        d.text((cx, cy), t, font=font(10, bold=True), fill=RED)
        tw = d.textlength(t + " ", font=font(10, bold=True))
        d.text((cx + tw, cy), txt, font=font(10), fill=INK)
    y += 32
    d.line([MARGIN, y, W - MARGIN, y], fill=RULE, width=1)
    y += 5

    # Hero stories 1-3
    hero_w = (CW - 12) / 3
    hero_top = y
    for i in range(3):
        num, region, place, head, summ, src, tag = STORIES[i]
        hx = MARGIN + i * (hero_w + 6)
        d.rectangle([hx, hero_top, hx + hero_w, hero_top + 168], fill=CARD, outline=CARD_LINE, width=1)
        hero_illustration(d, num, hx + 5, hero_top + 5, hero_w - 10, 50)
        hy = hero_top + 58
        d.text((hx + 6, hy), f"{num}  {place}", font=font(9, bold=True), fill=NAVY)
        hy += 12
        hy = draw_wrap(d, hx + 6, hy, head, font(12, bold=True), hero_w - 12, INK, 14, max_lines=2)
        hy = draw_wrap(d, hx + 6, hy + 1, summ, font(10), hero_w - 12, INK, 12, max_lines=6)
        chip_end = tag_chip(d, hx + 6, hero_top + 152, tag)
        d.text((chip_end + 5, hero_top + 154), src, font=font(8), fill=GRAY)
    y = hero_top + 173

    # Illustrated stories 4-13 (5 columns x 2 rows)
    d.text((MARGIN, y), "MORE OF SUNDAY", font=font(10, bold=True), fill=NAVY)
    y += 13
    cell_w2 = (CW - 16) / 5
    row_h = 120
    for j in range(10):
        num, region, place, head, summ, src, tag = STORIES[3 + j]
        cx = MARGIN + (j % 5) * (cell_w2 + 4)
        cy = y + (j // 5) * (row_h + 4)
        d.rectangle([cx, cy, cx + cell_w2, cy + row_h], fill=CARD, outline=CARD_LINE, width=1)
        small_icon(d, num, cx + 5, cy + 4, 26)
        d.text((cx + 35, cy + 5), f"{num} {place}", font=font(8, bold=True), fill=NAVY)
        hy = draw_wrap(d, cx + 5, cy + 32, head, font(10, bold=True), cell_w2 - 10, INK, 12, max_lines=3)
        avail = int(((cy + row_h - 15) - (hy + 1)) // 11)
        hy = draw_wrap(d, cx + 5, hy + 1, summ, font(9), cell_w2 - 10, INK, 11, max_lines=max(1, avail))
        d.text((cx + 5, cy + row_h - 12), f"{src} \u00b7 {tag}", font=font(7), fill=TAG_COLORS[tag])
    y += 2 * row_h + 4 + 5

    # Briefs 14-36 (3 columns)
    d.text((MARGIN, y), "ALSO ON SUNDAY", font=font(10, bold=True), fill=NAVY)
    y += 13
    briefs = STORIES[13:]
    bcol_w = (CW - 12) / 3
    rows = (len(briefs) + 2) // 3
    brow_h = 26
    for k, (num, region, place, head, line, src, tag) in enumerate(briefs):
        cx = MARGIN + (k // rows) * (bcol_w + 6)
        cy = y + (k % rows) * brow_h
        txt = f"{num} {place} \u2014 {line} [{src} \u00b7 {tag}]"
        draw_wrap(d, cx, cy, txt, font(10), bcol_w, INK, 12, max_lines=2)
    y += rows * brow_h + 4
    d.line([MARGIN, y, W - MARGIN, y], fill=RULE, width=1)
    y += 5

    # Bottom band: dotted world map (left) + DATE CHECK / HOW SURE (right)
    map_w, map_h = 560, 104
    mx, my = MARGIN, y
    d.rectangle([mx, my, mx + map_w, my + map_h], fill=(245, 248, 252), outline=CARD_LINE, width=1)
    mask_h, mask_w = len(LAND_MASK), 72
    for r_i, row in enumerate(LAND_MASK):
        row = row.ljust(mask_w)
        for c_i, ch in enumerate(row):
            if ch == "#":
                px = mx + 4 + c_i * (map_w - 8) / mask_w
                py = my + 3 + r_i * (map_h - 6) / mask_h
                d.ellipse([px, py, px + 3, py + 3], fill=(120, 160, 190))
    for n, (lon, lat) in PINS.items():
        px = mx + 4 + (lon + 180) / 360 * (map_w - 8)
        py = my + 3 + (90 - lat) / 180 * (map_h - 6)
        d.ellipse([px - 6, py - 6, px + 6, py + 6], fill=RED, outline=(255, 255, 255), width=1)
        tw = d.textlength(str(n), font=font(7, bold=True))
        d.text((px - tw / 2, py - 4), str(n), font=font(7, bold=True), fill=(255, 255, 255))
    d.text((mx, my + map_h + 3),
           "WHERE IT HAPPENED - pins 1-13. Scenes are drawn illustrations, not photographs.",
           font=font(8), fill=GRAY)

    fx = mx + map_w + 12
    fw = W - MARGIN - fx
    fy = y
    d.text((fx, fy), "DATE CHECK", font=font(10, bold=True), fill=NAVY)
    fy += 13
    fy = draw_wrap(d, fx, fy,
                   "Early edition: every story happened or was first reported on Sunday 29 November 2026 (UTC); wires read to 13:30 UTC. Left out as Saturday stories: 162-drone night over Ukraine (28 Nov); California M5.0 quake (28 Nov); Kunar school blast (28 Nov); Taiwan election results (28 Nov).",
                   font(9), fw, INK, 11)
    fy += 4
    d.text((fx, fy), "HOW SURE", font=font(10, bold=True), fill=NAVY)
    fy += 13
    draw_wrap(d, fx, fy,
              "CONFIRMED = 2+ outlets \u00b7 OFFICIAL = on record \u00b7 REPORTED = one outlet \u00b7 CLAIM = one side's account",
              font(9), fw, INK, 11)

    out = Path(__file__).resolve().parent / "image.png"
    img.save(out, format="PNG", optimize=True)
    print(f"stories={total}")
    print("regions=" + ", ".join(f"{r} {counts[r]}" for r in REGION_ORDER))
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
