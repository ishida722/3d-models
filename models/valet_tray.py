"""財布・鍵・マルチツールを入れる小物トレー。

上から見た配置 (下が手前):

    +--------+--------+----+------+
    |        |        |    | 小物 |
    |  鍵    |  財布  | ツ | (浅) |
    |        |        | |  +-||---+
    |        |        | ル |      |
    |        +--------+----+ Plaud|
    |        |  小物 (手前)  | (浅) |
    +--------+---------------+------+

鍵・財布・マルチツール・Plaud NotePin S のくぼみは、指定の寸法に片側 CLEARANCE の
遊びを足した大きさにする。余った場所は小物用のくぼみにする。
Plaud NotePin S は平たいカプセル形なので、上から見て両端が半円の長円形のくぼみにする。
平たくて深いくぼみだと指が入らずつまめないため、このくぼみは浅くして本体を上へ出す。
Plaud の奥の小物用くぼみも同じ深さにし、Plaud の頭 (奥側の端) から幅 GROOVE_W の溝で
つなぐ。溝には Plaud のペンダントパーツが収まる。
くぼみの底の縁は丸めて、鍵や小銭を指ですくい出しやすくする。
くぼみは財布の厚みより浅くして、財布の上側がトレーから出るのでつかみやすい。

印刷向き: 底を下にしてそのまま印刷する。

実行: uv run models/valet_tray.py
  - out/valet_tray.stl と out/valet_tray.step を出力
  - OCP CAD Viewer が起動していればプレビュー表示
"""

from pathlib import Path

from build123d import *

# パラメータ (mm)
TRAY_W = 220  # 横幅 (X)
TRAY_D = 140  # 奥行き (Y)
HEIGHT = 17  # 高さ
FLOOR = 2  # くぼみの底の厚み
RIM = 3  # 外周の壁の厚み
DIVIDER = 3  # くぼみの間の仕切りの厚み
CORNER_R = 8  # 外形の縦の角の丸め
POCKET_R = 5  # くぼみの縦の角の丸め
POCKET_FILLET = 4  # くぼみの底の縁の丸め (すくい出しやすくする)
TOP_FILLET = 1  # 上面の縁の丸め
CLEARANCE = 1.5  # 指定の寸法に足す遊び (片側)。出し入れしやすくする

KEY_W = 80  # 鍵のくぼみの横幅。奥行きはトレーいっぱい
WALLET_W = 70  # 財布のくぼみの横幅
WALLET_D = 105  # 財布のくぼみの奥行き
TOOL_W = 22  # マルチツールのくぼみの横幅
TOOL_D = 105  # マルチツールのくぼみの奥行き (財布とそろえて奥側に置く)
PIN_W = 21  # Plaud NotePin S の幅
PIN_L = 50  # Plaud NotePin S の長さ (両端の丸みを含む)
PIN_DEPTH = 6  # Plaud のくぼみの深さ。本体の厚みより浅くして、上に出た部分をつまむ
PIN_FILLET = 2  # Plaud のくぼみの底の縁の丸め
GROOVE_W = 7  # Plaud の頭と奥の小物用くぼみをつなぐ溝の幅 (ペンダントパーツが入る)

pocket_depth = HEIGHT - FLOOR
key_w = KEY_W + 2 * CLEARANCE
wallet_w, wallet_d = WALLET_W + 2 * CLEARANCE, WALLET_D + 2 * CLEARANCE
tool_w, tool_d = TOOL_W + 2 * CLEARANCE, TOOL_D + 2 * CLEARANCE
pin_w, pin_l = PIN_W + 2 * CLEARANCE, PIN_L + 2 * CLEARANCE
inner_w = TRAY_W - 2 * RIM
inner_d = TRAY_D - 2 * RIM
x_left = -inner_w / 2
y_front, y_back = -inner_d / 2, inner_d / 2

