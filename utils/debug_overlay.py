"""
デバッグUI表示モジュール (v1.5)
キー操作を画面上にオーバーレイ表示してデバッグを支援する
"""
import ctypes
import sys
import threading
import tkinter as tk
from tkinter import font as tkfont
from typing import Optional
from datetime import datetime

# Windows 10 2004+ でウィンドウをスクリーンショットから除外するフラグ
_WDA_EXCLUDEFROMCAPTURE = 0x00000011


def _exclude_window_from_capture(hwnd: int) -> None:
    """ウィンドウをスクリーンショットの対象から除外する（Win32 API）.

    SetWindowDisplayAffinity(WDA_EXCLUDEFROMCAPTURE) を呼び出す．
    Windows 10 バージョン 2004 以降でのみ有効．
    非対応環境では何もしない（無視する）．

    Args:
        hwnd: 対象ウィンドウの HWND
    """
    if sys.platform != "win32":
        return
    try:
        ctypes.windll.user32.SetWindowDisplayAffinity(hwnd, _WDA_EXCLUDEFROMCAPTURE)
    except Exception:
        pass

from utils.logger import setup_logger

logger = setup_logger(__name__)


class DebugOverlay:
    """
    デバッグ用オーバーレイUI管理クラス
    
    画面の四隅に操作情報を一時的に表示する。
    スクリーンショット撮影に影響を与えないよう、非同期で表示する。
    """
    
    def __init__(self, position: str = "top-right", display_time: float = 1.5, enabled: bool = True):
        """
        初期化
        
        Args:
            position: 表示位置 ("top-right", "top-left", "bottom-right", "bottom-left")
            display_time: 表示時間（秒）
            enabled: デバッグUIの有効/無効
        """
        self.position = position
        self.display_time = display_time
        self.enabled = enabled
        
        # ウィンドウの寸法
        self.window_width = 300
        self.window_height = 100
        self.padding = 20  # 画面端からの余白
        
        # 現在表示中のウィンドウ（複数同時表示を防ぐ）
        self.current_window: Optional[tk.Tk] = None
        self.lock = threading.Lock()
        
        logger.debug(f"DebugOverlay initialized: position={position}, display_time={display_time}s, enabled={enabled}")
    
    def show(self, event_type: str, details: str, timestamp: Optional[str] = None):
        """
        オーバーレイを表示（非同期）
        
        この関数はスクリーンショット撮影後に呼び出される。
        別スレッドで実行されるため、メインスレッドをブロックしない。
        
        Args:
            event_type: イベント種別 ("keyboard" or "mouse")
            details: 操作詳細（例: "Ctrl+S", "Left Click (794, 410)"）
            timestamp: タイムスタンプ（省略時は現在時刻）
        """
        if not self.enabled:
            return
        
        # タイムスタンプが指定されていない場合は現在時刻を使用
        if timestamp is None:
            timestamp = datetime.now().strftime("%H:%M:%S.%f")[:-3]  # ミリ秒まで
        
        # 別スレッドでUI表示を実行（メインスレッドをブロックしない）
        display_thread = threading.Thread(
            target=self._display_window,
            args=(event_type, details, timestamp),
            daemon=True
        )
        display_thread.start()
    
    def _display_window(self, event_type: str, details: str, timestamp: str):
        """
        Tkinterウィンドウを生成して表示（内部メソッド）
        
        Args:
            event_type: イベント種別
            details: 操作詳細
            timestamp: タイムスタンプ
        """
        with self.lock:
            try:
                # 既存のウィンドウがある場合は閉じる
                if self.current_window is not None:
                    try:
                        self.current_window.destroy()
                    except Exception:
                        pass
                    self.current_window = None
                
                # 新しいウィンドウを作成
                root = tk.Tk()
                self.current_window = root
                
                # アイコンの選択
                icon = "🎹" if event_type == "keyboard" else "🖱️"
                event_label = "Keyboard" if event_type == "keyboard" else "Mouse"
                
                # ウィンドウの設定
                root.overrideredirect(True)  # タイトルバーなし
                root.attributes('-topmost', True)  # 最前面表示
                root.attributes('-alpha', 0.85)  # 半透明（85%不透明度）
                
                # 背景色（暗い灰色）
                bg_color = "#2b2b2b"
                fg_color = "#ffffff"
                
                # フレームの作成
                frame = tk.Frame(root, bg=bg_color, padx=15, pady=12, relief=tk.FLAT, bd=0)
                frame.pack(fill=tk.BOTH, expand=True)
                
                # フォント設定
                title_font = tkfont.Font(family="Segoe UI", size=11, weight="bold")
                detail_font = tkfont.Font(family="Segoe UI", size=13, weight="bold")
                time_font = tkfont.Font(family="Consolas", size=9)
                
                # タイトル行（アイコン + イベント種別）
                title_label = tk.Label(
                    frame,
                    text=f"{icon} {event_label}",
                    bg=bg_color,
                    fg=fg_color,
                    font=title_font,
                    anchor=tk.W
                )
                title_label.pack(fill=tk.X, pady=(0, 4))
                
                # 操作詳細
                detail_label = tk.Label(
                    frame,
                    text=details,
                    bg=bg_color,
                    fg="#00d4ff",  # シアン色で強調
                    font=detail_font,
                    anchor=tk.W
                )
                detail_label.pack(fill=tk.X, pady=(0, 4))
                
                # タイムスタンプ
                time_label = tk.Label(
                    frame,
                    text=timestamp,
                    bg=bg_color,
                    fg="#888888",  # グレー
                    font=time_font,
                    anchor=tk.W
                )
                time_label.pack(fill=tk.X)
                
                # ウィンドウサイズの更新（HWND 確定後に除外フラグを適用）
                root.update_idletasks()
                _exclude_window_from_capture(root.winfo_id())
                window_width = frame.winfo_reqwidth()
                window_height = frame.winfo_reqheight()
                
                # ウィンドウの位置を計算
                screen_width = root.winfo_screenwidth()
                screen_height = root.winfo_screenheight()
                
                if self.position == "top-right":
                    x = screen_width - window_width - self.padding
                    y = self.padding
                elif self.position == "top-left":
                    x = self.padding
                    y = self.padding
                elif self.position == "bottom-right":
                    x = screen_width - window_width - self.padding
                    y = screen_height - window_height - self.padding
                elif self.position == "bottom-left":
                    x = self.padding
                    y = screen_height - window_height - self.padding
                else:
                    # デフォルトは右上
                    x = screen_width - window_width - self.padding
                    y = self.padding
                
                # ウィンドウの位置を設定
                root.geometry(f"{window_width}x{window_height}+{x}+{y}")
                
                # 自動クローズタイマーを設定
                root.after(int(self.display_time * 1000), lambda: self._close_window(root))
                
                # メインループを開始（このスレッド内で実行）
                root.mainloop()
                
            except Exception as e:
                logger.debug(f"Failed to display overlay: {e}")
            finally:
                if self.current_window == root:
                    self.current_window = None
    
    def hide(self) -> None:
        """表示中のオーバーレイを即座に閉じる.

        スクリーンショット撮影直前に呼ぶことで，
        オーバーレイが映り込むのを防ぐ．
        """
        with self.lock:
            if self.current_window is not None:
                try:
                    self.current_window.quit()
                    self.current_window.destroy()
                except Exception:
                    pass
                self.current_window = None

    def _close_window(self, window: tk.Tk):
        """
        指定時間後にウィンドウを自動で閉じる（内部メソッド）
        
        Args:
            window: 閉じるTkinterウィンドウ
        """
        try:
            window.quit()
            window.destroy()
        except Exception:
            pass


def create_debug_overlay(position: str = "top-right", 
                        display_time: float = 1.5,
                        enabled: bool = True) -> DebugOverlay:
    """
    DebugOverlayインスタンスを作成する
    
    Args:
        position: 表示位置
        display_time: 表示時間（秒）
        enabled: 有効/無効
        
    Returns:
        DebugOverlayインスタンス
    """
    return DebugOverlay(position=position, display_time=display_time, enabled=enabled)
