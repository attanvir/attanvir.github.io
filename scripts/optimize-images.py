# Уменьшает картинки сайта, чтобы он быстро открывался с первого раза.
#   — обложки в site/img/books: не шире 640 px, JPEG ~78 качества с построчной загрузкой.
#     Файл меняется на месте, имена и ссылки остаются прежними. Уже уменьшенные не трогает.
#   — из больших PNG делает лёгкие WebP той ширины, в которой их показывает сайт:
#     logo-mark.webp (шапка и подвал), calligraphy.webp (первый экран), divider.webp (орнамент),
#     hero-book.webp (фото на первом экране).
# Запуск: python scripts/optimize-images.py. Его же вызывает GitHub Actions перед публикацией,
# так что новую обложку можно класть как есть.
from pathlib import Path
from PIL import Image, ImageFilter

IMG = Path(__file__).resolve().parent.parent / "site" / "img"
COVER_W = 640  # карточка в каталоге до ~320 px шириной, x2 для чётких экранов


def kb(p):
    return f"{p.stat().st_size / 1024:.0f} КБ"


def covers():
    for p in sorted((IMG / "books").glob("*.jpg")):
        im = Image.open(p)
        if im.width <= COVER_W and p.stat().st_size < 130 * 1024:
            continue  # уже лёгкая
        before = kb(p)
        im = im.convert("RGB")
        if im.width > COVER_W:
            im = im.resize((COVER_W, round(im.height * COVER_W / im.width)), Image.LANCZOS)
        im.save(p, "JPEG", quality=78, optimize=True, progressive=True)
        print(f"{p.name}: {before} -> {kb(p)}")


def webp(src, dst, width, quality, blur=0):
    src, dst = IMG / src, IMG / dst
    if dst.exists() and dst.stat().st_mtime >= src.stat().st_mtime:
        return
    im = Image.open(src)
    im = im.convert("RGBA" if im.mode in ("RGBA", "LA", "P") else "RGB")
    if im.width > width:
        im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    if blur:
        im = im.filter(ImageFilter.GaussianBlur(blur))
    im.save(dst, "WEBP", quality=quality, method=6)
    print(f"{dst.name}: {kb(src)} -> {kb(dst)} ({im.width}x{im.height})")


if __name__ == "__main__":
    covers()
    webp("calligraphy.png", "logo-mark.webp", 104, 90)    # показ 52 px
    webp("calligraphy.png", "calligraphy.webp", 920, 85)  # показ до 460 px
    webp("divider.png", "divider.webp", 720, 85)          # показ до 340 px
    webp("hero-book.jpg", "hero-book.webp", 1100, 55, blur=1)  # фон под затемнением, лёгкое размытие не видно
