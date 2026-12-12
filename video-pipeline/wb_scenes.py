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

def ml2_title():
    return [T(70, 560, "Day 2 of the", 110, INK, "marker"),
            T(70, 710, "LOCKOUT", 190, RED, "marker"),
            T(70, 940, "...and it's", 90, BLUE, "marker"), T(70, 1060, "getting ugly", 90, BLUE, "marker"),
            *padlock(860, 1010, 0.9),
            ("line", [(820, 1050), (850, 1080), (835, 1110), (865, 1140)], INK, 6)]

def ml2_bully():
    out = heading("The union fires back")
    out += [T(80, 720, "\u201c", 220, (170, 170, 180), "marker"),
            T(160, 800, "bully", 150, RED, "marker"), T(160, 960, "and break", 120, RED, "marker"),
            T(80, 1160, "- Bruce Meyer, players union", 58, INK)]
    return out

def ml2_cap():
    out = heading("MLB's offer: a cap")
    out += [rect(100, 800, 470, 1080),
            ("line", [(80, 840), (490, 840)], RED, 10), T(100, 666, "$258M cap", 60, RED, "marker"),
            ("line", [(140, 1060), (140, 950), (210, 950), (210, 1060)], BLUE, 7),
            ("line", [(250, 1060), (250, 890), (320, 890), (320, 1060)], BLUE, 7),
            ("line", [(360, 1060), (360, 860), (430, 860), (430, 1060)], BLUE, 7),
            T(540, 790, "starts in", 64, INK), T(540, 860, "2028", 100, RED, "marker"),
            T(540, 1000, "MLB says it", 58, INK), T(540, 1060, "helps small", 58, GREEN), T(540, 1120, "markets", 58, GREEN)]
    return out

def ml2_fifteen():
    out = heading("Free agency limit")
    out += [ellipse(260, 920, 160, 160, INK, 9), ("line", [(260, 920), (260, 760)], INK, 7),
            ("line", [(260, 920), (395, 835)], INK, 7), T(285, 780, "15%", 52, RED, "marker"),
            T(480, 780, "max offer =", 66, INK), T(480, 860, "15% of payroll", 66, RED, "marker"),
            T(80, 1120, "35 deals this winter", 66, INK), T(80, 1195, "wouldn't be allowed", 66, RED, "marker")]
    return out

def ml2_lawsuit():
    out = heading("The lawsuit")
    out += [rect(130, 800, 390, 900), ("line", [(260, 900), (260, 1060)], INK, 14),
            rect(120, 1060, 400, 1100), *arrow(420, 780, 360, 830, ORANGE, 8),
            T(480, 790, "MLB sued", 80, INK, "marker"), T(480, 880, "the union", 80, INK, "marker"),
            T(480, 1000, "Meyer:", 64, INK), T(480, 1070, "\"a tantrum\"", 76, RED, "marker")]
    return out

def ml2_freeze():
    out = heading("Right now")
    for x, lab, c in ((220, "teams", BLUE), (760, "players", RED)):
        out += [ellipse(x, 800, 50, 50, INK, 8), ("line", [(x, 850), (x, 970)], INK, 8),
                ("line", [(x - 60, 900), (x + 60, 900)], INK, 8), ("line", [(x - 50, 1050), (x, 970), (x + 50, 1050)], INK, 8),
                T(x - 70, 1070, lab, 60, c, "marker")]
    out += [("line", [(490, 740), (490, 1080)], RED, 14), ("line", [(440, 860), (540, 960)], RED, 10), ("line", [(540, 860), (440, 960)], RED, 10),
            T(80, 1180, "can't talk + no new talks yet", 58, INK)]
    return out

def ml2_outro():
    return [T(80, 580, "Owners or", 140, BLUE, "marker"), T(80, 740, "players?", 150, RED, "marker"),
            *bubble("comment!", INK, 1070)]

def ep_title():
    return [T(70, 545, "THE EPSTEIN FILES", 84, RED, "marker")]

def ep_who():
    return [T(70, 545, "Who was he?", 96, INK, "marker")]

def ep_files():
    out = heading("What are the files?")
    for i in range(3):
        x, y = 110 + i * 40, 760 + i * 40
        out += [rect(x, y, x + 300, y + 230, ORANGE if i == 2 else (170, 140, 90), 8)]
    out += [T(220, 900, "FILES", 70, RED, "marker"),
            T(560, 770, "government", 64, INK), T(560, 840, "records from", 64, INK), T(560, 910, "investigating", 64, INK), T(560, 980, "him", 64, INK),
            T(80, 1140, "who else was involved?", 70, BLUE, "marker")]
    return out

def ep_blackout():
    out = heading("Last year's law")
    out += [rect(140, 740, 500, 1100)]
    for k in range(6):
        y = 790 + k * 50
        if k in (1, 2, 4):
            out += [("line", [(180, y), (460, y)], INK, 30)]
        else:
            out += [("line", [(180, y), (420 - (k % 2) * 60, y)], (140, 140, 150), 6)]
    out += [T(570, 800, "files", 70, INK), T(570, 870, "released...", 70, INK),
            T(570, 980, "but heavily", 66, RED), T(570, 1050, "blacked out", 70, RED, "marker")]
    return out

def ep_votes():
    out = heading("This week's votes")
    out += [T(90, 760, "House", 80, INK, "marker"), T(470, 740, "419 - 4", 130, GREEN, "marker"),
            ("line", [(80, 920), (1000, 920)], (190, 190, 196), 5),
            T(90, 980, "Senate", 80, INK, "marker"), T(470, 970, "unanimous", 100, GREEN, "marker"),
            T(80, 1170, "almost nobody voted no", 66, BLUE)]
    return out

def ep_bill():
    out = heading("What the bill does")
    items = [("survivors, states +", "Congress can sue the DOJ"), ("prosecutors get", "unredacted records"), ("every redaction needs", "a written reason")]
    for i, (a, b) in enumerate(items):
        y = 740 + i * 150
        out += [check(80, y + 50, 0.7), T(180, y, a, 58, INK), T(180, y + 62, b, 58, BLUE)]
    return out

def ep_next():
    out = heading("What happens next")
    out += [rect(120, 900, 560, 1060), ("line", [(170, 940), (480, 940)], (150, 150, 160), 5), ("line", [(170, 980), (420, 980)], (150, 150, 160), 5),
            ("line", [(420, 1040), (520, 860)], INK, 9),
            T(640, 760, "sign it?", 76, GREEN, "marker"), T(640, 870, "or veto?", 76, RED, "marker"),
            T(80, 1130, "a veto can be overridden", 64, INK), T(80, 1200, "with a 2/3 vote", 64, BLUE)]
    return out

def ep_outro():
    return [T(80, 580, "Should every", 120, INK, "marker"), T(80, 720, "file be public?", 110, RED, "marker"),
            *bubble("comment!", BLUE, 1070)]

def mc_title():
    return [T(70, 545, "SIR MICHAEL CAINE", 82, INK, "marker")]

def mc_roots():
    out = heading("Where he started")
    out += [T(80, 720, "Maurice", 90, INK, "marker"), T(80, 830, "Micklewhite", 90, INK, "marker"),
            *arrow(560, 820, 690, 820, ORANGE, 9),
            T(720, 760, "Michael", 74, BLUE, "marker"), T(720, 850, "Caine", 90, BLUE, "marker"),
            T(80, 1000, "working-class London, 1933", 62, INK),
            T(80, 1080, "kept his Cockney accent", 62, RED)]
    return out

