@echo off
REM AI Work Logger セットアップスクリプト (Windows)

echo ============================================
echo AI Work Logger セットアップ
echo ============================================
echo.

REM Python のバージョンチェック
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python が見つかりません。
    echo Python 3.10 以上をインストールしてください。
    echo https://www.python.org/downloads/
    pause
    exit /b 1
)

echo [1/4] 仮想環境を作成しています...
if exist myenv (
    echo 仮想環境は既に存在します。
) else (
    python -m venv myenv
    if errorlevel 1 (
        echo [ERROR] 仮想環境の作成に失敗しました。
        pause
        exit /b 1
    )
    echo 仮想環境を作成しました。
)

echo.
echo [2/4] 仮想環境を有効化しています...
call myenv\Scripts\activate.bat
if errorlevel 1 (
    echo [ERROR] 仮想環境の有効化に失敗しました。
    pause
    exit /b 1
)

echo.
echo [3/4] 依存ライブラリをインストールしています...
python -m pip install --upgrade pip
pip install -r requirements.txt
if errorlevel 1 (
    echo [ERROR] ライブラリのインストールに失敗しました。
    pause
    exit /b 1
)

echo.
echo [4/4] .env ファイルを確認しています...
if not exist .env (
    echo .env ファイルが見つかりません。
    echo .env.example をコピーして .env を作成してください。
    echo.
    copy .env.example .env
    echo .env ファイルを作成しました。
    echo GOOGLE_API_KEY を設定してください。
)

echo.
echo ============================================
echo セットアップが完了しました！
echo ============================================
echo.
echo 次のステップ:
echo 1. .env ファイルを編集してAPIキーを設定
echo 2. run.bat を実行してアプリケーションを起動
echo.
pause
