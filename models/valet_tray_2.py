"""小物トレーの別バージョン。奥行きは valet_tray.py と同じ 140 mm で、
入れる物の寸法からくぼみの配置と横幅を決める。

上から見た配置 (下が手前):

    +-----------+------+--------+
    |           |  A   |        |
    |           |      | イヤホ |
    |     C     +------+ ンケー |
    |           |      |  ス    |
    |           |  B   +--------+
    |           |      |  小物  |
    +-----------+------+--------+

入れる物 (横 × 縦):
    A: 36 × 62 mm
    B: 26 × 55 mm
    C: 69 × 114 mm
    イヤホンケース: 直径 40 mm、長さ 86 mm のカプセル形

A〜C は物の寸法に片側 CLEARANCE を足した長方形のくぼみ。同じ列のくぼみは
横幅をそろえ、列の奥行きいっぱいに広げる。
イヤホンケースは寝かせて置く。くぼみはカプセル形を底板の上面まで沈めた形で、
ケースの丸みに沿って転がらない。余った手前は小物用のくぼみにする。
長方形のくぼみの底の縁は丸めて、すくい出しやすくする。

印刷向き: 底を下にしてそのまま印刷する。

実行: uv run models/valet_tray_2.py
  - out/valet_tray_2.stl と out/valet_tray_2.step を出力
  - OCP CAD Viewer が起動していればプレビュー表示
"""

import math
from pathlib import Path

from build123d import *

# パラメータ (mm)
TRAY_D = 140  # 奥行き (Y)。横幅は中身から決まる
HEIGHT = 17  # 高さ
FLOOR = 2  # くぼみの底の厚み
RIM = 3  # 外周の壁の厚み
DIVIDER = 3  # くぼみの間の仕切りの厚み
CORNER_R = 8  # 外形の縦の角の丸め
POCKET_R = 5  # 長方形のくぼみの縦の角の丸め
POCKET_FILLET = 4  # 長方形のくぼみの底の縁の丸め
TOP_FILLET = 1  # 上面の縁の丸め
CLEARANCE = 1.5  # 物とくぼみのすき間 (片側)

A = (36, 62)  # 横, 縦
B = (26, 55)
C = (69, 114)
EARPHONE_D = 40  # イヤホンケースの直径
EARPHONE_L = 86  # イヤホンケースの長さ (両端の丸みを含む)

pocket_depth = HEIGHT - FLOOR
inner_d = TRAY_D - 2 * RIM
y_front, y_back = -inner_d / 2, inner_d / 2


def fit(size):
    return size[0] + 2 * CLEARANCE, size[1] + 2 * CLEARANCE


a_w, a_d = fit(A)
b_w, b_d = fit(B)
c_w, c_d = fit(C)
cap_r = EARPHONE_D / 2 + CLEARANCE  # イヤホンくぼみの半径
cap_l = EARPHONE_L + 2 * CLEARANCE  # イヤホンくぼみの長さ
cap_w = 2 * cap_r  # イヤホンの列の横幅

# 各列が奥行きに収まるか確認する
for name, need in [("C", c_d), ("A + B", a_d + DIVIDER + b_d), ("イヤホン", cap_l)]:
    if need > inner_d:
        raise ValueError(f"{name} の列が奥行きに収まらない ({need:.1f} > {inner_d:.1f} mm)")

col_w = [c_w, max(a_w, b_w), cap_w]
inner_w = sum(col_w) + DIVIDER * (len(col_w) - 1)
tray_w = inner_w + 2 * RIM
x0 = -inner_w / 2
col_x = [x0, x0 + col_w[0] + DIVIDER, x0 + col_w[0] + col_w[1] + 2 * DIVIDER]

# 長方形のくぼみ: (名前, 左端 X, 手前端 Y, 横幅, 奥行き)
# A と B は列の奥行きの余りを半分ずつ足す
ab_extra = (inner_d - (a_d + DIVIDER + b_d)) / 2
a_d2, b_d2 = a_d + ab_extra, b_d + ab_extra
cap_front = y_back - cap_l  # イヤホンくぼみの手前端
misc_d = cap_front - DIVIDER - y_front
pockets = [
    ("C", col_x[0], y_front, col_w[0], inner_d),
    ("A", col_x[1], y_back - a_d2, col_w[1], a_d2),
    ("B", col_x[1], y_front, col_w[1], b_d2),
]
if misc_d >= 2 * POCKET_R:
    pockets.append(("小物", col_x[2], y_front, col_w[2], misc_d))

print(f"トレー: {tray_w:.1f} x {TRAY_D} x {HEIGHT} mm")
for name, px, py, w, d in pockets:
    print(f"{name}: {w:.1f} x {d:.1f} mm")
cap_top_w = 2 * math.sqrt(cap_r**2 - (cap_r - pocket_depth) ** 2) if pocket_depth < cap_r else cap_w
print(f"イヤホン: 半径 {cap_r:.1f}, 長さ {cap_l:.1f} mm (上面での開口幅 {cap_top_w:.1f} mm)")

with BuildPart() as tray:
    with BuildSketch():
        RectangleRounded(tray_w, TRAY_D, CORNER_R)
    extrude(amount=HEIGHT)
    fillet(tray.edges().group_by(Axis.Z)[-1], radius=TOP_FILLET)

    with BuildSketch(Plane.XY.offset(FLOOR)):
        for _, px, py, w, d in pockets:
            with Locations((px + w / 2, py + d / 2)):
                RectangleRounded(w, d, POCKET_R)
    extrude(amount=pocket_depth, mode=Mode.SUBTRACT)
    pocket_bottom = [e for e in tray.edges() if abs(e.center().Z - FLOOR) < 1e-3 and e.bounding_box().size.Z < 1e-3]
    fillet(pocket_bottom, radius=POCKET_FILLET)

    # イヤホンケースのくぼみ: Y 方向に寝かせたカプセル形を、最下点が底板の上面に来るよう沈める
    # (長方形のくぼみの底を丸めた後に抜く。カプセルの継ぎ目の辺を丸めの対象に含めないため)
    cap_cx = col_x[2] + cap_w / 2
    cap_cy = y_back - cap_l / 2
    cap_cz = FLOOR + cap_r
    straight = cap_l - 2 * cap_r
    with Locations((cap_cx, cap_cy, cap_cz)):
        Cylinder(cap_r, straight, rotation=(90, 0, 0), mode=Mode.SUBTRACT)
    with Locations((cap_cx, cap_cy - straight / 2, cap_cz), (cap_cx, cap_cy + straight / 2, cap_cz)):
        Sphere(cap_r, mode=Mode.SUBTRACT)

out_dir = Path(__file__).resolve().parent.parent / "out"
out_dir.mkdir(exist_ok=True)
export_stl(tray.part, out_dir / "valet_tray_2.stl")
export_step(tray.part, out_dir / "valet_tray_2.step")
print(f"exported to {out_dir}")

from ocp_vscode import get_port, show

# ビューアが起動していなければ表示はスキップ (未起動時の show はエラーを大量に出力する)
if get_port() is not None:
    show(tray)
else:
    print("OCP CAD Viewer が起動していないためプレビューをスキップ")
