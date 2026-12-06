"""中興國小周邊公共機構示意圖（A4 直式，注音版）。

執行： python3 make_map.py
輸出： 中興國小周邊地圖_示意圖.png / .pdf（300 dpi）
"""
import math
from PIL import Image, ImageDraw, ImageFont

FONT = "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc"
W, H = 2480, 3508  # A4 @ 300 dpi

# ---- 注音字典（逐字，已人工校對：中興的興為一聲、姐姐第二字為輕聲） ----
ZY = {
    "中": "ㄓㄨㄥ", "興": "ㄒㄧㄥ", "國": "ㄍㄨㄛˊ", "小": "ㄒㄧㄠˇ",
    "游": "ㄧㄡˊ", "泳": "ㄩㄥˇ", "池": "ㄔˊ", "郵": "ㄧㄡˊ", "局": "ㄐㄩˊ",
    "消": "ㄒㄧㄠ", "防": "ㄈㄤˊ", "隊": "ㄉㄨㄟˋ", "圖": "ㄊㄨˊ", "書": "ㄕㄨ",
    "館": "ㄍㄨㄢˇ", "警": "ㄐㄧㄥˇ", "察": "ㄔㄚˊ", "區": "ㄑㄩ", "公": "ㄍㄨㄥ",
    "所": "ㄙㄨㄛˇ", "基": "ㄐㄧ", "隆": "ㄌㄨㄥˊ", "女": "ㄋㄩˇ",
    "我": "ㄨㄛˇ", "家": "ㄐㄧㄚ", "附": "ㄈㄨˋ", "近": "ㄐㄧㄣˋ", "的": "˙ㄉㄜ",
    "好": "ㄏㄠˇ", "鄰": "ㄌㄧㄣˊ", "居": "ㄐㄩ", "寄": "ㄐㄧˋ", "信": "ㄒㄧㄣˋ",
    "包": "ㄅㄠ", "裹": "ㄍㄨㄛˇ", "救": "ㄐㄧㄡˋ", "火": "ㄏㄨㄛˇ", "人": "ㄖㄣˊ",
    "看": "ㄎㄢˋ", "借": "ㄐㄧㄝˋ", "保": "ㄅㄠˇ", "護": "ㄏㄨˋ", "大": "ㄉㄚˋ",
    "安": "ㄢ", "全": "ㄑㄩㄢˊ", "學": "ㄒㄩㄝˊ", "運": "ㄩㄣˋ", "動": "ㄉㄨㄥˋ",
    "辦": "ㄅㄢˋ", "戶": "ㄏㄨˋ", "口": "ㄎㄡˇ", "幫": "ㄅㄤ", "忙": "ㄇㄤˊ",
    "們": "˙ㄇㄣ", "校": "ㄒㄧㄠˋ", "讀": "ㄉㄨˊ", "高": "ㄍㄠ",
    "二": "ㄦˋ", "路": "ㄌㄨˋ", "一": "ㄧ", "東": "ㄉㄨㄥ", "義": "ㄧˋ",
    "三": "ㄙㄢ", "五": "ㄨˇ", "往": "ㄨㄤˇ", "港": "ㄍㄤˇ",
    "在": "ㄗㄞˋ", "地": "ㄉㄧˋ", "上": "ㄕㄤˋ", "畫": "ㄏㄨㄚˋ", "出": "ㄔㄨ",
    "你": "ㄋㄧˇ",
}
# 「姐姐」：第一個三聲、第二個輕聲，個別處理
PHRASE_OVERRIDE = {"大姐姐讀書的高中": ["ㄉㄚˋ", "ㄐㄧㄝˇ", "˙ㄐㄧㄝ", "ㄉㄨˊ", "ㄕㄨ", "˙ㄉㄜ", "ㄍㄠ", "ㄓㄨㄥ"]}

_fonts = {}
def font(size):
    if size not in _fonts:
        _fonts[size] = ImageFont.truetype(FONT, size)
    return _fonts[size]


def ruby_width(text, s):
    z = s * 0.34
    w = 0
    for ch in text:
        if ch in ZY or ch in "姐":
            w += s + z * 1.25 + s * 0.12
        else:
            w += s * 0.6 if ch in "（）0123456789、，" else s * 1.0
    return w


