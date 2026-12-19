# room-watch

Webカメラで部屋を見守る、AIエージェント向けのスキル（SKILL.md）です。動きがあった時だけ、エージェントが1枚の画像を見て状況を判断し、短い言葉で声をかけたり、スマホに通知したりします。

[baby-watcher](https://github.com/Haradasn/baby-watcher)（赤ちゃんに語りかける見守りロボット）から、ハードウェアがなくても使える部分を切り出した汎用版です。

> 見守りの補助です。ベビーモニターや防犯・安全のための機器の代わりにはなりません。カメラに映る人には、事前に知らせてから使ってください。

## しくみ

```mermaid
graph LR
  A[watch.py<br>カメラ+動き検知] -->|動いた1枚を一時保存| B[エージェント<br>画像を見て判断]
  B -->|声をかける| C[speak.py<br>OSの読み上げ]
  B -->|知らせる| D[notify.py<br>ntfyへ文字だけ送信]
  B -->|次の動きを待つ| A
```

- **APIキー不要:** 画像を読むのは、スキルを使っているエージェント自身です。
- **画像を残さない:** 1枚ずつ一時ファイルに保存し、エージェントが見たらすぐ消します。スクリプトが画像を外に送ることはありません。
- **用途別プリセット:** ペット、留守宅、赤ちゃん（補助）、自由設定。

## 使い方（Claude Code）

```bash
python3 -m pip install opencv-python
mkdir -p ~/.claude/skills
git clone https://github.com/Haradasn/room-watch ~/.claude/skills/room-watch
```

あとは Claude Code に「room-watch を pet プリセットで30分使って」のように頼みます。スマホ通知を使うなら [ntfy](https://ntfy.sh) アプリで長くてランダムなトピックを購読してください（[references/setup-ntfy.md](references/setup-ntfy.md)）。

## ファイル

| ファイル | 役割 |
| --- | --- |
| `SKILL.md` | エージェントへの手順と安全上の約束 |
| `scripts/check_setup.py` | Python、OpenCV、カメラ、読み上げの確認 |
| `scripts/watch.py` | 動きを待って1枚だけ保存（ネット通信なし） |
| `scripts/speak.py` | OS標準の読み上げ（macOS / Windows / Linux） |
| `scripts/notify.py` | ntfy へ文字だけ送信 |
| `references/` | プリセット、ntfy の準備、困ったとき |
| `templates/config.example.md` | 設定項目の一覧 |

macOS で動作を確認しています。Windows と Linux は未確認です。

## ライセンス

[MIT](LICENSE)
