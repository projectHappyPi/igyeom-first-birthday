"""이겸이 돌잔치 영상 만들기 (스트리밍 홈 화면 스타일, 1920x1080 30fps)

사용법:
  python3 video/make_video.py            # 전체 영상 → video/igyeom-dol.mp4
  python3 video/make_video.py --stills   # 확인용 정지 화면 몇 장 → video/stills/

사진 바꾸기: 아래 PHOTOS 목록의 파일과 EPISODES 제목만 고치면 됩니다.
원본 사진은 video/src/ 에 넣어 두세요 (없으면 img/ 를 씁니다).
"""
import os, sys, math, subprocess, shutil
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W, H, FPS = 1920, 1080, 30
OUT = os.path.join(ROOT, "video", "igyeom-dol.mp4")
TMP = os.path.join(ROOT, "video", ".build")

NAVY = (11, 18, 42)
GOLD = (227, 182, 90)
WHITE = (255, 255, 255)
SOFT = (196, 204, 222)

SANS = "/usr/share/fonts/opentype/noto/NotoSansCJK-{}.ttc"
SERIF = "/usr/share/fonts/opentype/noto/NotoSerifCJK-{}.ttc"
def font(kind, weight, size):
    return ImageFont.truetype((SANS if kind == "sans" else SERIF).format(weight), size, index=1)  # 1 = KR

# ---- 내용 ----------------------------------------------------------------
HERO = "00.jpg"
EPISODES = [  # (사진, 에피소드 제목)
    ("01.jpg", "우리 셋, 처음 입은 한복"),
    ("02.jpg", "엄마 아빠 사이 내 자리"),
    ("03.jpg", "세상은 아직 궁금한 것투성이"),
    ("04.jpg", "꺄르르, 오늘의 웃음"),
    ("05.jpg", "양쪽에서 쏟아지는 뽀뽀"),
    ("06.jpg", "간지러워도 좋아"),
    ("07.jpg", "이겸이네 가족"),
    ("08.jpg", "첫 생일, 함께해 주세요"),
]
TITLE = "이겸이의 첫 생일!"
DESC = ["엄마 아빠에게 찾아온 작은 주인공 박이겸.", "웃고, 울고, 쑥쑥 자란 365일의 이야기를 공개합니다."]
END = ["박이겸 첫 번째 생일", "2027. 1. 24. 일요일 낮 12시", "장안 천우재"]

# ---- 도우미 --------------------------------------------------------------
_cache = {}
def photo(name):
    if name not in _cache:
        src = os.path.join(ROOT, "video", "src", name)
        if not os.path.exists(src):
            src = os.path.join(ROOT, "img", name)
        im = Image.open(src).convert("RGB")
        im.thumbnail((2600, 2600))
        _cache[name] = im
    return _cache[name]

def ease(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)

def cover(im, w, h, zoom=1.0, fx=0.5, fy=0.45):
    """im 을 w×h 에 꽉 채워 자르기. zoom>1 이면 확대, (fx,fy) 가 중심."""
    r = max(w / im.width, h / im.height) * zoom
    cw, ch = min(w / r, im.width), min(h / r, im.height)
    x = max(0.0, min(fx * im.width - cw / 2, im.width - cw))
    y = max(0.0, min(fy * im.height - ch / 2, im.height - ch))
    return im.resize((w, h), Image.BILINEAR, box=(x, y, x + cw, y + ch))

