# ReplyRiff の立体の絵を Blender で描き出す。共通の部品は同じフォルダの blendkit.py(絵柄を他のゲームとそろえる写し)。
# 使い方: blender --background --factory-startup --python tools/art/render.py -- <出力フォルダ> [game|promo|all]
# 出る物(PNG・背景は透明)。このあと python tools/art/pack.py <出力フォルダ> が assets/art/ と docs/ に置く。
#   key.png / key-press.png  鍵(104×140 の鍵 1 つ。普段の色と、押した青)。刻印・手がかりの縁・下の段はコードが描く
#   record.png              レコード 1 枚(題字・結果の回った回)。回りの光の筋はコードが重ねる
#   deep.png                舞台の奥の壁(1400×800。煉瓦とアンプ。壁の上に薄く敷く)
#   promo-hero.png / promo-icon.png  README の見出しとアイコンの題材(hero.py が背景と字を敷く)
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy  # noqa: E402
import blendkit as K  # noqa: E402

OUT = K.ARGS[0] if K.ARGS else "."
WHAT = K.ARGS[1] if len(K.ARGS) > 1 else "all"
os.makedirs(OUT, exist_ok=True)

# ui/kit.gd の色
C_KEY = "#2c1e26"
C_PRESS = "#6bb8ff"
C_CRIMSON = "#c8384e"
C_SPOT = "#fff1dc"
C_FLOOR = "#120c10"
KW, KH = 1.04, 1.40  # 鍵の大きさ(1 単位 = 100 px)


def keycap(name, hexcol, loc=(0, 0, 0), s=1.0, lying=False):
    """角の丸い鍵: 下の縁の箱と、少し小さい上の面(手前 -Y が上の面)。"""
    m = K.material(name, hexcol, rough=0.4, coat=0.4)
    K.bump(m, scale=30.0, strength=0.04)
    base = K.rbox(name + "_b", KW * s, KH * s, 0.22 * s, 0.11 * s, (0, 0.11 * s, 0), m, seg=5)
    top = K.rbox(name + "_t", (KW - 0.1) * s, (KH - 0.1) * s, 0.2 * s, 0.13 * s, (0, -0.06 * s, 0.015 * s), m, seg=6)
    for o in (base, top):
        if lying:
            o.location = (o.location[0], o.location[2], -o.location[1] + 0.22 * s)  # 下の縁が床(z = 0)に乗る
            o.rotation_euler = (math.radians(-90), 0, 0)
        o.location = (o.location[0] + loc[0], o.location[1] + loc[1], o.location[2] + loc[2])
    return base, top


def render_keys():
    # 光の強さは鍵ごと: 上の面の平均が元の色の定数に近くなる値(pack.py が測って出す)
    for name, col, sun in (("key", C_KEY, 3.6), ("key-press", C_PRESS, 6.0)):
        sc = K.reset(96)
        K.world(sc, "#6e5a62", "#0e090c", 0.6)
        K.sun_light(sun, (38, 0, -32), "#fff6ea")
        keycap(name, col)
        K.ortho_cam(sc, KW, (208, 280), (0, 0))
        K.render(sc, f"{OUT}/{name}.png")


