"""Illustrative pop-up panels (generic prediction-market visuals, no real branding)."""
import math
from PIL import ImageDraw, ImageFont

F = "/usr/share/fonts/opentype/inter/"
def font(n, s): return ImageFont.truetype(F + n, s)
TITLE = font("InterDisplay-Bold.otf", 44)
BIG = font("InterDisplay-Bold.otf", 64)
MED = font("Inter-SemiBold.otf", 36)
SM = font("Inter-Medium.otf", 28)
TAG = font("Inter-Bold.otf", 22)

FG = (244, 247, 240)
DIM = (150, 160, 170)
CARD = (22, 28, 36)
EDGE = (70, 82, 96)
YES = (64, 200, 120)
NO = (236, 92, 92)
GOLD = (255, 206, 84)

X0, Y0, X1, Y1 = 60, 760, 1020, 1200

def _c(col, a): return col + (int(255 * a),)

def _card(d, a, dy, title=None):
    d.rounded_rectangle((X0, Y0 + dy, X1, Y1 + dy), radius=36, fill=_c(CARD, a * 0.96), outline=_c(EDGE, a), width=3)
    d.rounded_rectangle((X1 - 150, Y0 + 22 + dy, X1 - 24, Y0 + 58 + dy), radius=18, fill=_c((50, 60, 72), a))
    d.text((X1 - 87 - TAG.getlength("EXAMPLE") / 2, Y0 + 28 + dy), "EXAMPLE", font=TAG, fill=_c(DIM, a))
    if title:
        d.text((X0 + 40, Y0 + 34 + dy), title, font=TITLE, fill=_c(FG, a))

def _button(d, a, box, label, price, col, hi=False):
    x0, y0, x1, y1 = box
    d.rounded_rectangle(box, radius=26, fill=_c(tuple(int(c * 0.28) for c in col), a), outline=_c(col, a), width=5 if hi else 3)
    d.text((x0 + 30, y0 + (y1 - y0) / 2 - 24), label, font=MED, fill=_c(col, a))
    d.text((x1 - 30 - BIG.getlength(price), y0 + (y1 - y0) / 2 - 38), price, font=BIG, fill=_c(FG, a))

def market(d, a, t, dy, highlight=False):
    _card(d, a, dy, "Will it rain in NYC tomorrow?")
    d.text((X0 + 40, Y0 + 100 + dy), "Pays $1 per share if correct", font=SM, fill=_c(DIM, a))
    pulse = highlight and (math.sin(t * 6) > 0)
    _button(d, a, (X0 + 40, Y0 + 170 + dy, X0 + 450, Y0 + 300 + dy), "YES", "62¢", YES, pulse)
    _button(d, a, (X0 + 510, Y0 + 170 + dy, X1 - 40, Y0 + 300 + dy), "NO", "39¢", NO, pulse)
    if highlight:
        # 1¢–99¢ scale
        y = Y0 + 360 + dy
        d.rounded_rectangle((X0 + 40, y, X1 - 40, y + 14), radius=7, fill=_c((60, 70, 82), a))
        p = 0.62
        xm = X0 + 40 + (X1 - X0 - 80) * p
        d.rounded_rectangle((X0 + 40, y, xm, y + 14), radius=7, fill=_c(YES, a))
        d.ellipse((xm - 16, y - 9, xm + 16, y + 23), fill=_c(FG, a))
        d.text((X0 + 40, y + 24), "1¢", font=SM, fill=_c(DIM, a))
        d.text((X1 - 40 - SM.getlength("99¢"), y + 24), "99¢", font=SM, fill=_c(DIM, a))
    else:
        d.text((X0 + 40, Y0 + 340 + dy), "Buy YES if you think it will rain. Buy NO if you think it won't.", font=SM, fill=_c(DIM, a))

