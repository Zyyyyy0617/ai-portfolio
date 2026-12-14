"""自绘三张 L1 静态表情图（不抓取网络素材，符合讲义素材红线）。
运行：D:/Python/myenv/Scripts/python.exe faces/draw_faces.py
输出：face_鼓励.png / face_讲解.png / face_纠错.png
"""
import os
from PIL import Image, ImageDraw, ImageFont

OUT_DIR = os.path.dirname(os.path.abspath(__file__))
SIZE = 240
FONT_PATH = "C:/Windows/Fonts/msyh.ttc"


def font(size):
    try:
        return ImageFont.truetype(FONT_PATH, size)
    except Exception:
        return ImageFont.load_default()


def draw_face(kind, bg, accent, label, badge, mouth):
    img = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    # 圆角底色卡
    d.rounded_rectangle([8, 8, SIZE - 8, SIZE - 8], radius=40, fill=bg)
    # 脸
    face = [52, 40, 188, 176]
    d.ellipse(face, fill="#FFFDF7", outline=accent, width=5)
    # 眼睛
    for cx in (88, 152):
        if kind == "讲解":
            d.arc([cx - 14, 80, cx + 14, 102], start=190, end=350, fill=accent, width=5)
        else:
            d.ellipse([cx - 8, 82, cx + 8, 98], fill=accent)
    # 眉毛
    if kind == "纠错":
        d.line([(74, 76), (102, 70)], fill=accent, width=5)
        d.line([(138, 70), (166, 76)], fill=accent, width=5)
    # 嘴：arc 需要指定角度；笑脸 0-180，平嘴直线，纠错 downward arc
    if mouth == "smile":
        d.arc([98, 104, 142, 140], start=10, end=170, fill=accent, width=6)
    elif mouth == "flat":
        d.line([(104, 124), (136, 124)], fill=accent, width=6)
    else:
        d.arc([98, 116, 142, 148], start=190, end=350, fill=accent, width=6)
    # 角标（鼓励用线条画对勾 / 讲解 ? / 纠错 !，避免字体缺字形显示成方框）
    d.ellipse([176, 20, 224, 68], fill=accent)
    if badge == "check":
        d.line([(190, 44), (198, 52), (214, 34)], fill="#FFFFFF", width=5, joint="curve")
    else:
        d.text([200, 44], badge, font=font(30), fill="#FFFFFF", anchor="mm")
    # 底部标签
    d.rounded_rectangle([64, 190, 176, 226], radius=18, fill=accent)
    d.text([120, 208], label, font=font(20), fill="#FFFFFF", anchor="mm")
    path = os.path.join(OUT_DIR, f"face_{label}.png")
    img.save(path)
    print(f"saved {path}")


draw_face("鼓励", "#FFF3D6", "#F2A93B", "鼓励", "check", "smile")
draw_face("讲解", "#E8F3FC", "#3E8ECC", "讲解", "?", "flat")
draw_face("纠错", "#FBE9E5", "#C0563F", "纠错", "!", "frown")
