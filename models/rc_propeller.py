"""ラジコン (小型ドローンなど) 用の二枚羽プロペラ。スペアパーツ用。

直径 PROP_D、羽の最大幅 CHORD_MAX、軸穴 SHAFT_D。羽はねじれていて、根元ほど
角度が大きく、先端ほど寝ている (ピッチ PROP_PITCH の一定ピッチ)。断面は薄い楕円。

回転の向き:
  ccw: 上から見て反時計回りに回すと、空気を下へ送る (機体を持ち上げる)
  cw : 上から見て時計回り。ccw の鏡像
  クアッドコプターは対角の 2 個ずつで向きが逆なので、元のプロペラの羽の傾きと
  見比べて、合うほうを使う。

印刷の注意:
  - 羽は先端で厚さ 0.5 mm ほどと薄い。光造形 (レジン) プリンタ向き。
    FDM で印刷するなら、0.2 mm ノズル、細かい積層、羽の下にツリーサポートを使う。
  - 軸穴 0.6 mm は FDM ではほぼ埋まる。穴を目印として残すので、0.6 mm のドリルで
    さらい直す。きつめに入るよう、ドリルは軸と同じ径にする。
  - 印刷後、羽の左右の重さをそろえる (細い棒に通して、下がる側を軽く削る)。
    重さがずれていると振動して、モーターや機体を傷める。

実行: uv run models/rc_propeller.py
  - out/rc_propeller_ccw.{stl,step} と out/rc_propeller_cw.{stl,step} を出力
  - OCP CAD Viewer が起動していればプレビュー表示
"""

import math
from pathlib import Path

from build123d import *

# パラメータ (mm)
PROP_D = 42  # 直径 (羽の先端から先端まで)
CHORD_MAX = 9  # 羽の最大幅
SHAFT_D = 0.6  # 軸穴の直径
HUB_D = 4  # ハブの直径
HUB_H = 5  # ハブ (軸部分) の高さ
PROP_PITCH = 25  # ピッチ (1 回転で進む距離)。大きいほど羽が立つ
ANGLE_MAX = 28  # 羽の角度の上限 (根元が立ちすぎないようにする)
T_ROOT = 1.2  # 羽の根元の厚み
T_TIP = 0.5  # 羽の先端の厚み
SECTION_POINTS = 24  # 断面の楕円を作る点の数

# 羽の幅の分布: (半径に対する割合, 最大幅に対する割合)
CHORD_PROFILE = [(0.0, 0.45), (0.15, 0.5), (0.35, 0.83), (0.6, 1.0), (0.85, 0.9), (0.95, 0.65), (1.0, 0.35)]
# 断面を置く位置 (半径に対する割合)。根元はハブの中に埋めてつなぐ
STATIONS = [0.05, 0.1, 0.18, 0.28, 0.4, 0.52, 0.64, 0.76, 0.86, 0.93, 0.97, 1.0]

R = PROP_D / 2


def interp(table, x):
    for (x0, y0), (x1, y1) in zip(table, table[1:]):
        if x0 <= x <= x1:
            return y0 + (y1 - y0) * (x - x0) / (x1 - x0)
    return table[-1][1]


def blade_angle(r):
    """一定ピッチの羽の角度 (度)。根元は ANGLE_MAX で頭打ちにする。"""
    return min(math.degrees(math.atan(PROP_PITCH / (2 * math.pi * r))), ANGLE_MAX)


def make_blade(direction):
    """+X 方向に伸びる羽 1 枚。direction = +1 で ccw、-1 で cw。"""
    sections = []
    for s in STATIONS:
        r = s * R
        chord = CHORD_MAX * interp(CHORD_PROFILE, s)
        thick = T_ROOT + (T_TIP - T_ROOT) * s
        # 半径方向 (X 軸) に垂直な面に楕円を置き、X 軸まわりに羽の角度だけ傾ける。
        # ccw では回転の進む側 (+Y) の縁が上がるように傾ける
        a = math.radians(direction * blade_angle(r))
        chord_dir = Vector(0, math.cos(a), math.sin(a))  # 羽の幅の向き
        thick_dir = Vector(0, -math.sin(a), math.cos(a))  # 羽の厚みの向き
        # 楕円は閉じたスプラインで作る (Ellipse どうしのロフトは OCC で失敗するため)。
        # どの断面も同じ点数・同じ始点にして、ロフトがねじれないようにする
        pts = [
            Vector(r, 0, 0) + chord_dir * (chord / 2 * math.cos(t)) + thick_dir * (thick / 2 * math.sin(t))
            for t in (2 * math.pi * i / SECTION_POINTS for i in range(SECTION_POINTS))
        ]
        sections.append(Wire([Edge.make_spline(pts, periodic=True)]))  # Face を渡すとロフトが失敗するので Wire で渡す
    return Solid.make_loft(sections)


def make_prop(direction):
    blade = make_blade(direction)
    hub = Cylinder(HUB_D / 2, HUB_H)  # 中心が原点。羽はハブの高さの中央に付く
    prop = hub + blade + Rot(0, 0, 180) * blade
    prop -= Cylinder(SHAFT_D / 2, HUB_H + 2)
    return Pos(0, 0, HUB_H / 2) * prop  # ハブの底を z = 0 に


props = {"ccw": make_prop(1), "cw": make_prop(-1)}

out_dir = Path(__file__).resolve().parent.parent / "out"
out_dir.mkdir(exist_ok=True)
for name, prop in props.items():
    bb = prop.bounding_box()
    print(f"{name}: {bb.size.X:.1f} x {bb.size.Y:.1f} x {bb.size.Z:.1f} mm, 体積 {prop.volume:.0f} mm³")
    export_stl(prop, out_dir / f"rc_propeller_{name}.stl")
    export_step(prop, out_dir / f"rc_propeller_{name}.step")
print(f"exported to {out_dir}")

from ocp_vscode import get_port, show

# ビューアが起動していなければ表示はスキップ (未起動時の show はエラーを大量に出力する)
if get_port() is not None:
    show(props["ccw"], Pos(50, 0, 0) * props["cw"], names=["ccw", "cw"])
else:
    print("OCP CAD Viewer が起動していないためプレビューをスキップ")