def payout(d, a, t, dy):
    _card(d, a, dy, "You buy 1 YES share at 40¢")
    k = min(1.0, max(0.0, (t - 0.6) / 0.5))
    for i, (lab, val, sub, col) in enumerate([("If YES wins", "$1.00", "profit +60¢", YES), ("If NO wins", "$0.00", "loss −40¢", NO)]):
        x0 = X0 + 40 + i * 470
        aa = a * (k if i else min(1.0, k * 1.5))
        d.rounded_rectangle((x0, Y0 + 120 + dy, x0 + 430, Y0 + 400 + dy), radius=28, fill=_c(tuple(int(c * 0.22) for c in col), aa), outline=_c(col, aa), width=4)
        d.text((x0 + 30, Y0 + 145 + dy), lab, font=MED, fill=_c(col, aa))
        d.text((x0 + 30, Y0 + 205 + dy), val, font=BIG, fill=_c(FG, aa))
        d.text((x0 + 30, Y0 + 310 + dy), sub, font=MED, fill=_c(col, aa))

def chart(d, a, t, dy, mode="odds"):
    title = "YES price over time" if mode == "odds" else "Selling before it ends"
    _card(d, a, dy, title)
    gx0, gy0, gx1, gy1 = X0 + 60, Y0 + 120 + dy, X1 - 220, Y1 - 50 + dy
    for k in range(5):
        y = gy0 + (gy1 - gy0) * k / 4
        d.line([(gx0, y), (gx1, y)], fill=_c((48, 58, 70), a), width=2)
    d.text((gx0 - 50, gy0 - 14), "99¢", font=TAG, fill=_c(DIM, a))
    d.text((gx0 - 40, gy1 - 14), "1¢", font=TAG, fill=_c(DIM, a))
    pts_v = [0.40, 0.42, 0.38, 0.45, 0.50, 0.48, 0.55, 0.58, 0.62, 0.60, 0.66, 0.70]
    if mode == "sell":
        pts_v = [0.40, 0.43, 0.41, 0.47, 0.52, 0.50, 0.57, 0.61, 0.60, 0.65]
    n = len(pts_v)
    prog = min(1.0, max(0.05, t / 1.6))
    m = max(2, int(n * prog))
    pts = [(gx0 + (gx1 - gx0) * i / (n - 1), gy1 - (gy1 - gy0) * v) for i, v in enumerate(pts_v[:m])]
    d.line(pts, fill=_c(YES, a), width=7, joint="curve")
    lx, ly = pts[-1]
    d.ellipse((lx - 12, ly - 12, lx + 12, ly + 12), fill=_c(FG, a))
    if mode == "odds":
        d.text((X1 - 190, Y0 + 150 + dy), f"{int(round(pts_v[m - 1] * 100))}¢", font=BIG, fill=_c(FG, a))
        d.text((X1 - 190, Y0 + 230 + dy), "≈ " + f"{int(round(pts_v[m - 1] * 100))}%", font=MED, fill=_c(YES, a))
        d.text((X1 - 190, Y0 + 275 + dy), "chance", font=MED, fill=_c(YES, a))
    else:
        bx, by = pts[0]
        d.ellipse((bx - 14, by - 14, bx + 14, by + 14), fill=_c(GOLD, a))
        d.text((bx + 18, by + 8), "bought 40¢", font=SM, fill=_c(GOLD, a))
        if prog >= 1.0:
            d.text((X1 - 200, Y0 + 150 + dy), "sell 65¢", font=MED, fill=_c(FG, a))
            d.text((X1 - 200, Y0 + 200 + dy), "+25¢", font=BIG, fill=_c(YES, a))
            d.text((X1 - 200, Y0 + 280 + dy), "locked in", font=SM, fill=_c(DIM, a))

