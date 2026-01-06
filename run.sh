#!/bin/bash
# AI Work Logger 実行スクリプト (macOS/Linux)

echo "============================================"
echo "AI Work Logger"
echo "============================================"
echo

# 仮想環境のチェック
if [ ! -d "myenv" ]; then
    echo "[ERROR] 仮想環境が見つかりません。"
    echo "./setup.sh を先に実行してください。"
    exit 1
fi

# .env ファイルのチェック
if [ ! -f ".env" ]; then
    echo "[ERROR] .env ファイルが見つかりません。"
    echo ".env.example をコピーして GOOGLE_API_KEY を設定してください。"
    exit 1
fi

echo "仮想環境を有効化しています..."
source myenv/bin/activate

echo "アプリケーションを起動しています..."
echo
python main.py
