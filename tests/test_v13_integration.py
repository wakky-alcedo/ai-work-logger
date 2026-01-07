"""
v1.3統合テスト - 修飾キー付きクリックとアノテーション画像の統合テスト
"""
import sys
from pathlib import Path

# プロジェクトルートをパスに追加
sys.path.insert(0, str(Path(__file__).parent.parent))

import unittest
from PIL import Image
import tempfile
import shutil
import json
import config
from utils.capture import capture_screenshot


class TestV13Integration(unittest.TestCase):
    """v1.3統合テスト"""
    
    def setUp(self):
        """テストのセットアップ"""
        # 一時ディレクトリを作成
        self.temp_dir = Path(tempfile.mkdtemp())
        
    def tearDown(self):
        """テストのクリーンアップ"""
        # 一時ディレクトリを削除
        if self.temp_dir.exists():
            shutil.rmtree(self.temp_dir)
    
    def test_mouse_event_with_modifiers(self):
        """修飾キー付きマウスイベントのキャプチャテスト"""
        output_path = self.temp_dir / "img_0001.jpg"
        
        # Ctrl+左クリックのイベント情報
        event_info = {
            "event_type": "mouse",
            "timestamp": "2026-01-07 15:00:00",
            "capture_number": 1,
            "mouse_x": 400,
            "mouse_y": 300,
            "button": "left",
            "modifiers": ["ctrl"]
        }
        
        # スクリーンショットをキャプチャ
        success, error = capture_screenshot(
            output_path,
            capture_mode="full_screen",
            event_info=event_info
        )
        
        self.assertTrue(success, f"Capture failed: {error}")
        self.assertTrue(output_path.exists())
        
        # メタデータファイルを確認
        metadata_path = output_path.with_suffix('.json')
        self.assertTrue(metadata_path.exists())
        
        with open(metadata_path, 'r', encoding='utf-8') as f:
            metadata = json.load(f)
        
        self.assertEqual(metadata["event_type"], "mouse")
        self.assertEqual(metadata["modifiers"], ["ctrl"])
        self.assertEqual(metadata["button"], "left")
        
        # アノテーション画像が生成されているか確認
        if config.ANNOTATE_CLICKS:
            self.assertIn("annotated_image", metadata)
            annotated_path = Path(metadata["annotated_image"])
            self.assertTrue(annotated_path.exists())
            
            # アノテーション画像が開けることを確認
            img = Image.open(annotated_path)
            self.assertIsNotNone(img)
    
    def test_keyboard_event_no_annotation(self):
        """キーボードイベントではアノテーション画像が生成されないことを確認"""
        output_path = self.temp_dir / "img_0002.jpg"
        
        # キーボードイベント情報
        event_info = {
            "event_type": "keyboard",
            "timestamp": "2026-01-07 15:00:01",
            "capture_number": 2,
            "key": "Ctrl+S",
            "modifiers": ["ctrl"],
            "is_shortcut": True
        }
        
        # スクリーンショットをキャプチャ
        success, error = capture_screenshot(
            output_path,
            capture_mode="full_screen",
            event_info=event_info
        )
        
        self.assertTrue(success, f"Capture failed: {error}")
        self.assertTrue(output_path.exists())
        
        # メタデータファイルを確認
        metadata_path = output_path.with_suffix('.json')
        self.assertTrue(metadata_path.exists())
        
        with open(metadata_path, 'r', encoding='utf-8') as f:
            metadata = json.load(f)
        
        # キーボードイベントではアノテーション画像は生成されない
        self.assertNotIn("annotated_image", metadata)
        
        # アノテーション画像ファイルが存在しないことを確認
        annotated_path = output_path.with_name(output_path.stem + "_annotated" + output_path.suffix)
        self.assertFalse(annotated_path.exists())
    
    def test_all_button_types(self):
        """すべてのボタンタイプのアノテーション生成テスト"""
        buttons = ["left", "right", "middle"]
        
        for idx, button in enumerate(buttons, 1):
            output_path = self.temp_dir / f"img_000{idx}.jpg"
            
            event_info = {
                "event_type": "mouse",
                "timestamp": f"2026-01-07 15:00:0{idx}",
                "capture_number": idx,
                "mouse_x": 100 * idx,
                "mouse_y": 100 * idx,
                "button": button,
                "modifiers": []
            }
            
            success, error = capture_screenshot(
                output_path,
                capture_mode="full_screen",
                event_info=event_info
            )
            
            self.assertTrue(success, f"Capture failed for {button}: {error}")
            
            if config.ANNOTATE_CLICKS:
                metadata_path = output_path.with_suffix('.json')
                with open(metadata_path, 'r', encoding='utf-8') as f:
                    metadata = json.load(f)
                
                annotated_path = Path(metadata["annotated_image"])
                self.assertTrue(annotated_path.exists(), f"Annotated image not found for {button}")


def run_tests():
    """テストを実行"""
    print("=" * 70)
    print("v1.3 統合テスト - 修飾キー付きクリックとアノテーション画像")
    print("=" * 70)
    print()
    
    # テストスイートを作成
    loader = unittest.TestLoader()
    suite = loader.loadTestsFromTestCase(TestV13Integration)
    
    # テストを実行
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    # 結果のサマリーを表示
    print()
    print("=" * 70)
    print(f"テスト結果: {result.testsRun} 件実行")
    print(f"成功: {result.testsRun - len(result.failures) - len(result.errors)} 件")
    print(f"失敗: {len(result.failures)} 件")
    print(f"エラー: {len(result.errors)} 件")
    print("=" * 70)
    
    return result.wasSuccessful()


if __name__ == "__main__":
    success = run_tests()
    sys.exit(0 if success else 1)
