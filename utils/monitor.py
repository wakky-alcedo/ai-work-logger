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
from utils.debug_overlay import create_debug_overlay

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
        
        # 修飾キー追跡（v1.2+）
        self.modifiers = {
            'ctrl': False,
            'alt': False,
            'shift': False,
            'cmd': False  # Windows Key / Command Key
        }
        
        # デバッグオーバーレイ（v1.5+）
        self.debug_overlay = create_debug_overlay(
            position=config.DEBUG_OVERLAY_POSITION,
            display_time=config.DEBUG_OVERLAY_DISPLAY_TIME,
            enabled=config.ENABLE_DEBUG_OVERLAY
        )
        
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
    
    def _update_modifiers(self, key, pressed: bool):
        """
        修飾キーの状態を更新する（v1.2+）
        
        Args:
            key: キーオブジェクト
            pressed: 押下状態（True=押下、False=リリース）
        """
        if key in (Key.ctrl, Key.ctrl_l, Key.ctrl_r):
            self.modifiers['ctrl'] = pressed
        elif key in (Key.alt, Key.alt_l, Key.alt_r, Key.alt_gr):
            self.modifiers['alt'] = pressed
        elif key in (Key.shift, Key.shift_l, Key.shift_r):
            self.modifiers['shift'] = pressed
        elif key in (Key.cmd, Key.cmd_l, Key.cmd_r):
            self.modifiers['cmd'] = pressed
    
    def _get_active_modifiers(self) -> list:
        """
        現在アクティブな修飾キーのリストを取得（v1.2+）
        
        Returns:
            アクティブな修飾キーのリスト
        """
        return [name for name, active in self.modifiers.items() if active]
    
    def _is_special_key(self, key) -> bool:
        """
        特殊キー（単独押下でキャプチャ対象）かどうかを判定（v1.2+）
        
        Args:
            key: キーオブジェクト
            
        Returns:
            特殊キーの場合True
        """
        if not hasattr(key, 'name'):
            return False
        
        key_name = key.name.lower()
        return key_name in config.SPECIAL_KEYS
    
    def _is_modifier_key(self, key) -> bool:
        """
        修飾キー単体かどうかを判定（v1.2+）
        
        Args:
            key: キーオブジェクト
            
        Returns:
            修飾キーの場合True
        """
        return key in (
            Key.ctrl, Key.ctrl_l, Key.ctrl_r,
            Key.alt, Key.alt_l, Key.alt_r, Key.alt_gr,
            Key.shift, Key.shift_l, Key.shift_r,
            Key.cmd, Key.cmd_l, Key.cmd_r
        )
    
    def _should_capture_key(self, key) -> bool:
        """
        キーイベントをキャプチャすべきかどうかを判定（v1.2+）
        
        Args:
            key: キーオブジェクト
            
        Returns:
            キャプチャすべき場合True
        """
        # 修飾キー単体は無視
        if self._is_modifier_key(key):
            return False
        
        # 特殊キーは常にキャプチャ
        if self._is_special_key(key):
            return True
        
        # ショートカットキー（Ctrl、Alt、Cmdのいずれかと組み合わせ）
        active_mods = self._get_active_modifiers()
        has_significant_modifier = any(mod in active_mods for mod in ['ctrl', 'alt', 'cmd'])
        
        if has_significant_modifier:
            return True
        
        # 通常文字入力のフィルタリング
        if config.CAPTURE_NORMAL_KEYS:
            return True  # すべてキャプチャ
        
        # Shift+文字は通常入力とみなして無視（大文字や記号入力）
        if active_mods == ['shift'] or not active_mods:
            return False
        
        return False
    
    def _format_key_name(self, key) -> str:
        """
        キー名を整形してショートカット形式で返す（v1.2+, v1.5修正）
        
        Args:
            key: キーオブジェクト
            
        Returns:
            整形されたキー名（例: "Ctrl+S", "Enter", "Alt+F4"）
        """
        # 修飾キーのプレフィックス
        modifiers = []
        if self.modifiers['ctrl']:
            modifiers.append('Ctrl')
        if self.modifiers['alt']:
            modifiers.append('Alt')
        if self.modifiers['cmd']:
            modifiers.append('Win')
        if self.modifiers['shift'] and (self.modifiers['ctrl'] or self.modifiers['alt'] or self.modifiers['cmd']):
            # 他の修飾キーと組み合わせの場合のみShiftを表示
            modifiers.append('Shift')
        
        # ベースキー名
        if hasattr(key, 'char') and key.char:
            # 制御文字の処理（v1.5修正）
            # Ctrl+A～Ctrl+Z は制御文字 \x01～\x1a として表現されるため、
            # これを人間が読める形式（A～Z）に変換する
            char_code = ord(key.char)
            if 1 <= char_code <= 26:
                # Ctrl+A=1, Ctrl+B=2, ..., Ctrl+Z=26
                base_key = chr(char_code + 64)  # 'A'=65, 'B'=66, ...
            elif char_code == 27:
                # Ctrl+[ (Escape)
                base_key = '['
            elif char_code == 28:
                # Ctrl+\ 
                base_key = '\\'
            elif char_code == 29:
                # Ctrl+]
                base_key = ']'
            elif char_code == 0:
                # Ctrl+Space など
                base_key = 'Space'
            else:
                # 通常の文字
                base_key = key.char.upper()
        elif hasattr(key, 'name'):
            # 特殊キー名の整形
            name = key.name
            if name.startswith('Key.'):
                name = name[4:]
            # スネークケースをタイトルケースに変換（例: page_up -> PageUp）
            base_key = ''.join(word.capitalize() for word in name.split('_'))
        else:
            base_key = str(key).replace('Key.', '')
        
        # ショートカット形式で結合
        if modifiers:
            return '+'.join(modifiers) + '+' + base_key
        else:
            return base_key
    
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
            
            # 修飾キーの状態を更新（v1.2+）
            self._update_modifiers(key, pressed=True)
            
            # ホットキーチェック
            if self._check_hotkey():
                self.toggle_suspend()
                return
            
            # サスペンド中はキャプチャしない
            if self.is_suspended:
                return
            
            # キャプチャ対象かどうかを判定（v1.2+）
            if not self._should_capture_key(key):
                logger.debug(f"Key filtered: {key}")
                return
            
            # キー名を整形（ショートカット形式）
            key_name = self._format_key_name(key)
            
            # 修飾キーの情報を取得
            active_modifiers = self._get_active_modifiers()
            is_shortcut = len(active_modifiers) > 0 and any(mod in active_modifiers for mod in ['ctrl', 'alt', 'cmd'])
            
            # キャプチャを実行
            self._trigger_capture(
                "keyboard", 
                key_name=key_name,
                modifiers=active_modifiers,
                is_shortcut=is_shortcut
            )
    
    def _on_key_release(self, key):
        """
        キーリリース時のコールバック
        
        Args:
            key: 離されたキー
        """
        with self.lock:
            self.current_keys.discard(key)
            # 修飾キーの状態を更新（v1.2+）
            self._update_modifiers(key, pressed=False)
    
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
            
            # 現在の修飾キー状態を取得（v1.3+）
            active_modifiers = self._get_active_modifiers()
            
            # キャプチャを実行
            self._trigger_capture("mouse", x=x, y=y, button=button_name, modifiers=active_modifiers)
    
    def _trigger_capture(self, event_type: str, x: int = None, y: int = None, button: str = None, 
                        key_name: str = None, modifiers: list = None, is_shortcut: bool = False):
        """
        キャプチャをトリガーする（チャタリング対策付き）
        
        Args:
            event_type: イベントタイプ ("keyboard" or "mouse")
            x: マウスのX座標（オプション）
            y: マウスのY座標（オプション）
            button: マウスボタン名（オプション）
            key_name: キー名（オプション）
            modifiers: 修飾キーのリスト（v1.2+）
            is_shortcut: ショートカットキーかどうか（v1.2+）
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
            event_info["modifiers"] = modifiers or []
            event_info["is_shortcut"] = is_shortcut
            logger.debug(f"Keyboard event: {key_name} (modifiers: {modifiers}, shortcut: {is_shortcut})")
        elif event_type == "mouse" and x is not None and y is not None:
            event_info["mouse_x"] = x
            event_info["mouse_y"] = y
            event_info["button"] = button or "left"
            event_info["modifiers"] = modifiers or []
            logger.debug(f"Mouse event: button={button} at ({x}, {y}) with modifiers: {modifiers}")
        
        # 前回のオーバーレイが残っていればスクショ前に閉じる（映り込み防止）
        self.debug_overlay.hide()
        time.sleep(0.05)  # ウィンドウが破棄されるのを待つ

        # スクリーンショットを撮影
        success, error = capture_screenshot(output_path, event_info=event_info)
        
        if success:
            # ログ出力
            if event_type == "keyboard":
                logger.info(f"📸 Screenshot saved: {output_path} [Key: {key_name}]")
            else:
                # 修飾キー付きクリックの表示（v1.3+）
                if modifiers:
                    mod_str = '+'.join([m.capitalize() for m in modifiers])
                    logger.info(f"📸 Screenshot saved: {output_path} [Click: {mod_str}+{button} at ({x}, {y})]")
                else:
                    logger.info(f"📸 Screenshot saved: {output_path} [Click: {button} at ({x}, {y})]")
            
            # デバッグオーバーレイを表示（v1.5+）
            # 重要: スクリーンショット撮影後に表示（非同期で実行されるため影響なし）
            if event_type == "keyboard" and key_name:
                self.debug_overlay.show(
                    event_type="keyboard",
                    details=key_name,
                    timestamp=event_info["timestamp"].split()[1]  # 時刻部分のみ
                )
            elif event_type == "mouse" and x is not None and y is not None:
                # マウスクリックの詳細文字列を構築
                if modifiers:
                    mod_str = '+'.join([m.capitalize() for m in modifiers])
                    click_details = f"{mod_str}+{button.capitalize()} Click ({x}, {y})"
                else:
                    click_details = f"{button.capitalize()} Click ({x}, {y})"
                
                self.debug_overlay.show(
                    event_type="mouse",
                    details=click_details,
                    timestamp=event_info["timestamp"].split()[1]  # 時刻部分のみ
                )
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
