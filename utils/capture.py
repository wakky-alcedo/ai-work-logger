"""
スクリーンショット撮影モジュール
アクティブウィンドウのキャプチャと画像最適化を担当する
"""
import sys
import mss
import mss.tools
from PIL import Image, ImageDraw
from pathlib import Path
from datetime import datetime
from typing import Optional, Tuple
import io
import config
from utils.logger import setup_logger, log_error_code

logger = setup_logger(__name__)


def get_active_window_info() -> Optional[dict]:
    """
    アクティブウィンドウの情報を取得する
    
    Returns:
        ウィンドウ情報の辞書（rect, title, process_name）またはNone
    """
    try:
        if sys.platform == "win32":
            try:
                import win32gui
                import win32process
                import psutil
            except ImportError:
                # pywin32 がインストールされていない場合（MSYS2など）
                logger.warning("pywin32 not available - window info will be limited")
                return None
            
            hwnd = win32gui.GetForegroundWindow()
            if not hwnd:
                return None
            
            # ウィンドウタイトルを取得
            title = win32gui.GetWindowText(hwnd)
            
            # ウィンドウの位置とサイズを取得
            rect = win32gui.GetWindowRect(hwnd)
            left, top, right, bottom = rect
            
            # プロセス名を取得
            _, pid = win32process.GetWindowThreadProcessId(hwnd)
            try:
                process = psutil.Process(pid)
                process_name = process.name()
            except:
                process_name = ""
            
            return {
                "rect": {
                    "left": left,
                    "top": top,
                    "width": right - left,
                    "height": bottom - top
                },
                "title": title,
                "process_name": process_name
            }
            
        elif sys.platform == "darwin":
            # macOS用の実装
            from Quartz import (
                CGWindowListCopyWindowInfo,
                kCGWindowListOptionOnScreenOnly,
                kCGNullWindowID
            )
            from AppKit import NSWorkspace
            
            windows = CGWindowListCopyWindowInfo(
                kCGWindowListOptionOnScreenOnly,
                kCGNullWindowID
            )
            
            for window in windows:
                if window.get('kCGWindowLayer', 0) == 0:
                    bounds = window.get('kCGWindowBounds', {})
                    app_name = window.get('kCGWindowOwnerName', '')
                    
                    return {
                        "rect": {
                            "left": int(bounds.get('X', 0)),
                            "top": int(bounds.get('Y', 0)),
                            "width": int(bounds.get('Width', 0)),
                            "height": int(bounds.get('Height', 0))
                        },
                        "title": window.get('kCGWindowName', ''),
                        "process_name": app_name
                    }
            return None
            
        else:  # Linux
            import subprocess
            
            # xdotoolを使用してアクティブウィンドウを取得
            try:
                window_id = subprocess.check_output(
                    ["xdotool", "getactivewindow"],
                    universal_newlines=True
                ).strip()
                
                # ウィンドウの位置とサイズを取得
                geometry = subprocess.check_output(
                    ["xdotool", "getwindowgeometry", window_id],
                    universal_newlines=True
                )
                
                # ウィンドウ名を取得
                name = subprocess.check_output(
                    ["xdotool", "getwindowname", window_id],
                    universal_newlines=True
                ).strip()
                
                # geometryから位置とサイズを解析
                import re
                pos_match = re.search(r'Position: (\d+),(\d+)', geometry)
                size_match = re.search(r'Geometry: (\d+)x(\d+)', geometry)
                
                if pos_match and size_match:
                    x, y = map(int, pos_match.groups())
                    width, height = map(int, size_match.groups())
                    
                    return {
                        "rect": {
                            "left": x,
                            "top": y,
                            "width": width,
                            "height": height
                        },
                        "title": name,
                        "process_name": ""
                    }
            except subprocess.CalledProcessError:
                logger.debug("xdotoolでのウィンドウ情報取得に失敗しました")
            
            return None
            
    except Exception as e:
        logger.debug(f"アクティブウィンドウ情報の取得に失敗: {e}")
        return None


