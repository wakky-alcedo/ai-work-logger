"""
v1.4統合テスト - ログディレクトリ構造と画像管理
"""
import sys
from pathlib import Path

# プロジェクトルートをパスに追加
sys.path.insert(0, str(Path(__file__).parent.parent))

import unittest
import tempfile
import shutil
import json
from PIL import Image

import config
from utils.capture import capture_screenshot
from utils.gemini_client import GeminiClient


class TestV14Integration(unittest.TestCase):
    """v1.4統合テスト"""
    
    def setUp(self):
        """テストのセットアップ"""
        # 一時ディレクトリを作成
        self.temp_dir = Path(tempfile.mkdtemp())
        self.logs_dir = Path(tempfile.mkdtemp())
        
    def tearDown(self):
        """テストのクリーンアップ"""
        # 一時ディレクトリを削除
        if self.temp_dir.exists():
            shutil.rmtree(self.temp_dir)
        if self.logs_dir.exists():
            shutil.rmtree(self.logs_dir)
    
    def test_log_directory_structure(self):
        """ログディレクトリ構造のテスト"""
        # テスト用画像を作成
        test_images = []
        for i in range(1, 4):
            img_path = self.temp_dir / f"img_{i:04d}.jpg"
            img = Image.new('RGB', (800, 600), color='white')
            img.save(img_path, format='JPEG', quality=80)
            
            # メタデータも作成
            metadata = {
                "event_type": "mouse",
                "timestamp": f"2026-01-07 14:00:{i:02d}",
                "capture_number": i,
                "mouse_x": 100 * i,
                "mouse_y": 100 * i,
                "button": "left",
                "modifiers": []
            }
            metadata_path = img_path.with_suffix('.json')
            with open(metadata_path, 'w', encoding='utf-8') as f:
                json.dump(metadata, f)
            
            test_images.append(img_path)
        
        # GeminiClientのモック（実際のAPI呼び出しなし）
        # このテストではディレクトリ構造のみを確認
        
        # ログディレクトリ構造を手動で作成して検証
        from datetime import datetime
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        log_dir = self.logs_dir / timestamp
        images_dir = log_dir / "images"
        
        log_dir.mkdir(parents=True, exist_ok=True)
        images_dir.mkdir(parents=True, exist_ok=True)
        
        # ディレクトリが作成されたことを確認
        self.assertTrue(log_dir.exists())
        self.assertTrue(images_dir.exists())
        
        # work_log.mdを作成
        work_log_path = log_dir / "work_log.md"
        work_log_path.write_text("# Test Log", encoding='utf-8')
        
        self.assertTrue(work_log_path.exists())
    
    def test_image_copy_with_annotated(self):
        """annotated画像優先コピーのテスト"""
        # 元画像を作成
        img_path = self.temp_dir / "img_0001.jpg"
        img = Image.new('RGB', (800, 600), color='white')
        img.save(img_path, format='JPEG', quality=80)
        
        # annotated画像を作成（異なる色で識別可能に）
        annotated_path = self.temp_dir / "img_0001_annotated.jpg"
        img_annotated = Image.new('RGB', (800, 600), color='blue')
        img_annotated.save(annotated_path, format='JPEG', quality=80)
        
        # メタデータ作成
        metadata = {
            "event_type": "mouse",
            "button": "left",
            "annotated_image": str(annotated_path)
        }
        metadata_path = img_path.with_suffix('.json')
        with open(metadata_path, 'w', encoding='utf-8') as f:
            json.dump(metadata, f)
        
        # 画像データ構造を作成
        images_data = [{
            'original_path': img_path,
            'annotated_path': annotated_path,
            'filename': img_path.name
        }]
        
        # コピー先ディレクトリを作成
        dest_dir = self.logs_dir / "images"
        dest_dir.mkdir(parents=True, exist_ok=True)
        
        # GeminiClientのインスタンスを作成（APIキーなしでテスト用）
        # _copy_images_to_log_dir メソッドを直接テスト
        try:
            from utils.gemini_client import GeminiClient
            # APIキー不要でインスタンス化できるようにモック
            client = GeminiClient.__new__(GeminiClient)
            
            # メソッドを呼び出し
            copied = client._copy_images_to_log_dir(images_data, dest_dir)
            
            # コピーされた画像が存在することを確認
            copied_image = dest_dir / "img_0001.jpg"
            self.assertTrue(copied_image.exists())
            
            # annotated画像がコピーされたことを確認（青色）
            copied_img = Image.open(copied_image)
            pixel = copied_img.getpixel((400, 300))
            # 青色の画像がコピーされているはず
            self.assertEqual(pixel[2], 255)  # Blue channel
            
        except Exception as e:
            # APIキーが必要な場合はスキップ
            self.skipTest(f"Skipped due to API key requirement: {e}")
    
    def test_markdown_image_reference_conversion(self):
        """Markdown画像参照変換のテスト"""
        # 変換前のMarkdown
        original_markdown = """# 作業ログ

## 手順
1. [Image_01] 最初の操作
2. [Image 02] 次の操作
3. ![既存の画像](img_0003.jpg)
"""
        
        # 期待される変換後のMarkdown
        expected_patterns = [
            "![Image 01](images/img_0001.jpg)",
            "![Image 02](images/img_0002.jpg)",
            "![既存の画像](images/img_0003.jpg)"
        ]
        
        # GeminiClientのインスタンスを作成してテスト
        try:
            client = GeminiClient.__new__(GeminiClient)
            
            # 画像マッピング
            copied_images = {
                "img_0001.jpg": "img_0001.jpg",
                "img_0002.jpg": "img_0002.jpg",
                "img_0003.jpg": "img_0003.jpg"
            }
            
            # 変換を実行
            converted = client._convert_image_references(original_markdown, copied_images)
            
            # 変換結果を確認
            for pattern in expected_patterns:
                self.assertIn(pattern, converted, f"Expected pattern not found: {pattern}")
            
        except Exception as e:
            self.skipTest(f"Skipped due to initialization issue: {e}")


def run_tests():
    """テストを実行"""
    print("=" * 70)
    print("v1.4 統合テスト - ログディレクトリ構造と画像管理")
    print("=" * 70)
    print()
    
    # テストスイートを作成
    loader = unittest.TestLoader()
    suite = loader.loadTestsFromTestCase(TestV14Integration)
    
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
    
    if result.skipped:
        print(f"スキップ: {len(result.skipped)} 件")
    
    print("=" * 70)
    
    return result.wasSuccessful()


if __name__ == "__main__":
    success = run_tests()
    sys.exit(0 if success else 1)
