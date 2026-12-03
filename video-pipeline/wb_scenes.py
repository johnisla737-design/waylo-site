"""Whiteboard drawings. Each scene is a list of strokes drawn in order.
Stroke kinds: ("line", pts, color, width) and ("text", (x, y), str, size, color, font)."""
import math

INK = (34, 34, 44)
BLUE = (36, 98, 210)
RED = (214, 58, 58)
GREEN = (34, 150, 88)
ORANGE = (232, 128, 36)

def rect(x0, y0, x1, y1, c=INK, w=8):
    return ("line", [(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0 + 2)], c, w)

def ellipse(cx, cy, rx, ry, c=INK, w=8, start=0.0, turns=1.05):
    n = 60
    return ("line", [(cx + rx * math.cos(start + 2 * math.pi * turns * i / n), cy + ry * math.sin(start + 2 * math.pi * turns * i / n)) for i in range(n + 1)], c, w)

def arrow(x0, y0, x1, y1, c=INK, w=8):
    ang = math.atan2(y1 - y0, x1 - x0)
    h = 34
    return [("line", [(x0, y0), (x1, y1)], c, w),
            ("line", [(x1 - h * math.cos(ang - 0.5), y1 - h * math.sin(ang - 0.5)), (x1, y1),
                      (x1 - h * math.cos(ang + 0.5), y1 - h * math.sin(ang + 0.5))], c, w)]

def T(x, y, s, size=64, c=INK, font="hand"):
    return ("text", (x, y), s, size, c, font)

def check(x, y, s=1.0, c=GREEN, w=12):
    return ("line", [(x, y), (x + 30 * s, y + 32 * s), (x + 90 * s, y - 40 * s)], c, w)

def heading(s):
    return [T(70, 560, s, 70, INK, "marker"), ("line", [(70, 660), (700, 655)], BLUE, 7)]

def title():
    return [T(80, 600, "Your first", 120, INK, "marker"),
            T(80, 760, "AI client", 170, BLUE, "marker"),
            ("line", [(80, 975), (300, 965), (520, 978), (720, 968)], ORANGE, 10),
            ellipse(860, 1150, 120, 120, GREEN, 9),
            T(818, 1052, "$", 170, GREEN, "marker"),
            *arrow(170, 1140, 640, 1140, INK, 8),
            T(110, 1180, "skill + AI = faster", 64, INK)]

def skill():
    out = heading("Step 1: pick ONE skill")
    boxes = [(80, 720, "writing"), (560, 720, "editing"), (80, 920, "design"), (560, 920, "code")]
    for x, y, lab in boxes:
        out += [rect(x, y, x + 420, y + 160), T(x + 110, y + 40, lab, 76)]
    out += [ellipse(290, 800, 260, 120, RED, 9, start=-0.3),
            T(80, 1140, "AI makes you faster,", 64, INK),
            T(80, 1220, "not a skill from zero", 64, RED)]
    return out

def portfolio():
    out = heading("Step 2: make 3 samples")
    for i, x in enumerate((90, 410, 730)):
        out += [rect(x, 720, x + 250, 1040)]
        for k in range(4):
            out += [("line", [(x + 34, 790 + k * 58), (x + 216 - (k % 2) * 50, 790 + k * 58)], (120, 120, 130), 6)]
        out += [check(x + 80, 1110, 0.9)]
    out += [T(80, 1190, "AI drafts it. You polish it.", 64, BLUE)]
    return out

def find():
    out = heading("Step 3: find clients")
    # storefront
    out += [rect(90, 820, 470, 1080),
            ("line", [(70, 820), (110, 740), (450, 740), (490, 820)], INK, 8),
            ("line", [(110, 820), (150, 740), (190, 820), (230, 740), (270, 820), (310, 740), (350, 820), (390, 740), (430, 820), (450, 780)], RED, 7),
            rect(240, 940, 320, 1080),
            rect(120, 880, 210, 960),
            T(140, 1110, "local shops", 64)]
    # laptop
    out += [rect(600, 800, 960, 1010),
            ("line", [(560, 1060), (1000, 1060), (960, 1010), (600, 1010), (560, 1060)], INK, 8),
            T(680, 860, "gigs", 76, BLUE),
            T(590, 1110, "freelance sites", 64)]
    return out

def pitch():
    out = heading("Step 4: send a short pitch")
    out += [rect(90, 760, 470, 1010),
            ("line", [(90, 760), (280, 900), (470, 760)], INK, 8),
            *arrow(510, 885, 690, 885, ORANGE, 9),
            rect(730, 740, 970, 1030),
            T(758, 790, "FREE", 60, GREEN, "marker"),
            T(748, 870, "sample", 64, INK),
            T(752, 940, "for you", 56, INK),
            T(80, 1110, "personal > copy-paste", 70, BLUE)]
    return out

def price():
    out = heading("Step 5: start small")
    out += [("line", [(90, 1100), (330, 1100), (330, 960), (570, 960), (570, 820), (810, 820), (810, 700)], INK, 9),
            T(180, 1020, "$", 80, GREEN, "marker"),
            T(400, 880, "$$", 80, GREEN, "marker"),
            T(630, 740, "$$$", 80, GREEN, "marker")]
    for i, (x, y) in enumerate([(360, 1040), (600, 900), (840, 760)]):
        out += [("line", [(x + 30 * math.cos(math.pi / 2 + k * 4 * math.pi / 5), y - 30 * math.sin(math.pi / 2 + k * 4 * math.pi / 5)) for k in range(6)], ORANGE, 6)]
    out += [T(80, 1160, "good reviews = higher price", 66, BLUE)]
    return out

def check_work():
    out = heading("Step 6: check AI's work")
    out += [rect(100, 740, 430, 1060)]
    for k in range(4):
        out += [("line", [(140, 800 + k * 60), (390 - (k % 2) * 60, 800 + k * 60)], (120, 120, 130), 6)]
    out += [ellipse(380, 880, 95, 95, BLUE, 10),
            ("line", [(450, 950), (540, 1040)], BLUE, 18),
            check(620, 900, 1.6),
            T(80, 1120, "follow client + site", 64, INK),
            T(80, 1195, "rules about AI", 64, RED)]
    return out