# くぼみ: (名前, 左端 X, 手前端 Y, 横幅, 奥行き)
x = x_left
pockets = [("鍵", x, y_front, key_w, inner_d)]
x += key_w + DIVIDER
wallet_x = x
pockets.append(("財布", x, y_back - wallet_d, wallet_w, wallet_d))
x += wallet_w + DIVIDER
pockets.append(("マルチツール", x, y_back - tool_d, tool_w, tool_d))
x += tool_w + DIVIDER
# 財布とマルチツールの手前の余り
front_d = inner_d - max(wallet_d, tool_d) - DIVIDER
pockets.append(("小物 (手前)", wallet_x, y_front, x - DIVIDER - wallet_x, front_d))
# 右側の余り: 手前に Plaud、奥に浅い小物用くぼみ (どちらも深さ PIN_DEPTH、溝でつなぐ)
side_w = inner_w / 2 - x
if side_w < pin_w:
    raise ValueError(f"右側の列 ({side_w:.1f} mm) が Plaud のくぼみ ({pin_w:.1f} mm) より狭い")
col_cx = x + side_w / 2
pin_y = y_front + pin_l / 2  # Plaud のくぼみの中心
back_y0 = y_front + pin_l + DIVIDER  # 奥の小物用くぼみの手前端
back_d = y_back - back_y0
print(f"Plaud: {pin_w:.1f} x {pin_l:.1f} mm (深さ {PIN_DEPTH} mm)")
print(f"小物 (右奥, 浅): {side_w:.1f} x {back_d:.1f} mm (深さ {PIN_DEPTH} mm)")

for name, px, py, w, d in pockets:
    print(f"{name}: {w:.1f} x {d:.1f} mm")
    if min(w, d) < 2 * POCKET_R:
        raise ValueError(f"{name} のくぼみが小さすぎる ({w:.1f} x {d:.1f} mm)")

with BuildPart() as tray:
    with BuildSketch():
        RectangleRounded(TRAY_W, TRAY_D, CORNER_R)
    extrude(amount=HEIGHT)
    fillet(tray.edges().group_by(Axis.Z)[-1], radius=TOP_FILLET)

    with BuildSketch(Plane.XY.offset(FLOOR)):
        for _, px, py, w, d in pockets:
            with Locations((px + w / 2, py + d / 2)):
                RectangleRounded(w, d, POCKET_R)
    extrude(amount=pocket_depth, mode=Mode.SUBTRACT)
    # くぼみの底の縁を丸める
    pocket_bottom = [e for e in tray.edges() if abs(e.center().Z - FLOOR) < 1e-3 and abs(e.bounding_box().size.Z) < 1e-3]
    fillet(pocket_bottom, radius=POCKET_FILLET)

    # 浅いくぼみ: Plaud (長円形) + 奥の小物用 + 両者をつなぐ溝
    pin_floor = HEIGHT - PIN_DEPTH
    with BuildSketch(Plane.XY.offset(pin_floor)):
        with Locations((col_cx, pin_y)):
            RectangleRounded(pin_w, pin_l, pin_w / 2 - 0.01)  # 角の半径を幅の半分にすると長円になる
        with Locations((col_cx, back_y0 + back_d / 2)):
            RectangleRounded(side_w, back_d, POCKET_R)
        # 溝: Plaud の頭の丸みの中から、奥のくぼみの中まで
        groove_y0 = pin_y + pin_l / 2 - pin_w / 2
        groove_y1 = back_y0 + POCKET_R
        with Locations((col_cx, (groove_y0 + groove_y1) / 2)):
            Rectangle(GROOVE_W, groove_y1 - groove_y0)
    extrude(amount=PIN_DEPTH, mode=Mode.SUBTRACT)
    pin_bottom = [e for e in tray.edges() if abs(e.center().Z - pin_floor) < 1e-3 and e.bounding_box().size.Z < 1e-3]
    fillet(pin_bottom, radius=PIN_FILLET)

out_dir = Path(__file__).resolve().parent.parent / "out"
out_dir.mkdir(exist_ok=True)
export_stl(tray.part, out_dir / "valet_tray.stl")
export_step(tray.part, out_dir / "valet_tray.step")
print(f"exported to {out_dir}")

from ocp_vscode import get_port, show

# ビューアが起動していなければ表示はスキップ (未起動時の show はエラーを大量に出力する)
if get_port() is not None:
    show(tray)
else:
    print("OCP CAD Viewer が起動していないためプレビューをスキップ")
