# -*- coding: utf-8 -*-
"""
Generate 5 high-resolution Chinese-annotated candlestick & data charts
for the Qullamaggie (Kristjan Kullamagi) trading system study guide.
Uses Pillow with 2x supersampling for crisp rendering.
US stock convention: Green = Up (#22C55E), Red = Down (#EF4444).
"""

import os
import math
from PIL import Image, ImageDraw, ImageFont

# Output directories
ARTIFACT_DIR = r"C:\Users\Administrator\.gemini\antigravity\brain\08b4c146-a737-4c43-b5fa-2607831e9cb8"
LOCAL_IMG_DIR = r"D:\程序\交易\瑞典交易手册\images"

os.makedirs(ARTIFACT_DIR, exist_ok=True)
os.makedirs(LOCAL_IMG_DIR, exist_ok=True)

# Fonts
FONT_REG_PATH = r"C:\Windows\Fonts\msyh.ttc"
FONT_BOLD_PATH = r"C:\Windows\Fonts\msyhbd.ttc"
if not os.path.exists(FONT_BOLD_PATH):
    FONT_BOLD_PATH = FONT_REG_PATH

# Palette
BG = "#0F172A"
PANEL = "#162033"
PANEL_ALT = "#111A2E"
GRID = "#243247"
BORDER = "#334155"
TEXT = "#F1F5F9"
TEXT_MUTED = "#94A3B8"
TEXT_DIM = "#64748B"

UP = "#22C55E"       # Green up (US convention)
DOWN = "#EF4444"     # Red down (US convention)
MA10_COL = "#FACC15" # Yellow
MA20_COL = "#38BDF8" # Cyan
MA50_COL = "#C084FC" # Purple
ACCENT = "#F59E0B"   # Amber highlight
BLUE_HL = "#3B82F6"
TEAL_HL = "#14B8A6"
RED_BG = "#451A1E"
GREEN_BG = "#143326"
AMBER_BG = "#3D2B10"
BLUE_BG = "#172554"

# Supersampling factor
S = 2
W_FINAL, H_FINAL = 1480, 860
W, H = W_FINAL * S, H_FINAL * S


def fnt(size, bold=False):
    return ImageFont.truetype(FONT_BOLD_PATH if bold else FONT_REG_PATH, int(size * S))


def new_canvas():
    img = Image.new("RGBA", (W, H), BG)
    draw = ImageDraw.Draw(img, "RGBA")
    return img, draw


def save_both(img, filename):
    out = img.convert("RGB").resize((W_FINAL, H_FINAL), Image.Resampling.LANCZOS)
    p1 = os.path.join(ARTIFACT_DIR, filename)
    p2 = os.path.join(LOCAL_IMG_DIR, filename)
    out.save(p1, "PNG", optimize=True)
    out.save(p2, "PNG", optimize=True)
    print(f"Saved: {filename} -> ({os.path.getsize(p1)//1024} KB)")


def hex_rgba(h, a=255):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)


def draw_alpha_rect(img, box, fill_hex, alpha, outline_hex=None, outline_alpha=180, width=2):
    """Draw a genuinely translucent rectangle via alpha_composite onto RGBA img."""
    overlay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay, "RGBA")
    fill = hex_rgba(fill_hex, alpha)
    outline = hex_rgba(outline_hex, outline_alpha) if outline_hex else None
    od.rectangle(box, fill=fill, outline=outline, width=int(width * S))
    img.alpha_composite(overlay)


def calc_sma(closes, period):
    res = [None] * len(closes)
    for i in range(period - 1, len(closes)):
        res[i] = sum(closes[i - period + 1:i + 1]) / period
    return res


def calc_ema(closes, period):
    res = [None] * len(closes)
    if len(closes) < period:
        return res
    k = 2.0 / (period + 1)
    sma0 = sum(closes[:period]) / period
    res[period - 1] = sma0
    for i in range(period, len(closes)):
        res[i] = closes[i] * k + res[i - 1] * (1 - k)
    return res


def draw_header(draw, title, subtitle, badge="美股配色：绿涨红跌"):
    draw.rectangle([0, 0, W, 88 * S], fill=PANEL)
    draw.line([0, 88 * S, W, 88 * S], fill=BORDER, width=2 * S)
    # Accent left bar
    draw.rectangle([0, 0, 7 * S, 88 * S], fill=ACCENT)
    draw.text((30 * S, 16 * S), title, font=fnt(26, True), fill=TEXT)
    draw.text((30 * S, 54 * S), subtitle, font=fnt(14, False), fill=TEXT_MUTED)

    # Right badge
    bw, bh = 210 * S, 36 * S
    bx1, by1 = W - bw - 28 * S, 26 * S
    draw.rounded_rectangle([bx1, by1, bx1 + bw, by1 + bh], radius=8 * S, fill=hex_rgba("#1E293B"), outline=BORDER, width=1 * S)
    # Green and Red dots
    draw.ellipse([bx1 + 14 * S, by1 + 12 * S, bx1 + 26 * S, by1 + 24 * S], fill=UP)
    draw.ellipse([bx1 + 30 * S, by1 + 12 * S, bx1 + 42 * S, by1 + 24 * S], fill=DOWN)
    draw.text((bx1 + 50 * S, by1 + 8 * S), badge, font=fnt(13, True), fill=TEXT)


def draw_footer(draw, text):
    draw.text((30 * S, H - 28 * S), text, font=fnt(12, False), fill=TEXT_DIM)


def draw_legend_pills(draw, x, y, items):
    cx = x * S
    cy = y * S
    for label, col, kind in items:
        if kind == "line":
            draw.line([cx, cy + 10 * S, cx + 22 * S, cy + 10 * S], fill=col, width=3 * S)
            tw = draw.textlength(label, font=fnt(13, True))
            draw.text((cx + 28 * S, cy + 1 * S), label, font=fnt(13, True), fill=TEXT)
            cx += 28 * S + tw + 22 * S
        elif kind == "box":
            draw.rectangle([cx, cy + 3 * S, cx + 14 * S, cy + 17 * S], fill=col)
            tw = draw.textlength(label, font=fnt(13, False))
            draw.text((cx + 20 * S, cy + 1 * S), label, font=fnt(13, False), fill=TEXT_MUTED)
            cx += 20 * S + tw + 20 * S


def draw_callout(draw, box_xy, title, lines, border_col, bg_col="#131F35", target_xy=None, text_col=TEXT):
    """Draw a rounded callout box with optional arrow pointer to target_xy (in final coords)."""
    x1, y1, x2, y2 = [v * S for v in box_xy]
    if target_xy is not None:
        tx, ty = target_xy[0] * S, target_xy[1] * S
        # Pick nearest anchor point on box border
        ax = max(x1 + 14 * S, min(tx, x2 - 14 * S))
        if ty < y1:
            ay = y1
        elif ty > y2:
            ay = y2
        else:
            ax = x1 if tx < x1 else x2
            ay = max(y1 + 14 * S, min(ty, y2 - 14 * S))
        draw_arrow(draw, ax, ay, tx, ty, border_col, width=int(2.5 * S))
        # Small glowing ring at target
        draw.ellipse([tx - 6 * S, ty - 6 * S, tx + 6 * S, ty + 6 * S], outline=border_col, width=2 * S)

    draw.rounded_rectangle([x1, y1, x2, y2], radius=8 * S, fill=hex_rgba(bg_col, 240), outline=border_col, width=2 * S)
    draw.text((x1 + 12 * S, y1 + 10 * S), title, font=fnt(13.5, True), fill=border_col)
    cy = y1 + 35 * S
    for line in lines:
        draw.text((x1 + 12 * S, cy), line, font=fnt(12, False), fill=text_col)
        cy += 21 * S


def draw_arrow(draw, x1, y1, x2, y2, color, width=2.5):
    draw.line([x1, y1, x2, y2], fill=color, width=int(width))
    ang = math.atan2(y2 - y1, x2 - x1)
    head_len = 11 * S
    head_w = 5.5 * S
    p1 = (x2, y2)
    p2 = (x2 - head_len * math.cos(ang) + head_w * math.sin(ang),
          y2 - head_len * math.sin(ang) - head_w * math.cos(ang))
    p3 = (x2 - head_len * math.cos(ang) - head_w * math.sin(ang),
          y2 - head_len * math.sin(ang) + head_w * math.cos(ang))
    draw.polygon([p1, p2, p3], fill=color)


def draw_dashed_line(draw, x1, y1, x2, y2, color, width=2, dash=10, gap=6):
    dist = math.hypot(x2 - x1, y2 - y1)
    if dist == 0:
        return
    dx, dy = (x2 - x1) / dist, (y2 - y1) / dist
    d = 0
    while d < dist:
        e = min(d + dash * S, dist)
        draw.line([x1 + dx * d, y1 + dy * d, x1 + dx * e, y1 + dy * e], fill=color, width=int(width * S))
        d += (dash + gap) * S


