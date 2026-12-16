"""Generate branded JPGs locally. Requires Pillow and a Japanese font."""
import argparse
import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

COLORS = {
    "相続登記": ("#E8E4D9", "#343D36"),
    "遺産分割・戸籍": ("#E8E4D9", "#343D36"),
    "遺言書": ("#DCE6DF", "#344D43"),
    "相続放棄": ("#E1E6EC", "#304254"),
    "預貯金・相続手続き": ("#E8E4D9", "#343D36"),
    "成年後見": ("#D9DFD1", "#354238"),
    "家族信託": ("#EBDDD5", "#59443C"),
    "不動産登記": ("#E1E6EC", "#304254"),
    "商業登記": ("#DCE2EB", "#303B4A"),
    "事務所案内": ("#F4F0E8", "#343D36"),
}

def wrap(draw, text, font, width):
    lines, line = [], ""
    for char in text:
        if line and draw.textlength(line + char, font=font) > width:
            lines.append(line)
            line = char
        else:
            line += char
    if line:
        lines.append(line)
    return lines

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--logo", default="assets/logo.png")
    p.add_argument("--font", required=True)
    p.add_argument("--output", default="generated")
    args = p.parse_args()
    logo = Image.open(args.logo).convert("RGBA")
    logo.thumbnail((360, 130), Image.Resampling.LANCZOS)
    posts = json.loads(Path("titles.json").read_text(encoding="utf-8"))
    out = Path(args.output)
    out.mkdir(parents=True, exist_ok=True)
    for i, post in enumerate(posts, 1):
        bg, fg = COLORS[post["category"]]
        image = Image.new("RGB", (1200, 900), bg)
        draw = ImageDraw.Draw(image)
        small = ImageFont.truetype(args.font, 42)
        draw.text((100, 100), post["category"], font=small, fill=fg)
        for size in range(86, 39, -2):
            font = ImageFont.truetype(args.font, size)
            lines = wrap(draw, post["title"], font, 960)
            if len(lines) <= 3:
                break
        draw.multiline_text((600, 420), "\n".join(lines), font=font,
                            fill=fg, anchor="mm", align="center", spacing=24)
        image.paste(logo, ((1200-logo.width)//2, 770-logo.height//2), logo)
        image.save(out / f"{i:03d}.jpg", quality=95, optimize=True)

if __name__ == "__main__":
    main()
