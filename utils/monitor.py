"""
操作イベント監視モジュール
キーボードとマウスのイベントを監視し、スクリーンショットをトリガーする
"""
import time
import threading
from pathlib import Path
from typing import Callable, Optional
from datetime import datetime
from pynput import keyboard, mouse
from pynput.keyboard import Key, KeyCode

import config
from utils.logger import setup_logger
from utils.capture import capture_screenshot

logger = setup_logger(__name__)


class EventMonitor:
    """操作イベント監視クラス"""
    
    def __init__(self, session_dir: Path):
        """
        初期化
        
        Args:
            session_dir: スクリーンショット保存先のセッションディレクトリ
        """
        self.session_dir = session_dir
        self.last_capture_time = 0
        self.capture_count = 0
        self.is_suspended = False
        self.is_running = False
        
        # リスナー
        self.keyboard_listener: Optional[keyboard.Listener] = None
        self.mouse_listener: Optional[mouse.Listener] = None
        
        # ホットキー検出用
        self.current_keys = set()
        
        # ロック（スレッドセーフ）
        self.lock = threading.Lock()
    
    def start(self):
        """監視を開始する"""
        if self.is_running:
            logger.warning("Monitor is already running")
            return
        
        self.is_running = True
        self.is_suspended = False
        
        logger.info("Recording started. Press Ctrl+C to stop.")
        logger.info(f"Hotkey: {config.SUSPEND_HOTKEY} to suspend/resume")
        
        # キーボードリスナーの開始（デーモンスレッド）
        self.keyboard_listener = keyboard.Listener(
            on_press=self._on_key_press,
            on_release=self._on_key_release
        )
        self.keyboard_listener.daemon = True
        self.keyboard_listener.start()
        
        # マウスリスナーの開始（デーモンスレッド）
        self.mouse_listener = mouse.Listener(
            on_click=self._on_mouse_click
        )
        self.mouse_listener.daemon = True
        self.mouse_listener.start()
    
    def stop(self):
        """監視を停止する"""
        if not self.is_running:
            return
        
        self.is_running = False
        
        if self.keyboard_listener:
            self.keyboard_listener.stop()
        
        if self.mouse_listener:
            self.mouse_listener.stop()
        
        logger.info(f"Recording stopped. Total captures: {self.capture_count}")
    
    def toggle_suspend(self):
        """サスペンド状態を切り替える"""
        self.is_suspended = not self.is_suspended
        status = "suspended" if self.is_suspended else "resumed"
        logger.info(f"Recording {status}")
    
    def _check_hotkey(self) -> bool:
        """
        ホットキーが押されているかチェック
        
        Returns:
            ホットキーが押されている場合True
        """
        # Ctrl+Shift+S のチェック
        required_keys = {
            Key.ctrl_l, Key.shift, KeyCode.from_char('s')
        }
        
        # 左右のCtrl, Shiftを考慮
        has_ctrl = Key.ctrl_l in self.current_keys or Key.ctrl_r in self.current_keys
        has_shift = Key.shift in self.current_keys or Key.shift_r in self.current_keys
        has_s = KeyCode.from_char('s') in self.current_keys or KeyCode.from_char('S') in self.current_keys
        
        return has_ctrl and has_shift and has_s
    
    def _on_key_press(self, key):
        """
        キー押下時のコールバック
        
        Args:
            key: 押されたキー
        """
        with self.lock:
            self.current_keys.add(key)
            
            # ホットキーチェック
            if self._check_hotkey():
                self.toggle_suspend()
                return
            
            # サスペンド中はキャプチャしない
            if self.is_suspended:
                return
            
            # キー名を取得
            try:
                if hasattr(key, 'char') and key.char:
                    key_name = key.char
                else:
                    key_name = str(key).replace('Key.', '')
            except:
                key_name = str(key)
            
            # キャプチャを実行
            self._trigger_capture("keyboard", key_name=key_name)
    
    def _on_key_release(self, key):
        """
        キーリリース時のコールバック
        
        Args:
            key: 離されたキー
        """
        with self.lock:
            self.current_keys.discard(key)
    
    def _on_mouse_click(self, x, y, button, pressed):
        """
        マウスクリック時のコールバック
        
        Args:
            x: X座標
            y: Y座標
            button: ボタン
            pressed: 押下状態
        """
        if not pressed:
            return
        
        with self.lock:
            # サスペンド中はキャプチャしない
            if self.is_suspended:
                return
            
            # ボタン名を取得
            button_name = str(button).replace('Button.', '')
            
            # キャプチャを実行
            self._trigger_capture("mouse", x=x, y=y, button=button_name)
    
    def _trigger_capture(self, event_type: str, x: int = None, y: int = None, button: str = None, key_name: str = None):
        """
        キャプチャをトリガーする（チャタリング対策付き）
        
        Args:
            event_type: イベントタイプ ("keyboard" or "mouse")
            x: マウスのX座標（オプション）
            y: マウスのY座標（オプション）
            button: マウスボタン名（オプション）
            key_name: キー名（オプション）
        """
        current_time = time.time()
        
        # チャタリング対策：DEBOUNCE_TIME以内の連続操作は無視
        if current_time - self.last_capture_time < config.DEBOUNCE_TIME:
            logger.debug(f"Debounced {event_type} event")
            return
        
        self.last_capture_time = current_time
        
        # ファイル名の生成
        self.capture_count += 1
        filename = f"img_{self.capture_count:04d}.jpg"
        output_path = self.session_dir / filename
        
        # イベント情報を構築
        event_info = {
            "event_type": event_type,
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "capture_number": self.capture_count
        }
        
        if event_type == "keyboard" and key_name:
            event_info["key"] = key_name
            logger.debug(f"Keyboard event: {key_name}")
        elif event_type == "mouse" and x is not None and y is not None:
            event_info["mouse_x"] = x
            event_info["mouse_y"] = y
            event_info["button"] = button or "left"
            logger.debug(f"Mouse event: button={button} at ({x}, {y})")
        
        # スクリーンショットを撮影
        success, error = capture_screenshot(output_path, event_info=event_info)
        
        if success:
            if event_type == "keyboard":
                logger.info(f"📸 Screenshot saved: {output_path} [Key: {key_name}]")
            else:
                logger.info(f"📸 Screenshot saved: {output_path} [Click: {button} at ({x}, {y})]")
        elif error == "excluded_app":
            logger.info(f"⏭️  Skipped (excluded app)")
        else:
            logger.warning(f"Screenshot failed: {error}")


def start_monitoring(session_dir: Path) -> EventMonitor:
    """
    イベント監視を開始する
    
    Args:
        session_dir: スクリーンショット保存先のセッションディレクトリ
        
    Returns:
        EventMonitorインスタンス
    """
    monitor = EventMonitor(session_dir)
    monitor.start()
    return monitor