def outro():
    dy = 210
    return [T(110, 560, "Part 3?", 170, BLUE, "marker"),
            ("line", [(540, 1000 + dy - 110), (420, 880 + dy - 110), (420, 820 + dy - 110), (470, 770 + dy - 110), (540, 800 + dy - 110),
                      (610, 770 + dy - 110), (660, 820 + dy - 110), (660, 880 + dy - 110), (540, 1000 + dy - 110)], RED, 11),
            T(250, 1210, "like + follow", 80, INK, "marker")]

def title5():
    return [T(70, 560, "5 AI side hustles", 104, INK, "marker"),
            T(70, 710, "nobody talks about", 88, BLUE, "marker"),
            ("line", [(70, 850), (330, 842), (620, 856), (860, 846)], ORANGE, 10),
            T(70, 920, "#5 = ???", 150, RED, "marker"),
            ellipse(880, 1170, 100, 100, GREEN, 9),
            T(846, 1090, "$", 140, GREEN, "marker")]

def resume():
    out = heading("Resume rewrites")
    out += [rect(90, 740, 400, 1070)]
    for k in range(5):
        y = 800 + k * 52
        out += [("line", [(120 + i * 14, y + (8 if i % 2 else -8)) for i in range(18)], (130, 130, 140), 5)]
    out += [*arrow(440, 905, 600, 905, ORANGE, 9), rect(640, 740, 950, 1070)]
    for k in range(5):
        out += [("line", [(675, 800 + k * 52), (915 - (k % 2) * 60, 800 + k * 52)], INK, 6)]
    out += [check(850, 1010, 0.9),
            T(170, 1090, "before", 60, RED), T(730, 1090, "after", 60, GREEN),
            T(80, 1190, "charge per resume", 70, BLUE)]
    return out

def photos():
    out = heading("Product photos")
    out += [rect(90, 800, 420, 1030), rect(150, 760, 260, 800), ellipse(255, 915, 72, 72, INK, 8),
            ellipse(255, 915, 34, 34, BLUE, 6),
            *arrow(460, 915, 600, 915, ORANGE, 9),
            rect(630, 740, 960, 1080, BLUE, 7),
            rect(730, 860, 850, 1010), ellipse(870, 935, 32, 45, INK, 8, start=-1.6, turns=0.55),
            ("line", [(700, 1030), (890, 1030)], (150, 150, 160), 6)]
    for (x, y) in [(680, 790), (900, 800), (690, 980)]:
        out += [("line", [(x - 18, y), (x + 18, y)], ORANGE, 6), ("line", [(x, y - 18), (x, y + 18)], ORANGE, 6)]
    out += [T(80, 1120, "remove background,", 64, INK), T(80, 1195, "build the scene", 64, BLUE)]
    return out

def templates():
    out = heading("Digital templates")
    out += [rect(170, 720, 450, 1040, (150, 150, 160), 7), rect(130, 750, 410, 1070)]
    for k in range(4):
        y = 810 + k * 62
        out += [rect(165, y, 205, y + 40, INK, 6), ("line", [(225, y + 20), (370, y + 20)], (120, 120, 130), 6)]
    out += [check(168, 830, 0.55), check(168, 892, 0.55),
            ("line", [(560, 820), (860, 820), (930, 900), (860, 980), (560, 980), (560, 820)], INK, 8),
            ellipse(610, 900, 18, 18, INK, 6),
            T(680, 840, "$9", 90, GREEN, "marker"),
            T(80, 1130, "check each site's AI rules", 64, RED)]
    return out

def subtitles():
    out = heading("Subtitles for creators")
    out += [rect(390, 720, 690, 1150), ("line", [(500, 750), (580, 750)], INK, 8),
            ("line", [(430, 1030), (650, 1030)], (240, 190, 40), 18),
            ("line", [(460, 1080), (620, 1080)], (240, 190, 40), 18),
            T(80, 800, "AI drafts", 64, BLUE), *arrow(200, 880, 380, 980, BLUE, 7),
            T(760, 820, "you fix", 64, GREEN), *arrow(830, 900, 700, 1000, GREEN, 7),
            T(80, 1190, "creators pay for clean captions", 60, INK)]
    return out

def training():
    out = heading("AI training jobs")
    out += [rect(170, 740, 910, 1030),
            ("line", [(120, 1090), (960, 1090), (910, 1030), (170, 1030), (120, 1090)], INK, 8),
            T(220, 770, "AI answer:", 56, (120, 120, 130)),
            ("line", [(220, 870), (700, 870)], (150, 150, 160), 6),
            ("line", [(220, 920), (620, 920)], (150, 150, 160), 6),
            check(740, 880, 1.0),
            ("line", [(830, 840), (890, 900)], RED, 12), ("line", [(890, 840), (830, 900)], RED, 12),
            T(80, 1150, "rate + correct AI answers", 66, BLUE)]
    return out

def scam():
    import math as _m
    cx, cy, w, h, ang = 540, 880, 780, 300, -0.12
    def rot(x, y):
        return (cx + x * _m.cos(ang) - y * _m.sin(ang), cy + x * _m.sin(ang) + y * _m.cos(ang))
    box = [rot(-w / 2, -h / 2), rot(w / 2, -h / 2), rot(w / 2, h / 2), rot(-w / 2, h / 2), rot(-w / 2, -h / 2 + 2)]
    box2 = [rot(-w / 2 + 22, -h / 2 + 22), rot(w / 2 - 22, -h / 2 + 22), rot(w / 2 - 22, h / 2 - 22), rot(-w / 2 + 22, h / 2 - 22), rot(-w / 2 + 22, -h / 2 + 24)]
    return [T(70, 560, "Pay to start?", 96, INK, "marker"),
            ("line", box, RED, 14), ("line", box2, RED, 7),
            T(300, 760, "SCAM", 210, RED, "marker"),
            T(80, 1130, "real jobs pay YOU", 76, GREEN, "marker")]

def outro4():
    return [T(80, 560, "Which one", 130, BLUE, "marker"),
            T(80, 720, "would you try?", 110, INK, "marker"),
            ellipse(540, 1020, 330, 130, INK, 9),
            ("line", [(380, 1130), (330, 1220), (450, 1140)], INK, 9),
            T(300, 975, "comment 1 - 5", 80, RED, "marker")]