def traders(d, a, t, dy):
    _card(d, a, dy, "Who's on the other side?")
    k = min(1.0, max(0.0, t / 0.8))
    for i, (who, side, price, col) in enumerate([("You", "YES", "70¢", YES), ("Another trader", "NO", "30¢", NO)]):
        x0 = X0 + 40 + i * 560
        d.rounded_rectangle((x0, Y0 + 130 + dy, x0 + 320, Y0 + 300 + dy), radius=26, fill=_c(tuple(int(c * 0.22) for c in col), a), outline=_c(col, a), width=4)
        d.text((x0 + 24, Y0 + 145 + dy), who, font=MED, fill=_c(FG, a))
        d.text((x0 + 24, Y0 + 200 + dy), f"{side} {price}", font=BIG, fill=_c(col, a))
    cx_ = (X0 + X1) / 2
    d.ellipse((cx_ - 80, Y0 + 150 + dy, cx_ + 80, Y0 + 290 + dy), fill=_c((60, 52, 20), a * k), outline=_c(GOLD, a * k), width=4)
    d.text((cx_ - BIG.getlength("$1") / 2, Y0 + 178 + dy), "$1", font=BIG, fill=_c(GOLD, a * k))
    d.text((X0 + 40, Y0 + 330 + dy), "Winner takes the $1. The exchange earns a small fee — no house.", font=SM, fill=_c(DIM, a))

def split(d, a, t, dy):
    _card(d, a, dy, "$200 purchase → pay in 4")
    labels = ["today", "2 wks", "4 wks", "6 wks"]
    for i in range(4):
        x = X0 + 110 + i * 240
        k = min(1.0, max(0.0, (t - 0.3 - i * 0.45) / 0.3))
        col = (64, 200, 120)
        if i < 3:
            d.line([(x + 70, Y0 + 250 + dy), (x + 170, Y0 + 250 + dy)], fill=_c((70, 82, 96), a), width=6)
        d.ellipse((x - 70, Y0 + 180 + dy, x + 70, Y0 + 320 + dy), fill=_c(tuple(int(c * 0.25) for c in col), a),
                  outline=_c(col, a * (0.35 + 0.65 * k)), width=5)
        d.text((x - MED.getlength("$50") / 2, Y0 + 228 + dy), "$50", font=MED, fill=_c(FG, a * (0.35 + 0.65 * k)))
        d.text((x - SM.getlength(labels[i]) / 2, Y0 + 340 + dy), labels[i], font=SM, fill=_c(DIM, a))

def stack(d, a, t, dy):
    _card(d, a, dy, "This week's BNPL bills")
    rows = [("Sneakers", "$25", "Fri"), ("Headphones", "$40", "Mon"), ("Groceries", "$30", "Wed")]
    for i, (item, amt, due) in enumerate(rows):
        k = min(1.0, max(0.0, (t - 0.2 - i * 0.5) / 0.3))
        y = Y0 + 110 + i * 78 + dy
        d.rounded_rectangle((X0 + 40, y, X1 - 300, y + 64), radius=18, fill=_c((34, 42, 52), a * k), outline=_c(EDGE, a * k), width=2)
        d.text((X0 + 66, y + 12), item, font=MED, fill=_c(FG, a * k))
        d.text((X1 - 330 - MED.getlength(amt), y + 12), amt, font=MED, fill=_c(GOLD, a * k))
        d.text((X0 + 330, y + 18), "due " + due, font=SM, fill=_c(DIM, a * k))
    k = min(1.0, max(0.0, (t - 1.8) / 0.4))
    d.text((X1 - 260, Y0 + 130 + dy), "total", font=MED, fill=_c(DIM, a * k))
    d.text((X1 - 260, Y0 + 180 + dy), "$95", font=BIG, fill=_c(NO, a * k))
    d.text((X1 - 260, Y0 + 260 + dy), "in 1 week", font=SM, fill=_c(DIM, a * k))

def draw(ui, kind, a, t, dy):
    if a <= 0.01: return
    d = ImageDraw.Draw(ui)
    if kind == "market": market(d, a, t, dy)
    elif kind == "market_price": market(d, a, t, dy, highlight=True)
    elif kind == "payout": payout(d, a, t, dy)
    elif kind == "odds": chart(d, a, t, dy, "odds")
    elif kind == "sell": chart(d, a, t, dy, "sell")
    elif kind == "traders": traders(d, a, t, dy)
    elif kind == "split": split(d, a, t, dy)
    elif kind == "stack": stack(d, a, t, dy)