def record(loc=(0, 0, 0), r=1.0, rot=(90, 0, 0)):
    vinyl = K.material("vinyl", "#161014", rough=0.22, coat=0.6)
    # 溝: 細かい同心の輪の凹凸
    nt = vinyl.node_tree
    tc = nt.nodes.new("ShaderNodeTexCoord")
    grad = nt.nodes.new("ShaderNodeTexGradient")
    grad.gradient_type = "SPHERICAL"
    wave = nt.nodes.new("ShaderNodeTexWave")
    wave.wave_type = "RINGS"
    wave.inputs["Scale"].default_value = 18.0 / r
    wave.inputs["Distortion"].default_value = 0.0
    nt.links.new(tc.outputs["Object"], wave.inputs["Vector"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.08
    nt.links.new(wave.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], nt.nodes["Principled BSDF"].inputs["Normal"])
    label = K.material("label", C_CRIMSON, rough=0.55)
    hole = K.material("hole", C_SPOT, rough=0.4)
    rx = [math.radians(a) for a in rot]
    for o in (K.cyl("disc", r, 0.04 * r, (0, 0, 0), (0, 0, 0), vinyl, verts=128, bevel=0.012 * r),
              K.cyl("label", 0.34 * r, 0.05 * r, (0, 0, 0), (0, 0, 0), label, verts=96),
              K.cyl("hole", 0.07 * r, 0.06 * r, (0, 0, 0), (0, 0, 0), hole, verts=32)):
        o.rotation_euler = rx
        o.location = loc


def render_record():
    sc = K.reset(96)
    K.world(sc, "#6e5a62", "#0e090c", 0.7)
    K.studio(1.2, 1.0, "#ffe0c8")
    record()
    K.ortho_cam(sc, 2.2, (256, 256), (0, 0))
    K.render(sc, f"{OUT}/record.png")


# ---- 舞台の奥の壁(1 単位 = 100 px。14 × 8 単位。床の線は y 640 = 上から 6.4 + 余り 0.4) ----
def deep():
    sc = K.reset(64)
    K.world(sc, "#6e5a62", "#0e090c", 0.45)
    K.sun_light(2.4, (35, 0, -25), "#ffe6cc")
    rnd = random.Random(5)
    mortar = K.material("mortar", "#1a1014", rough=0.95)
    K.rbox("back", 14.4, 8.4, 0.2, 0.0, (7.0, 0.3, -4.0), mortar)
    looks = []
    for i, c in enumerate(("#5e3a3c", "#553437", "#683f40", "#4d3033")):
        m = K.material(f"brick{i}", c, rough=0.85)
        K.bump(m, scale=6.0, strength=0.4, detail=6.0)
        looks.append(m)
    bw, bh = 0.9, 0.32
    rows = int(7.0 / bh) + 1
    for row in range(rows):
        z = -bh / 2 - row * bh
        x = -bw / 2 if row % 2 else 0.0
        while x < 14.0 + bw:
            o = K.rbox(f"b{row}_{x:.2f}", bw - 0.05, bh - 0.05, 0.3, 0.04, (x + bw / 2, rnd.uniform(-0.02, 0.02), z), rnd.choice(looks), seg=2)
            o.rotation_euler = (0, math.radians(rnd.uniform(-0.6, 0.6)), 0)
            x += bw
    # 床(y 640 から下)
    K.rbox("floor", 14.4, 1.8, 3.0, 0.0, (7.0, -1.2, -6.4 - 0.9), K.material("floor", "#24161e", rough=0.7))
    # アンプ 2 台(左右)と、真ん中奥のドラム
    cab = K.material("cab", "#1c1418", rough=0.6, coat=0.2)
    cloth = K.material("cloth", "#2e2328", rough=0.95)
    K.bump(cloth, scale=80.0, strength=0.3)
    cone = K.material("cone", "#0f0a0c", rough=0.7)
    metal = K.material("metal", "#b9a99c", rough=0.3, metallic=1.0)
    for ax in (2.2, 11.8):
        K.rbox(f"amp{ax}", 2.0, 2.6, 0.9, 0.08, (ax, -0.6, -6.4 + 1.3), cab, seg=3)
        K.rbox(f"grill{ax}", 1.8, 2.3, 0.1, 0.03, (ax, -1.06, -6.4 + 1.25), cloth, seg=2)
        for dx, dz in ((-0.45, 0.6), (0.45, 0.6), (-0.45, -0.5), (0.45, -0.5)):
            K.cyl(f"c{ax}{dx}{dz}", 0.36, 0.06, (ax + dx, -1.1, -6.4 + 1.25 + dz), (90, 0, 0), cone, verts=48, bevel=0.02)
            K.cyl(f"d{ax}{dx}{dz}", 0.1, 0.08, (ax + dx, -1.12, -6.4 + 1.25 + dz), (90, 0, 0), metal, verts=24)
    shell = K.material("shell", "#7a2432", rough=0.35, coat=0.6)
    head = K.material("head", "#d8cfc2", rough=0.6)
    K.cyl("kick", 0.95, 0.6, (7.0, -1.2, -6.4 + 0.95), (90, 0, 0), shell, bevel=0.04)
    K.cyl("kickhead", 0.82, 0.62, (7.0, -1.22, -6.4 + 0.95), (90, 0, 0), head)
    for dx, h in ((-1.4, 1.5), (1.4, 1.6)):
        K.cyl(f"tom{dx}", 0.45, 0.4, (7.0 + dx, -0.9, -6.4 + h), (75, 0, 0), shell, bevel=0.03)
        K.cyl(f"stand{dx}", 0.03, h + 0.6, (7.0 + dx * 1.3, -0.7, -6.4 + (h + 0.6) / 2), (0, 0, 0), metal, verts=12)
        K.cyl(f"cym{dx}", 0.6, 0.02, (7.0 + dx * 1.3, -0.7, -6.4 + h + 0.6), (12, 0, 0), metal, verts=64)
    K.ortho_cam(sc, 14.0, (1400, 800), (7.0, -4.0))
    K.render(sc, f"{OUT}/deep.png")


# ---- README とアイコンの題材(blendkit の hero_scene。床 z = 0 の上、原点のまわり) ----
def letter(ch, loc, size, mat):
    o = K.text3d(f"L{ch}{loc[0]:.2f}", ch, size, 0.02, loc, mat)
    o.rotation_euler = (0, 0, 0)  # 上の面に寝かせる
    return o


def promo():
    # 見出し: 立てかけたレコードと、床に並べた鍵 4 つ(A S D F)。1 つ(D)は押した青
    sc = K.hero_scene("hero", accent=C_CRIMSON, tilt=32.0, dist=11.5)
    for li in bpy.data.lights:
        li.energy *= 0.7
    record((1.25, 1.0, 1.05), 1.0, (78, 0, -8))
    ink = K.material("ink", "#f4e9da", rough=0.5)
    dark = K.material("darkink", "#120c10", rough=0.5)
    s = 0.7
    for i, ch in enumerate("ASDF"):
        x = -0.85 + i * 0.82
        col = C_PRESS if ch == "D" else C_KEY
        keycap(f"k{ch}", col, (x, -0.7, 0.0), s, lying=True)
        letter(ch, (x, -0.62, 0.38 * s + 0.01), 0.36, dark if ch == "D" else ink)
    K.render(sc, f"{OUT}/promo-hero.png")
    # アイコン: 少し傾けたレコード
    sc = K.hero_scene("icon", accent=C_CRIMSON, tilt=30.0)
    for li in bpy.data.lights:
        li.energy *= 0.7
    record((0.0, 0.0, 1.1), 1.15, (70, 0, -12))
    K.render(sc, f"{OUT}/promo-icon.png")


if WHAT in ("game", "all"):
    render_keys()
    render_record()
    deep()
if WHAT in ("promo", "all"):
    promo()