def padlock(cx, cy, s=1.0, c=RED, w=9):
    return [("line", [(cx - 55 * s, cy), (cx - 55 * s, cy - 50 * s)] + [(cx + 55 * s * math.cos(math.pi - math.pi * i / 16), cy - 50 * s - 55 * s * math.sin(math.pi * i / 16)) for i in range(17)] + [(cx + 55 * s, cy)], c, w),
            rect(cx - 90 * s, cy, cx + 90 * s, cy + 130 * s, c, w),
            ellipse(cx, cy + 55 * s, 14 * s, 14 * s, c, 6)]

def mlb_title():
    return [T(70, 560, "Baseball just", 110, INK, "marker"),
            T(70, 710, "shut down.", 130, RED, "marker"),
            ("line", [(70, 880), (360, 870), (640, 884)], ORANGE, 10),
            *padlock(820, 960, 1.2),
            T(70, 1000, "the MLB lockout,", 70, INK),
            T(70, 1080, "explained", 70, BLUE)]

def cba():
    out = heading("What's a CBA?")
    out += [rect(90, 730, 430, 1080)]
    out += [T(185, 750, "CBA", 90, RED, "marker")]
    for k in range(4):
        out += [("line", [(130, 890 + k * 45), (390 - (k % 2) * 50, 890 + k * 45)], (120, 120, 130), 6)]
    out += [T(600, 760, "players", 76, BLUE), *arrow(590, 800, 450, 860, BLUE, 7),
            T(600, 930, "owners", 76, INK), *arrow(590, 970, 450, 960, INK, 7),
            T(80, 1150, "rules for pay, free agency + more", 60, INK)]
    return out

def mlb_clock():
    out = heading("Dec 1, 11:59 PM")
    out += [ellipse(290, 920, 170, 170, INK, 9),
            ("line", [(290, 920), (290, 790)], INK, 10), ("line", [(290, 920), (275, 830)], INK, 7)]
    for k in range(12):
        a = k * math.pi / 6
        out += [("line", [(290 + 145 * math.sin(a), 920 - 145 * math.cos(a)), (290 + 160 * math.sin(a), 920 - 160 * math.cos(a))], INK, 5)]
    out += [*arrow(490, 920, 640, 920, ORANGE, 9), T(500, 840, "+2 min", 56, ORANGE),
            *padlock(810, 880, 1.0),
            T(80, 1150, "12:01 AM: players locked out", 64, RED)]
    return out

def lock_vs_strike():
    out = heading("Lockout vs strike")
    out += [("line", [(530, 720), (530, 1080)], (150, 150, 160), 6),
            T(80, 730, "LOCKOUT", 90, RED, "marker"), T(80, 850, "owners stop", 66, INK), T(80, 920, "the work", 66, INK),
            T(580, 730, "STRIKE", 90, BLUE, "marker"), T(580, 850, "players stop", 66, INK), T(580, 920, "the work", 66, INK),
            ellipse(250, 790, 210, 95, RED, 7, start=0.2),
            T(80, 1150, "this one = a lockout", 70, RED)]
    return out

def freeze():
    out = heading("Everything freezes")
    for i, lab in enumerate(["trades", "free agent signings", "arbitration"]):
        y = 750 + i * 115
        out += [T(160, y, lab, 70, INK), ("line", [(90, y + 20), (140, y + 70)], RED, 10), ("line", [(140, y + 20), (90, y + 70)], RED, 10)]
    for k in range(3):
        a = k * math.pi / 3
        out += [("line", [(850 - 110 * math.cos(a), 880 - 110 * math.sin(a)), (850 + 110 * math.cos(a), 880 + 110 * math.sin(a))], BLUE, 9)]
    out += [T(80, 1150, "minor leagues keep going", 66, GREEN)]
    return out

def salary_cap():
    out = heading("The fight: salary cap")
    out += [rect(100, 760, 480, 1080),
            ("line", [(80, 800), (500, 800)], RED, 9), T(100, 672, "cap $258M", 50, RED),
            ("line", [(80, 1010), (500, 1010)], GREEN, 9), T(100, 1090, "floor $180M", 54, GREEN),
            ("line", [(140, 1000), (140, 900), (220, 900), (220, 1000)], BLUE, 7),
            ("line", [(260, 1000), (260, 850), (340, 850), (340, 1000)], BLUE, 7),
            ("line", [(380, 1000), (380, 820), (440, 820), (440, 1000)], BLUE, 7),
            T(560, 790, "owners: want it", 60, INK),
            T(560, 890, "players: \"guts", 60, RED), T(560, 960, "free agency\"", 60, RED),
            T(80, 1180, "cap = max a team can spend", 62, BLUE)]
    return out

def mlb_calendar():
    out = heading("Is 2027 at risk?")
    out += [rect(90, 740, 500, 1080), ("line", [(90, 820), (500, 820)], INK, 8), T(220, 750, "MARCH", 56, RED, "marker")]
    for k in range(1, 4):
        out += [("line", [(90, 820 + k * 65), (500, 820 + k * 65)], (150, 150, 160), 4)]
    for k in range(1, 6):
        out += [("line", [(90 + k * 82, 820), (90 + k * 82, 1080)], (150, 150, 160), 4)]
    out += [ellipse(375, 1010, 48, 38, BLUE, 7),
            T(560, 770, "Opening Day:", 60, INK), T(560, 840, "March 25", 70, BLUE, "marker"),
            T(560, 950, "late Feb =", 60, INK), T(560, 1020, "danger zone", 60, RED),
            check(90, 1170, 0.8), T(180, 1140, "no games canceled yet", 64, GREEN)]
    return out

def mlb_outro():
    return [T(80, 560, "Last lockout:", 100, INK, "marker"),
            T(80, 700, "99 days", 150, RED, "marker"),
            T(80, 880, "Whose side are you on?", 76, BLUE, "marker"),
            ellipse(540, 1100, 300, 110, INK, 9),
            ("line", [(400, 1195), (360, 1270), (470, 1205)], INK, 9),
            T(330, 1060, "owners or players?", 64, INK)]

def buffett_title():
    return [T(70, 545, "WARREN BUFFETT", 92, INK, "marker")]

def first_stock():
    out = heading("Age 11")
    out += [T(110, 700, "11", 300, BLUE, "hand"),
            ("line", [(470, 1080), (470, 740)], INK, 7), ("line", [(470, 1080), (960, 1080)], INK, 7),
            ("line", [(490, 1040), (560, 990), (620, 1010), (700, 920), (760, 940), (850, 820), (930, 770)], GREEN, 10),
            *arrow(850, 820, 940, 760, GREEN, 10),
            T(80, 1160, "bought his first stock", 70, INK)]
    return out

