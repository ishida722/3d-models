"""ユニット式の戦車のおもちゃ。本体・左右のキャタピラ・砲台の 3 種類のユニットを
共通の差し込み口でつなぎ、組み替えて遊ぶ。形はブロック的に抽象化している。

ユニットと接続の規格:
  - 本体の左右の側面に、キャタピラ用の穴が 2 つずつある (間隔 TRACK_PEG_SPACING)。
    キャタピラの内側の面に同じ間隔で丸ピンが 2 本あり、差し込んで固定する。
    キャタピラは前後対称なので、同じ部品を 2 個印刷して左右どちらにも付けられる。
  - 本体の上面のターレットリングに丸ピンが立っている。砲台の底の穴をかぶせると
    砲台がくるくる回る。
  - この規格 (ピンの直径・長さ・間隔・高さ) を守れば、新しい砲台やキャタピラを
    作っても組み替えられる。規格の寸法はファイル先頭の「接続の規格」にまとめてある。

ユニットの種類:
  - 足回り (キャタピラの位置に付く): 長円形 (track)、三角形 (track_triangle)、車輪 (wheels)
  - 砲台: 単装砲 (turret_single)、連装砲 (turret_twin)、
          ミサイル (turret_missile + missile)、ビーム (turret_beam)、レールガン (turret_railgun)、
          ロケット (turret_rocket + missile)、重ねられる単装砲 (turret_stack)
    ミサイル砲台は前面に発射筒の穴が 4 つあり、別部品のミサイルを差し込む。
    ロケット砲台は発射筒が斜め上 (ROCKET_ANGLE) を向いていて、ミサイルと同じ部品を差し込む。
    重ねられる単装砲は上面に本体と同じ規格のピンがあり、その上にもう 1 つ砲台を載せられる。

印刷向き (出力ファイルはこの向きになっている。どれもサポート不要):
  - 本体: 底を下にする
  - キャタピラ: 外側の面を下、ピンを上にする (同じものを 2 個印刷する)
  - 砲台: 底を下にする。砲身やレールは底面と同じ高さにあり、ベッドの上に寝た形で印刷される
  - ミサイル: 先端を上にして立てる (4 本印刷する)。羽根は下側が 45° の斜面なので浮かない

実行: uv run models/unit_tank.py
  - out/unit_tank_<部品名>.{stl,step}   部品ごとに出力 (部品名は上の「ユニットの種類」)
  - out/unit_tank_body.{stl,step}       本体 ×1
  - out/unit_tank_assembly.step         組み立てた状態 (長円キャタピラ + 単装砲)
  - out/unit_tank_assembly_alt.step     組み立てた状態 (三角キャタピラ + ミサイル)
  - out/unit_tank_assembly_alt2.step    組み立てた状態 (車輪 + 重ねられる単装砲 + レールガン)
  - out/unit_tank_assembly_alt3.step    組み立てた状態 (長円キャタピラ + ロケット)
  - 全部の組み合わせで部品どうしがめり込まないか確認し、めり込みがあれば警告を出す
  - OCP CAD Viewer が起動していれば、組み立て例を並べてプレビュー表示
"""

import math
from pathlib import Path

from build123d import *

# 座標 (組み立てた状態): X が前、Y が左、Z が上。地面が z = 0

# --- 接続の規格 (ユニットを追加するときはこの値を守る) ---
TRACK_PEG_D = 6  # キャタピラのピンの直径
TRACK_PEG_L = 5  # キャタピラのピンの長さ
TRACK_PEG_SPACING = 30  # キャタピラのピン 2 本の間隔 (前後)
TRACK_PEG_Z = 11  # キャタピラのピンの高さ (地面から)
TURRET_PEG_D = 10  # 砲台を受けるピンの直径
TURRET_PEG_H = 5  # 砲台を受けるピンの高さ (ターレットリングの上面から)
FIT = 0.15  # 差し込んで固定するピンと穴のすき間 (片側)。抜けやすければ小さく、入らなければ大きく
TURRET_FIT = 0.25  # 砲台のピンと穴のすき間 (片側)。砲台が回る程度にゆるくする
PEG_CHAMFER = 0.5  # ピン先端の面取り (差し込みやすくする)

