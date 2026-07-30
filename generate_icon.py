import sys
import os

"""
Foydalanish: python3 generate_icon.py <telegram-src papkasi> <bitta harf, masalan 'A'>

Rasmiy Telegram logotipidan (oq qog'oz samolyot, ko'k doira) FOYDALANMASLIK
uchun oddiy, o'zimizga xos ikonka yaratadi va barcha mipmap-* papkalaridagi
ic_launcher.png / ic_launcher_round.png fayllarini shu bilan almashtiradi.

Talab qiladi: Pillow (pip install pillow)
"""

try:
    from PIL import Image, ImageDraw, ImageFont
except ImportError:
    print("XATO: Pillow o'rnatilmagan. Avval: pip install pillow")
    sys.exit(1)

src_root = sys.argv[1]
letter = sys.argv[2] if len(sys.argv) > 2 else "A"

# Rasmiy Telegram ranglaridan (ko'k/oq samolyot) atayin farqli sxema
BG_COLOR = (0, 121, 107)   # teal
FG_COLOR = (255, 255, 255)

DENSITY_SIZES = {
    "mipmap-mdpi": 48,
    "mipmap-hdpi": 72,
    "mipmap-xhdpi": 96,
    "mipmap-xxhdpi": 144,
    "mipmap-xxxhdpi": 192,
}


def make_icon(size: int) -> Image.Image:
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    draw.ellipse([0, 0, size - 1, size - 1], fill=BG_COLOR)

    try:
        font = ImageFont.truetype("DejaVuSans-Bold.ttf", int(size * 0.55))
    except Exception:
        font = ImageFont.load_default()

    bbox = draw.textbbox((0, 0), letter, font=font)
    text_w = bbox[2] - bbox[0]
    text_h = bbox[3] - bbox[1]
    draw.text(
        ((size - text_w) / 2 - bbox[0], (size - text_h) / 2 - bbox[1]),
        letter,
        fill=FG_COLOR,
        font=font,
    )
    return img


res_root = os.path.join(src_root, "TMessagesProj", "src", "main", "res")
if not os.path.isdir(res_root):
    print(f"XATO: {res_root} topilmadi.")
    sys.exit(1)

placed = 0
for density_dir, size in DENSITY_SIZES.items():
    target_dir = os.path.join(res_root, density_dir)
    if not os.path.isdir(target_dir):
        continue
    icon = make_icon(size)
    for fname in ("ic_launcher.png", "ic_launcher_round.png"):
        target_path = os.path.join(target_dir, fname)
        icon.save(target_path, "PNG")
        placed += 1

if placed == 0:
    print("OGOHLANTIRISH: hech qanday mipmap-* papka topilmadi - ikonka almashtirilmadi. "
          "Ilova rasmiy Telegram ikonkasi bilan chiqishi mumkin, buni qo'lda tekshiring.")
    sys.exit(1)
else:
    print(f"{placed} ta ikonka fayli o'z ikonkamiz bilan almashtirildi.")