def draw_candles(draw, data, x_of, y_of, vol_top, vol_bot, max_vol, candle_w):
    for i, (o, h, l, c, v) in enumerate(data):
        cx = x_of(i)
        col = UP if c >= o else DOWN
        # Wick
        draw.line([cx, y_of(h), cx, y_of(l)], fill=col, width=max(2, int(1.6 * S)))
        # Body
        yo, yc = y_of(o), y_of(c)
        top = min(yo, yc)
        bot = max(yo, yc)
        if bot - top < 2 * S:
            bot = top + 2 * S
        hw = candle_w * S / 2.0
        draw.rectangle([cx - hw, top, cx + hw, bot], fill=col, outline=col)
        # Volume bar
        vh = (v / max_vol) * (vol_bot - vol_top)
        vcol = hex_rgba(col, 175)
        draw.rectangle([cx - hw, vol_bot - vh, cx + hw, vol_bot], fill=vcol)


def draw_ma_line(draw, values, x_of, y_of, color, width=2.4):
    pts = []
    for i, val in enumerate(values):
        if val is not None:
            pts.append((x_of(i), y_of(val)))
        else:
            if len(pts) > 1:
                draw.line(pts, fill=color, width=int(width * S), joint="curve")
            pts = []
    if len(pts) > 1:
        draw.line(pts, fill=color, width=int(width * S), joint="curve")


def draw_price_grid(draw, chart_x1, chart_y1, chart_x2, chart_y2, pmin, pmax, step, fmt="${:.0f}"):
    def y_of(p):
        return (chart_y2 - (p - pmin) / (pmax - pmin) * (chart_y2 - chart_y1)) * S

    p = math.ceil(pmin / step) * step
    while p <= pmax:
        yy = y_of(p)
        draw.line([chart_x1 * S, yy, chart_x2 * S, yy], fill=GRID, width=1 * S)
        draw.text((chart_x2 * S + 8 * S, yy - 9 * S), fmt.format(p), font=fnt(11.5), fill=TEXT_DIM)
        p += step


def draw_panel_frame(draw, x1, y1, x2, y2, fill=PANEL):
    draw.rounded_rectangle([x1 * S, y1 * S, x2 * S, y2 * S], radius=10 * S, fill=fill, outline=BORDER, width=1 * S)


