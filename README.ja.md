[简体中文](README.md) | [English](README.en.md) | **日本語**

# LeatherStitch · ZBrush ブラシ（革のステッチ）

フィギュアの革ベルト・バックル・革ジャン用の ZBrush ブラシ 6 本です。縁に沿って一筆なぞるだけで、押し溝・斜めのステッチ・針穴がまとめて入り、カーブでもステッチがストロークの向きに追従します。

- 動作確認：**ZBrush 2022.0.5 / 2024.0.4 / 2025.0.1 / 2026.1**
- 一筆で溝を押し込みながら糸を盛り上げる
- 直線も S 字カーブも途切れず、継ぎ目が目立たない
- 普通の Standard ブラシ + アルファなので、プラグイン不要

![6 本のブラシ（直線とカーブ）](docs/brushes.png)

![曲がったベルト面での見え方](docs/strap.png)

> 気に入ったら ⭐ Star をお願いします · If you find it useful, please give it a ⭐ Star!

## ブラシ一覧

| ブラシ | 内容 |
|---|---|
| `Leather_Stitch_Slant` | 斜めステッチ：押し溝 + 斜めの縫い目 + 針穴（基本） |
| `Leather_Stitch_SlantR` | 上の左右反転版 |
| `Leather_Stitch_Straight` | まっすぐなミシン目 |
| `Leather_Crease` | 押し線：1 本の溝と、両脇のわずかな盛り上がり |
| `Leather_Edge_Crease_Stitch` | 縁の押し線 + 斜めステッチを一筆で。押し線はストローク進行方向の左側 |
| `Leather_Stitch_Double` | 2 列の斜めステッチ |

## インストール

1. [Releases](../../releases) から `ZBrush-LeatherStitch_v1.0.0.zip` をダウンロードして展開します。
2. ZBrush を閉じ、`brushes` の `.ZBP` 6 個を**起動時ブラシフォルダ**にコピーします：
   - 2022 / 2024 / 2025：`<ZBrush インストールフォルダ>\ZStartup\BrushPresets`
   - 2026：`%APPDATA%\Maxon\<インストールフォルダ名>_<番号>\ZStartup\BrushPresets`（中の `installpath.txt` でどのインストールか分かります）
3. ZBrush を起動し、ブラシパレットから `Leather_` で始まるブラシを選びます。

アンインストール：上のフォルダの `Leather_*.ZBP` を削除します。

> **2024 / 2025 / 2026 では起動時ブラシフォルダに入れてください。** これらのバージョンでは、起動後最初に LightBox や「ブラシを読み込み」で開いたブラシがぼやけ、ステッチがストロークの向きに回りません（ZBrush 側の問題で、2022 では起きません）。起動時フォルダから読み込まれ、パレットで選んだブラシは正常に動きます。

![4 バージョンでの確認](docs/versions.png)

## 使い方のコツ

1. 編集モードで、ベルトの縁に沿ってそのままドラッグします。LazyMouse は最初からオンです。
2. ステッチの大きさは**描画サイズ**で調整します。カーソルの円はステッチ幅のおよそ 2 倍です。
3. **Z 強度**はブラシに保存されず、今の値が使われます。既定の 25 でちょうどよく、深くしたいときは上げてください。
4. メッシュの密度が必要です。ステッチ 1 つに十数ポリゴン以上が目安。足りなければ先にディバイドしてください（3D プリントでは特に）。
5. 急なカーブでは小さな継ぎ目が出ることがあります。ゆっくり、短く分けて、またはブラシを小さくして描いてください。

## 仕組み · 自分で作る

- どのブラシも Standard ブラシ + 16 ビットのアルファ（`alphas\`）です：
  - 中間グレーは変化なし、暗い所は押し込み、明るい所は盛り上げ（Alpha → Modify → MidValue = 50）。
  - ストロークは Dots + **Roll**（Roll Dist 0.5）：アルファを一枚ずつストロークに沿って敷き詰めます。一枚に偶数個のステッチを入れているので、前後の枚がきれいに揃います。
  - ブラシには横方向の減衰があり溝の縁が浅くなるため、実測した減衰カーブでアルファ側を逆補正しています。
- `tools\make_alphas.py` で全アルファを生成できます（`pip install -r tools/requirements.txt`）。ピッチ・傾き・溝幅は引数で変えられます。
- 新しいアルファでブラシを作る手順：Standard を選択 → Brush → Clone → Alpha → Import → Alpha → Modify → MidValue を 50 → Stroke で Dots、Roll オン、Roll Dist 0.5（押し線のようにストローク方向に変化しない模様は Roll 不要）→ LazyMouse オン → Brush → Auto Masking → BackfaceMask → Brush → Save As。

## ライセンス

[AGPL-3.0](LICENSE)。対象はブラシ・アルファ・スクリプト自体の再配布で、これらで彫ったモデルはあなたのものです。
