# 2. 開発手順とシステム設計

本プロジェクトは、以下のフェーズに分けて開発を進めます。

## フェーズ1：コア機能の実装 ✅

動画生成の最も基本的な機能を実装します。

1.  **環境構築とライブラリ導入** ✅
    *   Python仮想環境を構築しました。
    *   必要なライブラリ（`moviepy==1.0.3`）をインストールしました。
    *   ImageMagickの設定を完了しました。

2.  **台本（スクリプト）パーサーの設計** ✅
    *   シンプルなテキストファイルから、セリフ、話者、簡単な指示（例：背景画像の指定）を読み込む機能を設計しました。

3.  **静的な動画生成** ✅
    *   1枚の背景画像の上に、読み込んだテキストを字幕として表示する動画を生成する機能（現在の`main.py`の機能）を安定させました。
    *   **成果物**: `output/final_video.mp4` - 5秒間の黒背景に白文字テキストが表示される動画

## フェーズ2：音声と字幕の同期 🔄

AIボイスを導入し、より表現力のある動画を目指します。

1.  **Text-to-Speech (TTS) の統合**
    *   台本から読み込んだセリフを、VOICEVOXやGoogle Cloud Text-to-SpeechなどのTTSエンジンに渡し、音声ファイルを生成する機能を実装します。

2.  **音声と映像の同期**
    *   生成した音声の長さに合わせて、背景画像や字幕の表示時間を自動で調整する機能を実装します。

3.  **字幕の動的生成**
    *   音声認識（Speech-to-Text）または、台本と音声のタイムスタンプ情報を元に、字幕を適切なタイミングで表示する機能を実装します。

## フェーズ3：表現力の強化

動画の視覚的な魅力を高める機能を追加します。

1.  **背景の動的変更**
    *   台本の指示に応じて、動画の途中で背景画像や背景動画を切り替える機能を実装します。

2.  **画面効果（トランジションとアニメーション）**
    *   シーンの切り替え時にフェードやスライドなどのトランジション効果を追加します。
    *   背景画像にゆっくりとした動き（パン、ズーム）を加える「Ken Burns Effect」などを実装します。

3.  **字幕の装飾**
    *   台本の強調指示（例：`**太字**`）を解釈し、字幕のフォントスタイル（色、サイズ、太さ）を変更する機能を実装します。

## フェーズ4：自動化と外部連携

コンテンツ制作のパイプラインを完成させます。

1.  **素材の自動取得**
    *   著作権フリーの素材サイト（Pexels, Pixabayなど）のAPIを利用し、台本の内容に関連するキーワードで背景素材を自動的に検索・ダウンロードする機能を実装します。

2.  **SNSへの自動投稿**
    *   完成した動画を、YouTube Data APIなどを利用して自動でアップロードする機能を実装します。

3.  **設定ファイルによる管理**
    *   フォントのパス、APIキー、出力動画の解像度などを、コードから分離した設定ファイル（例：`config.ini`, `.env`）で管理できるようにします。

---

### モジュール構成案

これらの機能を実現するため、以下のようなモジュール（Pythonファイル）構成を想定しています。

-   `main.py`: 全体の処理を統括するエントリーポイント。✅
-   `script_parser.py`: 台本ファイルを解析するモジュール。✅
-   `audio_generator.py`: テキストから音声ファイルを生成するモジュール。
-   `video_composer.py`: 画像、音声、テキストを組み合わせて動画を合成するモジュール。 
-   `asset_manager.py`: 外部から素材を取得・管理するモジュール。
-   `config.py`: プロジェクト全体の設定を管理するモジュール。

---

## 現在の進捗状況（2024年12月）

### 完了した機能
- Python仮想環境の構築
- moviepy 1.0.3のインストールと設定
- ImageMagickの設定
- 基本的な動画生成機能（テキスト表示）
- 台本パーサーの基本実装
- 動画合成機能の基本実装

### 解決した技術的課題
1. **moviepy 2.2.1のインポートエラー** → バージョン1.0.3にダウングレードで解決
2. **ImageMagickの設定問題** → 明示的なパス指定で解決
3. **仮想環境でのライブラリ管理** → 適切な仮想環境構築で解決

### 次の開発目標
- フェーズ2：音声機能の実装（TTS統合）
- 動画の表現力向上（背景画像、アニメーション効果）

---

## 進捗アップデート（2025-08）

- __依存整理__
  - `requirements.txt` から `pydub` を削除。音声変換は FFmpeg に一本化。
  - `docs/01_environment_setup.md` に FFmpeg インストール手順を追加。

- __ロガー統一__
  - `core.logger.Logger` のシングルトンを各モジュールで使用する方針に統一。

- __テキストパーサー修正__
  - `src/modules/text/parser.py` に欠落していた `ScriptParser._clean_line()` を実装し、`AttributeError` を解消。
  - 行クレンジング内容: 先頭末尾の空白除去、`//`/`;` 始まりのコメント行スキップ、`- ` `* ` `> ` などのMarkdown風プレフィックス除去、空白の正規化。

