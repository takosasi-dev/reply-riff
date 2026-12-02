# tools/art/render.py が描き出した PNG を、ゲームで使う大きさにして assets/art/ に置く(README の見出しは docs/hero.png)。
# 使い方: python tools/art/pack.py <render.py の出力フォルダ> [hero.py のパス]
#   key・key-press → 208×280 のまま(鍵 104×140 の 2 倍)
#   record → 256 px のまま(題字のレコードは半径 62 px ほど。絵の幅は半径の 2.2 倍)
#   deep → 1400×800 のまま(舞台の奥の壁。.import で圧縮する)
#   hero.py(共通の見出しの合成。blendkit に入っている)を渡すと、docs/hero.png と assets/art/icon.png も作る
import subprocess
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
SRC = Path(sys.argv[1])
OUT = ROOT / "assets" / "art"
OUT.mkdir(parents=True, exist_ok=True)
FACE = {"key": "2c1e26", "key-press": "6bb8ff"}  # ui/kit.gd の鍵の色(普段・押した光)


def load(name):
    return Image.open(SRC / f"{name}.png").convert("RGBA")


def save(im, name):
    im.save(OUT / f"{name}.png", optimize=True)
    print(name, im.size, (OUT / f"{name}.png").stat().st_size)


def main():
    for n, hexcol in FACE.items():
        im = load(n)
        px = [p for p in im.crop((40, 60, 168, 220)).getdata() if p[3] > 250]
        m = [round(sum(p[i] for p in px) / len(px)) for i in range(3)]
        print(n, "上の面", m, "元の色", [int(hexcol[i:i + 2], 16) for i in (0, 2, 4)])
        save(im, n)
    save(load("record"), "record")
    save(load("deep").convert("RGB"), "deep")
    if len(sys.argv) > 2:
        hero = sys.argv[2]
        common = ["--accent", "#C8384E", "--bg", "#2B1A23,#1B1218"]
        subprocess.run([sys.executable, hero, "hero", str(SRC / "promo-hero.png"), str(ROOT / "docs" / "hero.png"), "--title", "ReplyRiff",
                        "--tag", "聞いて、同じように弾き返す", "--sub", "ブラウザで遊べる 60 秒の音のゲーム", *common], check=True)
        subprocess.run([sys.executable, hero, "icon", str(SRC / "promo-icon.png"), str(OUT / "icon.png"), "--size", "256", *common], check=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