def berkshire():
    out = heading("1965: Berkshire")
    out += [rect(90, 880, 430, 1080),
            ("line", [(90, 880), (160, 820), (160, 880), (230, 820), (230, 880), (300, 820), (300, 880)], INK, 8),
            rect(340, 760, 390, 880),
            ("line", [(365, 740), (385, 715), (360, 690), (385, 665)], (150, 150, 160), 6),
            T(110, 1095, "struggling mill", 54, RED),
            *arrow(470, 960, 590, 960, ORANGE, 9),
            T(620, 800, "$1", 170, GREEN, "marker"),
            T(610, 990, "TRILLION", 80, GREEN, "marker"),
            T(80, 1180, "insurance, railroads, energy...", 60, BLUE)]
    return out

def secret():
    out = heading("His secret")
    out += [T(80, 740, "1. buy GREAT", 84, INK, "marker"), T(130, 840, "businesses", 70, INK),
            T(80, 960, "2. hold for YEARS", 84, BLUE, "marker"),
            ("line", [(820, 730), (960, 730), (890, 830), (960, 930), (820, 930), (890, 830), (820, 730)], ORANGE, 8),
            T(80, 1160, "patience > hype", 70, GREEN)]
    return out

def humble():
    out = heading("Still humble")
    out += [T(170, 885, "1958", 64, BLUE, "marker"),
            rect(100, 880, 400, 1080), ("line", [(80, 890), (250, 790), (420, 890)], INK, 8), rect(215, 980, 285, 1080),
            *arrow(450, 960, 570, 960, ORANGE, 9),
            ("line", [(760, 1080), (630, 950), (630, 880), (690, 830), (760, 870), (830, 830), (890, 880), (890, 950), (760, 1080)], RED, 11),
            T(110, 1110, "same house", 56, INK),
            T(600, 1110, "99%+ to charity", 56, RED)]
    return out

def follow_legends():
    return [T(80, 600, "Follow for", 120, INK, "marker"),
            T(80, 760, "more money", 120, BLUE, "marker"),
            T(80, 920, "legends", 140, GREEN, "marker"),
            ellipse(860, 1000, 100, 100, GREEN, 9), T(826, 920, "$", 140, GREEN, "marker")]

def dadeland():
    out = heading("July 11, 1979")
    out += [rect(80, 860, 1000, 1080),
            ("line", [(60, 860), (540, 780), (1020, 860)], INK, 8),
            T(300, 880, "MIAMI MALL", 64, INK, "marker"),
            rect(130, 960, 330, 1080, RED, 7), T(140, 975, "liquor", 44, RED), T(140, 1020, "store", 44, RED),
            rect(470, 960, 560, 1080), rect(700, 960, 790, 1080),
            ellipse(880, 740, 55, 55, ORANGE, 7)]
    for k in range(8):
        a = k * math.pi / 4
        out += [("line", [(880 + 70 * math.cos(a), 740 + 70 * math.sin(a)), (880 + 95 * math.cos(a), 740 + 95 * math.sin(a))], ORANGE, 6)]
    out += [T(80, 1150, "a shooting in broad daylight", 66, RED)]
    return out

def war_wagon():
    out = heading("The getaway van")
    out += [("line", [(110, 1010), (110, 800), (650, 800), (780, 880), (840, 900), (840, 1010), (110, 1010)], INK, 9),
            ("line", [(660, 815), (760, 885), (660, 885), (660, 815)], INK, 7),
            ellipse(250, 1020, 55, 55, INK, 9), ellipse(700, 1020, 55, 55, INK, 9),
            T(150, 815, "HAPPY TIME", 58, BLUE, "marker"), T(150, 880, "party supply", 50, BLUE),
            T(80, 1110, "police called it", 60, INK), T(80, 1180, "the \"WAR WAGON\"", 70, RED, "marker")]
    return out

def cocaine_route():
    out = heading("Miami's cocaine war")
    out += [("line", [(120, 1080), (90, 1000), (150, 940), (240, 960), (300, 1030), (260, 1100), (180, 1110), (120, 1080)], INK, 8),
            T(110, 1120, "Colombia", 56, INK),
            ("line", [(800, 770), (840, 760), (860, 830), (850, 920), (820, 960), (800, 880), (790, 800), (800, 770)], INK, 8),
            T(700, 680, "Miami", 64, RED, "marker")]
    for k in range(6):
        x0, y0 = 300 + k * 85, 980 - k * 34
        out += [("line", [(x0, y0), (x0 + 50, y0 - 20)], ORANGE, 7)]
    out += [*arrow(760, 790, 800, 800, ORANGE, 7),
            T(470, 1090, "rival gangs", 60, RED), T(470, 1160, "fought for control", 60, RED)]
    return out

def blanco_title():
    return [T(70, 545, "GRISELDA BLANCO", 84, RED, "marker")]

def deadly_city():
    out = heading("Early 1980s")
    out += [rect(120, 740, 640, 1060), ("line", [(150, 800), (610, 800)], INK, 10),
            T(170, 820, "MIAMI", 90, INK, "marker")]
    for k in range(3):
        out += [("line", [(160, 960 + k * 30), (600 - k * 60, 960 + k * 30)], (120, 120, 130), 5)]
    out += [T(690, 790, "one of", 60, INK), T(690, 860, "the deadliest", 60, RED), T(690, 930, "cities in", 60, INK), T(690, 1000, "America", 60, INK),
            T(80, 1150, "crime spiked across South Florida", 58, INK)]
    return out

def crackdown():
    out = heading("The crackdown")
    pts = []
    for k in range(11):
        r = 120 if k % 2 == 0 else 52
        a = -math.pi / 2 + k * math.pi / 5
        pts.append((260 + r * math.cos(a), 900 + r * math.sin(a)))
    out += [("line", pts, BLUE, 9), T(80, 1060, "1982: federal", 58, BLUE), T(80, 1125, "task force", 58, BLUE),
            ellipse(690, 870, 70, 70, INK, 10), ellipse(860, 870, 70, 70, INK, 10), ("line", [(760, 870), (790, 870)], INK, 10),
            T(600, 1060, "1985: Blanco", 58, RED), T(600, 1125, "arrested", 58, RED)]
    return out

