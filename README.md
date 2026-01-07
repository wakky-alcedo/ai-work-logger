# AI Work Logger

![Python](https://img.shields.io/badge/Python-3.10%2B-blue?logo=python&logoColor=white)
![Gemini](https://img.shields.io/badge/Gemini-1.5%20Flash-orange?logo=google&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green)
![Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20macOS%20%7C%20Linux-lightgrey)

> 🤖 AIを活用して，PC上の作業内容を自動で構造化されたMarkdownログに変換するツール

操作イベント（キー入力・クリック）をトリガーに画面をキャプチャし，**Gemini 1.5 Flash** で解析することで，作業手順書・技術ブログ・報告書作成の工数を大幅に削減します．

---

## 📋 目次

- [特徴](#-特徴)
- [デモ](#-デモ)
- [動作環境](#-動作環境)
- [セットアップ](#-セットアップ)
- [使い方](#-使い方)
- [ホットキー](#-ホットキー)
- [出力例](#-出力例)
- [設定](#-設定)
- [トラブルシューティング](#-トラブルシューティング)
- [詳細仕様](#-詳細仕様)
- [ライセンス](#-ライセンス)

---

## 🚀 特徴

| 機能 | 説明 |
|------|------|
| **イベント駆動キャプチャ** | 操作した瞬間を逃さず記録（アクティブウィンドウのみも設定可） |
| **イベント詳細追跡** | どのキーを押したか・どこをクリックしたかも記録し、AIの精度向上 |
| **スマートフィルタリング** | ショートカットキーや特殊キーのみ記録、通常文字入力は除外 |
| **クリック位置の可視化** | マウスクリック時、位置を示す円を自動描画（左=青、右=赤、中=緑） |
| **修飾キー付きクリック識別** | Ctrl+クリック、Alt+クリックなどを正確に記録 |
| **画像付きログ生成** | ログごとにディレクトリを作成し、画像も同梱して保存（v1.4+） |
| **Markdown画像埋め込み** | 相対パスで画像参照、Markdown内で画像を直接表示可能（v1.4+） |
| **デバッグUI** | キー操作を画面上にリアルタイム表示、開発・デバッグを支援（v1.5+） |
| **AI解析 (Gemini API)** | 試行錯誤の過程やエラー解決策をAIが自動で要約 |
| **Markdown出力** | タイムスタンプ付きの読みやすいレポートを生成 |
| **プライバシー保護** | アプリフィルタリング（LINE, Discord等）＆ホットキー搭載 |
| **画像最適化** | JPEG圧縮・リサイズによりストレージ消費を抑制 |
| **エラーリカバリ** | 指数バックオフによる自動リトライ機能 |

---

## 🎬 デモ

```
[Recording] 作業開始...
  📸 Screenshot saved: temp/20260107_150000/img_001.jpg [Key: Ctrl+S]
  📸 Screenshot saved: temp/20260107_150000/img_002.jpg [Click: left at (794, 410)]
  ...
[Ctrl+C detected] 解析を開始します...
  🔄 Sending 42 images to Gemini API...
  ✅ Log generated: logs/20260107_150000/work_log.md
```

**デバッグモード（v1.5+）:**

キー操作が画面右上にリアルタイム表示されます：

```
┌──────────────────────────────┐
│  🎹 Keyboard                 │
│  Ctrl+S                      │
│  14:22:01.234                │
└──────────────────────────────┘
```

---

## 💻 動作環境

- **OS**: Windows 10/11, macOS 10.15+, Linux (X11)
- **Python**: 3.10 以上
- **必須**: Gemini API キー ([取得はこちら](https://aistudio.google.com/apikey))

---

## 🛠 セットアップ

### 🚀 クイックスタート（推奨）

#### Windows

**PowerShell（推奨）:**
```powershell
# セットアップスクリプトを実行
.\setup.ps1

# .env ファイルを編集してAPIキーを設定
notepad .env

# アプリケーションを起動
.\run.ps1
```

**コマンドプロンプト:**
```cmd
setup.bat
notepad .env
run.bat
```

#### macOS/Linux

```bash
# セットアップスクリプトに実行権限を付与
chmod +x setup.sh run.sh

# セットアップを実行
./setup.sh

# .env ファイルを編集してAPIキーを設定
nano .env

# アプリケーションを起動
./run.sh
```

---

### 📝 手動セットアップ

自動スクリプトを使わない場合の詳細手順：

### 1. リポジトリのクローン

```bash
git clone https://github.com/your-username/ai-work-logger.git
cd ai-work-logger
```

### 2. 仮想環境の作成・有効化

```bash
# 仮想環境の作成
python -m venv myenv

# 有効化 (Windows)
myenv\Scripts\activate

# 有効化 (macOS/Linux)
source myenv/bin/activate
```

### 3. 依存ライブラリのインストール

```bash
pip install -r requirements.txt
```

### 4. 環境変数の設定

プロジェクトルートに `.env` ファイルを作成し，Gemini APIキーを設定してください．

```env
GOOGLE_API_KEY=your_api_key_here
```

> ⚠️ **注意**: `.env` ファイルは `.gitignore` に追加し，公開リポジトリにコミットしないでください．

詳細なセットアップ手順は [SETUP.md](SETUP.md) を参照してください．

---

## 📖 使い方

### 基本的な流れ

```bash
# 1. 仮想環境を有効化
myenv\Scripts\activate  # Windows
source myenv/bin/activate  # macOS/Linux

# 2. アプリケーションを起動
python main.py

# 3. 通常通り作業を行う（バックグラウンドで監視）

# 4. 作業終了時に Ctrl+C で停止
#    → 自動的にAI解析が開始され，ログが生成されます
```

### 出力先（v1.4+）

生成されたログは `./logs/YYYYMMDD_HHMMSS/` ディレクトリに保存されます．

```
logs/
└── 20260107_143022/
    ├── work_log.md       # 作業ログ（画像付き）
    └── images/           # ログで使用する画像
        ├── img_0001.jpg
        ├── img_0002.jpg
        └── ...
```

**特徴**:
- 各ログはタイムスタンプ付きディレクトリに独立して保存
- 使用した画像もディレクトリ内に同梱
- Markdown内で画像が直接表示可能

---

## ⌨️ ホットキー

| キー | 動作 |
|------|------|
| `Ctrl + C` | 監視を停止し，ログ生成を開始 |
| `Ctrl + Shift + S` | キャプチャの一時停止/再開（プライバシーモード） |

---

## 📝 出力例（v1.4+）

```markdown
# 作業ログ: 2026-01-07 14:30:22

## 作業概要
**ゴール**: Pythonプロジェクトの環境構築とテスト実行
**所要時間**: 約45分

## 最短手順 (Happy Path)
1. [14:30:35] VSCodeでプロジェクトを開く

   ![VSCode起動](images/img_0001.jpg)

2. [14:32:10] 仮想環境を作成 (`python -m venv venv`)

   ![仮想環境作成](images/img_0005.jpg)

3. [14:35:42] 依存関係をインストール

   ![パッケージインストール](images/img_0012.jpg)
...

## トラブルシューティング
### エラー1: ModuleNotFoundError
- **発生時刻**: 14:40:15
- **原因**: 仮想環境が未有効化
- **解決策**: `source venv/bin/activate` を実行

  ![エラー画面](images/img_0018.jpg)
```

**v1.4の改善点**:
- 画像がMarkdown内に埋め込まれ、直接表示可能
- ログディレクトリ内に画像も含まれるため、ログが自己完結
- クリック位置が可視化された画像（annotated画像）を優先使用

---

## ⚙️ 設定

`config.py` で以下の設定をカスタマイズできます．

| 設定項目 | デフォルト値 | 説明 |
|----------|--------------|------|
| `IMAGE_QUALITY` | `80` | JPEG圧縮品質 (1-100) |
| `IMAGE_WIDTH` | `1280` | リサイズ後の画像幅 |
| `IMAGE_HEIGHT` | `720` | リサイズ後の画像高さ |
| `DEBOUNCE_TIME` | `0.5` | チャタリング対策の間隔（秒） |
| `CAPTURE_MODE` | `"active_window"` | キャプチャ対象 (`active_window` / `full_screen`) |
| `EXCLUDED_APPS` | `["LINE", "Discord", "Slack"]` | キャプチャを除外するアプリ名のリスト |
| `MAX_RETRY` | `5` | API通信の最大リトライ回数 |
| `ENABLE_DEBUG_OVERLAY` | `False` | デバッグUI表示の有効化（v1.5+） |
| `DEBUG_OVERLAY_POSITION` | `"top-right"` | デバッグUI表示位置（v1.5+） |
| `DEBUG_OVERLAY_DISPLAY_TIME` | `1.5` | デバッグUI表示時間（秒、v1.5+） |

---

## 🔧 トラブルシューティング

### Q: APIエラーが発生する

**A**: 以下を確認してください．
1. `.env` ファイルに正しいAPIキーが設定されているか
2. APIキーの利用制限に達していないか
3. ネットワーク接続が正常か

### Q: キャプチャが動作しない

**A**: 以下を確認してください．
- **macOS**: システム環境設定 > セキュリティとプライバシー > アクセシビリティ でアプリを許可
- **Linux**: `xdotool` がインストールされているか確認

### Q: 画像が保存されない

**A**: `temp/` ディレクトリへの書き込み権限があるか確認してください．

---

## 📄 詳細仕様

詳細なドキュメントは `docs/` ディレクトリを参照してください：

- **[SPECIFICATION.md](docs/SPECIFICATION.md)** - システム構成、プロンプト設計、機能要件（v1.5対応）
- **[IMPLEMENTATION.md](docs/IMPLEMENTATION.md)** - 実装完了チェックリスト、コード品質
- **[SETUP.md](docs/SETUP.md)** - セットアップガイド、トラブルシューティング
- **[v1.2_IMPLEMENTATION_REPORT.md](docs/v1.2_IMPLEMENTATION_REPORT.md)** - v1.2実装完了レポート
- **[v1.3_IMPLEMENTATION_REPORT.md](docs/v1.3_IMPLEMENTATION_REPORT.md)** - v1.3実装完了レポート
- **[v1.4_IMPLEMENTATION_REPORT.md](docs/v1.4_IMPLEMENTATION_REPORT.md)** - v1.4実装完了レポート
- **[v1.5_IMPLEMENTATION_REPORT.md](docs/v1.5_IMPLEMENTATION_REPORT.md)** - v1.5実装完了レポート

**最新バージョン**: v1.5.0
- デバッグUI機能の追加（キー操作の画面上表示）
- スクリーンショットタイミングへの影響ゼロ
- 開発・デバッグ効率の向上

---

## 🤝 コントリビューション

1. このリポジトリをフォーク
2. フィーチャーブランチを作成 (`git checkout -b feature/amazing-feature`)
3. 変更をコミット (`git commit -m 'Add amazing feature'`)
4. ブランチをプッシュ (`git push origin feature/amazing-feature`)
5. プルリクエストを作成

---

## 📜 ライセンス

MIT License - 詳細は [LICENSE](LICENSE) を参照してください．

---

<p align="center">
  Made with ❤️ for productivity
</p>