# =============================================================================
# CHART 1: Classic Breakout Setup (Daily K-line + Volume + Full Lifecycle)
# =============================================================================
def build_chart1():
    img, draw = new_canvas()
    draw_header(
        draw,
        "图 1｜经典动量突破（Breakout）全流程日线 K 线解剖",
        "三段式结构：第一波主升浪（+40%~80%） → 缩量收敛“冲浪”10/20日均线 → 突破上沿入场与追踪止盈"
    )

    # Panel geometry (final coords)
    px1, py1, px2, py2 = 34, 108, 1446, 816
    draw_panel_frame(draw, px1, py1, px2, py2)

    cx1, cx2 = 64, 1372
    cy1, cy2 = 154, 650
    vy1, vy2 = 678, 788

    # Synthetic realistic OHLCV (60 daily bars)
    # 0-11: flat base around $30-$33
    # 12-25: strong leg 1 from $33 -> $56 (+70%)
    # 26-40: orderly consolidation/flag tightening from $56 -> $48 -> $52.8 surfing 10/20 MA, higher lows
    # 41: Breakout day (gap slight/open 52.3, low 51.9, high 57.6, close 57.1) big volume
    # 42-45: strong impulse 3-5 day move to $69.5 (day 45 take partial profit 1/3-1/2, stop to BE)
    # 46-54: continues riding 10 MA up to $78
    # 55-59: pullback & first close below 10 MA on bar 58 -> exit remaining!
    raw = [
        # Base (0-11)
        (30.2, 31.0, 29.8, 30.6, 1.1),
        (30.6, 31.2, 30.1, 30.4, 0.9),
        (30.5, 31.5, 30.2, 31.3, 1.2),
        (31.2, 31.8, 30.6, 30.9, 1.0),
        (30.9, 31.7, 30.5, 31.5, 1.1),
        (31.5, 32.1, 31.0, 31.2, 0.9),
        (31.3, 32.0, 30.8, 31.8, 1.0),
        (31.8, 32.5, 31.3, 32.2, 1.3),
        (32.1, 32.7, 31.5, 31.9, 1.0),
        (31.9, 32.6, 31.4, 32.4, 1.1),
        (32.3, 33.1, 32.0, 32.8, 1.4),
        (32.8, 33.5, 32.4, 33.2, 1.5),
        # Leg 1 (+70%, bars 12-25)
        (33.4, 35.8, 33.2, 35.5, 3.8),
        (35.6, 38.2, 35.1, 37.8, 4.4),
        (37.9, 39.5, 36.8, 37.4, 3.1),
        (37.6, 40.6, 37.3, 40.2, 4.0),
        (40.3, 42.8, 39.8, 42.1, 4.2),
        (42.0, 43.2, 40.8, 41.3, 2.9),
        (41.5, 44.5, 41.2, 44.0, 4.5),
        (44.2, 47.0, 43.6, 46.5, 4.9),
        (46.6, 49.4, 45.8, 48.9, 5.2),
        (48.8, 50.6, 47.2, 48.0, 3.6),
        (48.2, 52.0, 48.0, 51.4, 4.8),
        (51.5, 54.4, 50.9, 53.8, 5.1),
        (53.9, 56.2, 53.1, 55.5, 5.5),
        (55.4, 56.4, 53.8, 54.2, 3.9),
        # Consolidation / Tightening Flag (26-40)
        (54.1, 54.8, 51.0, 51.6, 2.6),
        (51.8, 53.1, 49.8, 50.6, 2.3),
        (50.8, 52.4, 49.2, 51.9, 1.9),
        (52.0, 53.8, 51.2, 53.3, 2.1),
        (53.2, 54.2, 51.8, 52.3, 1.7),
        (52.2, 52.9, 50.6, 51.2, 1.5),
        (51.3, 52.6, 50.4, 52.1, 1.3),
        (52.0, 53.4, 51.2, 52.9, 1.4),
        (52.8, 53.5, 51.5, 51.9, 1.1),
        (51.9, 52.8, 51.0, 52.4, 1.0),
        (52.4, 53.2, 51.6, 52.8, 0.9),
        (52.7, 53.1, 51.8, 52.2, 0.8),
        (52.2, 52.9, 51.8, 52.6, 0.7),
        (52.6, 53.0, 52.0, 52.7, 0.7),
        (52.6, 53.1, 52.1, 52.8, 0.65),
        # Breakout day (41)
        (53.0, 57.8, 52.3, 57.2, 5.8),
        # Impulse move 3-5 days (42-45)
        (57.4, 60.5, 56.9, 59.8, 4.9),
        (59.9, 63.8, 59.2, 63.1, 4.6),
        (63.2, 66.2, 62.3, 65.4, 4.3),
        (65.5, 69.8, 64.9, 69.0, 5.0),
        # Continuation surfing 10MA (46-54)
        (68.8, 70.4, 66.9, 67.5, 2.7),
        (67.6, 69.2, 66.4, 68.5, 2.4),
        (68.6, 72.1, 68.1, 71.5, 3.6),
        (71.6, 74.5, 70.8, 73.9, 3.9),
        (73.8, 76.2, 72.6, 75.4, 3.7),
        (75.3, 76.6, 73.4, 74.0, 2.6),
        (74.1, 76.8, 73.5, 76.1, 2.9),
        (76.2, 78.6, 75.5, 77.9, 3.3),
        (77.7, 78.8, 75.4, 75.8, 3.1),
        # Pullback & first close below 10 MA (55-59)
        (75.6, 76.5, 73.8, 74.3, 2.8),
        (74.2, 75.0, 72.4, 73.2, 3.0),
        (73.1, 73.9, 71.5, 72.6, 2.9),
        (72.5, 72.9, 69.4, 69.9, 4.6), # closes clearly below 10MA!
        (69.8, 70.9, 67.8, 68.4, 3.8),
    ]
    closes = [r[3] for r in raw]
    sma10 = calc_sma(closes, 10)
    sma20 = calc_sma(closes, 20)
    sma50 = calc_sma(closes, 50)

    pmin, pmax = 26, 86
    max_vol = 6.6
    n = len(raw)
    step_x = (cx2 - cx1) / (n + 0.5)

    def x_of(i):
        return (cx1 + (i + 0.75) * step_x) * S

    def y_of(p):
        return (cy2 - (p - pmin) / (pmax - pmin) * (cy2 - cy1)) * S

    # Highlight consolidation zone (true alpha composite!)
    zx1 = (cx1 + 26.2 * step_x) * S
    zx2 = (cx1 + 41.0 * step_x) * S
    draw_alpha_rect(img, [zx1, y_of(57.2), zx2, y_of(48.3)], "#38BDF8", 30, "#38BDF8", 130, 1.8)
    draw = ImageDraw.Draw(img, "RGBA")

    # Price grid & separator
    draw_price_grid(draw, cx1, cy1, cx2, cy2, pmin, pmax, 10, "${:.0f}")
    draw.line([cx1 * S, 662 * S, cx2 * S, 662 * S], fill=BORDER, width=1 * S)
    draw.text((cx1 * S, 665 * S), "成交量（Volume）", font=fnt(12, True), fill=TEXT_DIM)

    # Legend inside top-left of panel
    draw_legend_pills(draw, 64, 120, [
        ("10日均线（SMA10）", MA10_COL, "line"),
        ("20日均线（SMA20）", MA20_COL, "line"),
        ("50日均线（SMA50）", MA50_COL, "line"),
        ("阳线上涨", UP, "box"),
        ("阴线下跌", DOWN, "box"),
    ])

    # Consolidation trendlines (upper resistance & higher lows support)
    draw_dashed_line(draw, x_of(26), y_of(54.8), x_of(41), y_of(53.0), ACCENT, width=2.2, dash=8, gap=5)
    draw_dashed_line(draw, x_of(28), y_of(49.2), x_of(40), y_of(52.0), TEAL_HL, width=2.2, dash=8, gap=5)

    # Draw volume label for dry-up
    draw.line([x_of(26), vy2 * S - (2.6/max_vol)*(vy2-vy1)*S, x_of(40), vy2 * S - (0.65/max_vol)*(vy2-vy1)*S], fill=hex_rgba(ACCENT, 160), width=2 * S)
    draw.text(((x_of(28) + x_of(39)) / 2 - 48 * S, 706 * S), "缩量收敛（卖压枯竭）", font=fnt(11.5, True), fill=ACCENT)

    # Draw candles & volume
    draw_candles(draw, raw, x_of, y_of, vy1 * S, vy2 * S, max_vol, 11.5)

    # Draw moving averages on top
    draw_ma_line(draw, sma50, x_of, y_of, MA50_COL, 2.0)
    draw_ma_line(draw, sma20, x_of, y_of, MA20_COL, 2.3)
    draw_ma_line(draw, sma10, x_of, y_of, MA10_COL, 2.5)

    # Stop loss red line on breakout day (LOD = 52.3)
    lod_p = raw[41][2]
    draw_dashed_line(draw, x_of(40.3), y_of(lod_p), x_of(46.2), y_of(lod_p), DOWN, width=2.4, dash=7, gap=4)
    draw.text((x_of(46.5), y_of(lod_p) - 21 * S), f"初始止损 LOD ${lod_p:.1f}", font=fnt(11.5, True), fill=DOWN)

    # Breakeven line from bar 45 to 58
    be_p = 53.2
    draw_dashed_line(draw, x_of(45), y_of(be_p), x_of(55.5), y_of(be_p), BLUE_HL, width=2.0, dash=7, gap=5)
    draw.text((x_of(48.8), y_of(be_p) + 10 * S), "保本止损位（Breakeven）", font=fnt(11.5, True), fill=BLUE_HL)

    # X-axis rough tick labels
    ticks = [(0, "D1"), (12, "D13 主升启动"), (26, "D27 盘整开始"), (41, "D42 突破日"), (45, "D46 第5天"), (58, "D59 跌破MA10")]
    for idx, lab in ticks:
        tx = x_of(idx)
        tw = draw.textlength(lab, font=fnt(11))
        draw.text((tx - tw / 2, 792 * S), lab, font=fnt(11), fill=TEXT_DIM)

    # Callouts (carefully spaced to avoid overlap & taller boxes for padding)
    draw_callout(
        draw, [64, 174, 358, 282],
        "① 第一波主升浪（先行涨幅）",
        ["• 1~3 个月内涨幅常达 +30%~100%", "• 确认机构资金已强势入驻领涨股", "• 拒绝横盘弱势股，只做最强前 1%~2%"],
        UP, GREEN_BG, target_xy=(x_of(19) / S, y_of(46.5) / S)
    )

    draw_callout(
        draw, [388, 174, 706, 304],
        "② 缩量收敛 + “冲浪”均线",
        ["• K 线振幅逐日变窄，呈旗形/三角形", "• 沿 10/20 日均线有序贴靠，低点抬高", "• 成交量明显萎缩，浮筹洗净卖压枯竭", "• 提示：此时只盯盘，绝不提前猜顶底"],
        MA20_COL, BLUE_BG, target_xy=(x_of(34) / S, y_of(53.4) / S)
    )

    draw_callout(
        draw, [440, 514, 760, 644],
        "③ 突破入场 & ④ 铁血止损",
        ["• 放量突破收敛上沿（盘中用 ORH 触发）", "• 初始止损严格放当日最低价（LOD）", "• 红线约束：止损距离 ≤ 1 × ADR（20日）", "• 若突破当日即跌回 LOD，说明逻辑失效"],
        ACCENT, AMBER_BG, target_xy=(x_of(41) / S, y_of(55.0) / S)
    )

    draw_callout(
        draw, [748, 174, 1068, 282],
        "⑤ 第 3~5 天分批兑现 + 移保本",
        ["• 突破后爆发 3~5 天，逢高卖出 1/3~1/2", "• 剩余仓位止损立刻上移至成本保本价", "• 从此成为“零风险免费彩票”"],
        TEAL_HL, "#112F2C", target_xy=(x_of(45) / S, y_of(69.4) / S)
    )

    draw_callout(
        draw, [1082, 502, 1368, 632],
        "⑥ 均线追踪止盈清仓",
        ["• 剩仓沿 10 日（快股）或 20 日均线持有", "• 首次【收盘】跌破 10 日线全数离场", "• 新手建议严格固定使用 10 日均线", "• 不预测最高点，只吃完整主趋势段"],
        DOWN, RED_BG, target_xy=(x_of(58) / S, y_of(69.9) / S)
    )

    # Mark exact dots on key bars
    for (idx, val, col) in [(41, 53.6, ACCENT), (45, 69.8, TEAL_HL), (58, 69.9, DOWN)]:
        draw.ellipse([x_of(idx) - 7 * S, y_of(val) - 7 * S, x_of(idx) + 7 * S, y_of(val) + 7 * S], fill=col, outline="#FFFFFF", width=2 * S)

    draw_footer(draw, "资料依据：qullamaggie.com 官方博客《3 TIMELESS setups》及 YouTube《Swing Trading School》。本图为按真实均线公式动态计算的典型教学示意 K 线。")
    save_both(img, "chart1_breakout_anatomy.png")