def is_excluded_app(window_info: dict) -> bool:
    """
    除外対象のアプリかどうかを判定する
    
    Args:
        window_info: ウィンドウ情報の辞書
        
    Returns:
        除外対象ならTrue
    """
    if not window_info:
        return False
    
    title = window_info.get("title", "").lower()
    process_name = window_info.get("process_name", "").lower()
    
    for excluded_app in config.EXCLUDED_APPS:
        excluded_lower = excluded_app.lower()
        if excluded_lower in title or excluded_lower in process_name:
            logger.debug(f"除外対象アプリを検出: {excluded_app}")
            return True
    
    return False


def capture_screenshot(
    output_path: Path,
    capture_mode: str = None,
    event_info: dict = None
) -> Tuple[bool, Optional[str]]:
    """
    スクリーンショットを撮影して保存する
    
    Args:
        output_path: 保存先のパス
        capture_mode: キャプチャモード ("active_window" or "full_screen")
        event_info: イベント情報（event_type, key_name, mouse_x, mouse_y等）
        
    Returns:
        (成功フラグ, エラーメッセージ)
    """
    if capture_mode is None:
        capture_mode = config.CAPTURE_MODE
    
    try:
        with mss.mss() as sct:
            # キャプチャ範囲を決定
            if capture_mode == "active_window":
                window_info = get_active_window_info()
                
                if not window_info:
                    logger.debug("アクティブウィンドウが取得できませんでした")
                    # フォールバックとして全画面をキャプチャ
                    monitor = sct.monitors[1]
                elif is_excluded_app(window_info):
                    logger.debug("除外対象アプリのためキャプチャをスキップします")
                    return False, "excluded_app"
                else:
                    rect = window_info["rect"]
                    monitor = {
                        "left": rect["left"],
                        "top": rect["top"],
                        "width": rect["width"],
                        "height": rect["height"]
                    }
                    logger.debug(f"アクティブウィンドウをキャプチャ: {window_info.get('title', 'Unknown')}")
            else:
                # 全画面キャプチャ
                monitor = sct.monitors[1]
            
            # スクリーンショットを撮影
            screenshot = sct.grab(monitor)
            
            # PIL Imageに変換
            img = Image.frombytes(
                "RGB",
                screenshot.size,
                screenshot.bgra,
                "raw",
                "BGRX"
            )
            
            # リサイズ
            img = resize_image(img, config.IMAGE_WIDTH, config.IMAGE_HEIGHT)
            
            # 保存
            output_path.parent.mkdir(parents=True, exist_ok=True)
            img.save(
                output_path,
                format=config.IMAGE_FORMAT,
                quality=config.IMAGE_QUALITY,
                optimize=True
            )
            
            logger.debug(f"Screenshot saved: {output_path}")
            
            # マウスイベントの場合、アノテーション画像を生成（v1.3+）
            annotated_path = None
            if event_info and event_info.get("event_type") == "mouse":
                mouse_x = event_info.get("mouse_x")
                mouse_y = event_info.get("mouse_y")
                button = event_info.get("button", "left")
                
                if mouse_x is not None and mouse_y is not None:
                    annotated_path = create_annotated_image(
                        output_path,
                        mouse_x,
                        mouse_y,
                        button,
                        monitor
                    )
            
            # イベント情報をメタデータとして保存
            if event_info:
                # アノテーション画像のパスを追加
                if annotated_path:
                    event_info["annotated_image"] = str(annotated_path)
                
                metadata_path = output_path.with_suffix('.json')
                import json
                try:
                    with open(metadata_path, 'w', encoding='utf-8') as f:
                        json.dump(event_info, f, ensure_ascii=False, indent=2)
                    logger.debug(f"Metadata saved: {metadata_path}")
                except Exception as e:
                    logger.warning(f"Failed to save metadata: {e}")
            
            return True, None
            
    except PermissionError as e:
        log_error_code(logger, "E005", f"画面キャプチャの権限がありません: {e}")
        return False, "permission_error"
    except OSError as e:
        if "No space left on device" in str(e):
            log_error_code(logger, "E004", str(e))
            return False, "disk_full"
        else:
            log_error_code(logger, "E006", str(e))
            return False, "io_error"
    except Exception as e:
        logger.error(f"スクリーンショット撮影エラー: {e}", exc_info=True)
        return False, str(e)


