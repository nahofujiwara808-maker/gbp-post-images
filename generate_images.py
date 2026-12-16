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

# Explicit phrase boundaries for long titles; no arbitrary line wrapping.
BREAKS = {
    "相続登記を後回しにしない": "相続登記を\n後回しにしない",
    "住所が異なる登記名義人": "住所が異なる\n登記名義人",
    "出生から死亡までの戸籍": "出生から死亡までの\n戸籍",
    "財産が後から見つかった": "財産が後から\n見つかった",
    "遺言書を作るタイミング": "遺言書を作る\nタイミング",
    "財産の整理から始める遺言": "財産の整理から\n始める遺言",
    "相続放棄を考えている方へ": "相続放棄を\n考えている方へ",
    "複数の銀行の相続手続き": "複数の銀行の\n相続手続き",
    "司法書士に相談する前に": "司法書士に\n相談する前に",
}

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--logo", default="assets/logo.png")
    p.add_argument("--font", required=True)
    p.add_argument("--output", default="generated")
    args = p.parse_args()
    logo = Image.open(args.logo).convert("RGBA")
    logo = logo.crop(logo.getchannel("A").getbbox())
    scale = min(260 / logo.width, 145 / logo.height)
    logo = logo.resize((round(logo.width * scale), round(logo.height * scale)), Image.Resampling.LANCZOS)
    posts = json.loads(Path("titles.json").read_text(encoding="utf-8"))
    out = Path(args.output)
    out.mkdir(parents=True, exist_ok=True)
    for i, post in enumerate(posts, 1):
        bg, fg = COLORS[post["category"]]
        image = Image.new("RGB", (1200, 900), bg)
        draw = ImageDraw.Draw(image)
        small = ImageFont.truetype(args.font, 42)
        draw.text((100, 100), post["category"], font=small, fill=fg)
        headline = BREAKS.get(post["title"], post["title"])
        assert headline.replace("\n", "") == post["title"]
        lines = headline.splitlines()
        for size in range(86, 39, -2):
            font = ImageFont.truetype(args.font, size)
            if all(draw.textlength(line, font=font) <= 960 for line in lines):
                break
        else:
            raise ValueError("Title too wide: " + post["title"])
        draw.multiline_text((600, 420), headline, font=font,
                            fill=fg, anchor="mm", align="center", spacing=24)
        image.paste(logo, ((1200-logo.width)//2, 770-logo.height//2), logo)
        image.save(out / f"{i:03d}.jpg", quality=95, optimize=True)

if __name__ == "__main__":
    main()
