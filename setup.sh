#!/bin/bash
# AI Work Logger セットアップスクリプト (macOS/Linux)

echo "============================================"
echo "AI Work Logger セットアップ"
echo "============================================"
echo

# Python のバージョンチェック
if ! command -v python3 &> /dev/null; then
    echo "[ERROR] Python3 が見つかりません。"
    echo "Python 3.10 以上をインストールしてください。"
    exit 1
fi

echo "[1/4] 仮想環境を作成しています..."
if [ -d "myenv" ]; then
    echo "仮想環境は既に存在します。"
else
    python3 -m venv myenv
    if [ $? -ne 0 ]; then
        echo "[ERROR] 仮想環境の作成に失敗しました。"
        exit 1
    fi
    echo "仮想環境を作成しました。"
fi

echo
echo "[2/4] 仮想環境を有効化しています..."
source myenv/bin/activate
if [ $? -ne 0 ]; then
    echo "[ERROR] 仮想環境の有効化に失敗しました。"
    exit 1
fi

echo
echo "[3/4] 依存ライブラリをインストールしています..."
python -m pip install --upgrade pip
pip install -r requirements.txt
if [ $? -ne 0 ]; then
    echo "[ERROR] ライブラリのインストールに失敗しました。"
    exit 1
fi

echo
echo "[4/4] .env ファイルを確認しています..."
if [ ! -f ".env" ]; then
    echo ".env ファイルが見つかりません。"
    echo ".env.example をコピーして .env を作成してください。"
    echo
    cp .env.example .env
    echo ".env ファイルを作成しました。"
    echo "GOOGLE_API_KEY を設定してください。"
fi

# Linux の場合は xdotool のチェック
if [[ "$OSTYPE" == "linux-gnu"* ]]; then
    echo
    echo "[追加] Linux環境を検出しました。"
    if ! command -v xdotool &> /dev/null; then
        echo "[WARNING] xdotool がインストールされていません。"
        echo "アクティブウィンドウキャプチャを使用する場合は、以下のコマンドでインストールしてください:"
        echo "  sudo apt install xdotool  # Ubuntu/Debian"
        echo "  sudo yum install xdotool  # CentOS/RHEL"
    fi
fi

echo
echo "============================================"
echo "セットアップが完了しました！"
echo "============================================"
echo
echo "次のステップ:"
echo "1. .env ファイルを編集してAPIキーを設定"
echo "   vi .env  または  nano .env"
echo "2. ./run.sh を実行してアプリケーションを起動"
echo

# 実行権限を付与
chmod +x run.sh