# --- 本体 ---
BODY_L = 60  # 長さ (X)
BODY_W = 36  # 幅 (Y)。左右のキャタピラはこの外側に付く
BODY_H = 18  # 高さ
BODY_GROUND = 5  # 地面から本体の底までの高さ
GLACIS = 8  # 前面上の斜面 (面取り) の大きさ
TURRET_X = -4  # 砲台の中心の前後位置 (本体の中心から)
TURRET_RING_D = 26  # ターレットリングの直径
TURRET_RING_H = 3  # ターレットリングの高さ。砲身と甲板のすき間になる

# --- キャタピラ (共通) ---
TRACK_W = 14  # 幅
TREAD_PITCH = 6  # 履帯の溝の間隔
TREAD_W = 2  # 溝の幅
TREAD_D = 1  # 溝の深さ
WHEEL_D = 10  # 外側の面に彫る転輪の直径
WHEEL_DEPTH = 0.8  # 転輪の彫りの深さ

# --- 長円形のキャタピラ ---
TRACK_L = 70  # 長さ
TRACK_H = 22  # 高さ (両端は半円)
WHEEL_COUNT = 4  # 転輪の数

# --- 三角形のキャタピラ ---
TRI_L = 92  # 底辺の長さ (角を丸めるので、実際の長さはこれより短くなる)
TRI_H = 40  # 高さ (同上)
TRI_R = 7  # 角の丸め。角の転輪はこの円弧の中心に彫る

# --- 車輪 ---
WHEEL_UNIT_D = 22  # タイヤの直径 (キャタピラの高さと同じにして、ピンの高さをそろえる)
WHEEL_UNIT_PITCH = 24  # タイヤの間隔 (3 個並べる)
WHEEL_UNIT_BAR_H = 10  # タイヤをつなぐ梁の高さ
TIRE_NOTCHES = 16  # タイヤ 1 個あたりの溝の数
HUB_D = 10  # 外側の面に彫るハブの直径

# --- 砲台 (共通) ---
TURRET_D = 28  # 砲台の直径
TURRET_H = 12  # 砲台の高さ
TURRET_CHAMFER = 2  # 上面の縁の面取り

# --- 単装砲・連装砲 ---
BARREL_AF = 7  # 砲身 (八角柱) の対辺の幅。平らな面が下になる
BARREL_L = 28  # 砲身が砲台の縁から前へ出る長さ
TWIN_GAP = 3  # 連装砲の 2 本の砲身のすき間

# --- ミサイル砲台とミサイル ---
POD_L = 18  # 発射筒の箱の長さ (X)
POD_W = 20  # 幅
POD_H = 18  # 高さ (土台の面取りの下端から)。下段のミサイルの羽根が土台に当たらない高さにする
POD_X = 2  # 箱の中心の前後位置 (砲台の中心から)
MISSILE_D = 4.7  # ミサイルの胴の直径。発射筒の穴は MISSILE_D + 2 * FIT
MISSILE_PITCH_Y = 9  # 発射筒の左右の間隔
MISSILE_PITCH_Z = 7  # 発射筒の上下の間隔
MISSILE_HOLE_DEPTH = 9  # 発射筒の穴の深さ
MISSILE_BODY_L = 15  # ミサイルの胴の長さ (うち MISSILE_HOLE_DEPTH - 1 を差し込む)
MISSILE_NOSE_L = 5  # 先端の円すいの長さ
FIN_SPAN = 2  # 羽根が胴から張り出す量
FIN_T = 1  # 羽根の厚み

# --- ビーム砲台 ---
RAIL_W = 3  # レール 1 本の幅
RAIL_GAP = 4  # 2 本のレールのすき間
RAIL_H = 8  # レールの高さ
RAIL_L = 30  # レールが砲台の縁から前へ出る長さ
COIL_COUNT = 3  # レールを巻くコイルの数
COIL_L = 3  # コイルの長さ (X)
COIL_EXTRA = 1.5  # コイルがレールからはみ出す量 (横と上)
EMITTER_L = 4  # 先端の発射口の長さ
DOME_R = 8  # 砲台の上のドームの半径