def mc_oscars():
    out = heading("Two Oscars")
    for i, (x, film) in enumerate(((230, "Hannah and"), (690, "Cider House"))):
        out += [ellipse(x, 760, 34, 34, ORANGE, 8),
                ("line", [(x - 30, 800), (x - 20, 960), (x + 20, 960), (x + 30, 800)], ORANGE, 8),
                rect(x - 70, 960, x + 70, 1010, ORANGE, 8)]
    out += [T(110, 1040, "Hannah and", 54, INK), T(110, 1095, "Her Sisters", 54, INK),
            T(570, 1040, "The Cider", 54, INK), T(570, 1095, "House Rules", 54, INK),
            T(80, 1180, "+ knighted in 2000", 66, BLUE, "marker")]
    return out

def mc_alfred():
    out = heading("To a new generation...")
    out += [("line", [(150, 1060), (160, 860), (220, 800), (300, 780), (380, 800), (440, 860), (450, 1060)], INK, 9),
            ("line", [(260, 870), (300, 900), (340, 870)], INK, 8),
            ("line", [(250, 900), (300, 1060), (350, 900)], INK, 7),
            T(560, 800, "ALFRED", 110, INK, "marker"), T(560, 940, "Batman's butler", 60, BLUE),
            T(80, 1140, "+ Interstellar, Inception", 64, INK)]
    return out

def mc_career():
    return [T(70, 600, "130+", 220, BLUE, "marker"), T(70, 850, "movies", 120, INK, "marker"),
            T(70, 1030, "across 8 decades", 80, INK),
            ("line", [(70, 1170), (960, 1170)], ORANGE, 8)]

def mc_end():
    out = [T(70, 600, "1933 - 2026", 120, INK, "marker"),
           T(70, 800, "died at home", 74, INK), T(70, 880, "in London,", 74, INK), T(70, 960, "surrounded by family", 74, INK)]
    for k in range(4):
        x = 820 + 40 * math.cos(k * math.pi / 2); y = 860 + 40 * math.sin(k * math.pi / 2)
    out += [rect(860, 880, 940, 1100, ORANGE, 8), ("line", [(900, 880), (900, 840)], INK, 5), ellipse(900, 805, 20, 34, ORANGE, 7)]
    return out

def mc_outro():
    return [T(80, 580, "Your favorite", 120, INK, "marker"), T(80, 720, "Caine movie?", 120, BLUE, "marker"),
            *bubble("comment!", RED, 1070)]

def skyline(x0, base, c=INK):
    out = []
    for i, (w, h) in enumerate([(70, 160), (90, 240), (60, 120), (100, 300), (70, 180), (80, 220)]):
        x = x0 + sum(ww for ww, _ in [(70, 160), (90, 240), (60, 120), (100, 300), (70, 180), (80, 220)][:i]) + i * 10
        out.append(rect(x, base - h, x + w, base, c, 7))
    return out

def lc_title():
    return [T(70, 560, "The lockout", 130, INK, "marker"), T(70, 710, "hits YOUR city", 120, RED, "marker"),
            *skyline(120, 1180), ellipse(860, 1090, 95, 95, GREEN, 9), T(826, 1012, "$", 130, GREEN, "marker"),
            ("line", [(900, 1010), (870, 1060), (900, 1100), (870, 1160)], RED, 8)]

def lc_spring():
    out = heading("Spring training")
    out += [("line", [(110, 760), (330, 760), (330, 1000), (240, 1040), (110, 1000), (110, 760)], INK, 8),
            T(140, 830, "AZ", 90, ORANGE, "marker"),
            ("line", [(560, 770), (800, 770), (840, 820), (880, 940), (920, 1060), (880, 1100), (830, 1040), (790, 930), (740, 860), (560, 840), (560, 770)], INK, 8),
            T(580, 680, "FL", 90, BLUE, "marker"),
            T(80, 1150, "all 30 teams, every February", 64, INK)]
    return out

def lc_money():
    return [T(70, 560, "Arizona, last spring:", 90, INK, "marker"),
            T(70, 720, "$800M", 240, GREEN, "marker"),
            T(70, 990, "in economic activity", 76, INK),
            T(80, 1150, "per Arizona State University", 58, BLUE)]

def lc_hotels():
    out = heading("Who's counting on it")
    out += [rect(110, 760, 380, 1090), T(150, 780, "HOTEL", 64, INK, "marker")]
    for r in range(3):
        for c in range(3):
            out.append(rect(140 + c * 80, 870 + r * 70, 190 + c * 80, 910 + r * 70, BLUE, 5))
    out += [("line", [(500, 1090), (500, 860), (620, 760), (740, 860), (740, 1090)], INK, 8),
            T(530, 900, "BAR", 64, RED, "marker"),
            ellipse(880, 980, 70, 70, ORANGE, 8), ("line", [(820, 980), (940, 980)], ORANGE, 6),
            T(80, 1150, "their busiest weeks of the year", 62, RED)]
    return out

def lc_workers():
    out = heading("Hit the hardest")
    for x in (220, 540, 860):
        out += [ellipse(x, 790, 45, 45, INK, 8), ("line", [(x, 835), (x, 960)], INK, 8),
                ("line", [(x - 60, 890), (x + 60, 890)], INK, 8), ("line", [(x - 45, 1040), (x, 960), (x + 45, 1040)], INK, 8)]
    out += [rect(170, 880, 270, 920, ORANGE, 6), T(150, 1060, "vendors", 52, INK), T(475, 1060, "ushers", 52, INK), T(790, 1060, "parking", 52, INK),
            T(80, 1160, "no games = no paycheck", 70, RED, "marker")]
    return out

def lc_city():
    out = heading("If games get canceled")
    out += [("line", [(100, 1060), (140, 860), (480, 860), (520, 1060)], INK, 8), ("line", [(100, 1060), (520, 1060)], INK, 8),
            ("line", [(160, 960), (460, 960)], INK, 5),
            T(170, 760, "dark stadium", 52, INK),
            rect(620, 800, 940, 1060), rect(680, 860, 880, 940, RED, 7), T(695, 865, "CLOSED", 50, RED, "marker"),
            T(80, 1150, "lost shifts + lost sales", 70, RED, "marker")]
    return out

def lc_outro():
    return [T(80, 580, "Is there a team", 110, INK, "marker"), T(80, 710, "in your city?", 120, BLUE, "marker"),
            *bubble("comment!", RED, 1070)]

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
SCENES.update({"ml2_title": ml2_title, "ml2_bully": ml2_bully, "ml2_cap": ml2_cap, "ml2_fifteen": ml2_fifteen, "ml2_lawsuit": ml2_lawsuit, "ml2_freeze": ml2_freeze, "ml2_outro": ml2_outro})
SCENES.update({"ep_title": ep_title, "ep_who": ep_who, "ep_files": ep_files, "ep_blackout": ep_blackout, "ep_votes": ep_votes, "ep_bill": ep_bill, "ep_next": ep_next, "ep_outro": ep_outro})
SCENES.update({"mc_title": mc_title, "mc_roots": mc_roots, "mc_oscars": mc_oscars, "mc_alfred": mc_alfred, "mc_career": mc_career, "mc_end": mc_end, "mc_outro": mc_outro})
SCENES.update({"lc_title": lc_title, "lc_spring": lc_spring, "lc_money": lc_money, "lc_hotels": lc_hotels, "lc_workers": lc_workers, "lc_city": lc_city, "lc_outro": lc_outro})

# ---- Week of Dec 1, 2026 ----
GRAY = (150, 150, 160)
def bd_title():
    return [T(70, 545, "WARREN BUFFETT", 92, INK, "marker")]
def bd_date():
    out = heading("What happened")
    out += [rect(110, 740, 470, 1080), ("line", [(110, 820), (470, 820)], RED, 9), T(170, 745, "DEC", 64, RED, "marker"),
            T(205, 860, "1", 170, INK, "marker"),
            T(560, 800, "died", 80, INK, "marker"), T(560, 890, "peacefully", 70, INK), T(560, 980, "at 96", 100, BLUE, "marker"),
            T(80, 1160, "announced by Berkshire Hathaway", 58, INK)]
    return out
