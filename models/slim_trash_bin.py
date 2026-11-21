"""コーヒーメーカーの裏に置く、薄型のゴミ箱。

コーヒーかすやティーバッグを捨てる。ゴミ袋を内側に入れて、口を上端の縁に
折り返して掛けて使う。中身は袋が受け止めるので、壁と底はひし形の穴を並べた
メッシュにして材料を減らす。

上端に外側へ張り出した縁があり、折り返した袋がずり落ちないよう引っかける。
縁の下面は 45° の斜面なので、サポートなしで印刷できる。
メッシュの穴は縦長のひし形で、上側の辺も 45° より立っているのでサポートは不要。
上下の帯と縦の角は穴を開けずに残し、強度を確保する。

印刷向き: 底を下にしてそのまま印刷する。

実行: uv run models/slim_trash_bin.py
  - out/slim_trash_bin.stl と out/slim_trash_bin.step を出力
  - OCP CAD Viewer が起動していればプレビュー表示
"""

import math
from pathlib import Path

from build123d import *

# パラメータ (mm)
WIDTH = 62.4   # 60 + 1.2 × 2
DEPTH = 150  # 100 + 1.2 × 2
HEIGHT = 72    # 70 + 2.0
WALL = 1.2  # 側面の肉厚。0.4 mm ノズルで 3 周分
FLOOR = 2.0  # 底の厚み
CORNER_R = 6  # 縦の角の丸め半径 (外側)

LIP = 2.5  # 袋を引っかける縁の張り出し (片側)
LIP_H = 3  # 縁の垂直部分の高さ。この下に 45° の斜面 (高さ LIP) が付く

HOLE_W = 16  # ひし形の穴の幅
HOLE_H = 24  # ひし形の穴の高さ。幅より大きくして、上側の辺を 45° より立たせる
STRUT = 3  # 穴と穴の間の桟の太さ (辺に垂直な方向)
BAND_BOTTOM = 12  # 下端の穴を開けない帯の高さ (底面から)
BAND_TOP = 20  # 上端の穴を開けない帯の高さ (縁の上端から)
BAND_CORNER = 6  # 角の丸めの終わりから穴までの最小距離
FLOOR_MARGIN = 6  # 底の穴を開けない外周の幅 (壁の内面から)

# ひし形を斜めの格子に並べる。隣り合う穴の中心は (±PITCH_X, ±PITCH_Z) ずれる。
# 穴を相似に拡大した形を敷き詰めた配置で、桟の太さがどこでも STRUT になる。
a, b = HOLE_W / 2, HOLE_H / 2
k = 1 + STRUT * math.hypot(1 / a, 1 / b) / 2  # 穴に対する格子のセルの拡大率
PITCH_X = a * k
PITCH_Z = b * k


def lattice(u_max, v_min, v_max):
    """|u| <= u_max, v_min <= v <= v_max の範囲に収まる穴の中心を返す (u 方向は中央そろえ)。"""
    pts = []
    for j in range(int((v_max - v_min) / PITCH_Z) + 1):
        v = v_min + b + j * PITCH_Z
        if v + b > v_max:
            break
        offset = 0 if j % 2 == 0 else PITCH_X  # 1 段おきに半ピッチずらす
        n = int((u_max + offset) / (2 * PITCH_X)) + 1
        for i in range(-n, n + 1):
            u = offset + 2 * PITCH_X * i
            if abs(u) + a <= u_max:
                pts.append((u, v))
    return pts


diamond = [(a, 0), (0, b), (-a, 0), (0, -b)]

with BuildPart() as trash_bin:
    # 本体の外形
    body_h = HEIGHT - LIP_H - LIP
    with BuildSketch():
        RectangleRounded(WIDTH, DEPTH, CORNER_R)
    extrude(amount=body_h)
    # 縁の下面の 45° 斜面
    with BuildSketch(Plane.XY.offset(body_h)):
        RectangleRounded(WIDTH, DEPTH, CORNER_R)
    with BuildSketch(Plane.XY.offset(body_h + LIP)):
        RectangleRounded(WIDTH + 2 * LIP, DEPTH + 2 * LIP, CORNER_R + LIP)
    loft()
    # 縁の垂直部分
    with BuildSketch(Plane.XY.offset(body_h + LIP)):
        RectangleRounded(WIDTH + 2 * LIP, DEPTH + 2 * LIP, CORNER_R + LIP)
    extrude(amount=LIP_H)

    # 内側をくり抜く
    with BuildSketch(Plane.XY.offset(FLOOR)):
        RectangleRounded(WIDTH - 2 * WALL, DEPTH - 2 * WALL, CORNER_R - WALL)
    extrude(amount=HEIGHT, mode=Mode.SUBTRACT)

    # 長辺の壁 (前後) のメッシュ: 奥行き方向に貫通させて前後 2 枚を一度に抜く
    z_min, z_max = BAND_BOTTOM, HEIGHT - BAND_TOP
    with BuildSketch(Plane.XZ):
        with Locations(*lattice(WIDTH / 2 - CORNER_R - BAND_CORNER, z_min, z_max)):
            Polygon(*diamond)
    extrude(amount=DEPTH, both=True, mode=Mode.SUBTRACT)

    # 短辺の壁 (左右) のメッシュ: 穴は長辺の壁に当たらない範囲にだけ並ぶ
    with BuildSketch(Plane.YZ):
        with Locations(*lattice(DEPTH / 2 - CORNER_R - BAND_CORNER, z_min, z_max)):
            Polygon(*diamond)
    extrude(amount=WIDTH, both=True, mode=Mode.SUBTRACT)

    # 底のメッシュ
    floor_pts = [
        (x, y - (DEPTH / 2 - WALL - FLOOR_MARGIN))
        for x, y in lattice(WIDTH / 2 - WALL - FLOOR_MARGIN, 0, DEPTH - 2 * (WALL + FLOOR_MARGIN))
    ]
    # 縦方向の並びが中央にそろうよう、余りを半分ずつ上下に振り分ける
    if floor_pts:
        ys = [y for _, y in floor_pts]
        shift = -(max(ys) + min(ys)) / 2
        floor_pts = [(x, y + shift) for x, y in floor_pts]
    with BuildSketch():
        with Locations(*floor_pts):
            Polygon(*diamond)
    extrude(amount=FLOOR, mode=Mode.SUBTRACT)

out_dir = Path(__file__).resolve().parent.parent / "out"
out_dir.mkdir(exist_ok=True)
export_stl(trash_bin.part, out_dir / "slim_trash_bin.stl")
export_step(trash_bin.part, out_dir / "slim_trash_bin.step")
print(f"exported to {out_dir}")

from ocp_vscode import get_port, show

# ビューアが起動していなければ表示はスキップ (未起動時の show はエラーを大量に出力する)
if get_port() is not None:
    show(trash_bin)
else:
    print("OCP CAD Viewer が起動していないためプレビューをスキップ")