def draw_ruby(d, x, y, text, s, fill="#222", anchor="l", zy_list=None):
    """在 (x, y) 畫一行國字＋直排注音。y 為國字的垂直中心。"""
    zy_list = zy_list or PHRASE_OVERRIDE.get(text)
    total = ruby_width(text, s)
    if anchor == "c":
        x -= total / 2
    elif anchor == "r":
        x -= total
    z = s * 0.34
    fz = font(int(z))
    i_zy = 0
    for ch in text:
        has = ch in ZY or ch == "姐"
        if not has:
            adv = s * 0.6 if ch in "（）0123456789、，" else s
            fs = font(int(s * 0.8)) if ch in "0123456789" else font(s)
            d.text((x + adv / 2, y), ch, font=fs, fill=fill, anchor="mm")
            x += adv
            continue
        code = zy_list[i_zy] if zy_list else ZY[ch]
        i_zy += 1
        d.text((x + s / 2, y), ch, font=font(s), fill=fill, anchor="mm")
        light = code.startswith("˙")
        code = code.lstrip("˙")
        tone = code[-1] if code[-1] in "ˊˇˋ" else ""
        syms = code.rstrip("ˊˇˋ")
        n = len(syms)
        cx = x + s + z * 0.55
        top = y - n * z / 2
        for k, sym in enumerate(syms):
            d.text((cx, top + z * (k + 0.5)), sym, font=fz, fill=fill, anchor="mm")
        if tone:
            ty = top + z * (n - 1) + z * 0.25 if n > 1 else top + z * 0.2
            d.text((cx + z * 0.72, ty), tone, font=fz, fill=fill, anchor="mm")
        if light:
            d.text((cx, top - z * 0.35), "˙", font=fz, fill=fill, anchor="mm")
        x += s + z * 1.25 + s * 0.12
    return total