# --- レールガン砲台 ---
RG_RAIL_W = 3  # レール 1 本の幅
RG_RAIL_GAP = 3  # 2 本のレールのすき間
RG_RAIL_H = 6  # レールの高さ
RG_RAIL_L = 46  # レールが砲台の縁から前へ出る長さ
RG_TIP = 3  # レール先端の上側を斜めに落とす大きさ
RG_TIE_PITCH = 12  # レールをつなぐ下側の横木の間隔
RG_TIE_L = 2  # 横木の長さ (X)
RG_TIE_H = 2  # 横木の高さ
RG_CAP_L = 12  # 砲台の上の蓄電池 (箱) の長さ
RG_CAP_W = 16  # 幅
RG_CAP_H = 8  # 高さ (土台の面取りの下端から)
RG_CAP_X = -4  # 前後位置 (砲台の中心から)

# --- ロケット砲台 (発射筒が斜め上を向く) ---
ROCKET_ANGLE = 30  # 発射筒の仰角 (水平から)
ROCKET_W = 22  # 発射台の幅 (Y)
ROCKET_FRONT_X = 10  # 発射台の前面の下端の位置 (砲台の中心から)
ROCKET_BACK_X = -9  # 発射台の背面の位置
ROCKET_FACE_H = 18  # 前面 (発射筒が並ぶ斜めの面) の長さ

body_top = BODY_GROUND + BODY_H
turret_z = body_top + TURRET_RING_H  # 組み立てたときの砲台の底の高さ


def make_body():
    with BuildPart() as body:
        with Locations((0, 0, BODY_GROUND)):
            Box(BODY_L, BODY_W, BODY_H, align=(Align.CENTER, Align.CENTER, Align.MIN))
        front_top = body.edges().filter_by(Axis.Y).group_by(Axis.Z)[-1].sort_by(Axis.X)[-1]
        chamfer(front_top, length=GLACIS)
        # ターレットリングと、砲台を受けるピン
        with Locations((TURRET_X, 0, body_top)):
            Cylinder(TURRET_RING_D / 2, TURRET_RING_H, align=(Align.CENTER, Align.CENTER, Align.MIN))
        with Locations((TURRET_X, 0, body_top + TURRET_RING_H)):
            Cylinder(TURRET_PEG_D / 2, TURRET_PEG_H, align=(Align.CENTER, Align.CENTER, Align.MIN))
        peg_top = body.edges().filter_by(GeomType.CIRCLE).group_by(Axis.Z)[-1]
        chamfer(peg_top, length=PEG_CHAMFER)
        # 左右の側面のキャタピラ用の穴
        hole_r = TRACK_PEG_D / 2 + FIT
        hole_depth = TRACK_PEG_L + 0.5
        for side in (1, -1):
            for x in (-TRACK_PEG_SPACING / 2, TRACK_PEG_SPACING / 2):
                with Locations(Location((x, side * BODY_W / 2, TRACK_PEG_Z), (-90 * side, 0, 0))):
                    Cylinder(hole_r, hole_depth, align=(Align.CENTER, Align.CENTER, Align.MAX), mode=Mode.SUBTRACT)
    return body.part


# ---------------------------------------------------------------- キャタピラ