def bd_growth():
    out = heading("What he built")
    out += [rect(100, 940, 330, 1100, GRAY, 8), T(120, 980, "textile", 52, GRAY), T(120, 1030, "mill", 52, GRAY),
            *arrow(370, 1010, 560, 860, GREEN, 10),
            T(590, 740, "$1.2", 130, GREEN, "marker"), T(590, 890, "TRILLION", 90, GREEN, "marker"),
            T(80, 1160, "from failing mill to giant", 62, INK)]
    return out
def bd_abel():
    out = heading("Who's in charge now")
    out += [ellipse(260, 860, 90, 90, INK, 9), ("line", [(130, 1080), (160, 980), (360, 980), (390, 1080)], INK, 9),
            T(160, 1100, "Greg Abel", 66, BLUE, "marker"),
            T(560, 780, "CEO since", 70, INK), T(560, 860, "Jan 1, 2026", 80, RED, "marker"),
            check(600, 1020, 1.0)]
    return out
def bd_family():
    out = heading("What changes?")
    out += [T(80, 740, "Chairman:", 70, INK), T(420, 740, "Howard Buffett", 70, BLUE, "marker"),
            T(80, 880, "Portfolio:", 70, INK), T(420, 880, "may shift", 76, ORANGE, "marker"),
            *arrow(430, 1040, 700, 1040, ORANGE, 9), ("line", [(140, 1010), (220, 1060), (300, 990), (380, 1040)], GREEN, 9)]
    return out
def bd_pledge():
    out = heading("His fortune")
    out += [ellipse(300, 920, 170, 170, GREEN, 10), T(220, 830, "$", 180, GREEN, "marker"),
            *arrow(500, 920, 700, 920, INK, 9),
            T(720, 820, "99%+", 110, RED, "marker"), T(720, 960, "to charity", 62, INK),
            T(80, 1160, "he pledged to give it away", 62, BLUE)]
    return out
def bd_outro():
    return [T(80, 580, "Best Buffett", 120, INK, "marker"), T(80, 730, "lesson?", 140, BLUE, "marker"), *bubble("comment!", GREEN, 1070)]

def chip(cx, cy, s=1.0, c=GREEN):
    out = [rect(cx - 110 * s, cy - 110 * s, cx + 110 * s, cy + 110 * s, c, 9), rect(cx - 50 * s, cy - 50 * s, cx + 50 * s, cy + 50 * s, c, 7)]
    for k in range(4):
        o = (-75 + k * 50) * s
        out += [("line", [(cx + o, cy - 110 * s), (cx + o, cy - 150 * s)], c, 7), ("line", [(cx + o, cy + 110 * s), (cx + o, cy + 150 * s)], c, 7),
                ("line", [(cx - 110 * s, cy + o), (cx - 150 * s, cy + o)], c, 7), ("line", [(cx + 110 * s, cy + o), (cx + 150 * s, cy + o)], c, 7)]
    return out
def jh_title():
    return [T(70, 560, "11 HOURS", 170, RED, "marker"), T(70, 760, "of questions", 100, INK, "marker"),
            *chip(820, 1050, 1.0), T(70, 940, "Nvidia's CEO", 80, BLUE, "marker"), T(70, 1040, "vs. Congress", 80, BLUE, "marker")]
def jh_who():
    out = heading("Who testified")
    out += [ellipse(260, 860, 90, 90, INK, 9), ("line", [(130, 1080), (160, 980), (360, 980), (390, 1080)], INK, 9),
            T(150, 1100, "Jensen Huang", 60, BLUE, "marker"),
            T(560, 760, "2 House", 76, INK, "marker"), T(560, 850, "committees", 76, INK, "marker"),
            T(560, 960, "closed doors", 66, RED), T(560, 1030, "Dec 1", 70, INK)]
    return out
def jh_smuggle():
    out = heading("Question 1")
    out += [*chip(230, 900, 0.7), *arrow(360, 900, 640, 900, RED, 10),
            T(670, 840, "CHINA", 100, RED, "marker"), T(420, 820, "?", 90, RED, "marker"),
            T(80, 1140, "were chips smuggled there?", 64, INK)]
    return out
def jh_alice():
    out = heading("Question 2")
    out += [ellipse(240, 860, 80, 80, INK, 9), ("line", [(130, 1060), (160, 960), (320, 960), (350, 1060)], INK, 9),
            T(120, 1080, "Alice Huang", 58, ORANGE, "marker"),
            T(520, 780, "how did", 70, INK), T(520, 860, "they meet?", 76, ORANGE, "marker"),
            T(520, 980, "\"sales team\"", 70, BLUE)]
    return out
def jh_recall():
    out = heading("The transcript")
    out += [rect(100, 740, 470, 1100), *[("line", [(140, 800 + k * 55), (430 - (k % 2) * 60, 800 + k * 55)], GRAY, 6) for k in range(6)],
            T(540, 760, "\"I don't", 76, INK, "marker"), T(540, 850, "recall\"", 76, INK, "marker"),
            T(540, 960, "130+", 130, RED, "marker"), T(540, 1110, "times", 66, RED)]
    return out
def jh_rules():
    out = heading("Both sides")
    out += [T(80, 760, "Huang:", 70, BLUE, "marker"), T(360, 760, "we follow the rules", 58, INK), check(860, 760, 0.8),
            T(80, 920, "Congress:", 70, RED, "marker"), T(470, 920, "no real answers", 58, INK),
            ("line", [(860, 900), (940, 980)], RED, 10), ("line", [(940, 900), (860, 980)], RED, 10)]
    return out
def jh_outro():
    return [T(80, 580, "Round 2:", 120, INK, "marker"), T(80, 730, "Dec 10", 150, RED, "marker"), *bubble("buy it?", BLUE, 1070)]

def il_title():
    return [T(70, 560, "Is Netanyahu", 120, INK, "marker"), T(70, 720, "OUT?", 200, RED, "marker"),
            rect(620, 900, 960, 1200, BLUE, 9), ("line", [(620, 960), (960, 960)], BLUE, 7), ("line", [(620, 1140), (960, 1140)], BLUE, 7),
            T(80, 1000, "Israel's leader", 70, BLUE), T(80, 1080, "could be replaced", 70, BLUE)]
def il_who():
    out = heading("The challenger")
    out += [ellipse(260, 860, 90, 90, INK, 9), ("line", [(130, 1080), (160, 980), (360, 980), (390, 1080)], INK, 9),
            T(140, 1100, "Gadi Eisenkot", 58, BLUE, "marker"),
            T(560, 760, "former", 70, INK), T(560, 840, "army chief", 76, INK, "marker"),
            T(560, 960, "\"emergency", 66, RED), T(560, 1030, "government\"", 66, RED)]
    return out
def il_vote():
    out = heading("The vote")
    out += [rect(120, 760, 480, 1040, INK, 9), T(170, 860, "Knesset", 80, BLUE, "marker"),
            T(560, 780, "approve =", 70, INK), T(560, 870, "new PM", 100, GREEN, "marker"),
            T(80, 1140, "vote expected this week", 64, RED)]
    return out
def il_arab():
    out = heading("The catch")
    out += [ellipse(300, 920, 170, 140, ORANGE, 9), T(180, 870, "votes", 80, ORANGE, "marker"),
            T(560, 780, "relies on", 70, INK), T(540, 860, "Arab-majority", 58, BLUE, "marker"), T(540, 930, "parties", 58, BLUE, "marker"),
            T(80, 1140, "controversial in Israel", 64, RED)]
    return out
