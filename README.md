# AutoVideoCraft

## 概要 (What it does)

このプロジェクトは、解説動画（ゆっくり解説、AIボイス解説など）の制作プロセスをAIとプログラミングによって完全に自動化し、コンテンツクリエイターの時間と労力を大幅に削減することを目的としたツールです。

## 特徴 (Key Features)

- **台本からの自動動画生成:** テキスト形式の台本を読み込み、動画を自動で生成します。
- **AIボイス対応:** VOICEVOXやGoogle Cloud Text-to-SpeechなどのTTSを利用し、キャラクターごとに異なるAIボイスを適用できます。
- **自動字幕生成・装飾:** 音声と同期した字幕を自動で表示し、台本の指示に応じて文字の装飾（色、サイズ、アニメーション）が可能です。
- **動的な背景:** 台本の内容に合わせて、背景画像や動画を自動で切り替え、アニメーション（パン、ズームなど）を適用します。
- **素材の自動取得:** Pexelsなどのフリー素材サイトから、台本のキーワードに合った背景素材を自動で検索・ダウンロードします。
- **SNSへの自動投稿:** 生成した動画をYouTubeやTikTokに自動でアップロードし、タイトルや概要欄も自動生成します。

## 目的とビジョン (Why it exists)

**目的:** 解説動画の制作プロセスを完全に自動化し、クリエイターがコンテンツの企画と台本制作に集中できる環境を提供すること。

**ビジョン:**
- アイデアと台本さえあれば、誰でも高品質な解説動画を瞬時に生成できる未来を実現する。
- 動画制作の技術的な障壁をなくし、多様な知識や情報が動画として発信される世界を創出する。
- 各プラットフォームに最適化された動画を自動で生成・投稿できるエコシステムを構築する。

## 技術スタック (Technologies Used)

- **プログラミング言語:** Python
- **動画/画像処理:** FFmpeg, MoviePy, Pillow, OpenCV
- **音声処理:** Google Cloud Text-to-Speech, Amazon Polly, VOICEVOX, Whisper
- **自然言語処理 (NLP):** spaCy, Hugging Face Transformers, Sentence-Transformers
- **API連携:** YouTube Data API, TikTok for Developers API, Pexels APIなど
- **データ形式:** JSON, YAML, Markdown
- **開発・運用環境:** Windows, Docker, Git/GitHub

## セットアップ方法 (Installation Guide)

### 前提条件

- Python 3.9以上
- FFmpeg

### 仮想環境の作成と有効化 (Conda)

```bash
conda create -n autovideocraft_env python=3.10
conda activate autovideocraft_env
```

### 依存ライブラリのインストール

```bash
pip install -r requirements.txt
```

### APIキーの設定

`.env.template` をコピーして `.env` ファイルを作成し、必要なAPIキーを記述してください。

```
# .env
GOOGLE_APPLICATION_CREDENTIALS="path/to/your/google_credentials.json"
PEXELS_API_KEY="YOUR_PEXELS_API_KEY"
```

## 使用方法 (How to Use)

1.  **台本ファイルの作成:** `scripts` フォルダに台本ファイル（例: `sample.md`）を作成します。
2.  **スクリプトの実行:**

    ```bash
    python main.py --script scripts/sample.md
    ```

## プロジェクトの構造 (Project Structure)

```
AutoVideoCraft/
├── .github/                # GitHub Actions ワークフロー
├── docs/                   # ドキュメント (仕様書、開発履歴など)
├── src/                    # ソースコード
│   ├── main.py             # メインスクリプト
│   ├── script_parser.py    # 台本解析
│   ├── audio_generator.py  # 音声生成
│   ├── video_composer.py   # 動画合成
│   └── ...                 # その他モジュール
├── scripts/                # 台本ファイル
├── output/                 # 生成された動画の出力先
├── tests/                  # テストコード
├── .env                    # 環境変数ファイル (Git管理外)
├── .gitignore
├── README.md
└── requirements.txt
```

## 今後のロードマップ (Roadmap)

### フェーズ 1: コア機能の実装 (MVP)

- [x] 台本の読み込み
- [ ] AIボイスでの音声生成
- [ ] 基本的な字幕のオーバーレイ
- [ ] 固定背景での動画生成

### フェーズ 2: 高度な編集機能の追加

- [ ] 字幕の装飾機能
- [ ] 話者の切り替え
- [ ] 背景の切り替えとトランジション

### フェーズ 3: 自動化と外部連携の強化

- [ ] 背景素材の自動取得
- [ ] 背景の自動アニメーション
- [ ] YouTube/TikTokへの自動投稿

### フェーズ 4: 堅牢性とユーザビリティの向上

- [ ] エラーハンドリングとロギング強化
- [ ] 設定ファイルの外部化
- [ ] パフォーマンス最適化