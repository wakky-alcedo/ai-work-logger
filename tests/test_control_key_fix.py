"""
制御文字の修正テスト
Ctrl+A～Ctrl+Zが正しく "Ctrl+A" 形式で表示されることを確認
"""
import unittest
from pathlib import Path
import sys
import tempfile
import shutil

# プロジェクトルートをパスに追加
sys.path.insert(0, str(Path(__file__).parent.parent))

from utils.monitor import EventMonitor
from pynput.keyboard import KeyCode


class TestControlKeyFix(unittest.TestCase):
    """制御文字の処理テスト"""
    
    def setUp(self):
        """テスト前のセットアップ"""
        # 一時ディレクトリを作成
        self.test_dir = Path(tempfile.mkdtemp())
    
    def tearDown(self):
        """テスト後のクリーンアップ"""
        # 一時ディレクトリを削除
        if self.test_dir.exists():
            shutil.rmtree(self.test_dir)
    
    def test_ctrl_c_format(self):
        """Ctrl+Cが正しく "Ctrl+C" と表示されるか"""
        monitor = EventMonitor(self.test_dir)
        monitor.debug_overlay.enabled = False
        
        # Ctrl キーを押した状態にする
        monitor.modifiers['ctrl'] = True
        
        # Ctrl+C のキーオブジェクトをシミュレート（制御文字 \x03）
        key = KeyCode.from_char('\x03')
        
        # キー名を整形
        key_name = monitor._format_key_name(key)
        
        # 期待値: "Ctrl+C"
        self.assertEqual(key_name, "Ctrl+C", f"Expected 'Ctrl+C', got '{key_name}'")
    
    def test_ctrl_a_format(self):
        """Ctrl+Aが正しく "Ctrl+A" と表示されるか"""
        monitor = EventMonitor(self.test_dir)
        monitor.debug_overlay.enabled = False
        
        monitor.modifiers['ctrl'] = True
        key = KeyCode.from_char('\x01')  # Ctrl+A
        
        key_name = monitor._format_key_name(key)
        self.assertEqual(key_name, "Ctrl+A")
    
    def test_ctrl_z_format(self):
        """Ctrl+Zが正しく "Ctrl+Z" と表示されるか"""
        monitor = EventMonitor(self.test_dir)
        monitor.debug_overlay.enabled = False
        
        monitor.modifiers['ctrl'] = True
        key = KeyCode.from_char('\x1a')  # Ctrl+Z (26)
        
        key_name = monitor._format_key_name(key)
        self.assertEqual(key_name, "Ctrl+Z")
    
    def test_ctrl_bracket_format(self):
        """Ctrl+[が正しく "Ctrl+[" と表示されるか"""
        monitor = EventMonitor(self.test_dir)
        monitor.debug_overlay.enabled = False
        
        monitor.modifiers['ctrl'] = True
        key = KeyCode.from_char('\x1b')  # Ctrl+[ (Escape, 27)
        
        key_name = monitor._format_key_name(key)
        self.assertEqual(key_name, "Ctrl+[")
    
    def test_normal_char_format(self):
        """通常の文字が正しく表示されるか"""
        monitor = EventMonitor(self.test_dir)
        monitor.debug_overlay.enabled = False
        
        monitor.modifiers['ctrl'] = False
        key = KeyCode.from_char('a')
        
        key_name = monitor._format_key_name(key)
        self.assertEqual(key_name, "A")  # 大文字に変換される
    
    def test_ctrl_s_format(self):
        """Ctrl+Sが正しく "Ctrl+S" と表示されるか"""
        monitor = EventMonitor(self.test_dir)
        monitor.debug_overlay.enabled = False
        
        monitor.modifiers['ctrl'] = True
        key = KeyCode.from_char('\x13')  # Ctrl+S (19)
        
        key_name = monitor._format_key_name(key)
        self.assertEqual(key_name, "Ctrl+S")
    
    def test_all_ctrl_letters(self):
        """Ctrl+A～Ctrl+Z全てが正しく表示されるか"""
        monitor = EventMonitor(self.test_dir)
        monitor.debug_overlay.enabled = False
        
        monitor.modifiers['ctrl'] = True
        
        # Ctrl+A (1) から Ctrl+Z (26) まで
        for i in range(1, 27):
            key = KeyCode.from_char(chr(i))
            key_name = monitor._format_key_name(key)
            expected_letter = chr(i + 64)  # A=65, B=66, ...
            expected = f"Ctrl+{expected_letter}"
            self.assertEqual(key_name, expected, 
                           f"Failed for Ctrl+{expected_letter}: got '{key_name}'")


if __name__ == '__main__':
    print("Running Control Key Fix Tests...")
    print("=" * 60)
    unittest.main(verbosity=2)