# =============================================================================
# CHART 2: Intraday ORH Entry + ADR Constraint + Position Sizing Calculator
# =============================================================================
def build_chart2():
    img, draw = new_canvas()
    draw_header(
        draw,
        "图 2｜突破日盘中入场（ORH 开盘区间高点）与风险倒推仓位计算",
        "为什么不用等收盘才买？用 1m / 5m / 60m 开盘区间高点精确卡位，同时严守 LOD ≤ 1×ADR 与单股 ≤ 30% 红线"
    )

    # Left panel: Intraday 5-minute K-line chart (x: 34..925)
    lx1, ly1, lx2, ly2 = 34, 108, 926, 816
    draw_panel_frame(draw, lx1, ly1, lx2, ly2)
    draw.text((58 * S, 126 * S), "突破日盘中 5 分钟 K 线图（示例：美东时间 09:30 开盘）", font=fnt(16, True), fill=TEXT)

    cx1, cx2 = 62, 854
    cy1, cy2 = 178, 662
    vy1, vy2 = 688, 780

    # 20 intraday 5-min bars from 09:30 to 11:05
    # Previous day close / tight consolidation upper edge = $53.00
    # Bar 0 (09:30-09:35): opens 53.20, dips to 52.60 (LOD), rallies to 54.40 (ORH), closes 54.15
    # Bar 1 (09:35-09:40): pulls back inside range, low 53.65, high 54.35, close 54.25
    # Bar 2 (09:40-09:45): breaks above 54.40 ORH! Entry triggered at 54.45
    raw = [
        (53.20, 54.40, 52.60, 54.15, 6.2), # 09:30 (5m OR bar!)
        (54.15, 54.35, 53.65, 54.25, 3.8), # 09:35
        (54.25, 55.10, 54.10, 54.95, 5.4), # 09:40 -> ORH breakout!
        (54.95, 55.45, 54.65, 55.25, 4.1),
        (55.25, 55.35, 54.85, 55.00, 2.5),
        (55.00, 55.65, 54.90, 55.55, 3.4),
        (55.55, 56.10, 55.35, 55.90, 3.6), # 10:00 (30m mark / 60m candle closes)
        (55.90, 56.05, 55.55, 55.70, 2.1),
        (55.70, 56.35, 55.60, 56.25, 2.9),
        (56.25, 56.70, 56.05, 56.50, 3.0),
        (56.50, 56.60, 56.10, 56.30, 1.9),
        (56.30, 56.95, 56.20, 56.85, 2.8),
        (56.85, 57.30, 56.65, 57.15, 3.1),
        (57.15, 57.25, 56.80, 56.95, 2.0),
        (56.95, 57.45, 56.85, 57.35, 2.5),
        (57.35, 57.80, 57.15, 57.60, 2.8),
        (57.60, 57.70, 57.20, 57.40, 1.8),
        (57.40, 57.85, 57.25, 57.75, 2.4),
        (57.75, 58.10, 57.50, 57.95, 2.6),
        (57.95, 58.25, 57.70, 58.15, 2.9),
    ]
    pmin, pmax = 51.6, 59.0
    max_vol = 7.0
    n = len(raw)
    step_x = (cx2 - cx1) / (n + 0.5)

    def x_of(i):
        return (cx1 + (i + 0.7) * step_x) * S

    def y_of(p):
        return (cy2 - (p - pmin) / (pmax - pmin) * (cy2 - cy1)) * S

    draw_price_grid(draw, cx1, cy1, cx2, cy2, pmin, pmax, 1.0, "${:.1f}")
    draw.line([cx1 * S, 675 * S, cx2 * S, 675 * S], fill=BORDER, width=1 * S)
    draw.text((cx1 * S, 678 * S), "盘中 5 分钟成交量（开盘首根通常放巨量）", font=fnt(11.5, True), fill=TEXT_DIM)

    # Shaded opening range box (bar 0: 52.60 - 54.40) using true alpha composite
    ox1 = x_of(0) - 17 * S
    ox2 = x_of(0) + 17 * S
    draw_alpha_rect(img, [ox1, y_of(54.40), ox2, y_of(52.60)], ACCENT, 40, ACCENT, 210, 2)
    draw = ImageDraw.Draw(img, "RGBA")

    # Horizontal key levels
    draw_dashed_line(draw, cx1 * S, y_of(53.00), cx2 * S, y_of(53.00), TEXT_DIM, width=1.8, dash=6, gap=6)
    draw.text((x_of(2.8), y_of(53.00) + 6 * S), "昨日收敛上沿 $53.00（突破参考位）", font=fnt(11), fill=TEXT_DIM)

    draw_dashed_line(draw, ox1, y_of(54.40), cx2 * S, y_of(54.40), UP, width=2.4, dash=9, gap=5)
    draw.text((x_of(4), y_of(54.40) - 20 * S), "5分钟 ORH 触发线：$54.40（买点）", font=fnt(12, True), fill=UP)

    draw_dashed_line(draw, ox1, y_of(52.60), cx2 * S, y_of(52.60), DOWN, width=2.4, dash=9, gap=5)
    draw.text((x_of(4), y_of(52.60) + 7 * S), "当日最低价 LOD 止损线：$52.60", font=fnt(12, True), fill=DOWN)

    # 60m candle reference line (bar 6 = 10:00 EST)
    draw_dashed_line(draw, x_of(6.5), cy1 * S, x_of(6.5), cy2 * S, MA20_COL, width=1.8, dash=6, gap=6)
    draw.text((x_of(6.65), cy1 * S + 6 * S), "10:00 美东（首根60m完成，确认更稳但止损更宽）", font=fnt(11, True), fill=MA20_COL)

    # Draw candles
    draw_candles(draw, raw, x_of, y_of, vy1 * S, vy2 * S, max_vol, 19)

    # Risk distance bracket between 54.40 and 52.60
    bx = x_of(13.8)
    draw.line([bx, y_of(54.40), bx, y_of(52.60)], fill=ACCENT, width=3 * S)
    draw.line([bx - 7 * S, y_of(54.40), bx + 7 * S, y_of(54.40)], fill=ACCENT, width=int(2.5 * S))
    draw.line([bx - 7 * S, y_of(52.60), bx + 7 * S, y_of(52.60)], fill=ACCENT, width=int(2.5 * S))
    draw.rounded_rectangle([bx + 10 * S, y_of(53.85), bx + 206 * S, y_of(53.05)], radius=6 * S, fill=AMBER_BG, outline=ACCENT, width=int(1.5 * S))
    draw.text((bx + 18 * S, y_of(53.75)), "止损空间 = $1.80 (3.3%)", font=fnt(11.5, True), fill=ACCENT)
    draw.text((bx + 18 * S, y_of(53.40)), "若 20日 ADR = 5.5% → 合格!", font=fnt(11, False), fill=UP)

    # Entry marker at bar 2 (54.45)
    ex, ey = x_of(2), y_of(54.45)
    draw.ellipse([ex - 8 * S, ey - 8 * S, ex + 8 * S, ey + 8 * S], fill=UP, outline="#FFFFFF", width=2 * S)
    draw_callout(
        draw, [215, 224, 488, 332],
        "突破触发点（ORH Buy）",
        ["• 突破 5 分钟高点 $54.40 立刻买入", "• 假突破扫损后若重返高点可二次入场", "• 绝不扛单，跌破 $52.60 秒砍"],
        UP, GREEN_BG, target_xy=(ex / S, ey / S)
    )

    # Time labels
    for idx, tlab in [(0, "09:30"), (3, "09:45"), (6, "10:00"), (12, "10:30"), (18, "11:00")]:
        tx = x_of(idx)
        draw.text((tx - 18 * S, 785 * S), tlab, font=fnt(11), fill=TEXT_DIM)

    # Right panel: 3-card knowledge + sizing calculator (x: 948..1446)
    rx1, rx2 = 948, 1446

    # Card A: 1m / 5m / 60m comparison
    draw_panel_frame(draw, rx1, 108, rx2, 344)
    draw.text((rx1 * S + 20 * S, 124 * S), "三种 ORH 周期怎么选？", font=fnt(16, True), fill=ACCENT)
    rows = [
        ("1 分钟 ORH", "买点最早、止损极窄、盈亏比最高", "假突破洗盘多，新手易连续止损", UP),
        ("5 分钟 ORH", "兼顾早入场与初步过滤开盘噪点", "最适合多数波段交易者主力使用", MA20_COL),
        ("60 分钟 ORH", "美股首根30m(9:30-10:00)，确认度最高", "止损变宽、成本抬高，需缩小股数", MA50_COL),
    ]
    ry = 160
    for name, pro, con, col in rows:
        draw.rounded_rectangle([(rx1 + 18) * S, ry * S, (rx2 - 18) * S, (ry + 52) * S], radius=7 * S, fill=PANEL_ALT, outline=BORDER, width=1 * S)
        draw.rectangle([(rx1 + 18) * S, ry * S, (rx1 + 24) * S, (ry + 52) * S], fill=col)
        draw.text(((rx1 + 34) * S, (ry + 6) * S), name, font=fnt(13, True), fill=col)
        draw.text(((rx1 + 136) * S, (ry + 6) * S), "优点：" + pro, font=fnt(11.5), fill=TEXT)
        draw.text(((rx1 + 136) * S, (ry + 28) * S), "代价：" + con, font=fnt(11.5), fill=TEXT_MUTED)
        ry += 60

    # Card B: Risk-first Formula & Exact Worked Example
    draw_panel_frame(draw, rx1, 360, rx2, 650)
    draw.text((rx1 * S + 20 * S, 376 * S), "风险倒推股数公式（核心风控）", font=fnt(16, True), fill=UP)

    draw.rounded_rectangle([(rx1 + 18) * S, 412 * S, (rx2 - 18) * S, 474 * S], radius=8 * S, fill=GREEN_BG, outline=UP, width=int(1.5 * S))
    draw.text(((rx1 + 34) * S, 424 * S), "买入股数  =  （总账户净值 × 单笔风险%） ÷ （入场价 − 止损价）", font=fnt(13.5, True), fill=TEXT)
    draw.text(((rx1 + 34) * S, 449 * S), "单笔风险：大账户 0.25%~0.5% ｜ 标准 0.5% ｜ 小账户最多 1%~1.5%", font=fnt(11.5), fill=TEXT_MUTED)

    calc_lines = [
        ("实战演算（假设账户 $100,000，单笔风险 0.5%）", ACCENT, True),
        ("1. 本笔最大允许亏损 = $100,000 × 0.5% = $500", TEXT, False),
        ("2. 每股止损空间 = $54.40 − $52.60 = $1.80（3.3%）", TEXT, False),
        ("3. 理论股数 = $500 ÷ $1.80 = 277 股", UP, True),
        ("4. 占用本金 = 277 × $54.40 = $15,069（占账户 15.1%）", TEXT, False),
        ("5. 隔夜上限校验：15.1% ≤ 30%（通过 PASS）", UP, True),
        ("6. ADR 校验：止损 3.3% ≤ 20日 ADR 5.5%（PASS）", UP, True),
    ]
    cy_t = 490
    for txt, col, is_b in calc_lines:
        draw.text(((rx1 + 24) * S, cy_t * S), txt, font=fnt(12.2, is_b), fill=col)
        cy_t += 22.5

    # Card C: Hard ADR & Overnight Caps Warning
    draw_panel_frame(draw, rx1, 666, rx2, 816, fill="#24151B")
    draw.rounded_rectangle([rx1 * S, 666 * S, rx2 * S, 816 * S], radius=10 * S, outline=DOWN, width=2 * S)
    draw.text((rx1 * S + 20 * S, 682 * S), "两条保命红线（违反即弃单或降仓）", font=fnt(15.5, True), fill=DOWN)
    rules = [
        "• 单笔止损距离绝不能大于 1×ADR（突破）或 1.5×ADR（EP）；",
        "  若某只股今日低开太深导致 LOD 距离超标 → 放弃或减半！",
        "• 单只股票【隔夜持仓市值】绝不超过账户总值的 30%（防隔",
        "  夜利空暴跌直接击穿止损线）；常规单仓多在 10%~20%。",
    ]
    ry2 = 716
    for r in rules:
        draw.text(((rx1 + 22) * S, ry2 * S), r, font=fnt(12, False), fill=TEXT)
        ry2 += 22

    draw_footer(draw, "说明：首根60分钟K线在美股交易时段仅含 09:30–10:00（30分钟）；实际交易时先算风险再定股数，永远不要先拍脑袋买“1000股”。")
    save_both(img, "chart2_orh_intraday.png")