def il_offer():
    out = heading("Netanyahu's offer")
    out += [ellipse(300, 920, 150, 150, INK, 9), *arrow(300, 770, 430, 840, BLUE, 8), *arrow(300, 1070, 170, 1000, BLUE, 8),
            T(560, 800, "share power", 76, BLUE, "marker"), T(560, 900, "& take turns", 70, INK),
            T(560, 1000, "as PM", 70, INK)]
    return out
def il_likud():
    out = heading("Likud says...")
    out += [T(80, 760, "“", 220, (170, 170, 180), "marker"),
            T(160, 820, "minority", 110, RED, "marker"), T(160, 960, "government\"", 100, RED, "marker")]
    return out
def il_outro():
    return [T(80, 580, "Will it", 140, INK, "marker"), T(80, 740, "pass?", 160, BLUE, "marker"), *bubble("comment!", RED, 1070)]

def fh_title():
    return [T(70, 560, "First military", 110, INK, "marker"), T(70, 700, "execution", 140, RED, "marker"),
            T(70, 880, "in decades", 110, INK, "marker"), T(70, 1060, "by firing squad", 80, BLUE)]
def fh_who():
    out = heading("Who was it?")
    out += [ellipse(260, 860, 90, 90, INK, 9), ("line", [(130, 1080), (160, 980), (360, 980), (390, 1080)], INK, 9),
            T(150, 1100, "Nidal Hasan", 62, INK, "marker"),
            T(560, 780, "former", 70, INK), T(560, 860, "Army", 80, BLUE, "marker"), T(560, 950, "psychiatrist", 70, BLUE, "marker")]
    return out
def fh_2009():
    out = heading("2009: Fort Hood, Texas")
    out += [T(80, 760, "13", 220, RED, "marker"), T(330, 820, "killed", 80, INK, "marker"),
            T(80, 1000, "32", 160, ORANGE, "marker"), T(330, 1030, "wounded", 80, INK, "marker")]
    return out
def fh_trial():
    out = heading("The case")
    out += [T(80, 760, "2013", 110, BLUE, "marker"), *arrow(360, 810, 620, 810, INK, 9), T(650, 760, "2026", 110, RED, "marker"),
            T(80, 920, "sentenced", 70, INK), T(650, 920, "carried out", 70, INK),
            T(80, 1140, "13 years of appeals", 64, INK)]
    return out
def fh_court():
    out = heading("Last-minute appeals")
    out += [("line", [(150, 1060), (450, 1060)], INK, 9), *[("line", [(180 + k * 70, 1060), (180 + k * 70, 860)], INK, 8) for k in range(4)],
            ("line", [(130, 860), (300, 760), (470, 860), (130, 860)], INK, 9),
            T(560, 820, "Supreme", 76, INK, "marker"), T(560, 900, "Court:", 76, INK, "marker"), T(560, 1000, "denied", 90, RED, "marker")]
    return out
def fh_squad():
    out = heading("Saturday, Dec 5")
    out += [T(80, 760, "14", 220, BLUE, "marker"), T(330, 820, "soldiers", 80, INK, "marker"),
            T(80, 1040, "at Fort Hood", 80, INK, "marker")]
    return out
def fh_outro():
    return [T(80, 580, "Death penalty", 110, INK, "marker"), T(80, 720, "in the military?", 100, BLUE, "marker"), *bubble("your view", ORANGE, 1070)]

def thermo(cx, cy, s=1.0, c=RED):
    return [("line", [(cx - 30 * s, cy + 120 * s), (cx - 30 * s, cy - 180 * s), (cx, cy - 210 * s), (cx + 30 * s, cy - 180 * s), (cx + 30 * s, cy + 120 * s)], INK, 8),
            ellipse(cx, cy + 165 * s, 60 * s, 60 * s, INK, 8), ("line", [(cx, cy + 160 * s), (cx, cy - 150 * s)], c, 22)]
def cl_title():
    return [T(70, 560, "Earth just", 130, INK, "marker"), T(70, 720, "passed 2°C", 150, RED, "marker"),
            *thermo(880, 1090, 0.7), T(70, 960, "for a whole", 76, BLUE), T(70, 1040, "month", 76, BLUE)]
def cl_number():
    out = heading("November 2026")
    out += [T(80, 760, "+2.05°C", 190, RED, "marker"), T(80, 1000, "vs. before factories", 66, INK),
            T(80, 1080, "and power plants", 66, INK)]
    return out
def cl_record():
    out = heading("Smashed the record")
    out += [("line", [(120, 1100), (120, 760)], INK, 7), ("line", [(120, 1100), (900, 1100)], INK, 7)]
    pts = [(140 + i * 35, 1050 - i * 6 - (25 if i % 3 == 0 else 0)) for i in range(20)] + [(860, 760)]
    out += [("line", pts, BLUE, 7), ellipse(860, 760, 34, 34, RED, 8), T(560, 760, "+0.27°", 76, RED, "marker"),
            T(80, 1160, "biggest jump since 1940", 62, INK)]
    return out
def cl_models():
    out = heading("Ahead of schedule")
    out += [T(80, 760, "expected:", 76, INK), T(460, 740, "~2034", 120, GRAY, "marker"),
            T(80, 940, "actual:", 76, INK), T(460, 920, "2026", 120, RED, "marker"), ellipse(590, 990, 190, 90, RED, 8)]
    return out
def cl_nino():
    out = heading("Why?")
    out += [("line", [(100 + i * 20, 900 + 40 * math.sin(i * 0.5)) for i in range(20)], BLUE, 9), T(120, 960, "El Nino", 70, BLUE, "marker"),
            T(520, 860, "+", 120, INK, "marker"),
            T(620, 840, "long-term", 66, RED), T(620, 910, "warming", 76, RED, "marker")]
    return out
def cl_paris():
    out = heading("The 2° line")
    out += [("line", [(100, 880), (960, 880)], RED, 9), T(100, 790, "Paris climate goal", 62, RED),
            ("line", [(120, 1080), (400, 1040), (650, 960), (880, 900)], BLUE, 8),
            T(80, 1160, "measured over decades", 62, INK)]
    return out
def cl_outro():
    return [T(80, 580, "Did November", 120, INK, "marker"), T(80, 730, "feel warm?", 140, ORANGE, "marker"), *bubble("comment!", BLUE, 1070)]

def capitol(cx, cy, s=1.0, c=INK):
    return [("line", [(cx - 220 * s, cy + 140 * s), (cx + 220 * s, cy + 140 * s)], c, 9),
            *[("line", [(cx + (-180 + k * 72) * s, cy + 140 * s), (cx + (-180 + k * 72) * s, cy + 40 * s)], c, 8) for k in range(6)],
            ("line", [(cx - 210 * s, cy + 30 * s), (cx + 210 * s, cy + 30 * s)], c, 9),
            ellipse(cx, cy + 30 * s, 120 * s, 120 * s, c, 9, start=math.pi, turns=0.5), ("line", [(cx, cy - 90 * s), (cx, cy - 150 * s)], c, 8)]
def sd_title():
    return [T(70, 560, "SHUTDOWN", 170, RED, "marker"), T(70, 760, "this Friday?", 110, INK, "marker"), *capitol(540, 1060, 1.1)]
def sd_deadline():
    out = heading("The deadline")
    out += [rect(110, 740, 470, 1080), ("line", [(110, 820), (470, 820)], RED, 9), T(170, 745, "DEC", 64, RED, "marker"),
            T(180, 860, "11", 170, INK, "marker"),
            T(560, 800, "funding", 76, INK, "marker"), T(560, 890, "runs out", 76, RED, "marker"), T(560, 980, "at midnight", 66, INK)]
    return out
def sd_bills():
    out = heading("Spending bills passed")
    out += [T(80, 760, "0", 240, RED, "marker"), T(300, 820, "of 12", 120, INK, "marker"),
            T(80, 1140, "living on short-term fixes", 62, BLUE)]
    return out