# ---------------- 圖示（簡單幾何圖形，白色線條畫在彩色圓上） ----------------
def icon(d, cx, cy, r, kind, color):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=color, outline="white", width=max(4, r // 14))
    u = r / 100.0
    wht = "white"
    lw = max(3, int(7 * u))
    if kind == "school":  # 校舍＋旗子
        d.rectangle([cx - 50*u, cy - 10*u, cx + 50*u, cy + 50*u], fill=wht)
        d.polygon([(cx - 62*u, cy - 8*u), (cx, cy - 48*u), (cx + 62*u, cy - 8*u)], fill=wht)
        d.rectangle([cx - 12*u, cy + 15*u, cx + 12*u, cy + 50*u], fill=color)
        d.line([(cx, cy - 48*u), (cx, cy - 80*u)], fill=wht, width=lw)
        d.polygon([(cx, cy - 80*u), (cx + 32*u, cy - 70*u), (cx, cy - 60*u)], fill="#ffd54f")
        for dx in (-34, 22):
            d.rectangle([cx + dx*u, cy + 2*u, cx + (dx + 12)*u, cy + 14*u], fill=color)
    elif kind == "gradcap":  # 學士帽（高中）
        d.polygon([(cx - 70*u, cy - 15*u), (cx, cy - 45*u), (cx + 70*u, cy - 15*u), (cx, cy + 15*u)], fill=wht)
        d.polygon([(cx - 40*u, cy), (cx + 40*u, cy), (cx + 40*u, cy + 40*u), (cx - 40*u, cy + 40*u)], fill=wht)
        d.arc([cx - 40*u, cy + 20*u, cx + 40*u, cy + 60*u], 0, 180, fill=wht, width=lw)
        d.line([(cx + 55*u, cy - 10*u), (cx + 55*u, cy + 40*u)], fill="#ffd54f", width=lw)
        d.ellipse([cx + 47*u, cy + 38*u, cx + 63*u, cy + 54*u], fill="#ffd54f")
    elif kind == "pool":  # 泳者＋波浪
        d.ellipse([cx - 20*u, cy - 60*u, cx + 14*u, cy - 26*u], fill=wht)
        d.line([(cx - 45*u, cy - 5*u), (cx - 5*u, cy - 20*u), (cx + 40*u, cy - 35*u)], fill=wht, width=lw + 2)
        for k in range(3):
            yy = cy + (12 + k * 24) * u
            pts = [(cx + (t - 70) * u, yy + 8 * u * math.sin(t / 12.0)) for t in range(0, 141, 4)]
            d.line(pts, fill=wht, width=lw)
    elif kind == "post":  # 信封
        d.rectangle([cx - 60*u, cy - 38*u, cx + 60*u, cy + 40*u], fill=wht)
        d.line([(cx - 60*u, cy - 38*u), (cx, cy + 8*u), (cx + 60*u, cy - 38*u)], fill=color, width=lw)
    elif kind == "fire":  # 火焰
        d.polygon([(cx, cy - 70*u), (cx + 30*u, cy - 25*u), (cx + 45*u, cy - 45*u), (cx + 55*u, cy + 10*u),
                   (cx + 40*u, cy + 55*u), (cx - 40*u, cy + 55*u), (cx - 55*u, cy + 10*u),
                   (cx - 38*u, cy - 30*u), (cx - 15*u, cy - 10*u)], fill=wht)
        d.polygon([(cx, cy - 10*u), (cx + 25*u, cy + 25*u), (cx + 18*u, cy + 52*u),
                   (cx - 18*u, cy + 52*u), (cx - 25*u, cy + 25*u)], fill="#ffd54f")
    elif kind == "library":  # 打開的書
        d.polygon([(cx - 68*u, cy - 35*u), (cx - 4*u, cy - 25*u), (cx - 4*u, cy + 45*u), (cx - 68*u, cy + 35*u)], fill=wht)
        d.polygon([(cx + 68*u, cy - 35*u), (cx + 4*u, cy - 25*u), (cx + 4*u, cy + 45*u), (cx + 68*u, cy + 35*u)], fill=wht)
        for k in range(3):
            yy = (-12 + k * 16) * u
            d.line([(cx - 56*u, cy + yy - 2*u), (cx - 16*u, cy + yy + 4*u)], fill=color, width=max(2, lw // 2))
            d.line([(cx + 56*u, cy + yy - 2*u), (cx + 16*u, cy + yy + 4*u)], fill=color, width=max(2, lw // 2))
    elif kind == "police":  # 盾牌＋星星
        d.polygon([(cx - 52*u, cy - 50*u), (cx, cy - 68*u), (cx + 52*u, cy - 50*u), (cx + 48*u, cy + 15*u),
                   (cx, cy + 65*u), (cx - 48*u, cy + 15*u)], fill=wht)
        star = []
        for k in range(10):
            rr = (30 if k % 2 == 0 else 12) * u
            a = -math.pi / 2 + k * math.pi / 5
            star.append((cx + rr * math.cos(a), cy - 5*u + rr * math.sin(a)))
        d.polygon(star, fill=color)
    elif kind == "office":  # 公所：有柱子的建築
        d.polygon([(cx - 68*u, cy - 25*u), (cx, cy - 62*u), (cx + 68*u, cy - 25*u)], fill=wht)
        d.rectangle([cx - 62*u, cy - 22*u, cx + 62*u, cy - 12*u], fill=wht)
        for dx in (-48, -18, 12, 42):
            d.rectangle([cx + dx*u, cy - 8*u, cx + (dx + 10)*u, cy + 38*u], fill=wht)
        d.rectangle([cx - 68*u, cy + 40*u, cx + 68*u, cy + 54*u], fill=wht)


def star_badge(d, cx, cy, r, fill):
    pts = []
    for k in range(10):
        rr = r if k % 2 == 0 else r * 0.45
        a = -math.pi / 2 + k * math.pi / 5
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    d.polygon(pts, fill=fill, outline="white")


# ---------------- 地點資料 ----------------
# side: up = 信二路單號側 / down = 雙號側（示意）
PLACES = [
    # key, 名稱, 圖示, 顏色, x, icon_y, 標籤在圖示上(True)或下
    ("library", "圖書館", "library", "#8e5bd6", 270, 1120, True),
    ("school", "中興國小", "school", "#e8862a", 560, 1790, False),
    ("pool", "游泳池", "pool", "#1e9bd7", 830, 2180, False),
    ("post", "郵局", "post", "#2e9b4f", 1110, 1790, False),
    ("office", "區公所", "office", "#c9a227", 1440, 1120, True),
    ("police", "警察局", "police", "#2f5fb3", 1830, 1120, True),
    ("fire", "消防隊", "fire", "#e0403a", 2190, 1120, True),
    ("girls", "基隆女中", "gradcap", "#d6578f", 2150, 1790, False),
]

ROAD_Y = 1450
ROAD_W = 78


def main():
    img = Image.new("RGB", (W, H), "#fffdf6")
    d = ImageDraw.Draw(img)

    # ---- 標題 ----
    d.rounded_rectangle([80, 70, W - 80, 400], radius=50, fill="#ffe9a8")
    draw_ruby(d, W / 2, 195, "我家附近的好鄰居", 120, fill="#5a3b00", anchor="c")
    d.text((W / 2, 330), "基隆市信義區・中興國小周邊公共機構（示意圖）", font=font(56), fill="#7a5a10", anchor="mm")

    # ---- 地圖底 ----
    MX0, MY0, MX1, MY1 = 80, 450, W - 80, 2470
    d.rounded_rectangle([MX0, MY0, MX1, MY1], radius=40, fill="#e8f4dc", outline="#9cc58a", width=6)

    road = "#9aa1a8"
    edge = "#7c838a"
    # 信二路（主幹道）
    x_left, x_right = 430, 2140
    d.rectangle([x_left, ROAD_Y - ROAD_W / 2, x_right, ROAD_Y + ROAD_W / 2], fill=road)
    # 信一路：往左下接到港口方向
    d.line([(MX0 + 10, 1620), (x_left + 2, ROAD_Y)], fill=road, width=ROAD_W)
    # 東信路：往右上
    d.line([(x_right - 2, ROAD_Y), (MX1 - 10, 1300)], fill=road, width=ROAD_W)
    d.ellipse([x_left - ROAD_W / 2, ROAD_Y - ROAD_W / 2, x_left + ROAD_W / 2, ROAD_Y + ROAD_W / 2], fill=road)
    d.ellipse([x_right - ROAD_W / 2, ROAD_Y - ROAD_W / 2, x_right + ROAD_W / 2, ROAD_Y + ROAD_W / 2], fill=road)
    # 橫交道路：義三路、義五路
    cross = {"義三路": 1260, "義五路": 1660}
    for name, cx in cross.items():
        d.rectangle([cx - 30, MY0 + 6, cx + 30, MY1 - 6], fill=road)
    # 中線虛線
    for x in range(x_left + 20, x_right - 20, 90):
        if any(abs(x + 25 - cx) < 70 for cx in cross.values()):
            continue
        d.line([(x, ROAD_Y), (x + 50, ROAD_Y)], fill="white", width=8)
    # 斑馬線
    for cx in cross.values():
        for side in (-1, 1):
            bx = cx + side * 62
            for k in range(-3, 4):
                yy = ROAD_Y + k * 20
                d.line([(bx - 14, yy), (bx + 14, yy)], fill="white", width=10)

    # 道路名稱牌
    def road_tag(x, y, text, s=50, bg="#ffffff"):
        wdt = ruby_width(text, s)
        d.rounded_rectangle([x - wdt / 2 - 22, y - s * 0.85, x + wdt / 2 + 22, y + s * 0.85],
                            radius=18, fill=bg, outline="#7c838a", width=4)
        draw_ruby(d, x, y, text, s, fill="#33393f", anchor="c")

    road_tag(820, ROAD_Y - 150, "信二路", 58)
    road_tag(1260, 640, "義三路", 46)
    road_tag(1660, 2330, "義五路", 46)
    road_tag(255, 1700, "信一路", 46)
    road_tag(2275, 1570, "東信路", 40)
    # 方向提示
    d.polygon([(MX0 + 30, 1820), (MX0 + 80, 1785), (MX0 + 80, 1855)], fill="#4d7a3a")
    draw_ruby(d, MX0 + 95, 1820, "往基隆港", 40, fill="#4d7a3a")

    # 中興國小校地（淡色區塊）
    d.rounded_rectangle([420, 1550, 980, 2390], radius=30, fill="#fbe3c8", outline="#e8862a", width=4)

    # ---- 地點 ----
    for key, name, kind, color, x, iy, label_up in PLACES:
        r = 115
        if label_up:
            d.line([(x, iy + r), (x, ROAD_Y - ROAD_W / 2 - 6)], fill=color, width=8)
            d.ellipse([x - 16, ROAD_Y - ROAD_W / 2 - 22, x + 16, ROAD_Y - ROAD_W / 2 + 10], fill=color)
        else:
            d.line([(x, ROAD_Y + ROAD_W / 2 + 6), (x, iy - r)], fill=color, width=8)
            d.ellipse([x - 16, ROAD_Y + ROAD_W / 2 - 10, x + 16, ROAD_Y + ROAD_W / 2 + 22], fill=color)
        icon(d, x, iy, r, kind, color)
        s = 72
        wdt = ruby_width(name, s)
        ly = iy - r - 80 if label_up else iy + r + 80
        d.rounded_rectangle([x - wdt / 2 - 20, ly - 58, x + wdt / 2 + 20, ly + 58], radius=24,
                            fill="white", outline=color, width=6)
        draw_ruby(d, x, ly, name, s, fill="#222", anchor="c")
        if key == "school":
            star_badge(d, x + 95, iy - 95, 46, "#ffd400")

    # ---- 圖例 ----
    LY0 = 2530
    draw_ruby(d, 130, LY0 + 40, "我們的好鄰居", 64, fill="#5a3b00")
    legend = [
        ("school", "中興國小", "我們的學校", "#e8862a"),
        ("pool", "游泳池", "學游泳運動", "#1e9bd7"),
        ("post", "郵局", "寄信寄包裹", "#2e9b4f"),
        ("library", "圖書館", "看書借書", "#8e5bd6"),
        ("police", "警察局", "保護大家的安全（110）", "#2f5fb3"),
        ("fire", "消防隊", "救火救人（119）", "#e0403a"),
        ("office", "區公所", "辦戶口幫忙大家", "#c9a227"),
        ("gradcap", "基隆女中", "大姐姐讀書的高中", "#d6578f"),
    ]
    colw = (W - 160) / 2
    for i, (kind, name, desc, color) in enumerate(legend):
        col, row = i % 2, i // 2
        x0 = 80 + col * colw
        y0 = LY0 + 110 + row * 175
        d.rounded_rectangle([x0 + 10, y0, x0 + colw - 10, y0 + 155], radius=28, fill="white", outline=color, width=5)
        icon(d, x0 + 95, y0 + 78, 58, kind, color)
        draw_ruby(d, x0 + 175, y0 + 48, name, 54, fill="#222")
        draw_ruby(d, x0 + 175, y0 + 115, desc, 40, fill="#555")

    # ---- 頁尾 ----
    d.text((W / 2, 3395), "說明：本圖為示意圖，地點的前後順序依門牌號碼排列，距離與方向未依實際比例，請以實地為準。",
           font=font(34), fill="#777", anchor="mm")
    d.text((W / 2, 3445), "地址：中興國小 信二路40號｜市立游泳池 信二路40-1號｜區公所 信二路179號｜警察局 信二路205號",
           font=font(30), fill="#999", anchor="mm")
    d.text((W / 2, 3485), "消防局信二分隊 信二路299號｜郵局 義三路與信二路口｜基隆女中 東信路324號｜市立圖書館總館 文化中心2、3樓",
           font=font(30), fill="#999", anchor="mm")

    img.save("中興國小周邊地圖_示意圖.png", dpi=(300, 300))
    img.save("中興國小周邊地圖_示意圖.pdf", resolution=300)
    img.resize((W // 3, H // 3), Image.LANCZOS).save("/tmp/claude-0/s/603201790677/scratchpad/preview.png")


if __name__ == "__main__":
    main()