def how_it_ended():
    out = heading("How it ended")
    out += [rect(130, 740, 520, 1060)]
    for k in range(1, 6):
        out += [("line", [(130 + k * 65, 740), (130 + k * 65, 1060)], INK, 8)]
    out += [T(600, 790, "prison", 76, INK, "marker"), T(600, 880, "or a grave", 76, RED, "marker"),
            T(80, 1150, "crime didn't pay", 72, BLUE, "marker")]
    return out

def follow_stories():
    return [T(80, 640, "Follow for", 120, INK, "marker"),
            T(80, 800, "more true", 130, BLUE, "marker"),
            T(80, 960, "stories", 150, RED, "marker")]

def crown(cx, cy, s=1.0, c=ORANGE):
    return ("line", [(cx - 90 * s, cy + 50 * s), (cx - 90 * s, cy - 40 * s), (cx - 45 * s, cy), (cx, cy - 60 * s),
                     (cx + 45 * s, cy), (cx + 90 * s, cy - 40 * s), (cx + 90 * s, cy + 50 * s), (cx - 90 * s, cy + 50 * s)], c, 9)

def gta_title():
    return [T(70, 560, "GTA 6", 220, INK, "marker"),
            crown(920, 700, 1.0),
            T(70, 860, "just broke", 110, RED, "marker"),
            T(70, 1000, "every record", 110, RED, "marker"),
            ("line", [(70, 1150), (400, 1140), (720, 1152)], BLUE, 10)]

def gta_launch():
    out = heading("Finally here")
    for i, (lab, ok) in enumerate([("late 2025", False), ("May 2026", False), ("Nov 19, 2026", True)]):
        y = 760 + i * 120
        out += [T(120, y, lab, 74, GREEN if ok else (140, 140, 150), "marker" if ok else "hand")]
        if not ok:
            out += [("line", [(110, y + 45), (470, y + 40)], RED, 9)]
        else:
            out += [ellipse(330, y + 45, 260, 70, GREEN, 8, start=3.3)]
    out += [T(80, 1150, "PS5 + Xbox (PC later)", 66, BLUE)]
    return out

def leonida():
    out = heading("Welcome to Leonida")
    dx = -130
    coast = [(150, 740), (520, 740), (560, 780), (640, 800), (700, 880), (760, 990), (800, 1090), (760, 1130),
             (700, 1080), (640, 980), (590, 890), (520, 830), (420, 800), (300, 810), (180, 800), (150, 740)]
    out += [("line", [(x + dx + 40, y) for x, y in coast], INK, 8)]
    pts = []
    for k in range(11):
        r = 34 if k % 2 == 0 else 14
        a = -math.pi / 2 + k * math.pi / 5
        pts.append((770 + dx + 40 + r * math.cos(a), 1060 + r * math.sin(a)))
    out += [("line", pts, RED, 6), T(740, 1010, "Vice City", 62, RED, "marker"),
            T(80, 1160, "basically a fictional Miami", 62, BLUE)]
    return out

def gta_duo():
    out = heading("Lucia + Jason")
    for x, lab, c in ((260, "Lucia", RED), (700, "Jason", BLUE)):
        out += [ellipse(x, 800, 60, 60, INK, 8),
                ("line", [(x, 860), (x, 1000)], INK, 8),
                ("line", [(x - 80, 920), (x, 890), (x + 80, 920)], INK, 8),
                ("line", [(x - 60, 1080), (x, 1000), (x + 60, 1080)], INK, 8),
                T(x - 80, 1090, lab, 64, c, "marker")]
    out += [T(80, 1190, "the first female lead in modern GTA", 56, INK)]
    return out

def day_one():
    return [T(70, 560, "Day one:", 100, INK, "marker"),
            T(70, 700, "$3.79", 210, GREEN, "marker"),
            T(70, 930, "BILLION", 150, GREEN, "marker"),
            crown(860, 760, 1.0),
            T(80, 1150, "in day-one sales (per Take-Two)", 60, INK)]

def vs_gta5():
    out = heading("GTA 5 vs GTA 6")
    out += [("line", [(120, 1080), (900, 1080)], INK, 8),
            rect(200, 1010, 380, 1080, BLUE, 8), T(190, 920, "$0.8B", 64, BLUE, "marker"), T(205, 1095, "GTA 5", 50, INK),
            rect(560, 730, 740, 1080, GREEN, 8), T(545, 640, "$3.79B", 64, GREEN, "marker"), T(585, 1095, "GTA 6", 50, INK),
            T(80, 1180, "almost 5x as big", 70, RED, "marker")]
    return out

def preorders():
    out = heading("Before it even came out")
    for i in range(3):
        for j in range(3 - i):
            x = 120 + j * 120 + i * 60
            y = 990 - i * 100
            out += [rect(x, y, x + 110, y + 90, ORANGE, 6)]
    out += [T(560, 780, "32.5", 140, BLUE, "marker"), T(560, 950, "MILLION", 90, BLUE, "marker"),
            T(80, 1150, "copies sold before release", 66, INK)]
    return out

def gta_outro():
    return [T(80, 600, "Have you", 130, INK, "marker"),
            T(80, 760, "played it?", 140, RED, "marker"),
            ellipse(600, 1050, 320, 120, INK, 9),
            ("line", [(460, 1155), (420, 1240), (530, 1165)], INK, 9),
            T(320, 1005, "tell me below", 72, BLUE, "marker")]

def stitch_intro():
    return [T(70, 560, "That clip is", 110, INK, "marker"),
            *arrow(820, 700, 920, 560, ORANGE, 12),
            T(70, 720, "REAL GTA 6", 150, RED, "marker"),
            T(70, 920, "and it broke", 110, INK, "marker"),
            T(70, 1060, "every record", 110, BLUE, "marker"),
            crown(900, 1030, 0.9)]

def note(x, y, c=INK, s=1.0):
    return [ellipse(x, y, 26 * s, 20 * s, c, 8), ("line", [(x + 24 * s, y), (x + 24 * s, y - 110 * s), (x + 70 * s, y - 80 * s)], c, 8)]

def bubble(text, color=BLUE, y=1050):
    return [ellipse(540, y, 330, 120, INK, 9), ("line", [(400, y + 105), (360, y + 190), (470, y + 115)], INK, 9),
            T(540 - 18 * len(text), y - 45, text, 72, color, "marker")]

