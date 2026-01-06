@echo off
REM AI Work Logger 実行スクリプト (Windows)

echo ============================================
echo AI Work Logger
echo ============================================
echo.

REM 仮想環境のチェック
if not exist myenv (
    echo [ERROR] 仮想環境が見つかりません。
    echo setup.bat を先に実行してください。
    pause
    exit /b 1
)

REM .env ファイルのチェック
if not exist .env (
    echo [ERROR] .env ファイルが見つかりません。
    echo .env.example をコピーして GOOGLE_API_KEY を設定してください。
    pause
    exit /b 1
)

echo 仮想環境を有効化しています...
call myenv\Scripts\activate.bat

echo アプリケーションを起動しています...
echo.
python main.py

pause
