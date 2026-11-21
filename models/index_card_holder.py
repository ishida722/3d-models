"""5×3 インチのインデックスカード用の下敷き兼ケース。

b6_card_holder.py のカード寸法を、手持ちの 5×3 インチカードの実測値に変えた版。

カードサイズのくぼみにカードをはめて持ち歩き、そのまま書ける板。

実行: uv run models/index_card_holder.py
  - out/index_card_holder.stl と out/index_card_holder.step を出力
  - OCP CAD Viewer が起動していればプレビュー表示
"""

from pathlib import Path

from build123d import *

# パラメータ (mm)
CARD_W = 125  # 長辺。手持ちのカードの実測値 (規格は 5 インチ = 127 mm)
CARD_H = 75  # 短辺。手持ちのカードの実測値 (規格は 3 インチ = 76.2 mm)
CLEARANCE = 0.5  # カードと溝のすき間 (片側)
POCKET_DEPTH = 3  # 溝の深さ
FLOOR = 1.6  # 底板の厚み
RIM = 2  # 外周の壁の幅
CORNER_R = 2  # 外形の角の丸み
NOTCH_R = 12  # 指かけ切り欠きの半径

pocket_w = CARD_W + 2 * CLEARANCE
pocket_h = CARD_H + 2 * CLEARANCE
outer_w = pocket_w + 2 * RIM
outer_h = pocket_h + 2 * RIM

with BuildPart() as holder:
    with BuildSketch():
        RectangleRounded(outer_w, outer_h, CORNER_R)
    extrude(amount=FLOOR + POCKET_DEPTH)
    # カードを収めるくぼみ
    with BuildSketch(Plane.XY.offset(FLOOR)):
        Rectangle(pocket_w, pocket_h)
    extrude(amount=POCKET_DEPTH, mode=Mode.SUBTRACT)
    # 4 辺の中央の壁を切り欠いて、カードを指でつまみ出せるようにする
    with BuildSketch(Plane.XY.offset(FLOOR)):
        with Locations((0, -pocket_h / 2), (0, pocket_h / 2), (-pocket_w / 2, 0), (pocket_w / 2, 0)):
            Circle(NOTCH_R)
    extrude(amount=POCKET_DEPTH, mode=Mode.SUBTRACT)
    # 底の外周エッジを丸める (造形時の象の足対策にもなる)
    fillet(holder.edges().group_by(Axis.Z)[0], radius=1)

out_dir = Path(__file__).resolve().parent.parent / "out"
out_dir.mkdir(exist_ok=True)
export_stl(holder.part, out_dir / "index_card_holder.stl")
export_step(holder.part, out_dir / "index_card_holder.step")
print(f"exported to {out_dir}")

from ocp_vscode import get_port, show

# ビューアが起動していなければ表示はスキップ (未起動時の show はエラーを大量に出力する)
if get_port() is not None:
    show(holder)
else:
    print("OCP CAD Viewer が起動していないためプレビューをスキップ")
