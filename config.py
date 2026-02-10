"""
設定値管理モジュール
アプリケーションの全設定パラメータを一元管理する
"""
import os
import sys
from pathlib import Path

# ベースディレクトリ
# PyInstallerでexe化された場合はexeファイルのディレクトリを使用する
if getattr(sys, 'frozen', False):
    BASE_DIR = Path(sys.executable).parent.absolute()
else:
    BASE_DIR = Path(__file__).parent.absolute()

# ディレクトリ設定
TEMP_DIR = BASE_DIR / "temp"
LOGS_DIR = BASE_DIR / "logs"

# 画像設定
IMAGE_FORMAT = "JPEG"
IMAGE_QUALITY = 80
IMAGE_WIDTH = 1280
IMAGE_HEIGHT = 720

# キャプチャ設定
CAPTURE_MODE = "active_window"  # "active_window" or "full_screen"
DEBOUNCE_TIME = 0.5  # 秒

# キーボードイベントフィルタリング設定（v1.2+）
CAPTURE_NORMAL_KEYS = False  # 通常文字入力でもキャプチャするか
MODIFIER_KEYS_REQUIRED = True  # 文字キーには修飾キーが必要か

# 特殊キー（単独押下でキャプチャ対象となるキー）
SPECIAL_KEYS = [
    "enter", "tab", "esc", "backspace", "delete",
    "up", "down", "left", "right",
    "page_up", "page_down", "home", "end", "insert",
    "f1", "f2", "f3", "f4", "f5", "f6",
    "f7", "f8", "f9", "f10", "f11", "f12",
]

# クリック位置アノテーション設定（v1.3+）
ANNOTATE_CLICKS = True  # クリック位置をマークした画像を生成するか
ANNOTATION_CIRCLE_RADIUS = 15  # アノテーション円の半径（ピクセル）
ANNOTATION_LINE_WIDTH = 3  # アノテーション円の線幅（ピクセル）

# ボタンタイプ別の色設定（v1.3+）
BUTTON_COLORS = {
    "left": (0, 120, 255),    # 青色 (RGB)
    "right": (255, 0, 0),      # 赤色 (RGB)
    "middle": (0, 255, 0),     # 緑色 (RGB)
}

# プライバシー設定：除外するアプリケーション名のリスト
EXCLUDED_APPS = [
    "LINE",
    "Discord",
    "Slack",
    "Microsoft Teams",
    "Zoom",
    "Skype",
]

# ホットキー設定
SUSPEND_HOTKEY = "<ctrl>+<shift>+s"

# デバッグUI設定（v1.5+）
ENABLE_DEBUG_OVERLAY = True  # デバッグUI表示の有効化（本番環境では無効）
DEBUG_OVERLAY_POSITION = "top-right"  # 表示位置: "top-right", "top-left", "bottom-right", "bottom-left"
DEBUG_OVERLAY_DISPLAY_TIME = 1.5  # 表示時間（秒）

# API設定
# 利用可能なモデル（check_models.py で確認可能）:
GEMINI_MODEL = "models/gemini-2.5-flash"
MAX_RETRY = 5
RETRY_BASE_DELAY = 1.0  # 秒

# ログレベル
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")

# エラーコード
ERROR_CODES = {
    "E001": "APIキー未設定",
    "E002": "API通信エラー",
    "E003": "APIレート制限",
    "E004": "ディスク容量不足",
    "E005": "権限エラー",
    "E006": "画像読み込みエラー",
}


def ensure_directories():
    """必要なディレクトリが存在することを確認する"""
    TEMP_DIR.mkdir(parents=True, exist_ok=True)
    LOGS_DIR.mkdir(parents=True, exist_ok=True)