# ---- Spotify Wrapped ----
def wr_title():
    return [T(70, 560, "Wrapped", 170, GREEN, "marker"), T(70, 760, "season!", 130, INK, "marker"),
            ellipse(860, 1040, 120, 120, INK, 9), ellipse(860, 1040, 34, 34, INK, 7), *note(560, 1180, BLUE), *note(680, 1150, RED),
            T(70, 1000, "how it knows you", 74, BLUE)]
def wr_calendar():
    out = heading("What gets counted")
    out += [("line", [(90, 900), (990, 900)], INK, 8)]
    for i, m in enumerate("JFMAMJJASOND"):
        x = 110 + i * 78
        out += [("line", [(x, 880), (x, 920)], INK, 5), T(x - 14, 935, m, 44, INK)]
    out += [("line", [(110, 840), (880, 840)], GREEN, 14), T(300, 760, "counted", 60, GREEN, "marker"),
            ("line", [(900, 840), (970, 840)], RED, 14), T(660, 1010, "December?", 60, RED, "marker"),
            T(80, 1140, "last year: Jan to mid-Nov", 64, BLUE)]
    return out
def wr_dec():
    out = heading("Your December songs")
    out += [*note(300, 960, BLUE, 1.6), ("line", [(180, 780), (480, 1040)], RED, 12), ("line", [(480, 780), (180, 1040)], RED, 12),
            T(560, 820, "might not", 76, RED, "marker"), T(560, 920, "count", 90, RED, "marker")]
    return out
def wr_rules():
    out = heading("To get a Wrapped")
    out += [T(90, 740, "30+", 160, GREEN, "marker"), T(400, 790, "different songs", 70, INK),
            T(90, 950, "5+", 160, BLUE, "marker"), T(400, 1000, "different artists", 70, INK),
            T(80, 1180, "(that was last year's rule)", 54, (130, 130, 140))]
    return out
def wr_private():
    out = heading("Hide guilty pleasures")
    out += [rect(120, 760, 420, 1080), ("line", [(170, 760), (170, 690), (370, 690), (370, 760)], INK, 9),
            ellipse(270, 900, 30, 30, INK, 7), ("line", [(270, 930), (270, 990)], INK, 9),
            T(500, 800, "private", 90, BLUE, "marker"), T(500, 910, "session", 90, BLUE, "marker"),
            T(80, 1140, "Spotify won't use it to personalize", 56, INK)]
    return out
def wr_ads():
    out = heading("The genius part")
    out += [rect(120, 740, 380, 1080), ("line", [(200, 770), (300, 770)], INK, 6), *note(230, 960, GREEN),
            *arrow(420, 820, 560, 760, ORANGE, 8), *arrow(420, 900, 580, 900, ORANGE, 8), *arrow(420, 980, 560, 1040, ORANGE, 8),
            T(620, 830, "FREE", 120, GREEN, "marker"), T(620, 960, "ads", 110, GREEN, "marker"),
            T(80, 1160, "millions share it every year", 60, INK)]
    return out
def wr_outro():
    return [T(80, 580, "Your top", 130, INK, "marker"), T(80, 730, "artist?", 140, GREEN, "marker"), *bubble("comment it!", BLUE, 1060)]

# ---- 24 hours awake ----
def aw_title():
    return [T(70, 560, "No sleep", 150, INK, "marker"), T(70, 740, "= wild", 150, RED, "marker"),
            ellipse(820, 1000, 120, 120, INK, 9), ("line", [(820, 1000), (820, 920)], INK, 9), ("line", [(820, 1000), (880, 1030)], INK, 9),
            T(70, 960, "what 24 hours", 70, BLUE), T(70, 1040, "awake does", 70, BLUE)]
def aw_17():
    out = heading("17 hours awake")
    out += [ellipse(250, 900, 140, 140, INK, 9), T(185, 840, "17h", 90, BLUE, "marker"),
            T(470, 860, "=", 120, INK, "marker"), T(580, 780, "BAC", 80, INK, "marker"), T(580, 880, "0.05", 120, ORANGE, "marker"),
            T(80, 1130, "slower reactions, like a drink or two", 54, INK)]
    return out
def aw_24():
    out = heading("24 hours awake")
    out += [ellipse(250, 900, 140, 140, INK, 9), T(185, 840, "24h", 90, RED, "marker"),
            T(470, 860, "=", 120, INK, "marker"), T(580, 880, "0.10", 120, RED, "marker"),
            ("line", [(560, 1020), (980, 1020)], INK, 6), T(600, 1035, "legal limit 0.08", 52, INK),
            T(80, 1160, "over the driving limit", 66, RED, "marker")]
    return out
def aw_micro():
    out = heading("Microsleeps")
    out += [ellipse(330, 900, 170, 90, INK, 9), ("line", [(160, 900), (500, 900)], INK, 12),
            T(580, 760, "z", 90, BLUE, "marker"), T(660, 700, "z", 110, BLUE, "marker"), T(760, 630, "Z", 130, BLUE, "marker"),
            T(80, 1110, "seconds of sleep", 70, INK), T(80, 1190, "you don't notice", 70, RED)]
    return out
def aw_brain():
    out = heading("What takes a hit")
    for i, lab in enumerate(["memory", "mood", "focus"]):
        y = 750 + i * 110
        out += [T(120, y, lab, 76, INK), *arrow(420, y + 20, 420, y + 80, RED, 8)]
    out += [ellipse(760, 900, 140, 140, ORANGE, 12), ellipse(760, 900, 45, 45, ORANGE, 8),
            T(650, 1080, "junk food", 60, ORANGE, "marker"), T(650, 1150, "cravings", 60, ORANGE, "marker")]
    return out
def aw_fix():
    out = heading("The only real fix")
    out += [rect(120, 900, 640, 1020), ("line", [(120, 900), (120, 800)], INK, 9), rect(160, 840, 300, 900),
            ("line", [(120, 1020), (120, 1070)], INK, 9), ("line", [(640, 1020), (640, 1070)], INK, 9),
            T(700, 820, "sleep", 120, BLUE, "marker"), T(80, 1140, "caffeine only hides it", 66, RED)]
    return out
def aw_outro():
    return [T(80, 580, "Ever pulled", 120, INK, "marker"), T(80, 730, "an all-nighter?", 110, RED, "marker"), *bubble("comment!", BLUE, 1060)]

