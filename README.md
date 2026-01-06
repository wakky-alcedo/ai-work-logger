AI Work Logger

AIを活用して，PC上の作業内容を自動で構造化されたMarkdownログに変換するツールです．操作イベント（キー入力・クリック）をトリガーに画面をキャプチャし，Gemini 1.5 Flashで解析します．

🚀 特徴

イベント駆動キャプチャ: 無駄な録画をせず，操作した瞬間を逃さず記録．

AI解析 (Gemini API): 試行錯誤の過程やエラー解決策をAIが自動で要約．

Markdown出力: タイムスタンプ付きの読みやすいレポートを生成．

プライバシー配慮: キャプチャのサスペンド/レジューム機能を搭載．

🛠 セットアップ

1. 環境構築

# リポジトリのクローン
git clone <repository-url>
cd ai_work_logger

# 仮想環境の作成
python -m venv myenv
source myenv/bin/activate  # Windowsの場合は myenv\Scripts\activate

# 依存ライブラリのインストール
pip install -r requirements.txt


2. 環境変数の設定

.env ファイルを作成し，Gemini APIキーを設定してください．

GOOGLE_API_KEY=your_api_key_here


📖 使い方

アプリケーションを起動します．

python main.py


通常通り作業を行います（バックグラウンドで監視が行われます）．

作業終了後，ターミナルで Ctrl + C を押します．

./logs/ ディレクトリにMarkdown形式のログが生成されます．

📄 詳細仕様

システム構成，プロンプト設計，ディレクトリ構造などの詳細については SPECIFICATION.md を参照してください．

📜 ライセンス

MIT License