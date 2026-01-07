"""
クリック位置アノテーション機能のテスト（v1.3）
"""
import sys
from pathlib import Path

# プロジェクトルートをパスに追加
sys.path.insert(0, str(Path(__file__).parent.parent))

import unittest
from PIL import Image
import tempfile
import shutil
import config
from utils.capture import create_annotated_image


class TestClickAnnotation(unittest.TestCase):
    """クリック位置アノテーション機能のテスト"""
    
    def setUp(self):
        """テストのセットアップ"""
        # 一時ディレクトリを作成
        self.temp_dir = Path(tempfile.mkdtemp())
        
        # テスト用画像を作成（800x600の白い画像）
        self.test_image = self.temp_dir / "test.jpg"
        img = Image.new('RGB', (800, 600), color='white')
        img.save(self.test_image, format='JPEG', quality=80)
        
    def tearDown(self):
        """テストのクリーンアップ"""
        # 一時ディレクトリを削除
        if self.temp_dir.exists():
            shutil.rmtree(self.temp_dir)
    
    def test_create_annotated_image_left_click(self):
        """左クリックのアノテーション画像生成テスト"""
        monitor = {"left": 0, "top": 0, "width": 800, "height": 600}
        annotated_path = create_annotated_image(
            self.test_image,
            click_x=400,  # 中央
            click_y=300,
            button="left",
            monitor=monitor
        )
        
        self.assertIsNotNone(annotated_path)
        self.assertTrue(annotated_path.exists())
        self.assertEqual(annotated_path.stem, "test_annotated")
        
        # 画像が開けることを確認
        img = Image.open(annotated_path)
        self.assertIsNotNone(img)
        
    def test_create_annotated_image_right_click(self):
        """右クリックのアノテーション画像生成テスト"""
        monitor = {"left": 0, "top": 0, "width": 800, "height": 600}
        annotated_path = create_annotated_image(
            self.test_image,
            click_x=100,
            click_y=100,
            button="right",
            monitor=monitor
        )
        
        self.assertIsNotNone(annotated_path)
        self.assertTrue(annotated_path.exists())
        
    def test_create_annotated_image_middle_click(self):
        """中クリックのアノテーション画像生成テスト"""
        monitor = {"left": 0, "top": 0, "width": 800, "height": 600}
        annotated_path = create_annotated_image(
            self.test_image,
            click_x=700,
            click_y=500,
            button="middle",
            monitor=monitor
        )
        
        self.assertIsNotNone(annotated_path)
        self.assertTrue(annotated_path.exists())
        
    def test_create_annotated_image_with_offset(self):
        """オフセット付きウィンドウのアノテーション画像生成テスト"""
        # ウィンドウが(100, 50)の位置にある場合
        monitor = {"left": 100, "top": 50, "width": 800, "height": 600}
        annotated_path = create_annotated_image(
            self.test_image,
            click_x=500,  # スクリーン座標
            click_y=350,
            button="left",
            monitor=monitor
        )
        
        self.assertIsNotNone(annotated_path)
        self.assertTrue(annotated_path.exists())
        
    def test_button_colors(self):
        """ボタン色設定のテスト"""
        self.assertEqual(config.BUTTON_COLORS["left"], (0, 120, 255))
        self.assertEqual(config.BUTTON_COLORS["right"], (255, 0, 0))
        self.assertEqual(config.BUTTON_COLORS["middle"], (0, 255, 0))
        
    def test_annotation_disabled(self):
        """アノテーション無効時のテスト"""
        original_setting = config.ANNOTATE_CLICKS
        try:
            config.ANNOTATE_CLICKS = False
            
            monitor = {"left": 0, "top": 0, "width": 800, "height": 600}
            annotated_path = create_annotated_image(
                self.test_image,
                click_x=400,
                click_y=300,
                button="left",
                monitor=monitor
            )
            
            # アノテーションが無効の場合はNoneを返す
            self.assertIsNone(annotated_path)
            
        finally:
            config.ANNOTATE_CLICKS = original_setting


def run_tests():
    """テストを実行"""
    print("=" * 70)
    print("クリック位置アノテーション機能のテスト (v1.3)")
    print("=" * 70)
    print()
    
    # テストスイートを作成
    loader = unittest.TestLoader()
    suite = loader.loadTestsFromTestCase(TestClickAnnotation)
    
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