def sd_iran():
    out = heading("The big fight")
    out += [T(80, 760, "Iran conflict", 90, RED, "marker"),
            T(80, 900, "some Dems:", 62, BLUE), T(450, 900, "end it first", 62, INK),
            T(80, 990, "some GOP:", 62, RED), T(450, 990, "keep funding it", 62, INK)]
    return out
def sd_effects():
    out = heading("If there's no deal")
    out += [T(80, 760, "Sat Dec 12:", 80, RED, "marker"), T(80, 870, "shutdown starts", 76, INK),
            ellipse(820, 940, 110, 110, GREEN, 9), T(770, 870, "$", 120, GREEN, "marker"), ("line", [(720, 1040), (920, 840)], RED, 10),
            T(80, 1140, "workers unpaid before Christmas", 58, INK)]
    return out
def sd_more():
    out = heading("Also expiring")
    out += [T(80, 760, "flood insurance", 80, BLUE, "marker"), T(80, 880, "highway programs", 80, BLUE, "marker"),
            T(80, 1140, "unless Congress acts", 64, RED)]
    return out
def sd_outro():
    return [T(80, 580, "Will they", 140, INK, "marker"), T(80, 740, "make it?", 150, BLUE, "marker"), *bubble("comment!", RED, 1070)]

for _n in ["bd_title", "bd_date", "bd_growth", "bd_abel", "bd_family", "bd_pledge", "bd_outro",
           "jh_title", "jh_who", "jh_smuggle", "jh_alice", "jh_recall", "jh_rules", "jh_outro",
           "il_title", "il_who", "il_vote", "il_arab", "il_offer", "il_likud", "il_outro",
           "fh_title", "fh_who", "fh_2009", "fh_trial", "fh_court", "fh_squad", "fh_outro",
           "cl_title", "cl_number", "cl_record", "cl_models", "cl_nino", "cl_paris", "cl_outro",
           "sd_title", "sd_deadline", "sd_bills", "sd_iran", "sd_effects", "sd_more", "sd_outro"]:
    SCENES[_n] = globals()[_n]

# ---- Good news, week of Dec 1, 2026 ----
def lion(cx, cy, s=1.0, c=ORANGE):
    return [ellipse(cx, cy, 90 * s, 80 * s, c, 9), ellipse(cx - 60 * s, cy - 70 * s, 24 * s, 24 * s, c, 8), ellipse(cx + 60 * s, cy - 70 * s, 24 * s, 24 * s, c, 8),
            ellipse(cx - 30 * s, cy - 10 * s, 8 * s, 8 * s, INK, 8), ellipse(cx + 30 * s, cy - 10 * s, 8 * s, 8 * s, INK, 8),
            ("line", [(cx - 14 * s, cy + 24 * s), (cx, cy + 36 * s), (cx + 14 * s, cy + 24 * s)], INK, 7)]
def bridge(cx, cy, s=1.0):
    out = [("line", [(cx - 420 * s, cy + 100 * s), (cx - 300 * s, cy - 40 * s), (cx + 300 * s, cy - 40 * s), (cx + 420 * s, cy + 100 * s)], GREEN, 10)]
    for k in range(6):
        x = cx - 250 * s + k * 100 * s
        out += [("line", [(x, cy - 40 * s), (x - 20 * s, cy - 90 * s), (x + 20 * s, cy - 110 * s), (x + 10 * s, cy - 40 * s)], GREEN, 7)]
    out += [("line", [(cx - 460 * s, cy + 160 * s), (cx + 460 * s, cy + 160 * s)], INK, 7), ("line", [(cx - 460 * s, cy + 230 * s), (cx + 460 * s, cy + 230 * s)], INK, 7)]
    for k in range(5):
        out += [("line", [(cx - 380 * s + k * 200 * s, cy + 195 * s), (cx - 320 * s + k * 200 * s, cy + 195 * s)], (150, 150, 160), 6)]
    return out
def wc_title():
    return [T(70, 560, "World's biggest", 110, INK, "marker"), T(70, 700, "ANIMAL BRIDGE", 110, GREEN, "marker"), *bridge(540, 1000, 0.95)]
def wc_where():
    out = heading("Where is it?")
    out += [*bridge(540, 900, 0.8), T(80, 1110, "over the 101 Freeway", 66, BLUE, "marker"), T(80, 1190, "near Los Angeles", 62, INK)]
    return out
def wc_size():
    out = heading("How big?")
    out += [*arrow(120, 800, 920, 800, BLUE, 9), *arrow(920, 800, 120, 800, BLUE, 9), T(300, 840, "1,250 ft", 120, BLUE, "marker"),
            T(80, 1060, "covered in native plants", 64, GREEN), T(80, 1140, "so animals skip the cars", 64, INK)]
    return out
def wc_why():
    out = heading("Why build it?")
    out += [*lion(300, 900, 1.2), ("line", [(470, 760), (470, 1060)], INK, 9), ("line", [(130, 760), (130, 1060)], INK, 9),
            T(560, 800, "boxed in by", 66, INK), T(560, 880, "freeways", 80, RED, "marker"), T(560, 970, "+ the ocean", 70, BLUE, "marker")]
    return out
def wc_animals():
    out = heading("Already spotted")
    out += [*lion(240, 880, 1.1), *lion(440, 960, 0.6), *lion(580, 960, 0.6),
            T(700, 820, "bobcats", 62, ORANGE), T(700, 900, "foxes", 62, ORANGE), T(700, 980, "deer", 62, ORANGE),
            T(80, 1140, "a mama lion + 2 kittens!", 64, GREEN)]
    return out
def wc_cost():
    out = heading("The price tag")
    out += [T(80, 760, "$114M", 170, GREEN, "marker"), T(80, 990, "$25M from one", 70, INK), T(80, 1070, "foundation", 70, INK)]
    return out
def wc_outro():
    return [T(80, 580, "Need one in", 120, INK, "marker"), T(80, 730, "your city?", 140, GREEN, "marker"), *bubble("comment!", ORANGE, 1070)]

def cloud(cx, cy, s=1.0, c=BLUE):
    return [ellipse(cx - 70 * s, cy, 70 * s, 55 * s, c, 8), ellipse(cx + 20 * s, cy - 30 * s, 85 * s, 70 * s, c, 8), ellipse(cx + 100 * s, cy + 5 * s, 60 * s, 50 * s, c, 8)]
def rain(cx, cy, s=1.0):
    return [("line", [(cx + k * 50 * s, cy), (cx + k * 50 * s - 20 * s, cy + 60 * s)], BLUE, 7) for k in range(-2, 4)]
def heart(cx, cy, s=1.0, c=RED):
    return ("line", [(cx, cy + 110 * s), (cx - 120 * s, cy - 10 * s), (cx - 120 * s, cy - 70 * s), (cx - 70 * s, cy - 110 * s), (cx, cy - 70 * s),
                     (cx + 70 * s, cy - 110 * s), (cx + 120 * s, cy - 70 * s), (cx + 120 * s, cy - 10 * s), (cx, cy + 110 * s)], c, 10)
def hd_title():
    return [T(70, 560, "Wife in labor.", 110, INK, "marker"), T(70, 700, "He stopped", 120, BLUE, "marker"), T(70, 840, "to save the cars.", 100, BLUE, "marker"),
            *cloud(700, 1080, 1.0), *rain(700, 1160, 1.0)]
def hd_storm():
    out = heading("The storm")
    out += [*cloud(300, 860, 1.2), *rain(300, 960, 1.2),
            T(560, 780, "7+ inches", 96, BLUE, "marker"), T(560, 900, "of rain in", 66, INK), T(560, 970, "2 days", 80, RED, "marker"),
            T(80, 1140, "Newhall, California", 64, INK)]
    return out