def blurred_bg(name):
    key = ("blur", name)
    if key not in _cache:
        b = cover(photo(name), W // 4, H // 4).filter(ImageFilter.GaussianBlur(10))
        b = Image.blend(b, Image.new("RGB", b.size, NAVY), 0.45)
        _cache[key] = b.resize((W, H), Image.BILINEAR)
    return _cache[key]

def hgrad(w, h, c, a0, a1):
    g = Image.new("L", (w, 1))
    g.putdata([int(a0 + (a1 - a0) * i / (w - 1)) for i in range(w)])
    layer = Image.new("RGBA", (w, h), c + (0,))
    layer.putalpha(g.resize((w, h)))
    return layer

def vgrad(w, h, c, a0, a1):
    g = Image.new("L", (1, h))
    g.putdata([int(a0 + (a1 - a0) * i / (h - 1)) for i in range(h)])
    layer = Image.new("RGBA", (w, h), c + (0,))
    layer.putalpha(g.resize((w, h)))
    return layer

def fade(img, a):
    return img if a >= 1 else Image.blend(Image.new("RGB", img.size, (0, 0, 0)), img, max(0.0, a))

def text_layer(draw_fn):
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw_fn(ImageDraw.Draw(layer))
    return layer

def alpha_mul(layer, a):
    if a >= 1: return layer
    l = layer.copy()
    l.putalpha(l.getchannel("A").point(lambda v: int(v * max(0, a))))
    return l

# ---- 장면 1: 로고 인트로 -------------------------------------------------
LOGO = "GYEOM CINEMA"
def s_intro(t, dur=3.5):
    img = Image.new("RGB", (W, H), (0, 0, 0))
    f = font("serif", "Black", 150)
    a = ease(t / 0.9) * (1 - ease((t - (dur - 0.7)) / 0.7))
    s = 1.12 - 0.12 * ease(t / 2.2)
    layer = Image.new("RGBA", (1600, 300), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.text((800, 150), LOGO, font=f, fill=GOLD, anchor="mm")
    # 빛줄기
    sx = int(-400 + 2400 * ease((t - 0.6) / 1.6))
    shine = Image.new("L", layer.size, 0)
    ImageDraw.Draw(shine).polygon([(sx, 0), (sx + 140, 0), (sx + 40, 300), (sx - 100, 300)], fill=150)
    shine = shine.filter(ImageFilter.GaussianBlur(18))
    white = Image.new("RGBA", layer.size, (255, 244, 214, 0))
    white.putalpha(Image.composite(shine, Image.new("L", layer.size, 0), layer.getchannel("A")))
    layer = Image.alpha_composite(layer, white)
    layer = layer.resize((int(1600 * s), int(300 * s)), Image.BILINEAR)
    img.paste(alpha_mul(layer, a), ((W - layer.width) // 2, (H - layer.height) // 2 - 20), alpha_mul(layer, a))
    sub = text_layer(lambda d: d.text((W // 2, H // 2 + 120), "이겸이네 오리지널 시리즈", font=font("sans", "Medium", 40), fill=SOFT, anchor="mm"))
    img.paste(sub, (0, 0), alpha_mul(sub, ease((t - 1.2) / 0.8) * (1 - ease((t - (dur - 0.7)) / 0.7))))
    return img

# ---- 장면 2: 스트리밍 홈 화면 --------------------------------------------
THUMB_W, THUMB_H, GAP, MX = 206, 290, 16, 80
def nav_items(d):
    x = 480
    for i, s in enumerate(["홈", "시리즈", "영화", "새로 올라온 콘텐츠", "내가 찜한 순간"]):
        f = font("sans", "Bold" if i == 0 else "Medium", 27)
        d.text((x, 58), s, font=f, fill=WHITE if i == 0 else SOFT, anchor="lm")
        x += d.textlength(s, font=f) + 44

def home_static():
    if "home" in _cache: return _cache["home"]
    nav = text_layer(lambda d: (
        d.text((MX, 58), "GYEOM CINEMA", font=font("serif", "Black", 40), fill=GOLD, anchor="lm"),
        nav_items(d),
        d.text((W - MX, 58), "이겸이네", font=font("sans", "Medium", 26), fill=SOFT, anchor="rm"),
    ))
    hero_txt = text_layer(lambda d: (
        d.text((MX, 250), TITLE, font=font("serif", "Black", 104), fill=WHITE, anchor="ls"),
        d.rounded_rectangle((MX, 290, MX + 58, 348), 8, fill=GOLD),
        d.text((MX + 29, 319), "TOP\n1", font=font("sans", "Black", 17), fill=NAVY, anchor="mm", align="center", spacing=0),
        d.text((MX + 76, 320), "오늘 우리 집 시리즈 순위 1위", font=font("sans", "Bold", 36), fill=WHITE, anchor="lm"),
        [d.text((MX, 400 + i * 48), line, font=font("sans", "Regular", 31), fill=SOFT) for i, line in enumerate(DESC)],
        d.text((MX, 520), "2027.1.24 첫 생일 · 가족 · 성장 · 웃음 보장", font=font("sans", "Medium", 26), fill=GOLD),
    ))
    row_title = text_layer(lambda d: d.text((MX, 690), "회원님을 위한 콘텐츠 · 이겸이의 365일", font=font("sans", "Bold", 32), fill=WHITE, anchor="lm"))
    thumbs = []
    for i, (name, title) in enumerate(EPISODES):
        th = cover(photo(name), THUMB_W, THUMB_H, fy=0.4).convert("RGBA")
        th = Image.alpha_composite(th, vgrad(THUMB_W, THUMB_H, (0, 0, 0), 0, 200))
        d = ImageDraw.Draw(th)
        d.text((12, THUMB_H - 44), f"EP.{i + 1}", font=font("sans", "Black", 22), fill=GOLD)
        d.rectangle((0, THUMB_H - 6, int(THUMB_W * (0.25 + 0.09 * i)), THUMB_H), fill=GOLD)
        m = Image.new("L", th.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, THUMB_W - 1, THUMB_H - 1), 10, fill=255)
        th.putalpha(m)
        thumbs.append(th)
    _cache["home"] = (nav, hero_txt, row_title, thumbs)
    return _cache["home"]

def buttons(press=0.0, ring=0.0):
    l = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(l)
    s = 1 - 0.06 * press
    x0, y0, bw, bh = MX, 570, 230, 76
    cx, cy = x0 + bw / 2, y0 + bh / 2
    box = (cx - bw * s / 2, cy - bh * s / 2, cx + bw * s / 2, cy + bh * s / 2)
    if ring > 0:
        r = 6 + 10 * ring
        d.rounded_rectangle((box[0] - r, box[1] - r, box[2] + r, box[3] + r), 12 + r, outline=GOLD + (int(255 * (1 - ring * 0.6)),), width=5)
    d.rounded_rectangle(box, 12, fill=WHITE)
    d.polygon([(cx - 70 * s, cy - 17 * s), (cx - 70 * s, cy + 17 * s), (cx - 42 * s, cy)], fill=NAVY)
    d.text((cx + 18, cy), "재생", font=font("sans", "Bold", int(34 * s)), fill=NAVY, anchor="mm")
    d.rounded_rectangle((x0 + 250, y0, x0 + 250 + 270, y0 + bh), 12, fill=(255, 255, 255, 60))
    d.text((x0 + 385, y0 + bh / 2), "ⓘ 상세 정보", font=font("sans", "Bold", 32), fill=WHITE, anchor="mm")
    return l

def s_home(t, dur=9.0):
    nav, hero_txt, row_title, thumbs = home_static()
    img = Image.new("RGB", (W, H), NAVY)
    # 오른쪽 큰 사진 (천천히 확대), 왼쪽·아래로 남색 그라데이션
    z = 1.0 + 0.06 * (t / dur) + 0.5 * ease((t - (dur - 1.2)) / 1.2)
    hw = 1240
    hero = cover(photo(HERO), hw, H, zoom=z, fx=0.52, fy=0.38)
    img.paste(hero, (W - hw, 0))
    img = img.convert("RGBA")
    img.alpha_composite(hgrad(760, H, NAVY, 255, 0), (W - hw, 0))
    img.alpha_composite(vgrad(W, 520, NAVY, 0, 255), (0, H - 520))
    img.alpha_composite(vgrad(W, 140, (0, 0, 0), 160, 0), (0, 0))
    img.alpha_composite(nav)
    img.alpha_composite(alpha_mul(hero_txt, ease((t - 0.4) / 0.9)))
    press = ease((t - 6.6) / 0.15) * (1 - ease((t - 6.9) / 0.2))
    ring = (math.sin((t - 5.2) * 4) * 0.5 + 0.5) if 5.2 < t < 6.7 else 0
    img.alpha_composite(alpha_mul(buttons(press, ring), ease((t - 0.8) / 0.7)))
    img.alpha_composite(alpha_mul(row_title, ease((t - 1.4) / 0.6)))
    for i, th in enumerate(thumbs):
        k = ease((t - 1.6 - i * 0.12) / 0.6)
        x = MX + i * (THUMB_W + GAP)
        y = int(725 + 60 * (1 - k))
        img.alpha_composite(alpha_mul(th, k), (x, y))
    out = img.convert("RGB")
    return fade(out, ease(t / 0.6) * (1 - ease((t - (dur - 0.5)) / 0.5)))

# ---- 장면 3: 에피소드 (사진마다 3.6초, 0.6초 교차) -----------------------
EP_LEN, XF = 3.6, 0.6
def ep_frame(i, t):
    name, title = EPISODES[i]
    im = photo(name)
    z = 1.04 + 0.08 * (t / EP_LEN)
    if im.width >= im.height:  # 가로 사진: 꽉 채워 천천히 확대·이동
        fx = 0.5 + (0.03 if i % 2 else -0.03) * (t / EP_LEN)
        frame = cover(im, W, H, zoom=z, fx=fx, fy=0.42)
    else:  # 세로 사진: 흐린 배경 + 가운데 사진
        frame = blurred_bg(name).copy()
        ph = int(H * 0.9 * (z - 0.04))
        pw = int(ph * im.width / im.height)
        p = im.resize((pw, ph), Image.BILINEAR)
        frame.paste(p, ((W - pw) // 2, (H - ph) // 2))
    frame = frame.convert("RGBA")
    frame.alpha_composite(vgrad(W, 360, (0, 0, 0), 0, 210), (0, H - 360))
    k = ease((t - 0.5) / 0.6)
    lab = text_layer(lambda d: (
        d.text((MX, H - 168), f"EPISODE {i + 1}", font=font("sans", "Black", 30), fill=GOLD),
        d.text((MX, H - 125), title, font=font("serif", "Black", 62), fill=WHITE),
    ))
    frame.alpha_composite(alpha_mul(lab, k), (int(-30 * (1 - k)), 0))
    d = ImageDraw.Draw(frame)
    total = len(EPISODES) * EP_LEN
    prog = (i * EP_LEN + t) / total
    d.rectangle((0, H - 8, W, H), fill=(255, 255, 255, 50))
    d.rectangle((0, H - 8, int(W * prog), H), fill=GOLD)
    return frame.convert("RGB")

def s_episodes(t):
    step = EP_LEN - XF
    i = min(int(t // step), len(EPISODES) - 1)
    lt = t - i * step
    f = ep_frame(i, lt)
    if lt > step and i + 1 < len(EPISODES):
        f = Image.blend(f, ep_frame(i + 1, lt - step), ease((lt - step) / XF))
    dur = len(EPISODES) * step + XF
    return fade(f, ease(t / 0.5) * (1 - ease((t - (dur - 0.5)) / 0.5)))

# ---- 장면 4: 엔딩 ---------------------------------------------------------
def s_end(t, dur=6.0):
    img = blurred_bg(HERO).copy().convert("RGBA")
    img.alpha_composite(Image.new("RGBA", (W, H), NAVY + (150,)))
    lines = [
        (END[0], font("serif", "Black", 96), WHITE, H // 2 - 110),
        (END[1], font("sans", "Bold", 44), GOLD, H // 2 + 10),
        (END[2], font("sans", "Medium", 40), SOFT, H // 2 + 75),
        ("본편은 돌잔치 날 공개됩니다", font("sans", "Regular", 32), SOFT, H // 2 + 190),
    ]
    for j, (s, f, c, y) in enumerate(lines):
        k = ease((t - 0.3 - j * 0.35) / 0.7)
        l = text_layer(lambda d: d.text((W // 2, y + int(20 * (1 - k))), s, font=f, fill=c, anchor="mm"))
        img.alpha_composite(alpha_mul(l, k))
    return fade(img.convert("RGB"), ease(t / 0.6) * (1 - ease((t - (dur - 1.0)) / 1.0)))

SCENES = [
    ("01_intro", s_intro, 3.5),
    ("02_home", s_home, 9.0),
    ("03_episodes", s_episodes, len(EPISODES) * (EP_LEN - XF) + XF),
    ("04_end", s_end, 6.0),
]

def render_scene(name, fn, dur):
    os.makedirs(TMP, exist_ok=True)
    final = os.path.join(TMP, name + ".mp4")
    tmp = os.path.join(TMP, name + ".part.mp4")
    n = int(round(dur * FPS))
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                          "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "20",
                          "-preset", "veryfast", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
    for k in range(n):
        p.stdin.write(fn(k / FPS).tobytes())
    p.stdin.close()
    if p.wait() == 0:
        os.replace(tmp, final)
    else:
        sys.exit(f"render failed: {name}")
    return final

def main():
    if "--stills" in sys.argv:
        d = os.path.join(ROOT, "video", "stills"); os.makedirs(d, exist_ok=True)
        for tag, fn, t in [("intro", s_intro, 2.0), ("home", s_home, 6.0), ("ep_land", s_episodes, 3.0 * 4 + 1.5),
                           ("ep_port", s_episodes, 1.6), ("end", s_end, 3.0)]:
            fn(t).save(os.path.join(d, tag + ".jpg"), quality=88)
        print("stills ->", d); return
    only = [a for a in sys.argv[1:] if not a.startswith("-")]
    files = []
    for name, fn, dur in SCENES:
        path = os.path.join(TMP, name + ".mp4")
        if not only or name in only or not os.path.exists(path):
            print("render", name, f"{dur:.1f}s", flush=True)
            path = render_scene(name, fn, dur)
        files.append(path)
    lst = os.path.join(TMP, "list.txt")
    with open(lst, "w") as f:
        f.writelines(f"file '{p}'\n" for p in files)
    tmp = OUT[:-4] + ".part.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst,
                    "-c", "copy", "-movflags", "+faststart", tmp], check=True)
    os.replace(tmp, OUT)
    print("done ->", OUT)

if __name__ == "__main__":
    main()