# =============================================================================
# CHART 3: Episodic Pivot (EP) Setup
# =============================================================================
def build_chart3():
    img, draw = new_canvas()
    draw_header(
        draw,
        "图 3｜事件驱动跳空（EP / Episodic Pivot）日线 K 线与巨量解剖",
        "源自 Stockbee（Pradeep Bonde），Qullamaggie 核心暴利招式：长期被忽视 + 超预期财报 + 跳空 ≥10% + 巨量重构定价"
    )

    px1, py1, px2, py2 = 34, 108, 1446, 816
    draw_panel_frame(draw, px1, py1, px2, py2)

    cx1, cx2 = 64, 1372
    cy1, cy2 = 154, 646
    vy1, vy2 = 676, 788

    # 50 daily bars:
    # 0-24: neglected flat base around $22-$25, tiny volume (~0.8M)
    # 25: EP Gap Day! Earnings blowout -> opens $29.8 (+25% gap!), dips $28.6 (LOD), closes $32.4, MASSIVE volume (11.5M!)
    # 26-39: institutional accumulation wave, pulls back lightly to 10MA then shoots to $48
    # 40-49: keeps grinding to $55, then rides 10/20MA
    raw = [
        (23.2, 23.8, 22.8, 23.4, 0.7), (23.4, 24.0, 23.0, 23.1, 0.6), (23.1, 23.6, 22.7, 23.5, 0.7),
        (23.5, 24.1, 23.1, 23.8, 0.8), (23.7, 24.2, 23.2, 23.3, 0.6), (23.2, 23.7, 22.6, 22.9, 0.7),
        (22.9, 23.5, 22.5, 23.3, 0.6), (23.3, 24.0, 23.0, 23.7, 0.8), (23.8, 24.3, 23.3, 23.4, 0.7),
        (23.4, 23.9, 22.9, 23.1, 0.5), (23.1, 23.6, 22.7, 23.4, 0.6), (23.5, 24.2, 23.2, 24.0, 0.8),
        (24.0, 24.5, 23.5, 23.7, 0.7), (23.7, 24.1, 23.1, 23.3, 0.6), (23.3, 23.8, 22.8, 23.5, 0.5),
        (23.5, 24.0, 23.0, 23.2, 0.6), (23.2, 23.7, 22.7, 23.6, 0.7), (23.6, 24.2, 23.2, 23.9, 0.7),
        (23.9, 24.4, 23.4, 23.6, 0.6), (23.6, 24.1, 23.1, 23.8, 0.6), (23.8, 24.3, 23.3, 23.5, 0.5),
        (23.5, 24.0, 23.0, 23.7, 0.6), (23.7, 24.1, 23.2, 23.4, 0.6), (23.4, 23.9, 23.0, 23.6, 0.7),
        (23.6, 24.1, 23.2, 23.8, 0.8), # bar 24: before earnings
        # EP GAP DAY (bar 25) -> gap +25%!
        (29.8, 33.1, 28.6, 32.5, 11.4),
        # Day 2-5
        (32.6, 34.4, 31.8, 33.9, 6.8),
        (33.8, 35.6, 33.1, 35.2, 5.4),
        (35.3, 37.5, 34.6, 36.9, 5.1),
        (37.0, 38.4, 35.8, 36.5, 3.8),
        # Brief pause surfing 10MA
        (36.4, 37.6, 35.5, 36.8, 2.7),
        (36.8, 38.2, 36.1, 37.9, 3.1),
        (37.9, 40.5, 37.4, 40.1, 4.4),
        (40.2, 42.6, 39.5, 42.0, 4.6),
        (42.1, 43.4, 40.9, 41.6, 3.0),
        (41.7, 44.5, 41.2, 44.1, 4.3),
        (44.2, 46.8, 43.6, 46.2, 4.8),
        (46.1, 47.4, 44.9, 45.4, 3.1),
        (45.5, 48.2, 45.0, 47.7, 4.1),
        (47.8, 50.1, 47.0, 49.5, 4.5),
        (49.4, 51.0, 48.2, 48.8, 3.3),
        (48.9, 51.8, 48.4, 51.3, 3.9),
        (51.4, 53.6, 50.8, 53.0, 4.2),
        (53.1, 55.2, 52.3, 54.6, 4.6),
        (54.5, 55.6, 52.9, 53.4, 3.4),
        (53.3, 54.8, 52.1, 52.9, 3.2),
        (52.8, 53.9, 51.4, 52.1, 3.5),
        (52.0, 52.6, 49.6, 50.2, 4.9), # closes below 10MA
        (50.1, 51.3, 49.0, 50.8, 3.7),
        (50.9, 52.0, 50.1, 51.4, 3.2),
    ]
    closes = [r[3] for r in raw]
    sma10 = calc_sma(closes, 10)
    sma20 = calc_sma(closes, 20)
    sma50 = calc_sma(closes, 50)

    pmin, pmax = 19, 60
    max_vol = 12.8
    n = len(raw)
    step_x = (cx2 - cx1) / (n + 0.5)

    def x_of(i):
        return (cx1 + (i + 0.75) * step_x) * S

    def y_of(p):
        return (cy2 - (p - pmin) / (pmax - pmin) * (cy2 - cy1)) * S

    # Shaded neglected zone & Gap zone (true alpha composite!)
    draw_alpha_rect(img, [x_of(0) - 10 * S, y_of(25.2), x_of(24) + 10 * S, y_of(21.8)], "#94A3B8", 32, "#94A3B8", 130, 1.8)
    draw_alpha_rect(img, [x_of(24.2), y_of(28.6), x_of(25.8), y_of(24.1)], ACCENT, 58, ACCENT, 160, 1.2)
    draw = ImageDraw.Draw(img, "RGBA")
    draw.text((x_of(26.5), y_of(26.4)), "跳空缺口 +25%（≥10%达标）", font=fnt(12, True), fill=ACCENT)

    draw_price_grid(draw, cx1, cy1, cx2, cy2, pmin, pmax, 5, "${:.0f}")
    draw.line([cx1 * S, 660 * S, cx2 * S, 660 * S], fill=BORDER, width=1 * S)
    draw.text((cx1 * S, 663 * S), "成交量（注意 EP 日的史诗级放量：开盘 15~30 分钟常达平时全天均量）", font=fnt(12, True), fill=TEXT_DIM)

    draw_legend_pills(draw, 64, 120, [
        ("10日均线（SMA10）", MA10_COL, "line"),
        ("20日均线（SMA20）", MA20_COL, "line"),
        ("EP 巨量柱", UP, "box"),
        ("阴线下跌", DOWN, "box"),
    ])

    draw_candles(draw, raw, x_of, y_of, vy1 * S, vy2 * S, max_vol, 13.5)
    draw_ma_line(draw, sma20, x_of, y_of, MA20_COL, 2.3)
    draw_ma_line(draw, sma10, x_of, y_of, MA10_COL, 2.5)

    # LOD stop line
    draw_dashed_line(draw, x_of(24.6), y_of(28.6), x_of(31.8), y_of(28.6), DOWN, width=2.2, dash=7, gap=4)
    draw.text((x_of(15.2), y_of(28.6) - 20 * S), "EP 止损 LOD $28.6（≤1.5×ADR）", font=fnt(11.5, True), fill=DOWN)

    # Volume explosion ring label
    vx = x_of(25)
    vy_top = vy2 * S - (11.4 / max_vol) * (vy2 - vy1) * S
    draw_callout(
        draw, [760, 682, 1185, 766],
        "④ 机构进场铁证：史诗级成交量",
        ["• 平时日均量仅 ~0.7M，今日暴增至 11.4M（超 15 倍！）", "• 大机构一天买不完 → 形成持续数周至数月的主升浪"],
        UP, GREEN_BG, target_xy=(vx / S, (vy_top + 12 * S) / S)
    )

    draw_callout(
        draw, [84, 214, 445, 326],
        "① 前期数月“被忽视期”（Neglected）",
        ["• 股价横盘 3~6 个月无人问津，成交低迷", "• 华尔街分析师和基金经理均未提前埋伏", "• 越冷门被忽略，利好爆发后的重估空间越大"],
        TEXT_MUTED, PANEL_ALT, target_xy=(x_of(12) / S, y_of(24.4) / S)
    )

    draw_callout(
        draw, [480, 174, 865, 286],
        "② 重大意外催化剂（Earnings Blowout）",
        ["• 业绩与营收常达高双位数/三位数暴增", "• 大幅超出市场预期并上调全年业绩指引", "• 其他催化：FDA 获批、颠覆性政策/大订单"],
        ACCENT, AMBER_BG, target_xy=(x_of(25) / S, y_of(32.5) / S)
    )

    draw_callout(
        draw, [980, 502, 1345, 614],
        "③ 盘中执行：不盲追开盘竞价",
        ["• 观察开盘 1m / 5m / 60m ORH 突破买入", "• 止损放当日最低价 LOD（宽容度至 1.5×ADR）", "• 3~5 天冲高减仓 1/3~1/2 并移保本"],
        MA20_COL, BLUE_BG, target_xy=(x_of(26.0) / S, y_of(33.2) / S)
    )

    draw_callout(
        draw, [975, 146, 1330, 256],
        "⑤ 趋势追踪止盈（吃大波段）",
        ["• 机构持续建仓推升股价沿 10/20 日线上行", "• 剩仓持有至首次收盘跌破 10/20 日均线", "• 常诞生 2~5 倍年度超级大牛股"],
        TEAL_HL, "#112F2C", target_xy=(x_of(47) / S, y_of(50.2) / S)
    )

    # Dots
    for (idx, val, col) in [(25, 32.5, ACCENT), (47, 50.2, TEAL_HL)]:
        draw.ellipse([x_of(idx) - 7 * S, y_of(val) - 7 * S, x_of(idx) + 7 * S, y_of(val) + 7 * S], fill=col, outline="#FFFFFF", width=2 * S)

    draw_footer(draw, "资料依据：qullamaggie.com 官方 EP 说明及 Pradeep Bonde（Stockbee）原版规则。注：EP 核心是“意外+巨量”，不需要等它提前涨一倍。")
    save_both(img, "chart3_ep_setup.png")