def hd_flood():
    out = heading("The problem")
    out += [rect(120, 800, 300, 900, INK, 8), rect(380, 800, 560, 900, INK, 8),
            ("line", [(80 + i * 20, 930 + 12 * math.sin(i * 0.6)) for i in range(45)], BLUE, 9),
            rect(700, 950, 900, 1010, INK, 8), T(670, 1030, "clogged!", 66, RED, "marker"),
            T(80, 1140, "the lot was flooding fast", 62, INK)]
    return out
def hd_drain():
    out = heading("The fix")
    out += [ellipse(240, 860, 70, 70, INK, 9), ("line", [(240, 930), (240, 1060)], INK, 9), ("line", [(240, 960), (360, 1040)], INK, 9),
            rect(380, 1040, 560, 1090, INK, 8), *arrow(470, 980, 470, 1060, BLUE, 8),
            T(620, 820, "cleared in", 66, INK), T(620, 900, "SECONDS", 90, GREEN, "marker"), check(640, 1060, 1.0)]
    return out
def hd_hospital():
    out = heading("Then...")
    out += [rect(140, 780, 480, 1100, INK, 9), ("line", [(310, 820), (310, 940)], RED, 14), ("line", [(250, 880), (370, 880)], RED, 14),
            *arrow(560, 940, 760, 940, BLUE, 10), T(560, 800, "rushed to", 70, INK), T(560, 1000, "his wife", 80, BLUE, "marker")]
    return out
def hd_baby():
    out = heading("Welcome, baby girl!")
    out += [heart(300, 920, 1.3, RED), T(560, 790, "7.6 lbs", 110, RED, "marker"), T(560, 940, "daughter", 76, INK), T(560, 1010, "number 3", 76, BLUE, "marker"),
            T(80, 1160, "healthy and happy", 66, GREEN)]
    return out
def hd_outro():
    return [T(80, 580, "Tag a dad", 140, INK, "marker"), T(80, 740, "like this!", 140, BLUE, "marker"), heart(760, 1080, 0.9, RED)]

def capsule(cx, cy, s=1.0):
    return [ellipse(cx, cy, 200 * s, 70 * s, INK, 9), ("line", [(cx, cy - 70 * s), (cx, cy + 70 * s)], INK, 8),
            ("line", [(cx - 160 * s, cy - 20 * s), (cx - 40 * s, cy - 40 * s)], ORANGE, 8)]
def pc_title():
    return [T(70, 560, "A pill that", 120, INK, "marker"), T(70, 710, "brings HOPE", 140, GREEN, "marker"), *capsule(540, 1050, 1.3)]
def pc_hard():
    out = heading("The enemy")
    out += [T(80, 760, "pancreatic", 100, RED, "marker"), T(80, 880, "cancer", 120, RED, "marker"),
            T(80, 1060, "hard to catch early", 64, INK), T(80, 1140, "hard to treat", 64, INK)]
    return out
def pc_trial():
    out = heading("The trial")
    for i in range(10):
        for j in range(3):
            out += [ellipse(130 + i * 72, 800 + j * 90, 22, 22, BLUE, 7)]
    out += [T(80, 1080, "61 patients", 90, BLUE, "marker"), T(560, 1100, "pill + chemo", 64, INK)]
    return out
def pc_ninety():
    out = heading("Tumors stopped growing")
    for i in range(10):
        out += [ellipse(130 + i * 82, 860, 30, 30, GREEN if i < 9 else (150, 150, 160), 8)]
    out += [T(80, 960, "9 out of 10", 140, GREEN, "marker")]
    return out
def pc_shrink():
    out = heading("Even better")
    out += [ellipse(240, 920, 130, 130, RED, 9), *arrow(400, 920, 560, 920, INK, 9), ellipse(680, 920, 50, 50, RED, 9),
            T(80, 1100, "~6 in 10 shrank", 76, GREEN, "marker")]
    return out
def pc_next():
    out = heading("What's next")
    out += [T(80, 780, "early results", 80, ORANGE, "marker"), *arrow(120, 900, 120, 1000, INK, 8),
            T(80, 1030, "BIG trial next", 96, BLUE, "marker")]
    return out
def pc_outro():
    return [T(80, 580, "Share some", 130, INK, "marker"), T(80, 730, "good news", 140, GREEN, "marker"), heart(760, 1080, 0.9, RED)]

def shield(cx, cy, s=1.0, c=GREEN):
    return [("line", [(cx, cy - 150 * s), (cx + 140 * s, cy - 100 * s), (cx + 120 * s, cy + 60 * s), (cx, cy + 160 * s), (cx - 120 * s, cy + 60 * s), (cx - 140 * s, cy - 100 * s), (cx, cy - 150 * s)], c, 10),
            check(cx - 60 * s, cy, 1.1 * s, c)]
def ms_title():
    return [T(70, 560, "Measles deaths:", 110, INK, "marker"), T(70, 700, "RECORD LOW", 150, GREEN, "marker"), *shield(800, 1060, 1.0)]
def ms_number():
    out = heading("2025, worldwide")
    out += [T(80, 780, "~72,000", 170, RED, "marker"), T(80, 1010, "deaths, says the WHO", 66, INK)]
    return out
def ms_drop():
    out = heading("Since 2000")
    out += [("line", [(120, 1100), (120, 760)], INK, 7), ("line", [(120, 1100), (900, 1100)], INK, 7),
            ("line", [(140, 790), (400, 900), (650, 1030), (880, 1070)], GREEN, 10), *arrow(820, 1000, 880, 1070, GREEN, 9),
            T(500, 760, "-91%", 130, GREEN, "marker")]
    return out
def ms_saved():
    out = heading("Lives saved")
    out += [T(80, 760, "60 MILLION+", 130, GREEN, "marker"), *shield(300, 1060, 0.7), T(500, 1040, "by vaccines", 76, BLUE, "marker")]
    return out
def ms_catch():
    out = heading("The catch")
    out += [T(80, 770, "vaccine gaps", 90, ORANGE, "marker"), T(80, 900, "U.S. lost its", 70, INK), T(80, 980, "measles-free status", 70, RED, "marker")]
    return out
def ms_vax():
    out = heading("The fix")
    out += [T(80, 770, "2 doses =", 100, INK, "marker"), T(80, 900, "~97%", 170, GREEN, "marker"), T(80, 1120, "protection", 70, BLUE)]
    return out
def ms_outro():
    return [T(80, 580, "Did you", 140, INK, "marker"), T(80, 730, "know that?", 140, GREEN, "marker"), *bubble("comment!", BLUE, 1070)]

for _n in ["wc_title", "wc_where", "wc_size", "wc_why", "wc_animals", "wc_cost", "wc_outro",
           "hd_title", "hd_storm", "hd_flood", "hd_drain", "hd_hospital", "hd_baby", "hd_outro",
           "pc_title", "pc_hard", "pc_trial", "pc_ninety", "pc_shrink", "pc_next", "pc_outro",
           "ms_title", "ms_number", "ms_drop", "ms_saved", "ms_catch", "ms_vax", "ms_outro"]:
    SCENES[_n] = globals()[_n]

# ---- Brain rot slang ----
def sl_title():
    return [T(70, 560, "Brain rot", 150, INK, "marker"), T(70, 740, "DICTIONARY", 140, RED, "marker"),
            rect(620, 960, 960, 1220, BLUE, 9), ("line", [(790, 960), (790, 1220)], BLUE, 7),
            T(80, 1000, "for parents", 76, BLUE), T(80, 1080, "(and confused", 60, INK), T(80, 1150, "adults)", 60, INK)]
def sl_67():
    out = heading("\"6 7\"")
    out += [T(80, 740, "6", 260, RED, "marker"), T(330, 740, "7", 260, BLUE, "marker"),
            *[("line", [(620 + k * 50, 820 + (k % 2) * 60), (650 + k * 50, 880 - (k % 2) * 60)], ORANGE, 9) for k in range(5)],
            T(80, 1100, "means... nothing. really.", 62, INK)]
    return out
