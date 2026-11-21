"""5×3 インチのインデックスカードを縦に立てて収める、積み重ねできるケース。

カードは長辺を下にして立て、前後 (Y) 方向に並べる。カードファイルのように
上から指でめくって探せる。

カードは規格寸法 (127×76.2 mm) から計算し、裁断のばらつきを見込んですき間を
多めにとる (index_card_holder.py は手持ちのカードの実測値)。

積み重ね: 壁の上端は外側半分だけ COLLAR_H 高く立ち上がる (カラー)。
底の外周は同じ高さだけ内側へ引っ込んでいて (足)、下のケースのカラーの内側に
落ち込み、壁の内側半分の上端 (段) に乗る。上のケースの底板が下のケースの
ふたになるので、重ねると全体が閉じた箱になる。
足と本体の境目は 45° の斜面にしてあり、サポートなしで印刷できる。

前後の壁 (長辺) の中央に U 字の切り欠きがあり、端のカードも指でつまみ出せる。

印刷向き: 底を下にしてそのまま印刷する。

実行: uv run models/index_card_case.py
  - out/index_card_case.stl と out/index_card_case.step を出力
  - OCP CAD Viewer が起動していればプレビュー表示
"""

from pathlib import Path

from build123d import *

# パラメータ (mm)
CARD_W = 5 * 25.4  # カード長辺 5 インチ (127 mm)
CARD_H = 3 * 25.4  # カード短辺 3 インチ (76.2 mm)
CLEARANCE = 1.0  # カードと内壁のすき間 (片側)。裁断のばらつきを見込んで多めにとる
DECK_T = 30  # カードを並べる奥行き (Y, 内寸)。1 枚 0.2〜0.25 mm として約 120〜150 枚分
WALL = 2.8  # 側面の肉厚
FLOOR = 1.6  # 底板の厚み (0.2 mm 積層で 8 層)
INNER_R = 2  # 内側の縦の角の丸め。カードの角が当たらないよう CLEARANCE に収まる大きさにする

COLLAR_T = 1.2  # カラー (壁の外側半分の立ち上がり) の厚み
COLLAR_H = 3  # カラーの高さ = 足の高さ
STACK_CLEARANCE = 0.25  # 足とカラーのすき間 (片側)。きつければ大きく、がたつけば小さくする
LEAD_IN = 0.5  # カラー上端の内側と足の下端の面取り (はめやすくし、象の足も逃がす)

NOTCH_W = 30  # 指かけ切り欠きの幅
NOTCH_DEPTH = 30  # 切り欠きの深さ (段の高さから下へ)

inner_w = CARD_W + 2 * CLEARANCE
inner_h = DECK_T
outer_w = inner_w + 2 * WALL
outer_h = inner_h + 2 * WALL
outer_r = INNER_R + WALL
foot_inset = COLLAR_T + STACK_CLEARANCE  # 足が外形から引っ込む量
# 壁の内側半分の上端 (上のケースが乗る段)。立てたカードの上に CLEARANCE のすき間を残す
step_z = FLOOR + CARD_H + CLEARANCE
height = step_z + COLLAR_H  # カラーの上端まで


def rounded(inset):
    """外形を inset だけ内側へずらした角丸長方形。"""
    return RectangleRounded(outer_w - 2 * inset, outer_h - 2 * inset, outer_r - inset)


with BuildPart() as case:
    # 足
    with BuildSketch():
        rounded(foot_inset)
    extrude(amount=COLLAR_H)
    # 足から外形へ広がる 45° の斜面
    with BuildSketch(Plane.XY.offset(COLLAR_H)):
        rounded(foot_inset)
    with BuildSketch(Plane.XY.offset(COLLAR_H + foot_inset)):
        rounded(0)
    loft()
    # 本体 (カラーの上端まで)
    with BuildSketch(Plane.XY.offset(COLLAR_H + foot_inset)):
        rounded(0)
    extrude(amount=height - COLLAR_H - foot_inset)

    # カードを収める内側
    with BuildSketch(Plane.XY.offset(FLOOR)):
        RectangleRounded(inner_w, inner_h, INNER_R)
    extrude(amount=height, mode=Mode.SUBTRACT)
    # カラーの内側 (上のケースの足が入る)
    with BuildSketch(Plane.XY.offset(step_z)):
        rounded(COLLAR_T)
    extrude(amount=COLLAR_H, mode=Mode.SUBTRACT)

    # はめ合いの面取り: 足の下端の外周と、カラー上端の内周
    foot_bottom = case.edges().group_by(Axis.Z)[0]
    chamfer(foot_bottom, length=LEAD_IN)
    collar_top_inner = [
        e for e in case.edges().group_by(Axis.Z)[-1]
        if e.bounding_box().size.X < outer_w - COLLAR_T or e.bounding_box().size.Y < outer_h - COLLAR_T
    ]
    chamfer(collar_top_inner, length=LEAD_IN)

    # 前後の壁の指かけ切り欠き (U 字)
    notch_bottom = step_z - NOTCH_DEPTH
    with BuildSketch(Plane.XZ):
        with Locations((0, notch_bottom + NOTCH_W / 2)):
            Circle(NOTCH_W / 2)
        with Locations((0, (notch_bottom + NOTCH_W / 2 + height) / 2 + 1)):
            Rectangle(NOTCH_W, height - notch_bottom - NOTCH_W / 2 + 2)
    extrude(amount=outer_h, both=True, mode=Mode.SUBTRACT)

out_dir = Path(__file__).resolve().parent.parent / "out"
out_dir.mkdir(exist_ok=True)
export_stl(case.part, out_dir / "index_card_case.stl")
export_step(case.part, out_dir / "index_card_case.step")
print(f"exported to {out_dir}")

from ocp_vscode import get_port, show

# ビューアが起動していなければ表示はスキップ (未起動時の show はエラーを大量に出力する)
if get_port() is not None:
    show(case)
else:
    print("OCP CAD Viewer が起動していないためプレビューをスキップ")