# =============================================================================
# CHART 4: Parabolic Short + Why it is NOT an inverted Breakout
# =============================================================================
def build_chart4():
    img, draw = new_canvas()
    draw_header(
        draw,
        "图 4｜抛物线做空（Parabolic Short）K 线解剖与“禁空红线”",
        "重要纠偏：Qullamaggie 的做空绝不是把“突破规则”简单倒过来！而是等垂直暴涨力竭后的背面（Backside）崩塌"
    )

    # Left panel: chart (34..1020)
    lx1, ly1, lx2, ly2 = 34, 108, 1020, 816
    draw_panel_frame(draw, lx1, ly1, lx2, ly2)

    cx1, cx2 = 62, 956
    cy1, cy2 = 158, 650
    vy1, vy2 = 678, 786

    # 38 daily bars:
    # 0-17: steady around $12-$16
    # 18-26: CRAZY vertical parabolic squeeze $16 -> $58 (+260% in 9 days!)
    # 27: blow-off top reversal day (opens 56, spikes 63.5 HOD, collapses & closes 48.0, huge vol)
    # 28-32: rapid mean-reversion plunge to $25-$28 hitting 10/20 MA (cover 3-5 days!)
    # 33-37: weak bounce / choppy stabilization
    raw = [
        (12.2, 12.8, 11.9, 12.5, 0.9), (12.5, 13.0, 12.1, 12.3, 0.8), (12.3, 12.9, 12.0, 12.7, 0.9),
        (12.7, 13.3, 12.4, 13.0, 1.0), (13.0, 13.5, 12.6, 12.8, 0.8), (12.8, 13.4, 12.5, 13.2, 0.9),
        (13.2, 13.9, 12.9, 13.6, 1.1), (13.6, 14.2, 13.2, 13.4, 0.9), (13.4, 14.1, 13.1, 13.9, 1.0),
        (13.9, 14.5, 13.5, 14.2, 1.1), (14.2, 14.8, 13.8, 14.0, 1.0), (14.0, 14.7, 13.7, 14.5, 1.2),
        (14.5, 15.1, 14.1, 14.8, 1.2), (14.8, 15.4, 14.4, 15.0, 1.1), (15.0, 15.6, 14.5, 15.3, 1.3),
        (15.3, 15.9, 14.9, 15.1, 1.1), (15.1, 15.8, 14.8, 15.5, 1.3), (15.5, 16.4, 15.2, 16.1, 1.6),
        # Vertical Parabolic Run (bars 18-26)
        (16.5, 19.2, 16.2, 18.8, 3.8),
        (19.3, 22.8, 18.9, 22.2, 4.9),
        (23.0, 27.6, 22.5, 27.0, 6.2),
        (28.0, 31.4, 26.8, 29.5, 5.8), # small red/pause trap!
        (30.0, 35.8, 29.4, 35.2, 7.1),
        (36.0, 41.5, 35.2, 40.6, 8.2),
        (41.8, 48.0, 41.0, 47.2, 9.6),
        (48.5, 54.6, 47.6, 53.5, 10.8),
        (54.2, 59.0, 52.8, 57.6, 11.9),
        # Exhaustion Blow-off Top & Crack (bar 27)
        (56.5, 63.8, 46.8, 47.9, 15.5),
        # Backside collapse (bars 28-32)
        (47.0, 49.2, 39.4, 40.2, 11.2),
        (39.8, 41.6, 33.0, 33.8, 9.4),
        (33.2, 35.4, 28.1, 29.0, 8.0),
        (28.6, 30.2, 24.4, 25.5, 7.1),
        (25.2, 27.4, 23.0, 24.6, 6.2),
        # Bounce / chop
        (24.9, 28.5, 24.2, 27.8, 4.8),
        (27.5, 29.1, 25.4, 26.0, 4.0),
        (26.1, 27.2, 23.8, 24.4, 3.6),
        (24.5, 26.0, 22.8, 23.5, 3.3),
        (23.4, 24.8, 22.1, 22.9, 2.9),
    ]
    closes = [r[3] for r in raw]
    sma10 = calc_sma(closes, 10)
    sma20 = calc_sma(closes, 20)

    pmin, pmax = 6, 70
    max_vol = 17.5
    n = len(raw)
    step_x = (cx2 - cx1) / (n + 0.5)

    def x_of(i):
        return (cx1 + (i + 0.75) * step_x) * S

    def y_of(p):
        return (cy2 - (p - pmin) / (pmax - pmin) * (cy2 - cy1)) * S

    # Danger zone highlight (frontside squeeze) - true alpha composite!
    draw_alpha_rect(img, [x_of(18) - 10 * S, y_of(61.5), x_of(26) + 10 * S, y_of(15.5)], DOWN, 28, DOWN, 145, 1.8)
    draw = ImageDraw.Draw(img, "RGBA")

    draw_price_grid(draw, cx1, cy1, cx2, cy2, pmin, pmax, 10, "${:.0f}")
    draw.line([cx1 * S, 662 * S, cx2 * S, 662 * S], fill=BORDER, width=1 * S)
    draw.text((cx1 * S, 665 * S), "成交量（顶部出现历史天量滞涨/长上影反转）", font=fnt(12, True), fill=TEXT_DIM)

    draw_legend_pills(draw, 62, 120, [
        ("10日均线（SMA10）", MA10_COL, "line"),
        ("20日均线（SMA20）", MA20_COL, "line"),
        ("阳线暴拉", UP, "box"),
        ("阴线崩溃", DOWN, "box"),
    ])

    draw_candles(draw, raw, x_of, y_of, vy1 * S, vy2 * S, max_vol, 16)
    draw_ma_line(draw, sma20, x_of, y_of, MA20_COL, 2.4)
    draw_ma_line(draw, sma10, x_of, y_of, MA10_COL, 2.6)

    # Vertical rubber-band distance arrow at bar 26
    ma10_26 = sma10[26]
    ax = x_of(26) + 2 * S
    draw.line([ax, y_of(57.6), ax, y_of(ma10_26)], fill=ACCENT, width=int(2.5 * S))
    draw.line([ax - 6 * S, y_of(57.6), ax + 6 * S, y_of(57.6)], fill=ACCENT, width=2 * S)
    draw.line([ax - 6 * S, y_of(ma10_26), ax + 6 * S, y_of(ma10_26)], fill=ACCENT, width=2 * S)
    draw.text((ax - 122 * S, (y_of(57.6) + y_of(ma10_26)) / 2 - 8 * S), "严重偏离均线！", font=fnt(11.5, True), fill=ACCENT)

    # HOD stop line
    hod = raw[27][1]
    draw_dashed_line(draw, x_of(26.2), y_of(hod), x_of(34), y_of(hod), DOWN, width=2.4, dash=8, gap=4)
    draw.text((x_of(28.5), y_of(hod) - 20 * S), f"铁血止损 HOD ${hod:.1f}（突破即平仓）", font=fnt(11.5, True), fill=DOWN)

    # Callouts
    draw_callout(
        draw, [66, 200, 392, 312],
        "禁区：严禁在左侧抢空（Frontside）",
        ["• 散户狂热与逼空会连续拉涨停/翻倍", "• 小红K线常是陷阱（如图中中继震荡）", "• Q神名言：让它先疯完，背面有大把空间"],
        DOWN, RED_BG, target_xy=(x_of(21) / S, y_of(29.5) / S)
    )

    draw_callout(
        draw, [725, 260, 1002, 372],
        "① 背面破裂做空点（Backside）",
        ["• 天量冲高回落、长上影线确认力竭", "• 盘中跌破 ORL（开盘低点）做空", "• 或反抽 VWAP 失败转弱时介入"],
        ACCENT, AMBER_BG, target_xy=(x_of(27) / S, y_of(49.5) / S)
    )

    draw_callout(
        draw, [648, 530, 992, 642],
        "② 快速落袋（切忌死拿空单）",
        ["• 3~5 天内跌回 10/20 日均线分批平仓", "• 暴跌反弹同样凶猛，不可像多头那样", "  机械拿几个月；先锁利落袋为安！"],
        TEAL_HL, "#112F2C", target_xy=(x_of(31) / S, y_of(25.5) / S)
    )

    for (idx, val, col) in [(27, 49.5, ACCENT), (31, 25.5, TEAL_HL)]:
        draw.ellipse([x_of(idx) - 7 * S, y_of(val) - 7 * S, x_of(idx) + 7 * S, y_of(val) + 7 * S], fill=col, outline="#FFFFFF", width=2 * S)

    # Right panel: Side-by-side comparison table (1042..1446)
    rx1, rx2 = 1042, 1446
    draw_panel_frame(draw, rx1, 108, rx2, 816)
    draw.text(((rx1 + 20) * S, 128 * S), "做多突破 vs 抛物线做空", font=fnt(18, True), fill=TEXT)
    draw.text(((rx1 + 20) * S, 158 * S), "6 大核心维度（绝非简单镜像）", font=fnt(12.5), fill=TEXT_MUTED)

    comps = [
        ("趋势方向", "顺大势、做领涨股延续", "逆情绪、抓极度超涨均值回归"),
        ("均线位置", "贴近并“冲浪”10/20 日均线", "极度远离均线（橡皮筋拉断）"),
        ("入场节奏", "越早买紧止损越有利", "严禁抢早！等力竭破位才进"),
        ("止损锚点", "当日最低价 LOD（≤1×ADR）", "当日最高价 HOD（防无限逼空）"),
        ("止盈策略", "减半后剩仓沿均线拿数周/数月", "3~5 天回踩均线快速落袋平仓"),
        ("大盘依赖", "强依赖牛市（QQQ 10>20）", "可独立于大盘，熊市/疯牛均可用"),
    ]
    cy_c = 196
    for title, long_v, short_v in comps:
        draw.rounded_rectangle([(rx1 + 16) * S, cy_c * S, (rx2 - 16) * S, (cy_c + 86) * S], radius=8 * S, fill=PANEL_ALT, outline=BORDER, width=1 * S)
        draw.text(((rx1 + 28) * S, (cy_c + 8) * S), title, font=fnt(13, True), fill=ACCENT)
        draw.text(((rx1 + 28) * S, (cy_c + 33) * S), "多（突破）：" + long_v, font=fnt(11.8), fill=UP)
        draw.text(((rx1 + 28) * S, (cy_c + 57) * S), "空（抛物）：" + short_v, font=fnt(11.8), fill=DOWN)
        cy_c += 98

    # Bottom warning box inside right panel
    draw.rounded_rectangle([(rx1 + 16) * S, 784 * S - 0, (rx2 - 16) * S, 800 * S], radius=0, fill=PANEL)
    draw_footer(draw, "重要提醒：小盘妖股做空极易遭遇盘中停牌和融券逼空，本图仅供教学；Qullamaggie 本人明确建议新手先精通做多突破，勿急于碰抛物线做空。")
    save_both(img, "chart4_parabolic_short.png")