def sl_67b():
    out = heading("Where it came from")
    out += [T(80, 760, "a 2025 rap song", 76, INK), T(80, 860, "+ a 6'7\" NBA player", 76, BLUE, "marker"),
            T(80, 1000, "word of the year", 76, GREEN, "marker"), T(80, 1080, "(Dictionary.com)", 56, INK)]
    return out
def sl_aura():
    out = heading("\"Aura\"")
    out += [ellipse(300, 920, 120, 120, ORANGE, 9), ellipse(300, 920, 170, 170, ORANGE, 6), ellipse(300, 920, 220, 220, ORANGE, 4),
            T(600, 800, "your cool", 66, INK), T(600, 870, "points", 66, INK),
            T(560, 990, "-1000", 110, RED, "marker"), T(600, 1130, "if you trip", 56, INK)]
    return out
def sl_rizz():
    out = heading("\"Rizz\"")
    out += [heart(300, 920, 1.2, RED), T(560, 800, "= charm", 100, RED, "marker"),
            T(560, 960, "Oxford word", 64, INK), T(560, 1030, "of 2023", 70, BLUE, "marker")]
    return out
def sl_fanum():
    out = heading("\"Fanum tax\"")
    out += [rect(140, 820, 460, 1040, ORANGE, 9), ("line", [(400, 820), (440, 860), (420, 900), (460, 940)], INK, 8),
            T(560, 800, "when a friend", 64, INK), T(560, 870, "steals a bite", 72, RED, "marker"), T(560, 960, "of your food", 64, INK)]
    return out
def sl_outro():
    return [T(80, 580, "Which word", 130, INK, "marker"), T(80, 730, "do you HATE?", 120, RED, "marker"), *bubble("comment!", BLUE, 1070)]
for _n in ["sl_title", "sl_67", "sl_67b", "sl_aura", "sl_rizz", "sl_fanum", "sl_outro"]:
    SCENES[_n] = globals()[_n]

# ---- NBA Cup: Celtics (Dec 2026) ----
def trophy(cx, cy, s=1.0, c=ORANGE):
    return [("line", [(cx - 110 * s, cy - 120 * s), (cx + 110 * s, cy - 120 * s), (cx + 90 * s, cy + 10 * s), (cx + 30 * s, cy + 60 * s),
                      (cx - 30 * s, cy + 60 * s), (cx - 90 * s, cy + 10 * s), (cx - 110 * s, cy - 120 * s)], c, 10),
            ("line", [(cx - 110 * s, cy - 90 * s), (cx - 170 * s, cy - 80 * s), (cx - 150 * s, cy - 10 * s), (cx - 95 * s, cy)], c, 8),
            ("line", [(cx + 110 * s, cy - 90 * s), (cx + 170 * s, cy - 80 * s), (cx + 150 * s, cy - 10 * s), (cx + 95 * s, cy)], c, 8),
            ("line", [(cx, cy + 60 * s), (cx, cy + 130 * s)], c, 10),
            ("line", [(cx - 80 * s, cy + 130 * s), (cx + 80 * s, cy + 130 * s), (cx + 80 * s, cy + 170 * s), (cx - 80 * s, cy + 170 * s), (cx - 80 * s, cy + 130 * s)], c, 9)]
def statcircle(cx, cy, num, lab, c):
    return [ellipse(cx, cy, 120, 120, c, 9), T(cx - 34 * len(num), cy - 70, num, 110, c, "marker"), T(cx - 20 * len(lab), cy + 140, lab, 56, INK)]
def nb_title():
    return [T(70, 560, "NBA CUP", 140, INK, "marker"), T(80, 730, "CHAMPS:", 90, INK, "marker"), T(80, 850, "CELTICS", 120, GREEN, "marker"),
            *trophy(800, 960, 1.15, ORANGE)]
def nb_score():
    out = heading("FINAL")
    out += [rect(90, 740, 990, 1120, INK, 9), ("line", [(540, 760), (540, 1100)], INK, 6),
            T(150, 780, "BOS", 90, GREEN, "marker"), T(150, 900, "94", 170, GREEN, "marker"),
            T(610, 780, "SAS", 90, INK, "marker"), T(610, 900, "84", 170, INK, "marker"),
            T(90, 1160, "Indianapolis", 60, INK)]
    return out
def nb_mvp():
    out = heading("MVP: Tatum")
    out += statcircle(220, 900, "14", "PTS", GREEN) + statcircle(540, 900, "18", "REB", BLUE) + statcircle(860, 900, "7", "AST", ORANGE)
    return out
def nb_george():
    out = heading("Paul George")
    h = [40, 60, 50, 230]
    for k in range(4):
        x = 150 + k * 200; c = RED if k == 3 else INK
        out.append(rect(x, 1150 - h[k] * 1.6, x + 120, 1150, c, 9))
        out.append(T(x + 14, 1170, f"Q{k + 1}", 56, c))
    out += [T(150, 690, "15 of his 22", 84, RED, "marker"), *arrow(700, 760, 820, 840, RED, 9)]
    return out
def stick(cx, top, h, c=INK, w=9):
    hr = h * 0.09
    return [ellipse(cx, top + hr, hr, hr, c, w), ("line", [(cx, top + 2 * hr), (cx, top + h * 0.62)], c, w),
            ("line", [(cx - h * 0.18, top + h * 0.3), (cx, top + h * 0.22), (cx + h * 0.18, top + h * 0.3)], c, w),
            ("line", [(cx - h * 0.14, top + h), (cx, top + h * 0.62), (cx + h * 0.14, top + h)], c, w)]
def nb_wemby():
    out = heading("Wemby")
    out += stick(250, 700, 520, INK) + [T(470, 760, "30 PTS", 120, BLUE, "marker"), T(470, 920, "14 REB", 120, BLUE, "marker"),
                                         T(470, 1100, "still lost...", 64, INK)]
    return out
def bigx(cx, cy, r, c=RED, w=12):
    return [("line", [(cx - r, cy - r), (cx + r, cy + r)], c, w), ("line", [(cx + r, cy - r), (cx - r, cy + r)], c, w)]
def nb_two():
    out = heading("Cup finals")
    out += [T(110, 760, "2025", 110, INK, "marker"), *bigx(260, 1000, 90), T(610, 760, "2026", 110, INK, "marker"), *bigx(760, 1000, 90),
            T(110, 1140, "two years in a row", 70, RED, "marker")]
    return out
def nb_outro():
    return [T(80, 580, "Wemby's year", 120, INK, "marker"), T(80, 720, "next year?", 120, BLUE, "marker"), *bubble("comment!", GREEN, 1070)]

# ---- Shutdown / daylight saving time ----
def clockface(cx, cy, r, hh, mm, c=INK):
    out = [ellipse(cx, cy, r, r, c, 9)]
    for k in range(12):
        a = k * math.pi / 6
        out.append(("line", [(cx + 0.82 * r * math.sin(a), cy - 0.82 * r * math.cos(a)), (cx + 0.92 * r * math.sin(a), cy - 0.92 * r * math.cos(a))], c, 6))
    ah = (hh % 12 + mm / 60) * math.pi / 6; am = mm * math.pi / 30
    out += [("line", [(cx, cy), (cx + 0.5 * r * math.sin(ah), cy - 0.5 * r * math.cos(ah))], c, 10),
            ("line", [(cx, cy), (cx + 0.78 * r * math.sin(am), cy - 0.78 * r * math.cos(am))], RED, 7)]
    return out