def with_treads(profile):
    """キャタピラの横から見た形の、まっすぐな辺すべてに履帯の溝を刻む。"""
    cutters = []
    for e in profile.edges().filter_by(GeomType.LINE):
        if e.length < TREAD_PITCH:
            continue
        p0, p1 = e.position_at(0), e.position_at(1)
        angle = math.degrees(math.atan2(p1.Y - p0.Y, p1.X - p0.X))
        n = int(e.length // TREAD_PITCH)
        for i in range(n):
            p = e.position_at(0.5 + (i - (n - 1) / 2) * TREAD_PITCH / e.length)
            # 辺をまたぐ長方形: 外側半分は空振りし、内側半分が深さ TREAD_D の溝になる
            cutters.append(Pos(p.X, p.Y) * Rot(0, 0, angle) * Rectangle(TREAD_W, 2 * TREAD_D))
    return profile - cutters


def round_profile():
    """長円形: 横から見た形と転輪の位置 (どちらも x = 前後, y = 高さ)。"""
    profile = Pos(0, TRACK_H / 2) * RectangleRounded(TRACK_L, TRACK_H, TRACK_H / 2 - 0.01)
    span = TRACK_L - TRACK_H
    wheels = [((i - (WHEEL_COUNT - 1) / 2) * span / (WHEEL_COUNT - 1), TRACK_H / 2) for i in range(WHEEL_COUNT)]
    return profile, wheels


def triangle_profile():
    """三角形: 底辺が地面、頂点が上。転輪は 3 つの角と底辺の中央。"""
    tri = Polygon((-TRI_L / 2, 0), (TRI_L / 2, 0), (0, TRI_H), align=None)
    profile = fillet(tri.vertices(), radius=TRI_R)
    base_angle = math.atan2(TRI_H, TRI_L / 2)  # 底辺の角
    top_angle = math.pi - 2 * base_angle  # 頂点の角
    corner_x = TRI_L / 2 - TRI_R / math.tan(base_angle / 2)  # 底辺の角の円弧の中心
    top_y = TRI_H - TRI_R / math.sin(top_angle / 2)  # 頂点の円弧の中心
    wheels = [(-corner_x, TRI_R), (corner_x, TRI_R), (0, top_y), (0, TRI_R)]
    return profile, wheels


def wheels_profile():
    """車輪: タイヤ 3 個を梁でつなぐ。タイヤの周りに溝を刻み、外側の面にハブを彫る。"""
    r = WHEEL_UNIT_D / 2
    xs = [-WHEEL_UNIT_PITCH, 0, WHEEL_UNIT_PITCH]
    profile = Pos(0, r) * Rectangle(2 * WHEEL_UNIT_PITCH, WHEEL_UNIT_BAR_H)
    profile += [Pos(x, r) * Circle(r) for x in xs]
    cutters = []
    for x in xs:
        for i in range(TIRE_NOTCHES):
            a = 360 * i / TIRE_NOTCHES
            px, pz = x + r * math.cos(math.radians(a)), r + r * math.sin(math.radians(a))
            # 梁に重なる位置 (となりのタイヤとの間) には刻まない
            if abs(px) < WHEEL_UNIT_PITCH and abs(pz - r) < WHEEL_UNIT_BAR_H / 2 + 1:
                continue
            cutters.append(Pos(px, pz) * Rot(0, 0, a) * Rectangle(2 * TREAD_D, TREAD_W))
    return profile - cutters, [(x, r) for x in xs]


def make_track(profile_fn):
    """左側のキャタピラ (内側の面が y = 0、ピンは -Y 向き)。右側は Z 軸まわりに 180° 回して使う。"""
    profile, wheels = profile_fn()
    profile = with_treads(profile)
    with BuildPart() as track:
        extrude(Plane.XZ * profile, amount=-TRACK_W)  # Plane.XZ の法線は -Y。負の量で y = 0〜TRACK_W に伸ばす
        # 外側の面 (y = TRACK_W) に転輪を彫る
        with BuildSketch(Plane.XZ.offset(-TRACK_W)):
            with Locations(*wheels):
                Circle((HUB_D if profile_fn is wheels_profile else WHEEL_D) / 2)
        extrude(amount=WHEEL_DEPTH, mode=Mode.SUBTRACT)
        # 内側の面 (y = 0) のピン
        with Locations(*[Location((x, 0, TRACK_PEG_Z), (90, 0, 0)) for x in (-TRACK_PEG_SPACING / 2, TRACK_PEG_SPACING / 2)]):
            Cylinder(TRACK_PEG_D / 2, TRACK_PEG_L, align=(Align.CENTER, Align.CENTER, Align.MIN))
        peg_tips = [
            e for e in track.edges().filter_by(GeomType.CIRCLE)
            if abs(e.radius - TRACK_PEG_D / 2) < 1e-3 and abs(e.center().Y + TRACK_PEG_L) < 1e-3
        ]
        chamfer(peg_tips, length=PEG_CHAMFER)
    return track.part


# ---------------------------------------------------------------- 砲台


def turret_base():
    """砲台の土台 (円柱、上面の縁を面取り)。BuildPart の中で最初に呼ぶ。"""
    Cylinder(TURRET_D / 2, TURRET_H, align=(Align.CENTER, Align.CENTER, Align.MIN))
    part = BuildPart._get_context()
    chamfer(part.edges().group_by(Axis.Z)[-1], length=TURRET_CHAMFER)


def turret_socket():
    """底の穴 (本体のピンにかぶせる)。砲身などが穴にかからないよう BuildPart の最後に呼ぶ。"""
    Cylinder(
        TURRET_PEG_D / 2 + TURRET_FIT, TURRET_PEG_H + 0.5,
        align=(Align.CENTER, Align.CENTER, Align.MIN), mode=Mode.SUBTRACT,
    )


def make_turret_cannon(barrels, top_peg=False):
    """単装砲・連装砲。barrels は砲身の Y 位置のリスト。
    top_peg を True にすると、上面に本体と同じ規格のピンを立てて砲台を重ねられるようにする。"""
    with BuildPart() as turret:
        turret_base()
        if top_peg:
            with Locations((0, 0, TURRET_H)):
                Cylinder(TURRET_PEG_D / 2, TURRET_PEG_H, align=(Align.CENTER, Align.CENTER, Align.MIN))
            chamfer(turret.edges().filter_by(GeomType.CIRCLE).group_by(Axis.Z)[-1], length=PEG_CHAMFER)
        # 砲身: 八角柱を、平らな面が底面にそろう高さで前へ伸ばす
        with BuildSketch(Plane.YZ):
            with Locations(*[(y, BARREL_AF / 2) for y in barrels]):
                RegularPolygon(BARREL_AF / 2, 8, major_radius=False, rotation=22.5)
        extrude(amount=TURRET_D / 2 + BARREL_L)
        turret_socket()
    return turret.part


def missile_positions():
    """発射筒の穴の中心 (y, z)。z は砲台の底から。"""
    pod_cz = TURRET_H - TURRET_CHAMFER + POD_H / 2
    return [(sy * MISSILE_PITCH_Y / 2, pod_cz + sz * MISSILE_PITCH_Z / 2) for sy in (-1, 1) for sz in (-1, 1)]


def make_turret_missile():
    """ミサイル砲台: 土台の上に発射筒の箱を載せ、前面に穴を 4 つ開ける。"""
    with BuildPart() as turret:
        turret_base()
        # 箱は面取りの下端から立ち上げ、箱の角が土台の円柱の中に収まるようにする (宙に浮かない)
        pod_z0 = TURRET_H - TURRET_CHAMFER
        with Locations((POD_X, 0, pod_z0)):
            Box(POD_L, POD_W, POD_H, align=(Align.CENTER, Align.CENTER, Align.MIN))
        front_x = POD_X + POD_L / 2
        with BuildSketch(Plane.YZ.offset(front_x)):
            with Locations(*missile_positions()):
                Circle(MISSILE_D / 2 + FIT)
        extrude(amount=-MISSILE_HOLE_DEPTH, mode=Mode.SUBTRACT)
        turret_socket()
    return turret.part


def make_missile():
    """ミサイル (先端が +Z、差し込む側の端が z = 0)。"""
    r = MISSILE_D / 2
    # 羽根の形 (XZ 平面上)。差し込む部分より上に付け、下側を 45° の斜面にして立てて印刷できるようにする
    fin_z0 = MISSILE_HOLE_DEPTH
    fin_z1 = min(fin_z0 + FIN_SPAN + 3, MISSILE_BODY_L)
    fin = Polygon(
        (r - 0.5, fin_z0), (r + FIN_SPAN, fin_z0 + FIN_SPAN + 0.5), (r + FIN_SPAN, fin_z1), (r - 0.5, fin_z1),
        align=None,
    )
    with BuildPart() as missile:
        Cylinder(r, MISSILE_BODY_L, align=(Align.CENTER, Align.CENTER, Align.MIN))
        with Locations((0, 0, MISSILE_BODY_L)):
            Cone(r, 0.3, MISSILE_NOSE_L, align=(Align.CENTER, Align.CENTER, Align.MIN))
        chamfer(missile.edges().group_by(Axis.Z)[0], length=0.4)
        # 羽根は斜め 45° に 4 枚。真下に向けると下段のミサイルの羽根が土台に当たるため
        for a in (45, 135, 225, 315):
            extrude(Plane.XZ.rotated((0, 0, a)) * fin, amount=FIN_T / 2, both=True)
    return missile.part


def make_turret_beam():
    """ビーム砲台: 2 本のレールをコイルで巻いた形の砲身と、上面のドーム。"""
    rail_y = (RAIL_GAP + RAIL_W) / 2
    rail_end = TURRET_D / 2 + RAIL_L
    with BuildPart() as turret:
        turret_base()
        # 上面のドーム
        with Locations((0, 0, TURRET_H - 3)):
            Sphere(DOME_R)
        # レール (底面にそろえて前へ)
        for y in (-rail_y, rail_y):
            with Locations((rail_end / 2, y, 0)):
                Box(rail_end, RAIL_W, RAIL_H, align=(Align.CENTER, Align.CENTER, Align.MIN))
        # コイル: レールを外から巻く箱。底は底面にそろえる
        coil_w = RAIL_GAP + 2 * RAIL_W + 2 * COIL_EXTRA
        exposed0 = TURRET_D / 2 + 4
        exposed1 = rail_end - EMITTER_L - 4
        for i in range(COIL_COUNT):
            cx = exposed0 + (exposed1 - exposed0) * i / max(COIL_COUNT - 1, 1)
            with Locations((cx, 0, 0)):
                Box(COIL_L, coil_w, RAIL_H + COIL_EXTRA, align=(Align.CENTER, Align.CENTER, Align.MIN))
        # 先端の発射口 (2 本のレールをつなぐ)
        with Locations((rail_end - EMITTER_L / 2, 0, 0)):
            Box(EMITTER_L, RAIL_GAP + 2 * RAIL_W, RAIL_H, align=(Align.CENTER, Align.CENTER, Align.MIN))
        turret_socket()
    return turret.part


def make_turret_railgun():
    """レールガン砲台: 長い 2 本のレールを下側の横木でつなぎ、砲台の後ろに蓄電池の箱を載せる。"""
    rail_y = (RG_RAIL_GAP + RG_RAIL_W) / 2
    rail_end = TURRET_D / 2 + RG_RAIL_L
    # レールの横から見た形: 先端の上側を斜めに落とす
    rail_profile = Polygon(
        (0, 0), (rail_end, 0), (rail_end, RG_RAIL_H - RG_TIP), (rail_end - RG_TIP, RG_RAIL_H), (0, RG_RAIL_H),
        align=None,
    )
    with BuildPart() as turret:
        turret_base()
        for y in (-rail_y, rail_y):
            extrude(Plane.XZ.offset(-y) * rail_profile, amount=RG_RAIL_W / 2, both=True)
        # 横木: 砲台の外に出た部分に一定間隔で入れる。底面にそろえるのでベッドの上で印刷される
        x = TURRET_D / 2 + RG_TIE_PITCH / 2
        while x < rail_end - RG_TIP - RG_TIE_L:
            with Locations((x, 0, 0)):
                Box(RG_TIE_L, RG_RAIL_GAP + 2 * RG_RAIL_W, RG_TIE_H, align=(Align.CENTER, Align.CENTER, Align.MIN))
            x += RG_TIE_PITCH
        # 蓄電池の箱 (面取りの下端から立ち上げる)
        with Locations((RG_CAP_X, 0, TURRET_H - TURRET_CHAMFER)):
            Box(RG_CAP_L, RG_CAP_W, RG_CAP_H, align=(Align.CENTER, Align.CENTER, Align.MIN))
        turret_socket()
    return turret.part


def rocket_geometry():
    """ロケット発射台の横から見た形 (x, z) と、発射筒の中心・向き。z は砲台の底から。"""
    a = math.radians(ROCKET_ANGLE)
    d = Vector(math.cos(a), 0, math.sin(a))  # 発射の向き
    u = Vector(-math.sin(a), 0, math.cos(a))  # 前面に沿って上へ向かう向き
    z0 = TURRET_H - TURRET_CHAMFER
    front_bottom = Vector(ROCKET_FRONT_X, 0, z0)
    front_top = front_bottom + u * ROCKET_FACE_H
    # 上面は発射の向きと平行に、背面の位置まで下げる
    top_len = (front_top.X - ROCKET_BACK_X) / d.X
    back_top = front_top - d * top_len
    if back_top.Z < z0 + 2:
        raise ValueError("ロケット発射台の背面が低すぎる。ROCKET_FACE_H を大きくするか ROCKET_ANGLE を小さくする")
    profile = [(ROCKET_BACK_X, z0), (front_bottom.X, z0), (front_top.X, front_top.Z), (back_top.X, back_top.Z)]
    face_center = front_bottom + u * (ROCKET_FACE_H / 2)
    holes = [
        face_center + u * (sz * MISSILE_PITCH_Z / 2) + Vector(0, sy * MISSILE_PITCH_Y / 2, 0)
        for sy in (-1, 1) for sz in (-1, 1)
    ]
    return profile, holes, d


def make_turret_rocket():
    """ロケット砲台: 前面が斜め上を向いた発射台に、前面に垂直な発射筒の穴を開ける。
    前面と上面はどちらも上向きの斜面なので、サポートなしで印刷できる。"""
    profile, holes, _ = rocket_geometry()
    side = Polygon(*profile, align=None)  # BuildPart の外で作る (中では Polygon を使えない)
    with BuildPart() as turret:
        turret_base()
        extrude(Plane.XZ * side, amount=ROCKET_W / 2, both=True)
        # 穴: 円柱の軸 (+Z) を Y 軸まわりに (90 - 仰角) 回すと発射の向きになる。align MAX で前面から奥へ掘る
        for p in holes:
            with Locations(Location(p, (0, 90 - ROCKET_ANGLE, 0))):
                Cylinder(
                    MISSILE_D / 2 + FIT, MISSILE_HOLE_DEPTH,
                    align=(Align.CENTER, Align.CENTER, Align.MAX), mode=Mode.SUBTRACT,
                )
        turret_socket()
    return turret.part


# ---------------------------------------------------------------- 組み立てと出力

body = make_body()
tracks = {
    "track": make_track(round_profile),
    "track_triangle": make_track(triangle_profile),
    "wheels": make_track(wheels_profile),
}
twin_offset = (BARREL_AF + TWIN_GAP) / 2
turrets = {
    "turret_single": make_turret_cannon([0]),
    "turret_twin": make_turret_cannon([-twin_offset, twin_offset]),
    "turret_missile": make_turret_missile(),
    "turret_beam": make_turret_beam(),
    "turret_railgun": make_turret_railgun(),
    "turret_rocket": make_turret_rocket(),
    "turret_stack": make_turret_cannon([0], top_peg=True),
}
missile = make_missile()


def place_tracks(track):
    return Pos(0, BODY_W / 2, 0) * track, Pos(0, -BODY_W / 2, 0) * Rot(0, 0, 180) * track


def place_turret(turret, level=0):
    """level 段目に載せた砲台 (0 = 本体の上、1 = 重ねられる単装砲の上)。"""
    return Pos(TURRET_X, 0, turret_z + level * TURRET_H) * turret


def placed_missiles():
    """ミサイル砲台に差し込んだミサイル (組み立てた状態の座標)。"""
    front_x = TURRET_X + POD_X + POD_L / 2
    insert = MISSILE_HOLE_DEPTH - 1  # 穴の底に 1 mm 残して差し込む
    return [
        Pos(front_x - insert, y, turret_z + z) * Rot(0, 90, 0) * missile  # 先端 (+Z) を前 (+X) に向ける
        for y, z in missile_positions()
    ]


def placed_rockets():
    """ロケット砲台に差し込んだロケット (ミサイルと同じ部品、組み立てた状態の座標)。"""
    _, holes, d = rocket_geometry()
    insert = MISSILE_HOLE_DEPTH - 1
    return [
        Pos(TURRET_X, 0, turret_z) * Pos(p - d * insert) * Rot(0, 90 - ROCKET_ANGLE, 0) * missile
        for p in holes
    ]


def overlap(a, b):
    common = a & b
    return common.volume if common else 0


# 全部の組み合わせで部品どうしがめり込んでいないか確認する (接している面は体積 0 なので問題ない)
problems = 0
for name, track in tracks.items():
    for side, placed in zip(("左", "右"), place_tracks(track)):
        if (v := overlap(body, placed)) > 1e-3:
            print(f"警告: 本体と{side}の {name} が {v:.2f} mm³ めり込んでいる")
            problems += 1
for name, turret in turrets.items():
    placed = place_turret(turret)
    if (v := overlap(body, placed)) > 1e-3:
        print(f"警告: 本体と {name} が {v:.2f} mm³ めり込んでいる")
        problems += 1
missile_turret = place_turret(turrets["turret_missile"])
for m in placed_missiles():
    if (v := overlap(missile_turret, m)) > 1e-3:
        print(f"警告: ミサイルと発射筒が {v:.2f} mm³ めり込んでいる")
        problems += 1
ms = placed_missiles()
for i in range(len(ms)):
    for j in range(i + 1, len(ms)):
        if (v := overlap(ms[i], ms[j])) > 1e-3:
            print(f"警告: ミサイルどうしが {v:.2f} mm³ めり込んでいる")
            problems += 1
rocket_turret = place_turret(turrets["turret_rocket"])
rs = placed_rockets()
for i, r in enumerate(rs):
    if (v := overlap(rocket_turret, r)) > 1e-3:
        print(f"警告: ロケットと発射台が {v:.2f} mm³ めり込んでいる")
        problems += 1
    for r2 in rs[i + 1:]:
        if (v := overlap(r, r2)) > 1e-3:
            print(f"警告: ロケットどうしが {v:.2f} mm³ めり込んでいる")
            problems += 1
# 重ねられる単装砲の上に、各砲台を載せたとき
stack_lower = place_turret(turrets["turret_stack"])
for name, turret in turrets.items():
    if (v := overlap(stack_lower, place_turret(turret, level=1))) > 1e-3:
        print(f"警告: 重ねた砲台 turret_stack と {name} が {v:.2f} mm³ めり込んでいる")
        problems += 1
print("めり込みなし" if problems == 0 else f"めり込み {problems} 件")

assembly = Compound([body, *place_tracks(tracks["track"]), place_turret(turrets["turret_single"])])
assembly_alt = Compound(
    [body, *place_tracks(tracks["track_triangle"]), missile_turret, *placed_missiles()]
)
assembly_alt2 = Compound(
    [body, *place_tracks(tracks["wheels"]), stack_lower, place_turret(turrets["turret_railgun"], level=1)]
)
assembly_alt3 = Compound([body, *place_tracks(tracks["track"]), rocket_turret, *placed_rockets()])

# 印刷向きに置き直して出力する
# キャタピラ: 外側の面を下、ピンを上に。X 軸まわりに -90° 回すと -Y 向きのピンが +Z 向きになる
print_parts = {"body": body, "missile": missile}
print_parts |= {name: Rot(-90, 0, 0) * track for name, track in tracks.items()}
print_parts |= turrets
out_dir = Path(__file__).resolve().parent.parent / "out"
out_dir.mkdir(exist_ok=True)
for name, part in print_parts.items():
    part = Pos(0, 0, -part.bounding_box().min.Z) * part  # 底をベッド (z = 0) にそろえる
    export_stl(part, out_dir / f"unit_tank_{name}.stl")
    export_step(part, out_dir / f"unit_tank_{name}.step")
export_step(assembly, out_dir / "unit_tank_assembly.step")
export_step(assembly_alt, out_dir / "unit_tank_assembly_alt.step")
export_step(assembly_alt2, out_dir / "unit_tank_assembly_alt2.step")
export_step(assembly_alt3, out_dir / "unit_tank_assembly_alt3.step")
print(f"exported to {out_dir}")

from ocp_vscode import get_port, show

# ビューアが起動していなければ表示はスキップ (未起動時の show はエラーを大量に出力する)
if get_port() is not None:
    show(
        assembly, Pos(0, 90, 0) * assembly_alt, Pos(0, 180, 0) * assembly_alt2, Pos(0, 270, 0) * assembly_alt3,
        names=["round + single", "triangle + missile", "wheels + stack + railgun", "round + rocket"],
    )
else:
    print("OCP CAD Viewer が起動していないためプレビューをスキップ")