# =============================================================================
# CHART 5: Low Win-Rate Math + Verified Skatteverket Tax Earnings (2013-2021)
# =============================================================================
def build_chart5():
    img, draw = new_canvas()
    draw_header(
        draw,
        "图 5｜低胜率暴富数学模型 & 瑞典税务局（Skatteverket）2013–2021 公开报税净利",
        "为什么 25%~35% 的低胜率也能滚到上亿美元？靠极致的非对称盈亏比（肥尾效应）+ 熬过前两年后的牛市复利"
    )

    # LEFT PANEL: 10-Trade Asymmetric Payoff (x: 34..690)
    lx1, ly1, lx2, ly2 = 34, 108, 690, 816
    draw_panel_frame(draw, lx1, ly1, lx2, ly2)
    draw.text(((lx1 + 24) * S, 128 * S), "① 10 笔交易非对称盈亏模型（胜率仅 30%）", font=fnt(17, True), fill=TEXT)
    draw.text(((lx1 + 24) * S, 158 * S), "假设单笔固定风险 1R = 总账户的 0.5%（亏损死锁，盈利放飞）", font=fnt(12.5), fill=TEXT_MUTED)

    trades = [-1, -1, -1, 3, -1, -1, 4, -1, -1, 15]
    chart_x1, chart_x2 = 86, 650
    zero_y = 505
    scale_y = 18.0  # px per R

    # Horizontal gridlines
    for rv in [-2, 0, 5, 10, 15]:
        yy = (zero_y - rv * scale_y) * S
        col = TEXT_MUTED if rv == 0 else GRID
        w = 2 if rv == 0 else 1
        draw.line([chart_x1 * S, yy, chart_x2 * S, yy], fill=col, width=w * S)
        lab = f"{rv:+d}R" if rv != 0 else "0R"
        draw.text((48 * S, yy - 9 * S), lab, font=fnt(11.5, rv == 0), fill=TEXT_MUTED if rv == 0 else TEXT_DIM)

    bw = 36
    gap = (chart_x2 - chart_x1 - 10 * bw) / 11.0
    for i, val in enumerate(trades):
        bx1 = chart_x1 + gap + i * (bw + gap)
        bx2 = bx1 + bw
        by_top = zero_y - max(0, val) * scale_y
        by_bot = zero_y - min(0, val) * scale_y
        col = UP if val > 0 else DOWN
        draw.rounded_rectangle([bx1 * S, by_top * S, bx2 * S, by_bot * S], radius=4 * S, fill=col)
        vtxt = f"+{val}R" if val > 0 else f"{val}R"
        tw = draw.textlength(vtxt, font=fnt(11.5, True))
        ty = (by_top - 22) * S if val > 0 else (by_bot + 6) * S
        draw.text(((bx1 + bx2) / 2 * S - tw / 2, ty), vtxt, font=fnt(11.5, True), fill=col)
        t_idx = f"#{i+1}"
        twi = draw.textlength(t_idx, font=fnt(10.5))
        draw.text(((bx1 + bx2) / 2 * S - twi / 2, (zero_y + 52) * S), t_idx, font=fnt(10.5), fill=TEXT_DIM)

    # Highlight label on trade #10 (+15R home run)
    draw_callout(
        draw, [268, 222, 552, 312],
        "超级大赢家（Fat Tail 肥尾）",
        ["• 1 笔 +15R 盖过全部 7 笔止损", "• 这就是“趋势追踪剩仓”的威力！"],
        ACCENT, AMBER_BG, target_xy=(chart_x1 + gap + 9 * (bw + gap) + bw / 2, zero_y - 15 * scale_y + 12)
    )

    # Summary equation box at bottom of left panel
    draw.rounded_rectangle([(lx1 + 24) * S, 588 * S, (lx2 - 24) * S, 792 * S], radius=10 * S, fill=PANEL_ALT, outline=UP, width=int(1.8 * S))
    draw.text(((lx1 + 42) * S, 606 * S), "10 笔总账结算（即便连错 7 次！）", font=fnt(15, True), fill=UP)
    summary_lines = [
        ("• 7 笔止损（胜率 30%）：  7 × (−1R)  =  −7R", DOWN, True),
        ("• 2 笔常规盈利：  +3R + 4R  =  +7R（已回本！）", TEXT, False),
        ("• 1 笔趋势牛股：  +15R  =  纯利润爆发引擎", ACCENT, True),
        ("• 总净收益：  +15R（每笔 1R=0.5% → 账户 +7.5%）", UP, True),
        ("• 核心秘诀：紧止损 = 同样 0.5% 风险下可合法放大仓位；", TEXT_MUTED, False),
        ("  一年若有 50~100 次机会，复利雪球指数级膨胀。", TEXT_MUTED, False),
    ]
    sy = 640
    for t, c, b in summary_lines:
        draw.text(((lx1 + 42) * S, sy * S), t, font=fnt(12.6, b), fill=c)
        sy += 24

    # RIGHT PANEL: Verified Skatteverket Tax Filings 2013-2021 (x: 712..1446)
    rx1, ry1, rx2, ry2 = 712, 108, 1446, 816
    draw_panel_frame(draw, rx1, ry1, rx2, ry2)
    draw.text(((rx1 + 24) * S, 128 * S), "② 瑞典税务局 Skatteverket 公开净收益（2013–2021）", font=fnt(17, True), fill=TEXT)
    draw.text(((rx1 + 24) * S, 158 * S), "单位：百万瑞典克朗（M SEK）｜ 注：2011–2012 起步爆仓 3~4 次未计入高额报税", font=fnt(12), fill=TEXT_MUTED)

    years = ["2013", "2014", "2015", "2016", "2017", "2018", "2019", "2020", "2021"]
    sek_m = [0.35, 2.42, 2.20, 3.92, 12.90, 10.21, 11.43, 305.06, 360.90]
    usd_txt = ["$3.9万", "$27万", "$25万", "$44万", "$144万", "$114万", "$128万", "$3400万", "$4020万"]

    # Plot area using log-like visual scaling? Better: linear scale with clear inset note?
    # Linear makes 2013-2019 tiny, log makes growth crystal clear! Let's use LOG10 scale with explicit axis label.
    gx1, gx2 = 788, 1412
    gy1, gy2 = 216, 560
    log_min, log_max = -0.6, 2.75  # ~0.25M to ~560M

    def y_log(v):
        lv = math.log10(max(v, 0.25))
        return (gy2 - (lv - log_min) / (log_max - log_min) * (gy2 - gy1)) * S

    for gv, gl in [(0.3, "0.3M"), (1, "1M"), (3, "3M"), (10, "10M"), (30, "30M"), (100, "100M"), (300, "300M")]:
        yy = y_log(gv)
        draw.line([gx1 * S, yy, gx2 * S, yy], fill=GRID, width=1 * S)
        draw.text((734 * S, yy - 9 * S), gl, font=fnt(11), fill=TEXT_DIM)

    # Note: log scale badge
    draw.rounded_rectangle([796 * S, 200 * S, 956 * S, 226 * S], radius=5 * S, fill=BLUE_BG, outline=MA20_COL, width=1 * S)
    draw.text((806 * S, 204 * S), "纵轴：对数刻度（Log）", font=fnt(11.5, True), fill=MA20_COL)

    bw2 = 44
    gap2 = (gx2 - gx1 - len(years) * bw2) / (len(years) + 1.0)
    line_pts = []
    for i, (yr, val, ut) in enumerate(zip(years, sek_m, usd_txt)):
        bx1 = gx1 + gap2 + i * (bw2 + gap2)
        bx2 = bx1 + bw2
        btop = y_log(val)
        bbot = gy2 * S
        col = ACCENT if yr in ("2020", "2021") else TEAL_HL
        draw.rounded_rectangle([bx1 * S, btop, bx2 * S, bbot], radius=4 * S, fill=col)
        line_pts.append(((bx1 + bx2) / 2 * S, btop))

        # Value label above bar
        vstr = f"{val:.2f}M" if val < 1 else (f"{val:.1f}M" if val < 20 else f"{val:.0f}M")
        tw = draw.textlength(vstr, font=fnt(11, True))
        draw.text(((bx1 + bx2) / 2 * S - tw / 2, btop - 24 * S), vstr, font=fnt(11, True), fill=ACCENT if yr in ("2020", "2021") else TEXT)
        # Year & approx USD below bar
        twy = draw.textlength(yr, font=fnt(11.5, True))
        draw.text(((bx1 + bx2) / 2 * S - twy / 2, (gy2 + 8) * S), yr, font=fnt(11.5, True), fill=TEXT)
        twu = draw.textlength(ut, font=fnt(10))
        draw.text(((bx1 + bx2) / 2 * S - twu / 2, (gy2 + 27) * S), ut, font=fnt(10), fill=TEXT_DIM)

    draw.line(line_pts, fill="#FFFFFF", width=2 * S, joint="curve")
    for px, py in line_pts:
        draw.ellipse([px - 4 * S, py - 4 * S, px + 4 * S, py + 4 * S], fill="#FFFFFF")

    # 3-stage timeline strip below chart
    stages = [
        ("2011–2012", "入门交学费期", "约 $5,000 起步，爆仓 3~4 次\n靠做保安攒钱不断重来", DOWN, RED_BG, 736, 954),
        ("2013–2019", "系统成熟积累期", "耗时 7 年从 35 万克朗稳步\n爬升至千万克朗级（非暴富）", TEAL_HL, "#112F2C", 968, 1188),
        ("2020–2021", "超级牛市爆发期", "大水漫灌 + 复利满仓轮动\n两年合计赚超 6.6 亿克朗", ACCENT, AMBER_BG, 1202, 1422),
    ]
    for yr, st, desc, col, bgc, sx1, sx2 in stages:
        draw.rounded_rectangle([sx1 * S, 622 * S, sx2 * S, 742 * S], radius=8 * S, fill=bgc, outline=col, width=int(1.6 * S))
        draw.text(((sx1 + 14) * S, 634 * S), yr, font=fnt(12, True), fill=col)
        draw.text(((sx1 + 14) * S, 654 * S), st, font=fnt(14, True), fill=TEXT)
        dy = 682
        for ln in desc.split("\n"):
            draw.text(((sx1 + 14) * S, dy * S), ln, font=fnt(11.3), fill=TEXT_MUTED)
            dy += 20

    # Key takeaway bar
    draw.rounded_rectangle([736 * S, 756 * S, 1422 * S, 796 * S], radius=6 * S, fill=PANEL_ALT, outline=BORDER, width=1 * S)
    draw.text((752 * S, 766 * S), "真相提示：约 95% 的利润来自 2020–2021；如果没有前 9 年打磨系统与控回撤，大牛市来了也接不住！", font=fnt(12.2, True), fill=ACCENT)

    draw_footer(draw, "数据来源：瑞典税务局 Skatteverket 公开个人资本利得申报记录（USD 折算为社区常用历史参考汇率）；Chat With Traders #212 访谈。")
    save_both(img, "chart5_compounding_math.png")


if __name__ == "__main__":
    build_chart1()
    build_chart2()
    build_chart3()
    build_chart4()
    build_chart5()
    print("ALL 5 CHARTS GENERATED SUCCESSFULLY.")