# ---- Moon potatoes ----
def potato(cx, cy, s=1.0, c=ORANGE):
    pts = [(cx + 110 * s * math.cos(a) * (1 + 0.12 * math.sin(3 * a)), cy + 72 * s * math.sin(a) * (1 + 0.1 * math.cos(2 * a))) for a in [i * 2 * math.pi / 40 for i in range(41)]]
    return [("line", pts, c, 9), ellipse(cx - 40 * s, cy - 10 * s, 6, 6, c, 5), ellipse(cx + 30 * s, cy + 20 * s, 6, 6, c, 5)]
def mp_title():
    return [T(70, 560, "Moon", 180, BLUE, "marker"), T(70, 760, "potatoes?!", 140, ORANGE, "marker"),
            ellipse(830, 700, 130, 130, INK, 9), ellipse(790, 660, 22, 22, INK, 5), ellipse(870, 740, 30, 30, INK, 5),
            *potato(320, 1080, 1.2)]
def mp_problem():
    out = heading("Moon dirt is brutal")
    out += [("line", [(100, 1000), (160, 900), (210, 980), (270, 860), (330, 990), (390, 880), (450, 1000)], INK, 9),
            ("line", [(100, 1000), (450, 1000)], INK, 9),
            ("line", [(720, 1040), (720, 930), (680, 900)], GREEN, 9), ("line", [(720, 960), (770, 940)], GREEN, 7),
            T(560, 760, "sharp, dusty,", 66, INK), T(560, 830, "no nutrients", 66, RED),
            T(80, 1130, "plants barely grow", 66, RED, "marker")]
    return out
def mp_worms():
    out = heading("The fix: worm compost")
    out += [rect(100, 820, 380, 1040), T(140, 900, "moon", 60, (120, 120, 130)), T(140, 960, "soil", 60, (120, 120, 130)),
            T(430, 880, "+", 120, INK, "marker"),
            ("line", [(560, 960), (600, 920), (640, 960), (680, 920), (720, 960), (760, 920), (800, 960)], (200, 110, 120), 22),
            ellipse(812, 952, 12, 12, INK, 5), T(560, 1010, "worm compost", 56, (160, 90, 100)),
            T(80, 1140, "researchers at Oregon State", 60, BLUE)]
    return out
def mp_result():
    out = heading("The result")
    out += [ellipse(270, 920, 170, 170, INK, 9), ("line", [(270, 920), (270, 750)], INK, 7),
            ("line", [(270, 920), (430, 870)], INK, 7), T(150, 950, "70%", 56, (120, 120, 130)), T(310, 790, "30%", 52, GREEN),
            *potato(760, 900, 1.3), check(700, 1060, 1.0),
            T(80, 1150, "about as good as on Earth", 66, GREEN, "marker")]
    return out
def mp_safe():
    out = heading("Still good to eat")
    out += [*potato(300, 900, 1.5), check(560, 900, 1.6),
            T(80, 1100, "still nutritious", 70, GREEN), T(80, 1180, "no big jump in toxins", 64, INK)]
    return out
def mp_why():
    out = heading("Why it matters")
    out += [ellipse(820, 880, 140, 140, INK, 9), *arrow(200, 1060, 640, 860, ORANGE, 9),
            ("line", [(150, 1100), (230, 1020), (260, 1050)], INK, 8),
            T(80, 1140, "astronauts will need to", 62, INK), T(80, 1210, "grow their own food", 62, BLUE)]
    return out
def mp_outro():
    return [T(80, 580, "Would you eat", 110, INK, "marker"), T(80, 720, "a Moon potato?", 110, ORANGE, "marker"), *bubble("yes or no?", BLUE, 1060)]

# ---- Christmas lights ----
def tangle(cx, cy, s=1.0, c=GREEN):
    pts = [(cx + 120 * s * math.sin(1.7 * t) * math.cos(0.9 * t), cy + 90 * s * math.sin(2.3 * t)) for t in [i * 0.12 for i in range(90)]]
    out = [("line", pts, c, 7)]
    for i in range(0, 90, 11):
        x, y = pts[i]
        out.append(ellipse(x, y, 10, 14, [RED, ORANGE, BLUE][i % 3], 6))
    return out
def xl_title():
    return [T(70, 560, "Why lights", 140, INK, "marker"), T(70, 720, "ALWAYS tangle", 120, RED, "marker"),
            *tangle(540, 1030, 1.6), T(70, 1180, "it's actually physics", 64, BLUE)]
def xl_experiment():
    out = heading("The 2007 experiment")
    out += [rect(160, 760, 520, 1080), *tangle(340, 920, 0.9),
            ("line", [(600, 860)] + [(700 + 90 * math.cos(a), 920 + 90 * math.sin(a)) for a in [math.pi + i * 0.2 for i in range(20)]], ORANGE, 8),
            T(620, 1030, "spinning box", 60, ORANGE),
            T(80, 1140, "physicists tumbled strings", 62, INK)]
    return out
def xl_fast():
    out = heading("How fast?")
    out += [ellipse(300, 920, 150, 150, INK, 9), ("line", [(300, 920), (300, 800)], INK, 9), ("line", [(280, 760), (320, 760)], INK, 10),
            T(500, 850, "SECONDS", 96, RED, "marker"), T(80, 1140, "knots formed almost instantly", 62, INK)]
    return out
def xl_length():
    out = heading("Longer = worse")
    out += [("line", [(100, 820), (330, 820)], GREEN, 8), check(380, 800, 0.9), T(100, 860, "short", 56, INK),
            *tangle(700, 900, 1.1), T(620, 1040, "long + floppy", 56, RED)]
    out += [T(80, 1140, "longer strings knot more", 66, BLUE)]
    return out
def xl_half():
    return [T(70, 600, "Long strings:", 110, INK, "marker"), T(70, 780, "~50%", 220, RED, "marker"),
            T(70, 1040, "ended up knotted", 76, INK)]
def xl_fix():
    out = heading("The fix")
    out += [rect(200, 760, 600, 1060, ORANGE, 9)]
    for k in range(6):
        y = 790 + k * 45
        out += [("line", [(180, y), (620, y + 20)], GREEN, 7)]
    out += [T(650, 820, "wrap it on", 66, INK), T(650, 890, "cardboard", 70, ORANGE, "marker"),
            T(80, 1140, "so the ends can't wander", 64, BLUE)]
    return out
def xl_outro():
    return [T(80, 580, "Already", 140, INK, "marker"), T(80, 740, "tangled?", 150, RED, "marker"), *bubble("comment!", GREEN, 1060)]

