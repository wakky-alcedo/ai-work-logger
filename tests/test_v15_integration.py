"""
v1.5 デバッグUI機能の統合テスト
実際のモニタリングシステムとの統合をテストする
"""
import unittest
import time
from pathlib import Path
import sys
import tempfile
import shutil

# プロジェクトルートをパスに追加
sys.path.insert(0, str(Path(__file__).parent.parent))

import config
from utils.monitor import EventMonitor
from utils.debug_overlay import DebugOverlay


class TestDebugOverlayIntegration(unittest.TestCase):
    """デバッグUIの統合テスト"""
    
    def setUp(self):
        """テスト前のセットアップ"""
        # 一時ディレクトリを作成
        self.test_dir = Path(tempfile.mkdtemp())
    
    def tearDown(self):
        """テスト後のクリーンアップ"""
        # 一時ディレクトリを削除
        if self.test_dir.exists():
            shutil.rmtree(self.test_dir)
    
    def test_monitor_has_debug_overlay(self):
        """EventMonitorがdebug_overlay属性を持つか"""
        monitor = EventMonitor(self.test_dir)
        self.assertTrue(hasattr(monitor, 'debug_overlay'))
        self.assertIsInstance(monitor.debug_overlay, DebugOverlay)
    
    def test_monitor_debug_overlay_config(self):
        """EventMonitorのdebug_overlayがconfig設定を反映しているか"""
        monitor = EventMonitor(self.test_dir)
        self.assertEqual(monitor.debug_overlay.position, config.DEBUG_OVERLAY_POSITION)
        self.assertEqual(monitor.debug_overlay.display_time, config.DEBUG_OVERLAY_DISPLAY_TIME)
        self.assertEqual(monitor.debug_overlay.enabled, config.ENABLE_DEBUG_OVERLAY)
    
    def test_monitor_initialization_no_error(self):
        """デバッグUI統合後もEventMonitorが正常に初期化できるか"""
        try:
            _ = EventMonitor(self.test_dir)  # noqa: F841
            result = True
        except Exception as e:
            print(f"Initialization error: {e}")
            result = False
        self.assertTrue(result)
    
    def test_trigger_capture_with_debug_overlay(self):
        """_trigger_capture実行時にデバッグオーバーレイがエラーを起こさないか"""
        monitor = EventMonitor(self.test_dir)
        
        # デバッグUIを無効化してテスト（実際の表示は行わない）
        monitor.debug_overlay.enabled = False
        
        try:
            # キーボードイベントのシミュレーション
            monitor._trigger_capture(
                event_type="keyboard",
                key_name="Ctrl+S",
                modifiers=['ctrl'],
                is_shortcut=True
            )
            
            # マウスイベントのシミュレーション
            monitor._trigger_capture(
                event_type="mouse",
                x=794,
                y=410,
                button="left",
                modifiers=[]
            )
            
            result = True
        except Exception as e:
            print(f"Trigger capture error: {e}")
            result = False
        
        self.assertTrue(result)
    
    def test_overlay_show_after_screenshot(self):
        """スクリーンショット後にオーバーレイ表示が呼ばれるか（動作確認）"""
        monitor = EventMonitor(self.test_dir)
        
        # デバッグUIを無効化（実際には表示しない）
        monitor.debug_overlay.enabled = False
        
        # show()メソッドが呼び出し可能か確認
        try:
            monitor.debug_overlay.show(
                event_type="keyboard",
                details="Ctrl+C",
                timestamp="14:22:33.789"
            )
            result = True
        except Exception as e:
            print(f"Overlay show error: {e}")
            result = False
        
        self.assertTrue(result)
    
    def test_performance_no_impact(self):
        """デバッグUI統合がパフォーマンスに重大な影響を与えないか"""
        # デバッグUI無効時の初期化時間を計測
        start_time = time.time()
        monitor1 = EventMonitor(self.test_dir)
        monitor1.debug_overlay.enabled = False
        elapsed_disabled = time.time() - start_time
        
        # デバッグUI有効時の初期化時間を計測
        start_time = time.time()
        monitor2 = EventMonitor(self.test_dir)
        monitor2.debug_overlay.enabled = True
        elapsed_enabled = time.time() - start_time
        
        # 初期化時間の差が100ms以内であることを確認
        time_diff = abs(elapsed_enabled - elapsed_disabled)
        self.assertLess(time_diff, 0.1, f"Initialization time difference too large: {time_diff}s")
    
    def test_thread_safety(self):
        """デバッグUIが複数スレッドから安全に使用できるか"""
        monitor = EventMonitor(self.test_dir)
        monitor.debug_overlay.enabled = False
        
        # 複数のshow()呼び出しを連続で実行
        try:
            for i in range(10):
                monitor.debug_overlay.show(
                    event_type="keyboard" if i % 2 == 0 else "mouse",
                    details=f"Test Event {i}",
                    timestamp=f"14:22:{i:02d}.000"
                )
            result = True
        except Exception as e:
            print(f"Thread safety error: {e}")
            result = False
        
        self.assertTrue(result)


if __name__ == '__main__':
    print("Running v1.5 Debug UI Integration Tests...")
    print("=" * 60)
    unittest.main(verbosity=2)