def resize_image(img: Image.Image, max_width: int, max_height: int) -> Image.Image:
    """
    画像をアスペクト比を維持したままリサイズする
    
    Args:
        img: PIL Image オブジェクト
        max_width: 最大幅
        max_height: 最大高さ
        
    Returns:
        リサイズされた画像
    """
    original_width, original_height = img.size
    
    # アスペクト比を計算
    ratio = min(max_width / original_width, max_height / original_height)
    
    # リサイズが不要な場合はそのまま返す
    if ratio >= 1:
        return img
    
    new_width = int(original_width * ratio)
    new_height = int(original_height * ratio)
    
    return img.resize((new_width, new_height), Image.Resampling.LANCZOS)


def create_annotated_image(
    original_path: Path,
    click_x: int,
    click_y: int,
    button: str,
    monitor: dict
) -> Optional[Path]:
    """
    クリック位置をマークしたアノテーション画像を生成する（v1.3+）
    
    Args:
        original_path: 元画像のパス
        click_x: クリック位置のX座標（スクリーン座標）
        click_y: クリック位置のY座標（スクリーン座標）
        button: ボタン種別 ("left", "right", "middle")
        monitor: キャプチャ範囲（left, top, width, height）
        
    Returns:
        アノテーション画像のパス、またはNone（生成しない場合）
    """
    if not config.ANNOTATE_CLICKS:
        return None
    
    try:
        # 元画像を読み込み
        img = Image.open(original_path)
        draw = ImageDraw.Draw(img)
        
        # スクリーン座標をキャプチャ画像内の座標に変換
        relative_x = click_x - monitor["left"]
        relative_y = click_y - monitor["top"]
        
        # リサイズ後の座標に変換
        original_width = monitor["width"]
        original_height = monitor["height"]
        resized_width, resized_height = img.size
        
        scale_x = resized_width / original_width
        scale_y = resized_height / original_height
        
        annotated_x = int(relative_x * scale_x)
        annotated_y = int(relative_y * scale_y)
        
        # ボタンに応じた色を選択
        color = config.BUTTON_COLORS.get(button, config.BUTTON_COLORS["left"])
        
        # 円を描画
        radius = config.ANNOTATION_CIRCLE_RADIUS
        line_width = config.ANNOTATION_LINE_WIDTH
        
        bbox = [
            annotated_x - radius,
            annotated_y - radius,
            annotated_x + radius,
            annotated_y + radius
        ]
        
        draw.ellipse(bbox, outline=color, width=line_width)
        
        # アノテーション画像を保存
        annotated_path = original_path.with_name(
            original_path.stem + "_annotated" + original_path.suffix
        )
        img.save(
            annotated_path,
            format=config.IMAGE_FORMAT,
            quality=config.IMAGE_QUALITY,
            optimize=True
        )
        
        logger.debug(f"Annotated image created: {annotated_path}")
        return annotated_path
        
    except Exception as e:
        logger.error(f"Failed to create annotated image: {e}", exc_info=True)
        return None


def create_session_directory() -> Path:
    """
    セッション用の一時ディレクトリを作成する
    
    Returns:
        作成されたディレクトリのパス
    """
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    session_dir = config.TEMP_DIR / timestamp
    session_dir.mkdir(parents=True, exist_ok=True)
    logger.info(f"Session directory created: {session_dir}")
    return session_dir