# ---- Why you can't stop scrolling ----
def sc_title():
    return [T(70, 560, "Why you", 140, INK, "marker"), T(70, 720, "can't stop", 140, RED, "marker"),
            rect(160, 920, 380, 1260), ("line", [(240, 950), (300, 950)], INK, 6),
            rect(560, 940, 940, 1220, ORANGE, 9), T(600, 1020, "7  7  ?", 90, ORANGE, "marker"),
            ("line", [(940, 980), (990, 940)], INK, 8), ellipse(1000, 930, 16, 16, RED, 6)]
def sc_variable():
    out = heading("A variable reward")
    out += [rect(140, 740, 420, 1100)]
    for i, (t, c) in enumerate([("meh", (140, 140, 150)), ("meh", (140, 140, 150)), ("WOW", GREEN)]):
        out += [T(200, 770 + i * 105, t, 74, c, "marker"), ("line", [(150, 860 + i * 105), (410, 860 + i * 105)], (190, 190, 196), 4)]
    out += [*arrow(470, 1000, 470, 780, BLUE, 9), T(530, 840, "swipe", 76, BLUE, "marker"), T(530, 930, "again...", 76, BLUE, "marker"),
            T(80, 1160, "you never know what's next", 62, INK)]
    return out
def sc_science():
    out = heading("The science")
    out += [("line", [(120, 1060), (120, 760)], INK, 7), ("line", [(120, 1060), (600, 1060)], INK, 7),
            ("line", [(140, 1040), (590, 790)], RED, 9), T(380, 1080, "unpredictable", 46, RED),
            T(640, 790, "random", 74, RED, "marker"), T(640, 880, "rewards", 74, RED, "marker"), T(640, 970, "hook us", 74, INK, "marker"),
            T(80, 1160, "same trick as slot machines", 62, INK)]
    return out
def sc_infinite():
    out = heading("Infinite scroll")
    out += [rect(160, 740, 420, 1100)]
    for k in range(5):
        out += [("line", [(190, 780 + k * 60), (390 - (k % 2) * 60, 780 + k * 60)], (120, 120, 130), 6)]
    out += [*arrow(290, 1150, 290, 1240, INK, 8),
            T(500, 790, "invented", 70, INK), T(500, 870, "in 2006", 90, BLUE, "marker"),
            T(500, 990, "creator", 70, INK), T(500, 1060, "regrets it", 76, RED, "marker")]
    return out
def sc_fix():
    out = heading("How to break it")
    out += [ellipse(260, 900, 130, 130, INK, 9), ("line", [(260, 900), (260, 810)], INK, 9), ("line", [(260, 900), (320, 930)], INK, 9),
            T(150, 1060, "time limit", 60, BLUE),
            rect(620, 760, 860, 1060, (120, 120, 130), 9), T(640, 880, "B&W", 80, (120, 120, 130), "marker"),
            T(610, 1080, "grayscale", 60, INK)]
    return out
def sc_outro():
    return [T(80, 580, "Still here?", 140, INK, "marker"), T(80, 760, "Then follow", 120, BLUE, "marker"), T(80, 900, "for more", 120, BLUE, "marker"),
            ("line", [(560, 1220), (490, 1150), (490, 1100), (530, 1060), (560, 1080), (590, 1060), (630, 1100), (630, 1150), (560, 1220)], RED, 10)]

SCENES = {"title": title, "skill": skill, "portfolio": portfolio, "find": find, "pitch": pitch,
          "price": price, "check": check_work, "outro": outro,
          "title5": title5, "resume": resume, "photos": photos, "templates": templates,
          "subtitles": subtitles, "training": training, "scam": scam, "outro4": outro4,
          "mlb_title": mlb_title, "cba": cba, "mlb_clock": mlb_clock, "lock_vs_strike": lock_vs_strike,
          "freeze": freeze, "salary_cap": salary_cap, "mlb_calendar": mlb_calendar, "mlb_outro": mlb_outro,
          "buffett_title": buffett_title, "first_stock": first_stock, "berkshire": berkshire,
          "secret": secret, "humble": humble, "follow_legends": follow_legends,
          "dadeland": dadeland, "war_wagon": war_wagon, "cocaine_route": cocaine_route, "blanco_title": blanco_title,
          "deadly_city": deadly_city, "crackdown": crackdown, "how_it_ended": how_it_ended, "follow_stories": follow_stories,
          "gta_title": gta_title, "gta_launch": gta_launch, "leonida": leonida, "gta_duo": gta_duo,
          "day_one": day_one, "vs_gta5": vs_gta5, "preorders": preorders, "gta_outro": gta_outro, "stitch_intro": stitch_intro}
SCENES.update({"wr_title": wr_title, "wr_calendar": wr_calendar, "wr_dec": wr_dec, "wr_rules": wr_rules, "wr_private": wr_private, "wr_ads": wr_ads, "wr_outro": wr_outro, "aw_title": aw_title, "aw_17": aw_17, "aw_24": aw_24, "aw_micro": aw_micro, "aw_brain": aw_brain, "aw_fix": aw_fix, "aw_outro": aw_outro, "mp_title": mp_title, "mp_problem": mp_problem, "mp_worms": mp_worms, "mp_result": mp_result, "mp_safe": mp_safe, "mp_why": mp_why, "mp_outro": mp_outro, "xl_title": xl_title, "xl_experiment": xl_experiment, "xl_fast": xl_fast, "xl_length": xl_length, "xl_half": xl_half, "xl_fix": xl_fix, "xl_outro": xl_outro, "sc_title": sc_title, "sc_variable": sc_variable, "sc_science": sc_science, "sc_infinite": sc_infinite, "sc_fix": sc_fix, "sc_outro": sc_outro})

def midcta():
    return [T(70, 560, "Quick pause!", 120, INK, "marker"),
            ("line", [(300, 1080), (150, 930), (150, 850), (210, 790), (300, 830), (390, 790), (450, 850), (450, 930), (300, 1080)], RED, 12),
            T(500, 790, "LIKE +", 120, RED, "marker"), T(500, 950, "FOLLOW", 116, BLUE, "marker"),
            *arrow(760, 760, 900, 600, ORANGE, 10),
            T(80, 1160, "okay, back to it...", 66, INK)]
SCENES["midcta"] = midcta
