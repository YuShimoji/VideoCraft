# 1. 自動動画編集のための環境構築アプローチ

自動動画編集システムを構築するには、大きく分けて2つのアプローチが考えられます。

## アプローチ1：既存の動画編集ソフトの自動化

Adobe Premiere ProやDaVinci Resolveなどの高機能な動画編集ソフトウェアが提供するスクリプト機能やAPIを利用する方法です。

- **メリット**
    - ソフトウェアが持つ高度なエフェクトやUIをそのまま活用できる。
    - 手動での微調整が必要な場合に、GUIで直感的に操作できる。
- **デメリット**
    - 多くのソフトは、完全な自動化を想定したAPIを提供しておらず、機能が限定される場合がある。
    - UIの変更やアップデートに弱く、スクリプトが動作しなくなるリスクがある。
    - 各ソフトウェア独自のスクリプト言語や仕様を学習する必要がある。

## アプローチ2：プログラマブルな環境の構築

特定のソフトウェアに依存せず、Pythonなどのプログラミング言語と、FFmpegのようなライブラリを組み合わせて、動画生成の全工程をコードで制御する方法です。

- **メリット**
    - 独自のロジックを自由に実装でき、非常に高い柔軟性と拡張性を持つ。
    - 大量の動画を安定して、かつ高速に自動生成するスケーラビリティに優れる。
    - 特定のソフトウェアのバージョンアップに影響されない。
- **デメリット**
    - すべての機能を自前で実装する必要があるため、開発コストがかかる。
    - GUIのような直感的な微調整は難しい。

## 結論

本プロジェクト「VideoCraft」では、**高い柔軟性、拡張性、そして安定性**を重視し、**アプローチ2：プログラマブルな環境の構築** を採用します。

主要な技術スタックとして **Python** を選択し、その豊富なライブラリ（MoviePy, Pillow, OpenCVなど）と、動画処理のデファクトスタンダードである **FFmpeg** を組み合わせて開発を進めます。

---

## 環境構築手順

### 1. Python仮想環境の作成

```bash
python -m venv .venv
.venv\Scripts\activate
```

### 2. 必要なライブラリのインストール

**重要**: moviepyの最新バージョン（2.2.1）にはインポートエラーがあるため、安定版の1.0.3を使用します。

```bash
pip install moviepy==1.0.3
```

### 3. ImageMagickのインストール（Windows）

moviepyでTextClipを使用するためにImageMagickが必要です。

1. [ImageMagick公式サイト](https://imagemagick.org/script/download.php#windows)からWindows版をダウンロード
2. インストール時に「Install development headers and libraries for C and C++」にチェック
3. インストール後、システムのPATH環境変数に追加されることを確認

### 4. ImageMagickパスの設定

moviepyがImageMagickを認識できない場合は、プログラム内で明示的にパスを指定：

```python
from moviepy.config import change_settings
import os

imagemagick_path = r"C:\Program Files\ImageMagick-7.1.2-Q16-HDRI\magick.exe"
if os.path.exists(imagemagick_path):
    change_settings({"IMAGEMAGICK_BINARY": imagemagick_path})
```

### 5. FFmpeg のインストール（必須）

音声フォーマット変換や動画の結合処理に FFmpeg を使用します。各環境でインストールしてください。

- Windows (choco 推奨)
  - `choco install ffmpeg`
  - もしくは https://ffmpeg.org/download.html からバイナリを取得し、`ffmpeg.exe` のパスを環境変数 PATH に追加

- macOS (Homebrew)
  - `brew install ffmpeg`

- Linux (Debian/Ubuntu)
  - `sudo apt-get update && sudo apt-get install -y ffmpeg`

インストール確認:

```bash
ffmpeg -version
```

上記でバージョンが表示されない場合、PATH 設定を見直してください。

### 6. 動作確認

```bash
python src\main.py
```

正常に動作すると、`output/final_video.mp4`が生成されます。

## トラブルシューティング

### ModuleNotFoundError: No module named 'moviepy.editor'

- moviepyのバージョンを1.0.3にダウングレード
- Pythonキャッシュ（`__pycache__`フォルダ）を削除
- 仮想環境を再作成

### FileNotFoundError (ImageMagick関連)

- ImageMagickが正しくインストールされているか確認
- PATH環境変数にImageMagickが追加されているか確認
- プログラム内でImageMagickのパスを明示的に指定