def dst_title():
    return [T(70, 560, "Shutdown", 130, INK, "marker"), T(70, 700, "dodged...", 110, RED, "marker"),
            *capitol(300, 960, 0.95, INK), *clockface(800, 990, 150, 2, 0, BLUE), T(660, 1170, "because of clocks?", 50, BLUE)]
def dst_midnight():
    out = heading("The deadline")
    out += clockface(300, 930, 190, 11, 59, RED) + [T(560, 800, "FRIDAY", 100, INK, "marker"), T(560, 930, "11:59 PM", 100, RED, "marker")]
    return out
def votebars(yes, no, lab):
    m = max(yes, no)
    return [T(80, 740, lab, 80, INK, "marker"),
            rect(80, 870, 80 + int(820 * yes / m), 960, GREEN, 10), T(100, 980, f"YES {yes}", 70, GREEN, "marker"),
            rect(80, 1080, 80 + int(820 * no / m), 1170, RED, 10), T(100 + int(820 * no / m) + 30, 1090, f"NO {no}", 70, RED, "marker")]
def dst_house():
    return heading("Step 1: House") + votebars(344, 74, "stopgap bill")
def dst_hold():
    out = heading("The holdup")
    pts = [(260 + 150 * math.cos(math.pi / 8 + k * math.pi / 4), 950 + 150 * math.sin(math.pi / 8 + k * math.pi / 4)) for k in range(9)]
    out += [("line", pts, RED, 12), T(170, 910, "HOLD", 80, RED, "marker"),
            T(470, 760, "Sen. Rick Scott", 60, INK), T(470, 850, "wanted a vote on", 56, INK),
            T(470, 950, "permanent", 72, BLUE, "marker"), T(470, 1050, "daylight", 72, BLUE, "marker"), T(470, 1140, "saving time", 72, BLUE, "marker")]
    return out
def dst_drop():
    out = heading("Hold lifted")
    out += [ellipse(280, 880, 170, 90, INK, 8), T(170, 850, "Trump", 60, INK), ellipse(720, 880, 170, 90, INK, 8), T(620, 850, "Thune", 60, INK),
            *arrow(450, 880, 550, 880, ORANGE, 8), check(420, 1100, 1.6, GREEN, 14), T(620, 1060, "deal", 90, GREEN, "marker")]
    return out
def dst_senate():
    return heading("Step 2: Senate") + votebars(82, 14, "hours to spare")
def dst_march():
    out = heading("Funded until...")
    out += [rect(140, 760, 520, 1160, INK, 9), rect(140, 760, 520, 860, RED, 9), T(220, 775, "MARCH", 70, RED, "marker"),
            T(230, 930, "19", 190, INK, "marker"), T(580, 820, "then the", 64, INK), T(580, 910, "fight starts", 72, RED, "marker"), T(580, 1010, "again", 72, RED, "marker")]
    return out
def dst_outro():
    return [T(80, 580, "Stop changing", 110, INK, "marker"), T(80, 720, "the clocks?", 120, BLUE, "marker"), *bubble("comment!", RED, 1070)]

# ---- THC ban ----
def can(cx, cy, s=1.0, c=BLUE):
    return [rect(cx - 70 * s, cy - 130 * s, cx + 70 * s, cy + 130 * s, c, 9), ellipse(cx, cy - 130 * s, 70 * s, 18 * s, c, 7),
            T(cx - 52 * s, cy - 30 * s, "THC", int(48 * s), c, "marker")]
def gummy(cx, cy, s=1.0, c=ORANGE):
    return [ellipse(cx, cy - 70 * s, 50 * s, 45 * s, c, 8), ellipse(cx - 40 * s, cy - 115 * s, 16 * s, 16 * s, c, 7), ellipse(cx + 40 * s, cy - 115 * s, 16 * s, 16 * s, c, 7),
            ellipse(cx, cy + 35 * s, 70 * s, 80 * s, c, 8), ellipse(cx - 70 * s, cy + 0 * s, 22 * s, 30 * s, c, 7), ellipse(cx + 70 * s, cy + 0 * s, 22 * s, 30 * s, c, 7)]
def thc_title():
    return [T(70, 560, "THC drinks", 110, INK, "marker"), T(70, 690, "+ gummies:", 110, INK, "marker"),
            *can(250, 1000, 1.1, BLUE), *gummy(560, 1000, 1.0, ORANGE), rect(690, 890, 1030, 1040, RED, 12), T(712, 925, "BANNED", 64, RED, "marker")]
def thc_limit():
    out = heading("The new limit")
    out += [T(90, 760, "0.4", 260, RED, "marker"), T(560, 800, "mg THC", 90, INK, "marker"), T(560, 920, "per container", 66, INK),
            T(90, 1120, "(the whole can or bag)", 56, INK)]
    return out
def thc_tiny():
    out = heading("Most don't qualify")
    out += can(220, 960, 1.0, BLUE) + bigx(220, 960, 120) + gummy(540, 960, 0.9, ORANGE) + bigx(540, 960, 120) + can(860, 960, 1.0, GREEN) + bigx(860, 960, 120)
    return out
def thc_sale():
    out = heading("Last day sales")
    out += [("line", [(90, 1150), (90, 860), (300, 760), (510, 860), (510, 1150)], INK, 9), rect(240, 1000, 360, 1150, INK, 8),
            T(130, 880, "STORE", 60, INK, "marker"), *clockface(780, 950, 170, 12, 0, RED), T(600, 1150, "open till midnight", 46, RED)]
    return out
def pie(cx, cy, r, frac, c=RED, w=9):
    out = [ellipse(cx, cy, r, r, INK, w)]
    n = 40; pts = [(cx, cy)] + [(cx + r * math.cos(-math.pi / 2 + 2 * math.pi * frac * i / n), cy + r * math.sin(-math.pi / 2 + 2 * math.pi * frac * i / n)) for i in range(n + 1)] + [(cx, cy)]
    out.append(("line", pts, c, w + 2))
    for k in range(1, 8):
        rr = r * k / 8
        out.append(("line", [(cx + rr * math.cos(-math.pi / 2 + 2 * math.pi * frac * i / n), cy + rr * math.sin(-math.pi / 2 + 2 * math.pi * frac * i / n)) for i in range(n + 1)], c, 5))
    return out
def thc_90():
    out = heading("One drink maker:")
    out += pie(300, 950, 200, 0.9, RED) + [T(580, 820, "90%", 170, RED, "marker"), T(580, 1010, "of the business", 60, INK), T(580, 1080, "gone", 80, RED, "marker")]
    return out
def thc_cbd():
    out = heading("CBD too?")
    out += [rect(200, 820, 400, 1160, GREEN, 9), rect(250, 740, 350, 820, GREEN, 9), T(225, 940, "CBD", 70, GREEN, "marker"),
            T(520, 820, "some CBD", 80, INK, "marker"), T(520, 920, "products hit", 80, INK, "marker"), T(520, 1020, "too", 80, RED, "marker")]
    return out
def thc_congress():
    out = heading("A fix?")
    out += capitol(330, 940, 0.95, INK) + [T(660, 800, "not yet", 90, RED, "marker"), T(660, 920, "passed", 90, RED, "marker"), T(700, 1040, "?", 160, BLUE, "marker")]
    return out
def thc_outro():
    return [T(80, 580, "Good idea", 120, INK, "marker"), T(80, 720, "or not?", 130, GREEN, "marker"), *bubble("comment!", BLUE, 1070)]

for _n in ["nb_title", "nb_score", "nb_mvp", "nb_george", "nb_wemby", "nb_two", "nb_outro",
           "dst_title", "dst_midnight", "dst_house", "dst_hold", "dst_drop", "dst_senate", "dst_march", "dst_outro",
           "thc_title", "thc_limit", "thc_tiny", "thc_sale", "thc_90", "thc_cbd", "thc_congress", "thc_outro"]:
    SCENES[_n] = globals()[_n]