- __gTTS 実装改善__
  - `src/modules/audio/gtts.py` に `generate(text, output_path) -> (bool, duration)` を実装。
  - `ffprobe` による `_probe_duration()` を追加し、CLI 側の所要時間ログに対応。

- __トランジション強化（新オプション追加）__
  - CLI に以下を追加：
    - `--fade-in`: 各セクションのフェードイン秒数（デフォルト 0.5s）
    - `--fade-out`: 各セクションのフェードアウト秒数（デフォルト 0.5s）
    - `--crossfade`: セクション連結時のクロスフェード秒数（デフォルト 0.0 = 無効）
  - 実装箇所：`src/interfaces/cli.py`（引数追加および連結処理）、`src/modules/video/composer.py`（フェード適用は既存設定を使用）
  - 複数セクション連結時に `--crossfade` を指定すると、自然なシーン切替を実現。

---

## 実行・テスト手順（CLI/E2E）

1. __環境確認__
   - Python 仮想環境を有効化し、依存をインストール。
   - `ffmpeg -version` が表示されることを確認。

2. __CLI ヘルプ表示の確認__
   - 実行: `python src/main.py -h`
   - 期待: ヘルプテキストが表示され、`script`、`--config`、ロギングオプション等が出力される。

3. __インポート健全性の確認__
   - 実行: `python test_import.py`
   - 期待: 例外が発生しない（全モジュール import 成功）。

4. __最小 E2E 実行__
   - 入力: `scripts/sample_script.txt`
   - 実行例:
     - `python src/main.py scripts/sample_script.txt --config config.example.json -v`
     - （トランジション強化の例）
       - `python src/main.py scripts/sample_script.txt --config config.example.json --fade-in 0.3 --fade-out 0.3 --crossfade 0.5 --output output/final_video.mp4 -v`
   - 期待:
     - 音声が `output/audio/`（または CLI 指定の出力パス）に生成。
     - セクションごとの動画パートが生成され、最終的に `output/final_video.mp4` が作成。
     - ログに各セクションの音声生成時間が表示。

### テスト結果（2025-08-16 JST）

- __CLIヘルプ__: 表示成功（`python src/main.py -h`）。
- __インポート__: `python test_import.py` で `moviepy.editor` インポート成功。
- __E2E__: `python src/main.py scripts/sample_script.txt --config config.example.json -v --output output/final_video.mp4` を実行。`_clean_line` 未実装による `AttributeError` は解消済み。最終動画の生成を確認（ログ出力・生成ファイルを参照）。

5. __トラブルシュート__
   - gTTS でエラー: ネットワーク接続と gTTS のレート制限を確認。`--quiet/-v` でログ出力を調整。
   - FFmpeg 見つからない: PATH を設定し直す。Windows は `choco install ffmpeg` 推奨。

---

## コミットポリシー

- 区切りの良い単位でコミット・プッシュ。
- コミットメッセージ例:
  - `feat(audio): implement GTTSGenerator.generate() with duration probing`
  - `docs: add ffmpeg install steps and CLI/E2E test procedures`
  - `chore(deps): remove pydub from requirements`

---

## スクリプト記法サマリ（ScriptParser）

- __セクション見出し__
  - 形式: `# TYPE(key=value, key2=value2)`
  - `TYPE`: `TITLE`, `PARAGRAPH`, `DIALOGUE`, `IMAGE`, `VIDEO`, `AUDIO`, `COMMAND` など。
  - 例: `# TITLE(size=72,color=#ffffff,align=center)`

- __スタイル指定（style）__
  - 見出しパラメータ `style="key:value key2:value2"` で上書き可能。
  - 対応キー: `font`, `size`, `color`, `align`, `position`, `bold`, `italic`, `underline`
  - 例: `# PARAGRAPH(style="size:48 color:#ffeeaa bold:true")`

- __行クレンジング__（`_clean_line`）
  - 先頭/末尾空白の除去、`//`/`;` 始まりのコメント行は無視。
  - `- ` `* ` `> ` のMarkdown風プレフィックスを除去。
  - 連続空白は 1 つに正規化。

- __タイミング__（自動算出）
  - デフォルト: 150 wpm から内容の長さで秒数を推定。
  - パラメータで上書き: `duration=3.0`, `wpm=180`, `min_duration=1.0` など。

- __最小例__
  - `scripts/sample_script.txt`
    ```
    # TITLE
    VideoCraft プロジェクトへようこそ！

    # PARAGRAPH(style="size:48 color:#ffeeaa")
    箇条書き風の行もOKです。
    - ポイント1
    * ポイント2
    > 引用ぽい行
    ```

---

## リポジトリ情報

- __URL__: https://github.com/YuShimoji/VideoCraft.git
- __既定ブランチ__: `main`
- __トラッキング__: `origin/main`（プッシュ済み）

### クローン手順

```bash
git clone https://github.com/YuShimoji/VideoCraft.git
cd VideoCraft
python -m pip install -r requirements.txt