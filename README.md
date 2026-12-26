# 3d-models

[build123d](https://github.com/gumyr/build123d) で作る 3D プリンタ用モデル集です。
モデルはすべて Python コードで定義しており、パラメータを書き換えるだけで寸法を調整できます。

## 必要なもの

- [uv](https://docs.astral.sh/uv/)
- Python 3.12〜3.14 (`cadquery-ocp` のホイールが cp312〜cp314 のみのため。`.python-version` では 3.14 を指定)
- (任意) VS Code + [OCP CAD Viewer](https://marketplace.visualstudio.com/items?itemName=bernhard-42.ocp-cad-viewer) 拡張 — モデルのプレビュー用

## セットアップ

```sh
git clone https://github.com/ishida722/3d-models.git
cd 3d-models
uv sync
```

VS Code で開くと推奨拡張 (Python / OCP CAD Viewer) の導入を案内されます。インタプリタは `.venv` が自動で選ばれます。

## 使い方

各モデルは `models/` 以下の単体スクリプトです。実行すると `out/` に STL と STEP を出力します。

```sh
uv run models/sample_box.py
# -> out/sample_box.stl, out/sample_box.step
```

OCP CAD Viewer が起動していれば、同時にビューアへプレビューが表示されます (未起動ならスキップ)。

`out/` は `.gitignore` 対象なので、生成物はコミットされません。

## モデル一覧

| ファイル | 内容 |
| --- | --- |
| [models/sample_box.py](models/sample_box.py) | 角を丸めた小物入れ (60×40×25 mm, 肉厚 2 mm) |
| [models/b6_card_holder.py](models/b6_card_holder.py) | B6 情報カード用の下敷き兼ケース (191×137×7 mm, 深さ 5 mm のくぼみ) |
| [models/index_card_holder.py](models/index_card_holder.py) | 5×3 インチのインデックスカード用の下敷き兼ケース (カードは実測 125×75 mm, 外形 130×80×4.6 mm, 深さ 3 mm のくぼみ, 底板 1.6 mm)。b6_card_holder のカード寸法違いで、指かけ切り欠きは 4 辺の中央 |
| [models/index_card_case.py](models/index_card_case.py) | 5×3 インチのインデックスカードを長辺を下にして立てて収める、積み重ねできるケース (外寸 134.6×35.6×81.8 mm, 内寸は規格寸法 + すき間 1 mm, カードを並べる奥行き 30 mm で約 120〜150 枚, 肉厚 2.8 mm)。底の足が下のケースのカラーにはまり、上のケースの底板がふたになる。前後の壁に指かけの U 字切り欠き |
| [models/valet_tray.py](models/valet_tray.py) | 財布・鍵・マルチツール・Plaud NotePin S を入れる小物トレー (220×140×17 mm, くぼみの深さ 15 mm)。鍵 80 mm 幅, 財布 70×105, マルチツール 22×105 mm, Plaud 21×50 mm (長円形) に片側 1.5 mm の遊びを足したくぼみと、余りを使った小物用のくぼみ。右列は手前に Plaud、奥に小物用くぼみを置き、どちらも深さ 6 mm で、Plaud の頭から幅 7 mm の溝でつなぐ (ペンダントパーツ用) |
| [models/valet_tray_2.py](models/valet_tray_2.py) | 小物トレーの別バージョン (166×140×17 mm)。36×62, 26×55, 69×114 mm の物に片側 1.5 mm のすき間を足したくぼみと、直径 40×長さ 86 mm のカプセル形イヤホンケースを寝かせて置くカプセル形のくぼみ、余りの小物用くぼみ。横幅は中身から自動で決まる |
| [models/headphone_hook.py](models/headphone_hook.py) | 机の縁に差し込むヘッドホンフック (天板の厚み 40 mm 用, 幅 25 mm, 肉厚 6 mm)。C 字のクリップで天板をくわえ、下に内幅 45 mm の円弧のフックが付く。ヘッドホンの重さでクリップが机をくわえ込むのでねじは不要。横から見た形を寝かせて印刷する |
| [models/unit_tank.py](models/unit_tank.py) | ユニット式の戦車のおもちゃ。本体・足回り・砲台を共通のピンでつなぎ、組み替えて遊ぶ。足回りは本体側面の穴に丸ピン 2 本で差し込み、砲台は本体上面のピンにかぶせて回る。足回りは長円キャタピラ・三角キャタピラ・車輪、砲台は単装砲・連装砲・ミサイル・ビーム・レールガン・ロケット (発射筒が斜め 30° 上向き)・重ねられる単装砲 (上面のピンにもう 1 つ砲台を載せられる)。ミサイルとロケットは別部品のミサイルを差し込む。どれもサポートなしで印刷できる (`unit_tank_body` ×1, 足回り ×2, `unit_tank_turret_*`, `unit_tank_missile` ×4) |
| [models/rc_propeller.py](models/rc_propeller.py) | ラジコン用の二枚羽プロペラ (スペアパーツ)。直径 42 mm, 羽の最大幅 9 mm, 軸穴 0.6 mm, ハブの高さ 5 mm。羽はピッチ 25 mm でねじれた楕円断面。回転の向き違いを 2 種類出力する (`rc_propeller_ccw` / `rc_propeller_cw`)。羽が薄いので光造形向き、軸穴はドリルでさらう |
| [models/pill_case.py](models/pill_case.py) | ピルシート 2 錠用の片側開口ケース (内寸 33×18×6 mm + すき間, 肉厚 1.2 mm, 開口部に指かけ切り欠き) |
| [models/tumbler_rack.py](models/tumbler_rack.py) | タンブラー (外径 78 mm) を逆さにして乾かす水切りスタンド (215×256 mm, ペグ 6 本を 2-1-2-1 の千鳥配置, 上面はシンク側の長辺へ 2° の水切り勾配, シンク側に 15 mm 張り出す水切り溝つきドリップエッジ)。ペグは別部品で、寝かせて印刷して台座の八角穴に差し込む (`tumbler_rack_base` ×1, `tumbler_rack_peg` ×6) |
| [models/shower_holder.py](models/shower_holder.py) | 直径 22 mm のシャワーポールに付けるシャワーホルダー (高さ 40 mm)。クランプは前後の半割りで、ポールに横から当てて M4 ボルト・ナット 2 組で締める。太さ 25 mm の持ち手を前へ 15° 傾いた C 字カップに落とし込み、ホースは幅 18 mm の切り欠きから横に入れる (`shower_holder_front` ×1, `shower_holder_back` ×1) |
| [models/drain_cover.py](models/drain_cover.py) | 洗面台の排水口 (上端 φ80 mm → 深さ 30 mm で φ55 mm、壁は内側へ丸く膨らむ) にはめ込むゴミ受けカバー。上端に止水ゴムを貼る φ96 の縁つき (壁の膨らみは `MID_D` で調整, すき間 0.5 mm, 肉厚 2 mm, 側面スリット 24 本 + 底の水抜き穴, 中央につまみ) |
| [models/spice_box.py](models/spice_box.py) | 調味料入れを収める上面開口の箱 (外寸 183×160×200 mm, 肉厚 2.4 mm, 縦の角 R6) |
| [models/rice_frame.py](models/rice_frame.py) | 冷凍ご飯を成形する底なしのガイド枠 (内寸 100×82 mm, 高さ 33 mm, 肉厚 2 mm, 短辺に抜き取り用のつまみ) |
| [models/slim_trash_bin.py](models/slim_trash_bin.py) | コーヒーかすやティーバッグ用の薄型ゴミ箱 (62.4×150×72 mm, 肉厚 1.2 mm)。ゴミ袋を掛けて使う前提で、壁と底はひし形の穴 (16×24 mm, 桟 3 mm) のメッシュ。上端に袋を引っかける 2.5 mm の縁 (下面 45° でサポート不要) |

## その他

- [ocp_vscode_demo.py](ocp_vscode_demo.py) — build123d の Builder / Algebra モードと OCP CAD Viewer の表示オプションを試すデモ。`# %%` 区切りのセル単位で実行できます。

## モデルの追加

1. `models/<name>.py` を作成し、ファイル先頭にパラメータ (mm) を定数として並べる
2. `out/<name>.stl` / `out/<name>.step` を出力する (既存の [sample_box.py](models/sample_box.py) を参考に)
3. 上のモデル一覧に追記する

## ライセンス

[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) — クレジット表記をすれば、改変・再配布・商用利用が可能です。詳細は [LICENSE](LICENSE) を参照してください。
