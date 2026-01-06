# セットアップガイド

## 前提条件

- Python 3.10 以上
- Gemini API キー（[取得はこちら](https://aistudio.google.com/apikey)）

### OS別の追加要件

#### Windows
- 特になし（自動的にpywin32がインストールされます）

#### macOS
- アクセシビリティ権限が必要です
- システム環境設定 > セキュリティとプライバシー > アクセシビリティ でターミナルまたはPythonを許可してください

#### Linux
- アクティブウィンドウキャプチャを使用する場合は `xdotool` が必要です
```bash
# Ubuntu/Debian
sudo apt install xdotool

# CentOS/RHEL
sudo yum install xdotool
```

---

## クイックスタート

### Windows

**PowerShell（推奨）:**
```powershell
# 1. セットアップを実行
.\setup.ps1

# 2. .env ファイルを編集してAPIキーを設定
notepad .env

# 3. アプリケーションを起動
.\run.ps1
```

**コマンドプロンプト:**
```cmd
# 1. セットアップを実行
setup.bat

# 2. .env ファイルを編集してAPIキーを設定
notepad .env

# 3. アプリケーションを起動
run.bat
```

### macOS/Linux

```bash
# 1. セットアップスクリプトに実行権限を付与
chmod +x setup.sh run.sh

# 2. セットアップを実行
./setup.sh

# 3. .env ファイルを編集してAPIキーを設定
nano .env

# 4. アプリケーションを起動
./run.sh
```

---

## 手動セットアップ

自動スクリプトを使わない場合の手順：

### 1. 仮想環境の作成

```bash
python -m venv myenv

# Windows
myenv\Scripts\activate

# macOS/Linux
source myenv/bin/activate
```

### 2. 依存ライブラリのインストール

```bash
pip install -r requirements.txt
```

### 3. 環境変数の設定

`.env.example` をコピーして `.env` ファイルを作成し、APIキーを設定します。

```bash
# Unix系
cp .env.example .env

# Windows
copy .env.example .env
```

`.env` ファイルを編集：

```env
GOOGLE_API_KEY=your_actual_api_key_here
LOG_LEVEL=INFO
```

### 4. アプリケーションの起動

```bash
python main.py
```

---

## 設定のカスタマイズ

`config.py` を編集することで、以下の設定を変更できます：

### キャプチャ設定

```python
# アクティブウィンドウのみキャプチャ（デフォルト）
CAPTURE_MODE = "active_window"

# 全画面キャプチャに変更する場合
CAPTURE_MODE = "full_screen"
```

### 除外アプリの変更

```python
EXCLUDED_APPS = [
    "LINE",
    "Discord",
    "Slack",
    "Microsoft Teams",
    "Zoom",
    "Skype",
]

# 例: Chromeの特定のタブを除外したい場合
EXCLUDED_APPS.append("Gmail")
```

### 画像品質の調整

```python
# JPEG品質（1-100）
IMAGE_QUALITY = 80  # デフォルト

# 解像度
IMAGE_WIDTH = 1280
IMAGE_HEIGHT = 720
```

### チャタリング対策の調整

```python
# 連続操作の間引き間隔（秒）
DEBOUNCE_TIME = 0.5  # デフォルト

# より細かくキャプチャしたい場合
DEBOUNCE_TIME = 0.2
```

---

## トラブルシューティング

### Q: APIキーエラーが出る

**A**: 以下を確認してください：
1. `.env` ファイルが存在するか
2. `GOOGLE_API_KEY` が正しく設定されているか
3. APIキーに余分なスペースや引用符がないか

### Q: 画面キャプチャが動作しない (Windows)

**A**: 管理者権限で実行してみてください。

### Q: 画面キャプチャが動作しない (macOS)

**A**: 
1. システム環境設定 > セキュリティとプライバシー > プライバシー を開く
2. 左側のリストから「画面収録」を選択
3. ターミナル（またはPythonを実行しているアプリ）にチェックを入れる
4. アプリケーションを再起動

### Q: 画面キャプチャが動作しない (Linux)

**A**: 
```bash
# xdotoolをインストール
sudo apt install xdotool

# 権限を確認
xdotool getactivewindow
```

### Q: 除外アプリが機能しない

**A**: アプリ名の大文字・小文字は区別されません。プロセス名またはウィンドウタイトルに含まれる文字列を指定してください。

例：
- "Discord" → Discordアプリを除外
- "gmail" → Gmailのタブを除外

---

## アンインストール

```bash
# 仮想環境を削除
rm -rf myenv  # Unix系
rmdir /s myenv  # Windows

# 一時ファイルを削除
rm -rf temp/  # Unix系
rmdir /s temp  # Windows

# ログファイルを削除（任意）
rm -rf logs/  # Unix系
rmdir /s logs  # Windows
```

---

## 次のステップ

セットアップが完了したら、[README.md](README.md) の「使い方」セクションを参照してください。
