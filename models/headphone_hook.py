"""机の端に差し込んで使うヘッドホンフック。

横から見た形 (左が机の内側、右が机の外):

        ______________ ___
     机 |                 |  ← 上アーム (机の天板に乗る)
    ----+-----------+     |
        |  天板     |     |  ← 背 (机の縁に当たる)
    ----+-----------+     |
        ‾‾‾‾‾‾‾‾‾‾‾‾‾     |  ← 下アーム (天板の裏に当たる)
                          |
                          \\_______/  ← フック (ヘッドバンドを掛ける)

C 字のクリップを机の縁に差し込むだけで固定する。ヘッドホンの重さは
「上アームの先端を下へ、下アームの付け根を上へ」押す向きにかかるので、
重さがかかるほどクリップが机をくわえ込み、ねじなしでも外れない。
すき間がゆるい場合は、アームの内側に薄いゴムやフェルトを貼って調整する。

フックの底は円弧で、ヘッドバンドの当たりがやわらかい。先端は上へ立ち上げて
ヘッドホンが滑り落ちないようにする。

印刷向き: 横から見た形 (この図の向き) を寝かせて印刷する。積層がアームや
フックの曲がる向きに沿うので折れにくく、サポートも要らない。

実行: uv run models/headphone_hook.py
  - out/headphone_hook.stl と out/headphone_hook.step を出力
  - OCP CAD Viewer が起動していればプレビュー表示
"""

from pathlib import Path

from build123d import *

# パラメータ (mm)
DESK_T = 40  # 机の天板の厚み。実測して合わせる
DESK_CLEARANCE = 0.5  # 天板とクリップのすき間 (上下合計)
WIDTH = 25  # フックの幅 (印刷時の高さ)
T = 6  # アーム・背・フックの肉厚
TOP_ARM_L = 50  # 上アームが天板に乗る長さ (机の縁から内側へ)
BOTTOM_ARM_L = 30  # 下アームが天板の裏に当たる長さ
DROP = 15  # 下アームの下からフックの円弧の中心までの距離
HOOK_W = 45  # フックの内幅 (ヘッドバンドが乗る幅)
LIP_H = 15  # フック先端の立ち上がりの高さ (円弧の中心から)
EDGE_FILLET = 1  # 表裏の面の縁の丸め

gap = DESK_T + DESK_CLEARANCE
r_in = HOOK_W / 2
r_out = r_in + T
hook_cx = r_out  # 円弧の左の脚が背 (x = 0〜T) に重なる位置
hook_cy = -T - DROP

with BuildPart() as hook:
    with BuildSketch():
        # フックの円弧 (下半分のリング)。引き算でほかの部分を削らないよう最初に描く
        with Locations((hook_cx, hook_cy)):
            Circle(r_out)
            Circle(r_in, mode=Mode.SUBTRACT)
            with Locations((0, r_out / 2)):
                Rectangle(2 * r_out, r_out, mode=Mode.SUBTRACT)
        # 上アーム・背・下アーム (机の縁が x = 0、天板の裏が y = 0)
        with Locations(((T - TOP_ARM_L) / 2, gap + T / 2)):
            Rectangle(TOP_ARM_L + T, T)
        with Locations(((T - BOTTOM_ARM_L) / 2, -T / 2)):
            Rectangle(BOTTOM_ARM_L + T, T)
        with Locations((T / 2, (hook_cy + gap + T) / 2)):
            Rectangle(T, gap + T - hook_cy)
        # フック先端の立ち上がりと、丸めた先端
        with Locations((hook_cx + r_in + T / 2, hook_cy + LIP_H / 2)):
            Rectangle(T, LIP_H)
        with Locations((hook_cx + r_in + T / 2, hook_cy + LIP_H)):
            Circle(T / 2)
    extrude(amount=WIDTH)

    faces_z = hook.faces().filter_by(Axis.Z)
    fillet(faces_z.edges(), radius=EDGE_FILLET)

out_dir = Path(__file__).resolve().parent.parent / "out"
out_dir.mkdir(exist_ok=True)
export_stl(hook.part, out_dir / "headphone_hook.stl")
export_step(hook.part, out_dir / "headphone_hook.step")
print(f"exported to {out_dir}")

from ocp_vscode import get_port, show

# ビューアが起動していなければ表示はスキップ (未起動時の show はエラーを大量に出力する)
if get_port() is not None:
    show(hook)
else:
    print("OCP CAD Viewer が起動していないためプレビューをスキップ")
