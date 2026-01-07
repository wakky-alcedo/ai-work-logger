"""
v1.5 デバッグUI機能のテスト
DebugOverlayクラスの基本機能をテストする
"""
import unittest
from pathlib import Path
import sys

# プロジェクトルートをパスに追加
sys.path.insert(0, str(Path(__file__).parent.parent))

import config
from utils.debug_overlay import DebugOverlay, create_debug_overlay


class TestDebugOverlayBasic(unittest.TestCase):
    """DebugOverlayの基本機能テスト"""
    
    def test_import(self):
        """インポートが正常に動作するか"""
        # インポート済みのモジュールが使用できるか確認
        self.assertIsNotNone(DebugOverlay)
        self.assertIsNotNone(create_debug_overlay)
    
    def test_create_overlay_disabled(self):
        """デバッグUIを無効化した状態で作成できるか"""
        overlay = create_debug_overlay(enabled=False)
        self.assertIsInstance(overlay, DebugOverlay)
        self.assertFalse(overlay.enabled)
    
    def test_create_overlay_enabled(self):
        """デバッグUIを有効化した状態で作成できるか"""
        overlay = create_debug_overlay(enabled=True)
        self.assertIsInstance(overlay, DebugOverlay)
        self.assertTrue(overlay.enabled)
    
    def test_overlay_positions(self):
        """全ての表示位置が設定できるか"""
        positions = ["top-right", "top-left", "bottom-right", "bottom-left"]
        for pos in positions:
            overlay = create_debug_overlay(position=pos, enabled=False)
            self.assertEqual(overlay.position, pos)
    
    def test_overlay_display_time(self):
        """表示時間が正しく設定されるか"""
        display_time = 2.5
        overlay = create_debug_overlay(display_time=display_time, enabled=False)
        self.assertEqual(overlay.display_time, display_time)
    
    def test_show_method_disabled(self):
        """無効化状態でshow()を呼んでもエラーにならないか"""
        overlay = create_debug_overlay(enabled=False)
        try:
            overlay.show("keyboard", "Ctrl+S", "14:22:01.234")
            result = True
        except Exception:
            result = False
        self.assertTrue(result)
    
    def test_show_keyboard_event(self):
        """キーボードイベントの表示（実際には表示しない、エラーチェックのみ）"""
        overlay = create_debug_overlay(enabled=False)
        try:
            overlay.show("keyboard", "Alt+Tab", "14:22:15.567")
            result = True
        except Exception:
            result = False
        self.assertTrue(result)
    
    def test_show_mouse_event(self):
        """マウスイベントの表示（実際には表示しない、エラーチェックのみ）"""
        overlay = create_debug_overlay(enabled=False)
        try:
            overlay.show("mouse", "Left Click (794, 410)", "14:22:01.123")
            result = True
        except Exception:
            result = False
        self.assertTrue(result)
    
    def test_config_integration(self):
        """config.pyの設定値が正しく読み込まれるか"""
        self.assertFalse(config.ENABLE_DEBUG_OVERLAY)
        self.assertEqual(config.DEBUG_OVERLAY_POSITION, "top-right")
        self.assertEqual(config.DEBUG_OVERLAY_DISPLAY_TIME, 1.5)


if __name__ == '__main__':
    print("Running v1.5 Debug UI Basic Tests...")
    print("=" * 60)
    unittest.main(verbosity=2)
