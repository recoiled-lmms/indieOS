#!/usr/bin/env python3
"""Regenerate every indieOS graphic (needs Pillow; a DejaVu font if present).

Usage: python3 scripts/generate_assets.py [chroot-includes-dir]
"""
import math
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(sys.argv[1] if len(sys.argv) > 1 else
            Path(__file__).resolve().parent.parent / "config/includes.chroot")
INK, PANEL, TEXT = (20, 18, 31), (46, 41, 69), (242, 240, 250)
AMBER, VIOLET = (255, 178, 56), (123, 97, 255)


def out(rel):
    path = ROOT / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    return path


def font(size):
    try:
        return ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", size)
    except OSError:
        return ImageFont.load_default(size)


def logo(size):
    """A lowercase i built from two solids: a diamond dot over a slanted stem."""
    s = size * 4
    img = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    pt = lambda pts: [(x * s, y * s) for x, y in pts]
    d.polygon(pt([(.50, .04), (.68, .22), (.50, .40), (.32, .22)]), fill=AMBER)
    d.polygon(pt([(.34, .47), (.66, .47), (.66, .96), (.34, .82)]), fill=VIOLET)
    return img.resize((size, size), Image.LANCZOS)


def wordmark(img, cy, size):
    d = ImageDraw.Draw(img)
    f = font(size)
    w = d.textlength("indieOS", font=f)
    d.text(((img.width - w) / 2, cy), "indieOS", font=f, fill=TEXT)


def backdrop(w, h, base):
    """Flat ground with an isometric line field fading in from the bottom."""
    img = Image.new("RGB", (w, h), base)
    d = ImageDraw.Draw(img)
    step = h // 12
    rise = math.tan(math.radians(30))
    for i in range(-20, 40):
        y = i * step
        for y0, y1 in ((y, y + w * rise), (y + w * rise, y)):
            d.line([(0, y0), (w, y1)], fill=PANEL, width=max(1, h // 1000))
    fade = Image.linear_gradient("L").resize((w, h)).point(lambda v: int(v * .55))
    return Image.composite(img, Image.new("RGB", (w, h), base), fade)


def branded(w, h, base):
    img = backdrop(w, h, base)
    mark = logo(h // 5)
    img.paste(mark, ((w - mark.width) // 2, int(h * .12)), mark)
    wordmark(img, int(h * .34), h // 14)
    return img


branded(1920, 1080, INK).save(out("usr/share/backgrounds/indieos/wallpaper.png"))

# GRUB: logo sits above the menu area.
branded(1280, 960, INK).save(out("usr/share/grub/themes/indieos/background.png"))
out("usr/share/grub/themes/indieos/theme.txt").write_text('''title-text: ""
desktop-image: "background.png"
desktop-color: "#14121f"
terminal-font: "Unifont Regular 16"
+ boot_menu {
  left = 25%
  top = 50%
  width = 50%
  height = 32%
  item_font = "Unifont Regular 16"
  item_color = "#a9a4c2"
  selected_item_color = "#ffb238"
  item_height = 28
  item_spacing = 8
}
+ progress_bar {
  id = "__timeout__"
  left = 35%
  top = 88%
  width = 30%
  height = 6
  fg_color = "#ffb238"
  bg_color = "#2e2945"
  border_color = "#2e2945"
  show_text = false
}
''')

# Plymouth: black background, logo, rotating ring of dots.
ply = "usr/share/plymouth/themes/indieos"
splash = Image.new("RGBA", (360, 260), (0, 0, 0, 0))
mark = logo(160)
splash.paste(mark, (100, 0), mark)
wordmark(splash, 180, 48)
splash.save(out(f"{ply}/logo.png"))
for n in range(12):
    s = 256
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for k in range(12):
        a = 2 * math.pi * (n - k) / 12
        x, y = s / 2 + 96 * math.cos(a), s / 2 + 96 * math.sin(a)
        d.ellipse([x - 16, y - 16, x + 16, y + 16], fill=AMBER + (int(255 * (1 - k / 13)),))
    im.resize((64, 64), Image.LANCZOS).save(out(f"{ply}/spin-{n}.png"))
out(f"{ply}/indieos.plymouth").write_text('''[Plymouth Theme]
Name=indieOS
Description=indieOS logo and spinner
ModuleName=script

[script]
ImageDir=/usr/share/plymouth/themes/indieos
ScriptFile=/usr/share/plymouth/themes/indieos/indieos.script
''')
out(f"{ply}/indieos.script").write_text('''Window.SetBackgroundTopColor(0, 0, 0);
Window.SetBackgroundBottomColor(0, 0, 0);
logo.image = Image("logo.png");
logo.sprite = Sprite(logo.image);
logo.sprite.SetX((Window.GetWidth() - logo.image.GetWidth()) / 2);
logo.sprite.SetY(Window.GetHeight() / 2 - logo.image.GetHeight() * 0.75);
for (i = 0; i < 12; i++) frames[i] = Image("spin-" + i + ".png");
spin = Sprite();
spin.SetX((Window.GetWidth() - 64) / 2);
spin.SetY(Window.GetHeight() / 2 + 130);
tick = 0;
fun refresh() { spin.SetImage(frames[Math.Int(tick / 4) % 12]); tick++; }
Plymouth.SetRefreshFunction(refresh);
fun ask(prompt, bullets) {
    text = Image.Text(prompt + " " + String(bullets), 1, 1, 1);
    q = Sprite(text);
    q.SetPosition((Window.GetWidth() - text.GetWidth()) / 2, Window.GetHeight() - 80, 10);
    global.q = q;
}
fun password(prompt, count) {
    stars = "";
    for (i = 0; i < count; i++) stars += "*";
    ask(prompt, stars);
}
Plymouth.SetDisplayPasswordFunction(password);
''')

# Icons (PNG for Calamares, SVG for the theme).
for name in ("logo.png", "welcome.png"):
    logo(256).save(out(f"etc/calamares/branding/indieos/{name}"))
svg = ('<svg xmlns="http://www.w3.org/2000/svg" width="128" height="128" viewBox="0 0 128 128">'
       '<rect width="128" height="128" rx="26" fill="#14121f"/>{}</svg>\n')
icons = {
    "indieos": '<path d="M64 16l20 20-20 20-20-20z" fill="#ffb238"/><path d="M46 64h36v50L46 98z" fill="#7b61ff"/>',
    "indieos-game-mode": '<rect x="18" y="40" width="92" height="52" rx="26" fill="#7b61ff"/>'
                         '<path d="M36 66h24M48 54v24" stroke="#f2f0fa" stroke-width="8"/>'
                         '<circle cx="86" cy="58" r="6" fill="#ffb238"/><circle cx="76" cy="74" r="6" fill="#ffb238"/>',
    "indieos-desktop-mode": '<rect x="20" y="26" width="88" height="60" rx="6" fill="none" stroke="#7b61ff" stroke-width="8"/>'
                            '<path d="M48 106h32M64 88v16" stroke="#7b61ff" stroke-width="8"/>'
                            '<path d="M48 44l28 14-12 3-6 12z" fill="#ffb238"/>',
}
for name, body in icons.items():
    out(f"usr/share/icons/hicolor/scalable/apps/{name}.svg").write_text(svg.format(body))
print("assets written to", ROOT)
